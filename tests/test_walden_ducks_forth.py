"""The generated Walden Ducks director, run in the real zForth VM, equals timeline.py (see the script)."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("cc") is None or shutil.which("c++") is None, reason="needs a C and C++ compiler")
def test_director_matches_the_reference_model():
    # A fresh interpreter, so that another level's timeline or VM host cannot be the one that is checked.
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "verify_walden_ducks_forth.py")],
                       capture_output=True, text=True, timeout=900)
    print(r.stdout)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-2000:]
    assert r.stdout.strip().endswith("PASS"), r.stdout[-500:]
    assert int(re.search(r"(\d+) samples", r.stdout).group(1)) >= 200
