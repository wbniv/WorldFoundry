"""Regression for commas in quoted arguments to OAS macros."""
import os
from pathlib import Path
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_prep_keeps_gold_help_text_in_one_macro_argument(tmp_path):
    prep = Path(os.environ.get("WF_PREP_TEST_BIN", ROOT / "wftools/prep/prep"))
    if not prep.is_file():
        pytest.skip("build wftools/prep first")
    output = tmp_path / "gold.pp"
    subprocess.run([str(prep), "-DTYPEFILE_OAS=gold", "types3ds.s", str(output)],
                   cwd=ROOT / "wfsource/source/oas", check=True)
    lines = [line for line in output.read_text().splitlines() if '"Gold Value"' in line]
    assert len(lines) == 1
    assert '"coins awarded per pickup (0 = none, e.g. a power-up reusing the gold class)", SHOW_AS_NUMBER, -1, -1' in lines[0]


def test_prep_preserves_empty_and_nested_arguments(tmp_path):
    prep = Path(os.environ.get("WF_PREP_TEST_BIN", ROOT / "wftools/prep/prep"))
    if not prep.is_file():
        pytest.skip("build wftools/prep first")
    source = tmp_path / "args.s"
    source.write_text('@define WRAP(a=default,b=default) a | b\nWRAP(,second)\nWRAP(call(1,2),"left, right")\n')
    output = tmp_path / "args.pp"
    subprocess.run([str(prep), str(source), str(output)], cwd=tmp_path, check=True)
    text = output.read_text()
    assert "default | second" in text
    assert 'call(1,2) | "left, right"' in text


def test_prep_records_expanded_includes(tmp_path):
    prep = Path(os.environ.get("WF_PREP_TEST_BIN", ROOT / "wftools/prep/prep"))
    if not prep.is_file():
        pytest.skip("build wftools/prep first")
    (tmp_path / "root.s").write_text('@define CHOICE nested\n@include CHOICE@+.inc\n')
    (tmp_path / "nested.inc").write_text('@include deeper.inc\n')
    (tmp_path / "deeper.inc").write_text('included\n')
    depfile = tmp_path / "dependencies.txt"
    subprocess.run([str(prep), "root.s", str(tmp_path / "result.pp")], cwd=tmp_path,
                   env={**os.environ, "WF_PREP_DEPFILE": str(depfile)}, check=True)
    assert set(depfile.read_text().splitlines()) == {"root.s", "nested.inc", "deeper.inc"}
