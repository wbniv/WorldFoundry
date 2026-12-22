"""Copy the exported level, hold its animal clocks and author the diagnostic baseline."""

import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "wflevels/baseline"))
import build

root = build.ROOT
name = "aquarium_sea_stars"
src = Path(os.getenv("STARS_SOURCE", root / "wflevels" / name))
mode = sys.argv[2] if len(sys.argv) > 2 else "clear"
flags = {
    "clear": [],
    "fog": ["Linear fog"],
    "absorb": ["Test absorption"],
    "web": ["Test caustics"],
    "both": ["Test absorption", "Test caustics"],
}[mode]
base = build.OUT
out = base / ("stars-profile-" + mode)
dest = out / name
dest.mkdir(parents=True, exist_ok=True)
for pat in (
    "*.iff",
    "*.tga",
    "*.oad",
    "*.flags",
    name + "-standalone.iff.txt",
    "*.png",
):
    for path in src.glob(pat):
        shutil.copyfile(path, dest / path.name)
text = (src / (name + ".lev")).read_text()
for original, change in [
    (
        "INDEXOF_DELTA_TIME st@ dup .2 > if drop 0 else 0 max .05 min then st-dt st!",
        "st-clock st@ 2 < if .04 else 0 then st-dt st!",
    ),
    (
        ": st-dt INDEXOF_DELTA_TIME st@ 0 max .05 min ;",
        ": st-dt 1862 st@ 2 < if .04 else 0 then ;",
    ),
]:
    assert text.count(original) == 1
    text = text.replace(original, change)
marker = """{ 'I32' { 'NAME' "Show framerate" } { 'DATA' 1l } { 'STR' "1" } }"""
assert text.count(marker) == 1
text = text.replace(
    marker,
    marker
    + "".join(
        """\n\t\t{ 'I32' { 'NAME' "%s" } { 'DATA' %dl } { 'STR' "%d" } }"""
        % (key, value, value)
        for key, value in [("Diagnostic override", 1), ("Seed", 7)]
        + [(field, 1) for field in flags]
    ),
)
(dest / (name + ".lev")).write_text(text)
build.OUT = out
build.run(
    "bash",
    root / "wftools/wf_blender/build_level_binary.sh",
    name,
    cwd=root,
    env=dict(os.environ, WF_LEVEL_DIR=str(dest), WF_LEVEL_OUT_DIR=str(out)),
)
level = out / (name + "-standalone.iff")
build.run("python3", root / "scripts/aquarium_about.py", name, level, level, cwd=root)
build.run(
    root / "wftools/cdpack-rs/target/release/cdpack",
    root / "wfsource/source/game/shell.fth",
    level,
    "-o",
    out / "cd.iff",
)
(out / "build-receipt.json").write_text(
    json.dumps(
        dict(levelSha256=build.digest(level), cdSha256=build.digest(out / "cd.iff"))
    )
)
key = out / "development-signing.p12"
if not key.exists():
    key.symlink_to(base / key.name)
if len(sys.argv) > 1:
    build.package(Path(sys.argv[1]), True, profile_path="static")
