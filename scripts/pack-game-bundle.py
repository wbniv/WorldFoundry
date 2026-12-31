#!/usr/bin/env python3
"""Pack a game's CD bundle when the packer, shell, font or levels change."""
import hashlib
import os
from pathlib import Path
import sys

import build_node
import level_manifest


def main() -> None:
    if len(sys.argv) != 3 or Path(sys.argv[1]).name != sys.argv[1]:
        raise SystemExit("usage: pack-game-bundle.py MANIFEST_NAME OUTPUT")
    game, output = sys.argv[1], Path(sys.argv[2])
    menu = game.endswith("-menu")
    # World select and direct launch must use the same level indices.
    manifest = Path("wflevels") / (("smb-menu" if game == "smb" else game) + ".manifest")
    levels = [manifest.parent / entry.file for entry in level_manifest.read(manifest).entries]
    output.parent.mkdir(parents=True, exist_ok=True)
    packer = Path(os.environ.get("WF_CDPACK", "wftools/cdpack-rs/target/release/cdpack"))
    shell = Path("wfsource/source/game") / ("shell-menu.fth" if menu else "shell.fth")
    font = shell.with_name("ui-font.wfga")
    args = ["--manifest", str(manifest)] if menu else [str(level) for level in levels]
    key = hashlib.sha256(str(output.resolve()).encode()).hexdigest()[:16]
    state = Path("build-docker/build-nodes") / f"game-{game}-{key}.json"
    build_node.run(state, [Path(__file__), Path("scripts/build_node.py"), Path("scripts/level_manifest.py"),
                           packer, shell, font, *levels, manifest], [output],
                   [str(packer), str(shell), *args, "-o", str(output)], [])


if __name__ == "__main__":
    main()
