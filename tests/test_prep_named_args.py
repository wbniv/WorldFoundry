"""prep's named macro arguments (`name=>value`), with and without spaces around `=>`.

The OAS field macros take `stepUp=>5` (docs/plans/2026-12-03-slider-up-down-steps.md).
Two trim loops in wftools/prep/macro.cc used to hang on a space beside `=>`: the name's
trailing-space loop erased from the value, and the value's leading-space loop erased its
second character. Every expansion runs under a 10 s timeout so a hang fails the test.

The binary under test is wftools/prep/prep, the one the OAD builds pass to oas2oad
(`--prep=`), brought up to date the same way scripts/prepare-schema-view-in-container.sh does.
"""
import os
from pathlib import Path
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT / "wftools/prep/prep"
TIMEOUT = 10


@pytest.fixture(scope="module")
def prep():
    env = {**os.environ, "WF_PREP_CXX_VERSION": subprocess.run(
        ["g++", "--version"], capture_output=True, text=True, check=True).stdout}
    subprocess.run(
        ["python3", "scripts/build_node.py", "--state", "build-docker/build-nodes/prep.json",
         "--input", "wftools/prep", "--input", "wfsource/source/pigsys",
         "--input", "wfsource/source/cpplib", "--input", "wfsource/source/streams",
         "--env", "WF_PREP_CXX_VERSION",
         "--exclude", "__pycache__", "--exclude", "*.pyc", "--exclude", "*.md", "--exclude", "*.log",
         "--output", "wftools/prep/prep", "--", "bash", "wftools/prep/build.sh"],
        cwd=ROOT, env=env, check=True, timeout=600)
    assert PREP.is_file()
    return PREP


def expand(prep, tmp_path, body):
    source = tmp_path / "named.s"
    source.write_text("@define STEP(name, lo=0, stepUp=0, stepDown=0) [name|lo|stepUp|stepDown]\n" + body)
    output = tmp_path / "named.pp"
    subprocess.run([str(prep), str(source), str(output)], cwd=tmp_path, check=True, timeout=TIMEOUT)
    return output.read_text()


def test_named_argument_without_spaces(prep, tmp_path):
    assert "[a|0|5|0]" in expand(prep, tmp_path, "STEP(a,stepUp=>5)\n")


def test_named_argument_with_spaces_around_the_arrow(prep, tmp_path):
    text = expand(prep, tmp_path, "STEP(b, stepUp => 5)\nSTEP(c,stepDown =>2)\nSTEP(d,stepUp=>  7)\n")
    assert "[b|0|5|0]" in text
    assert "[c|0|0|2]" in text
    assert "[d|0|7|0]" in text


def test_two_named_arguments_after_positional_ones(prep, tmp_path):
    assert "[e|3|4|1]" in expand(prep, tmp_path, "STEP(e,3,stepUp=>4,stepDown=>1)\n")

