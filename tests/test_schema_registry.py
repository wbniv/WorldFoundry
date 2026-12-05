import importlib.util
from pathlib import Path
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("schema_registry", ROOT / "scripts/verify-schema-registry.py")
registry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registry)


def test_registry_build_is_incremental_and_repairs_stale_output(tmp_path, monkeypatch):
    source = tmp_path / "oas"
    source.mkdir()
    for template, output in registry.REGISTRY.items():
        (source / template).write_text(output)
        (source / output).write_text(output)
    (source / "objects.mac").write_text("definitions")
    prep = tmp_path / "prep"
    prep.write_text('''#!/usr/bin/env python3
import os, pathlib, sys
with open(os.environ["WF_PREP_DEPFILE"], "a") as trace:
    trace.write(sys.argv[1] + "\\nobjects.mac\\n")
pathlib.Path(sys.argv[2]).write_bytes(pathlib.Path(sys.argv[1]).read_bytes())
''')
    prep.chmod(0o755)
    monkeypatch.setattr(registry, "OAS", source)
    monkeypatch.setattr(registry, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(registry, "PREP", prep)
    assert registry.verify() is True
    assert registry.verify() is False
    (source / "unrelated.txt").write_text("unused")
    assert registry.verify() is False
    (source / "objects.mac").write_text("changed")
    assert registry.verify() is True
    (source / "objects.h").write_text("stale")
    assert registry.verify() is True
    assert (source / "objects.h").read_text() == "objects.h"
    assert registry.verify() is False
    (source / "objects.h").unlink()
    assert registry.verify() is True
    assert (source / "objects.h").read_text() == "objects.h"
    assert registry.verify() is False
