import importlib.util
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("schema_cache", ROOT / "scripts/update-schema-cache.py")
cache = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache)


def test_schema_cache_tracks_expanded_includes_and_preserves_source(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    (source / "types3ds.s").write_text("types")
    (source / "oadtypes.s").write_text("header types")
    (source / "objects.lc").write_text("objects")
    (source / "sample.oas").write_text("first.inc")
    (source / "sample.oad").write_text("checked-in")
    (source / "sample.ht").write_text("struct Sample { int field; };\n")
    (source / "first.inc").write_text("first")
    (source / "second.inc").write_text("second")
    prep = tmp_path / "prep"
    prep.write_text('''#!/usr/bin/env python3
import os, pathlib, sys
pathlib.Path(os.environ["WF_PREP_DEPFILE"]).write_text("oadtypes.s\\nsample.oas\\n")
text = "struct Sample { int next; };\\n" if pathlib.Path("oadtypes.s").read_text() == "updated" else "struct Sample { int field; };\\n"
pathlib.Path(sys.argv[-1]).write_text(text)
''')
    prep.chmod(0o755)
    compiler = tmp_path / "compiler"
    compiler.write_text('''#!/usr/bin/env python3
import os, pathlib, sys
schema = pathlib.Path(sys.argv[-1])
include = schema.read_text()
depfile = pathlib.Path(os.environ["WF_PREP_DEPFILE"])
depfile.write_text("types3ds.s\\nsample.oas\\n" + include + "\\n")
pathlib.Path(sys.argv[sys.argv.index("-o")+1]).write_text((schema.parent / include).read_text())
''')
    compiler.chmod(0o755)
    monkeypatch.setattr(cache, "OAS", source)
    monkeypatch.setattr(cache, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(cache, "PREP", prep)
    monkeypatch.setattr(cache, "COMPILER", compiler)
    assert cache.update("sample") is True
    assert cache.update("sample") is False
    (source / "unused.inc").write_text("not read")
    assert cache.update("sample") is False
    (source / "first.inc").write_text("changed")
    assert cache.update("sample") is True
    (source / "sample.oas").write_text("second.inc")
    assert cache.update("sample") is True
    assert cache.update("sample") is False
    (source / "first.inc").write_text("no longer read")
    assert cache.update("sample") is False
    assert (source / "sample.oad").read_text() == "checked-in"
    (source / "sample.oas").write_text("missing.inc")
    with pytest.raises(subprocess.CalledProcessError):
        cache.update("sample")
    assert (tmp_path / "cache/sample.oad").read_text() == "second"
    (source / "sample.oas").write_text("second.inc")
    assert cache.update("sample") is False
    (source / "sample.ht").write_text("stale header")
    assert cache.update("sample") is True
    assert (source / "sample.ht").read_text() == "struct Sample { int field; };\n"
    assert cache.update("sample") is False
    (source / "sample.ht").unlink()
    assert cache.update("sample") is True
    assert (source / "sample.ht").read_text() == "struct Sample { int field; };\n"
    assert cache.update("sample") is False
    assert (tmp_path / "cache/sample.oad").read_text() == "second"
    (source / "oadtypes.s").write_text("updated")
    assert cache.update("sample") is True
    assert (source / "sample.ht").read_text() == "struct Sample { int next; };\n"
    assert cache.update("sample") is False
