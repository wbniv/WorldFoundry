"""Build a diagnostic copy only. The regular pond always uses the player's settings."""

from pathlib import Path
import os
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "investigations/2026-12-31-mature-maple"))
from replay import ROOT, SOURCE, LEVEL, settings

OUT = ROOT / "build-docker/pond-sky"
FIELDS = (
    "Sky dome",
    "Rim lantern",
    "Bamboo row",
    "Bamboo clusters",
    "Stalks per cluster",
)
MODES = {
    "Flat, brass": (0, 0, 0, 5, 3),
    "Sky, brass": (1, 0, 0, 5, 3),
    "Flat, stone": (0, 1, 0, 5, 3),
    "Default": (1, 1, 0, 5, 3),
    "No shrubs": (1, 1, 1, 5, 3),
    "Dense": (1, 1, 0, 8, 6),
}


def prepare():
    dest = OUT / LEVEL
    dest.mkdir(exist_ok=True, parents=True)
    for pattern in ("*.iff", "*.tga", "*-standalone.iff.txt", "textile.flags"):
        for f in SOURCE.glob(pattern):
            shutil.copy(f, dest / f.name)
    owner, fields = settings()
    script = (SOURCE / (LEVEL + ".lev")).read_text()
    script = script.replace("INDEXOF_WALL_HOUR read-mailbox", "18").replace(
        "INDEXOF_WALL_MINUTE read-mailbox", "13"
    )
    # In this diagnostic only, use the live row switch for a bare crest.
    # Keep the normal bamboo groups fixed so only the shrub pass changes.
    assert (
        script.count("dup 709 write-mailbox") == script.count(": bp-bamboo bp-row") == 1
    )
    script = script.replace(
        "dup 709 write-mailbox", "dup bp-row if drop 0 then 709 write-mailbox"
    ).replace(": bp-bamboo bp-row", ": bp-bamboo 0")
    words = [
        f": bench-set >r dup {owner} r@ property@ drop <> if {owner} r@ property! drop else drop then r> drop ;",
        ": bench-tick INDEXOF_WALL_MINUTE read-mailbox 6 mod",
    ]
    for minute, values in enumerate(MODES.values()):
        words.append(f"dup {minute} = if")
        words.extend(
            f"{value} {fields[key]} bench-set" for key, value in zip(FIELDS, values)
        )
        words.append("then")
    words.append("drop ;")
    assert script.count(": bp-tick bp-lights") == script.count("m-clock m-tree") == 1
    script = script.replace(
        ": bp-tick bp-lights", " ".join(words) + " : bp-tick bench-tick bp-lights"
    ).replace(
        "m-clock m-tree",
        "m-clock INDEXOF_WALL_SECOND read-mailbox 4 / dup floor - 122 write-mailbox m-tree",
    )
    (dest / (LEVEL + ".lev")).write_text(script)
    subprocess.run(
        ["bash", "wftools/wf_blender/build_level_binary.sh", LEVEL],
        cwd=ROOT,
        env=dict(
            os.environ,
            WF_LEVEL_DIR=str(dest),
            WF_LEVEL_OUT_DIR=str(OUT),
            WF_ROTATION_TIMER="1",
        ),
        check=True,
    )
    assert (dest / "Perm.tga").read_bytes() == (SOURCE / "Perm.tga").read_bytes()


if __name__ == "__main__":
    prepare()
