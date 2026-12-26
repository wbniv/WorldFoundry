"""tests/level_files_plugin.py: a missing built level fails the session, naming `task levels-build`,
and never turns into a skip. Plan: docs/plans/2026-12-18-stop-tracking-built-levels.md, Phase 2.
Its level names are made up (zz_fake), so that the plugin in the outer session ignores them."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

TEST = '''
from pathlib import Path
LEVEL = Path(__file__).parent / "wflevels" / "zz_fake-standalone.iff"
def test_reads_the_level():
    assert LEVEL.read_bytes() == b"level"
def test_names_a_piece_only():
    assert "zz_fake_piece.iff"
'''


def run(tmp_path, expected):
    (tmp_path / "test_needs_level.py").write_text(TEST)
    env = dict(os.environ, WF_LEVEL_FILES_ROOT=str(tmp_path), WF_LEVEL_FILES_EXPECTED=expected,
               PYTHONPATH=str(HERE))
    return subprocess.run([sys.executable, "-m", "pytest", "-p", "level_files_plugin", "-p", "no:cacheprovider",
                           "-rs", str(tmp_path / "test_needs_level.py")], cwd=tmp_path, env=env,
                          capture_output=True, text=True)


def test_missing_level_errors_and_names_levels_build(tmp_path):
    r = run(tmp_path, "wflevels/zz_fake-standalone.iff,wflevels/zz_fake.iff")
    assert r.returncode != 0, r.stdout
    assert "task levels-build" in r.stdout
    assert "wflevels/zz_fake-standalone.iff" in r.stdout
    assert "wflevels/zz_fake.iff" not in r.stdout.replace("wflevels/zz_fake.iff,", "")   # not named by the test
    assert "skipped" not in r.stdout.splitlines()[-1]
    assert "2 errors" in r.stdout.splitlines()[-1]


def test_present_level_passes(tmp_path):
    (tmp_path / "wflevels").mkdir()
    (tmp_path / "wflevels/zz_fake-standalone.iff").write_bytes(b"level")
    r = run(tmp_path, "wflevels/zz_fake-standalone.iff")
    assert r.returncode == 0, r.stdout
    assert "2 passed" in r.stdout.splitlines()[-1]


def test_names_that_are_not_built_levels_are_ignored(tmp_path):
    r = run(tmp_path, "wflevels/other.iff")      # the test names zz_fake-standalone.iff, which nothing builds
    assert "task levels-build" not in r.stdout
