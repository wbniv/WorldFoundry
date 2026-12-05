#!/usr/bin/env python3
"""Incrementally generate native object registries from their source macros."""
from __future__ import annotations

import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import build_node

ROOT = Path(__file__).resolve().parent.parent
OAS = ROOT / "wfsource/source/oas"
CACHE = ROOT / "build-docker/schema-cache"
PREP = ROOT / "wftools/prep/prep"
REGISTRY = {"objects.s": "objects.c", "objects.cos": "objects.col", "objects.es": "objects.e",
            "objects.hs": "objects.h", "objects.ins": "objects.inc", "objects.lcs": "objects.lc",
            "objects.names.s": "objects.names"}


def verify() -> bool:
    CACHE.mkdir(parents=True, exist_ok=True)
    state = CACHE / "registry-verification.json"
    with (CACHE / "registry-verification.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            old = json.loads(state.read_text())
            parts = old["dependencies"]
            required = set(REGISTRY) | set(REGISTRY.values())
            if (not isinstance(parts, list) or not required <= set(parts)
                    or any(not isinstance(p, str) or Path(p).name != p for p in parts)):
                raise ValueError("invalid cached registry dependencies")
            inputs = [OAS / part for part in parts] + [PREP]
            if old.get("version") == 1 and old.get("fingerprint") == build_node.fingerprint(inputs):
                print("up to date: schema registry", flush=True)
                return False
        except (OSError, ValueError, KeyError, TypeError):
            pass
        print("checking: schema registry", flush=True)
        with tempfile.TemporaryDirectory(prefix="registry-", dir=CACHE) as tmp:
            stage = Path(tmp)
            shutil.copytree(OAS, stage, dirs_exist_ok=True)
            trace = stage / "registry-dependencies.txt"
            env = dict(os.environ, WF_PREP_DEPFILE=str(trace))
            for template, output in REGISTRY.items():
                generated = stage / ("generated-" + output)
                subprocess.run([str(PREP), template, str(generated)], cwd=stage, env=env, check=True)
            parts = set(trace.read_text().splitlines()) | set(REGISTRY.values())
            if not set(REGISTRY) <= parts or any(Path(part).name != part for part in parts):
                raise ValueError("invalid schema registry dependency trace")
            inputs = [OAS / part for part in sorted(parts)]
            for source in inputs:
                staged_source = stage / source.name
                if source.name in REGISTRY.values() and not source.exists() and not staged_source.exists():
                    continue
                if not source.is_file() or not staged_source.is_file() or source.read_bytes() != staged_source.read_bytes():
                    raise RuntimeError(f"{source} changed while generating registry; retry")
            for output in REGISTRY.values():
                source = OAS / output
                generated = stage / ("generated-" + output)
                if not source.is_file() or source.read_bytes() != generated.read_bytes():
                    os.replace(generated, source)
                    print(f"updated: {source}", flush=True)
            data = {"version": 1, "dependencies": sorted(parts),
                    "fingerprint": build_node.fingerprint(inputs + [PREP])}
            temporary = stage / "registry-state.json"
            temporary.write_text(json.dumps(data, sort_keys=True) + "\n")
            os.replace(temporary, state)
    return True


if __name__ == "__main__":
    verify()
