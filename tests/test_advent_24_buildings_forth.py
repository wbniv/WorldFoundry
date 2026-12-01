"""pytest wrapper: the Advent 24 Buildings directors in the real zForth VM against timeline.py, and the model's self-test."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_timeline_selftest():
    r = subprocess.run([sys.executable, str(ROOT / "wflevels/advent_24_buildings/timeline.py"), "--selftest"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_forth_matches_timeline():
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "verify_advent_24_buildings_forth.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
