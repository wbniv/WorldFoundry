#!/usr/bin/env python3
"""Update the Seahorse Grid level and Dream bundle from the planted tank."""
from pathlib import Path
import os
import re
import sys

import build_node

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ROOT / "wflevels"
STATE = ROOT / "build-docker/build-nodes"
PACKER = ROOT / "wftools/cdpack-rs/target/release/cdpack"
SHELL = ROOT / "wfsource/source/game/shell.fth"
FONT = ROOT / "wfsource/source/game/ui-font.wfga"
EXCLUDES = ["__pycache__", "*.pyc", "*.md", "*.log", "*.log.htm", "*screensaver*.fth"]
MESHES = {"sea_urchin.iff", "seahorse_f_fins.iff", "seahorse_m_body.iff",
          "seahorse_m_fins.iff", "seahorse_f_body.iff"}


def source_assets():
    source = LEVELS / "aquarium_plants"
    paths = [source / "aquarium_plants.lev", source / "textile.flags"]
    for name in sorted(MESHES):
        mesh = source / name
        paths.append(mesh)
        if mesh.is_file():
            # The model's texture references are embedded in its IFF bytes.
            for texture in set(re.findall(rb"[A-Za-z0-9_-]+\.tga", mesh.read_bytes())):
                paths.append(source / texture.decode("ascii"))
    return paths


def check_meshes():
    asset_list = (LEVELS / "seahorse_grid/asset.inc").read_text()
    actual = set(re.findall(r"ROOM_ENTRY\(([^,]+),", asset_list))
    if actual != MESHES:
        raise ValueError(f"Seahorse mesh dependencies changed: expected {sorted(MESHES)}, got {sorted(actual)}")


def main():
    level = LEVELS / "seahorse_grid-standalone.iff"
    build_node.run(STATE / "seahorse-grid.json", [
        Path(__file__), ROOT / "scripts/build-seahorse-grid-level.py", ROOT / "scripts/level_asset_links.py",
        ROOT / "scripts/about_art.py", ROOT / "android/screensaver/art-src/seahorse-grid-frame.png",
        ROOT / "wftools/wf_blender/build_level_binary.sh",
        ROOT / "wftools/iffcomp-rs/target/release/iffcomp", ROOT / "wftools/levcomp-rs/target/release/levcomp",
        ROOT / "wftools/textile-rs/target/release/textile", *source_assets()],
        [LEVELS / "seahorse_grid.iff", level, LEVELS / "seahorse_grid/asset.inc"],
        ["python3", str(ROOT / "scripts/build-seahorse-grid-level.py")],
        ["WF_LEVCOMP_ARGS"], excludes=EXCLUDES, schema_level=LEVELS / "seahorse_grid/seahorse_grid.lev",
        allow_schema_only=True, trace_schemas=True)
    check_meshes()
    if sys.argv[1:] == ["--level-only"]:
        return
    bundle = LEVELS / "seahorse-screensaver-cd.iff"
    build_node.run(STATE / "seahorse-bundle.json", [PACKER, SHELL, FONT, level], [bundle],
                   [str(PACKER), str(SHELL), str(level), "-o", str(bundle)], [])
    if b"UIFT" not in bundle.read_bytes()[:2048]:
        raise RuntimeError("cdpack is stale: rebuild wftools/cdpack-rs to include the UI font")
    assets = ROOT / "android/screensaver/src/seahorse/assets"
    assets.mkdir(parents=True, exist_ok=True)
    link = assets / "cd.iff"
    relative = Path(os.path.relpath(bundle, assets))
    if not link.is_symlink() or Path(os.readlink(link)) != relative:
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(relative)


if __name__ == "__main__":
    try:
        main()
    except build_node.FullSchemaViewRequired as error:
        sys.exit(build_node.report_schema_retry(error))
