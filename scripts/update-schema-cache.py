#!/usr/bin/env python3
"""Compile one OAS descriptor into an isolated, content-addressed cache.

The source tree's checked-in descriptors are never overwritten. prep records
the actual expanded includes so edits only invalidate the schemas that read
them. This command is a building block for the level build; callers must use
the cached descriptors explicitly before they can replace checked-in inputs.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import build_node

ROOT = Path(__file__).resolve().parent.parent
OAS = ROOT / "wfsource/source/oas"
CACHE = ROOT / "build-docker/schema-cache"
PREP = ROOT / "wftools/prep/prep"
COMPILER = ROOT / "wftools/oas2oad-rs/target/release/oas2oad"
SOURCE_SUFFIXES = {".oas", ".inc", ".h", ".ht", ".s", ".p", ".lc"}


def canonical_header(text: str) -> str:
    """Match regen-headers.sh's cstruct filter without modifying the source tree."""
    lines = []
    for line in text.splitlines():
        line = line.rstrip(" \t\r")
        if not line:
            continue
        fields = line.split('"')
        for index in range(1, len(fields), 2):
            fields[index] = re.sub(r"[^A-Za-z0-9_]", "", fields[index])
        lines.append("".join(fields))
    return "".join(line + "\n" for line in lines)


def update(name: str) -> bool:
    if not name or Path(name).name != name or not (OAS / f"{name}.oas").is_file():
        raise ValueError(f"unknown schema: {name!r}")
    for executable in (PREP, COMPILER):
        if not executable.is_file():
            raise FileNotFoundError(executable)
    CACHE.mkdir(parents=True, exist_ok=True)
    state = CACHE / f"{name}.json"
    output = CACHE / f"{name}.oad"
    with (CACHE / f"{name}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            old = json.loads(state.read_text())
            parts = old["dependencies"]
            if (not isinstance(parts, list) or not {"types3ds.s", "oadtypes.s", "objects.lc", f"{name}.oas", f"{name}.ht"} <= set(parts)
                    or any(not isinstance(p, str) or Path(p).name != p for p in parts)):
                raise ValueError("invalid cached dependency")
            dependencies = [OAS / part for part in parts]
        except (OSError, ValueError, KeyError, TypeError):
            old, dependencies = None, []
        tool_versions = [subprocess.check_output([tool, "--version"], text=True).splitlines()[0]
                         for tool in ("g++", "objcopy")]
        def identity(paths: list[Path]) -> dict:
            return {"version": 2, "inputs": build_node.fingerprint(paths + [PREP, COMPILER]),
                    "tool_versions": tool_versions}
        if old and output.is_file() and old.get("identity") == identity(dependencies) and old.get("output") == build_node.fingerprint([output]):
            print(f"up to date: schema-{name}", flush=True)
            return False
        print(f"building: schema-{name}", flush=True)
        with tempfile.TemporaryDirectory(prefix=f"schema-{name}-", dir=CACHE) as tmp:
            stage = Path(tmp)
            for source in OAS.iterdir():
                if source.is_file() and source.suffix in SOURCE_SUFFIXES:
                    shutil.copyfile(source, stage / source.name)
            trace = stage / "dependencies.txt"
            generated = stage / "result.oad"
            env = dict(os.environ, WF_PREP_DEPFILE=str(trace))
            subprocess.run([str(COMPILER), f"--prep={PREP}", f"--types={stage / 'types3ds.s'}",
                            f"--objects-lc={stage / 'objects.lc'}", "-o", str(generated),
                            str(stage / f"{name}.oas")], env=env, check=True)
            header_trace = stage / "header-dependencies.txt"
            header_pp = stage / "header.pp"
            subprocess.run([str(PREP), f"-dTYPEFILE_OAS={name}", "oadtypes.s", str(header_pp)],
                           cwd=stage, env=dict(os.environ, WF_PREP_DEPFILE=str(header_trace)), check=True)
            header = stage / f"{name}.ht"
            generated_header = canonical_header(header_pp.read_text())
            parts = set(trace.read_text().splitlines()) | set(header_trace.read_text().splitlines()) | {"objects.lc", f"{name}.ht"}
            if (not {"types3ds.s", "oadtypes.s", "objects.lc", f"{name}.oas", f"{name}.ht"} <= parts
                    or any(Path(part).name != part for part in parts)):
                raise ValueError(f"{name}: invalid prep dependency trace")
            dependencies = [OAS / part for part in sorted(parts)]
            for source in dependencies:
                staged_source = stage / source.name
                if source.name == f"{name}.ht" and not source.exists() and not staged_source.exists():
                    continue
                if not source.is_file() or not staged_source.is_file() or source.read_bytes() != staged_source.read_bytes():
                    raise RuntimeError(f"{source} changed while compiling; retry")
            # Headers are generated inputs to native builds. Refresh just this
            # schema after checking the source snapshot; keep unchanged files
            # untouched so incremental builds remain idle.
            source_header = OAS / f"{name}.ht"
            if not source_header.is_file() or source_header.read_text() != generated_header:
                staged_header = stage / "generated.ht"
                staged_header.write_text(generated_header)
                os.replace(staged_header, source_header)
                print(f"updated: {source_header}", flush=True)
            new_identity = identity(dependencies)
            if not output.is_file() or output.read_bytes() != generated.read_bytes():
                os.replace(generated, output)
            data = {"identity": new_identity, "dependencies": sorted(parts),
                    "output": build_node.fingerprint([output])}
            tmp_state = stage / "state.json"
            tmp_state.write_text(json.dumps(data, sort_keys=True) + "\n")
            os.replace(tmp_state, state)
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", help="OAS filename stem")
    update(parser.parse_args().schema)
