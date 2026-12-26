"""A level .iff carries its corresponding .lvl, so a level and the bundles built from it cannot drift apart.

Regression guard (triage 2026-11-26). 7ed6d60c5 ("Check in Aquarium and Clocks development build inputs") committed
an smb_w1_1.iff and smb_w1_1-standalone.iff built from an older .lvl, one without the Level Settings object
("Show framerate") that 8c78b004a gave every reachable level; wflevels/smb_w1_1/smb_w1_1.lvl still had it. The SMB
bundles (smb-cd.iff, smb-menu-cd.iff, the main cd.iff) were built from the right level, so five bundle tests failed
saying the bundles were stale, when the level was. iffcomp copies the .lvl into the .iff byte for byte, so checking
the copy finds this at the level, before any bundle is blamed.

Scope covers the Aquarium tanks and game levels previously checked from Git.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import level_producers as lp  # noqa: E402


def pairs():
    # Discover the tanks from their recipes. Looking for tracked .lvl files
    # would silently drop the regression check after untracking them.
    plan, _ = lp.build_plan(ROOT)
    tanks = next(p["levels"] for p in plan if p["name"] == "aquarium")
    levels = {name for name in tanks if name.startswith("aquarium")}
    levels.update({"condo_639_640", "dome", "filelight", "moon_site01",
                   "qbert_practice", "treemap", "smb_w1_1", "smb_w1_2", "smb_w1_3", "smb_w1_4"})
    for name in sorted(levels):
        lvl = ROOT / "wflevels" / name / f"{name}.lvl"
        for path in lp.level_outputs(name):
            yield pytest.param(lvl, ROOT / path, id=Path(path).name)


@pytest.mark.parametrize("lvl, iff", list(pairs()))
def test_the_iff_holds_the_lvl(lvl, iff):
    assert lvl.read_bytes() in iff.read_bytes(), \
        f"{iff.relative_to(ROOT)} was not built from {lvl.relative_to(ROOT)}: rebuild the level (task build-level -- {lvl.stem})"


@pytest.mark.parametrize('filename', ['filesys.iff', 'filesys-standalone.iff'])
def test_filesys_iff_holds_its_lvl(filename):
    # This historical level has no Level Settings sheet, but its binaries
    # must still correspond to the level source.
    lvl = (ROOT / 'wflevels/filesys/filesys.lvl').read_bytes()
    assert lvl in (ROOT / 'wflevels' / filename).read_bytes()
