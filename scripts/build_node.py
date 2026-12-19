#!/usr/bin/env python3
"""Content-addressed build nodes for generated levels and bundles.

Inputs and outputs are explicit. A node is skipped only if its inputs, command,
environment, and all outputs still match its last successful invocation. State
is disposable and lives outside the source tree's tracked files.
"""
from __future__ import annotations

import argparse
import fcntl
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

# Bump when fingerprint or freshness semantics change. Logging and refactors
# should not invalidate every successfully built asset.
CACHE_FORMAT_VERSION = 1


class FullSchemaViewRequired(Exception):
    """The selective view must be expanded or replaced before retrying."""

    def __init__(self, message: str, missing: set[str] | None = None):
        super().__init__(message)
        self.missing = missing or set()


def report_schema_retry(error: FullSchemaViewRequired) -> int:
    """Write the caller's optional per-invocation retry request atomically."""
    request = os.environ.get("WF_SCHEMA_MISSING_FILE")
    if request and error.missing:
        destination = Path(request)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=destination.parent, prefix=".schema-request-", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(sorted(error.missing), stream)
            stream.write("\n")
        os.replace(temporary, destination)
    print(error, file=sys.stderr)
    return 75


def fingerprint(paths: list[Path], excludes: list[str] | None = None, skip: frozenset | set = frozenset()) -> str:
    """Digest of paths and their contents. `skip` is paths left out wherever they appear, below a directory too: a
    node's own declared outputs, which can sit inside an input directory (wftools/prep/prep inside wftools/prep) and
    would otherwise change that directory's digest while the command writes them."""
    digest = hashlib.sha256()
    for path in sorted(paths, key=str):
        if path in skip or any(fnmatch.fnmatchcase(path.name, pattern) for pattern in (excludes or [])):
            continue
        digest.update(os.fsencode(str(path)) + b"\0")
        if not path.exists():
            digest.update(b"missing\0")
        elif path.is_dir():
            digest.update(b"dir\0")
            digest.update(fingerprint(list(path.iterdir()), excludes, skip).encode())
        elif path.is_file():
            digest.update(b"file\0")
            with path.open("rb") as source:
                while chunk := source.read(1024 * 1024):
                    digest.update(chunk)
        else:
            raise ValueError(f"unsupported input: {path}")
    return digest.hexdigest()


def run(state: Path, inputs: list[Path], outputs: list[Path], command: list[str],
        environment: list[str], environment_prefixes: list[str] | None = None,
        excludes: list[str] | None = None, schema_level: Path | None = None,
        artifact_level: Path | None = None, allow_schema_only: bool = False,
        trace_schemas: bool = False) -> bool:
    """Run a node if needed; return True when the command ran."""
    if not command or not outputs:
        raise ValueError("a build node needs a command and at least one output")
    if trace_schemas and schema_level is None:
        raise ValueError("schema tracing requires a level export")
    state.parent.mkdir(parents=True, exist_ok=True)
    lock = state.with_suffix(state.suffix + ".lock")
    with lock.open("a") as lockfile:
        fcntl.flock(lockfile, fcntl.LOCK_EX)
        try:
            previous = json.loads(state.read_text())
        except (OSError, ValueError):
            previous = None
        schema_directory = Path("wfsource/source/oas").resolve()
        schema_reads: set[str] = set()
        if trace_schemas and previous:
            recorded = previous.get("schema_reads", [])
            if (not isinstance(recorded, list) or
                    any(not isinstance(name, str) or Path(name).name != name or not name.lower().endswith(".oad")
                        for name in recorded)):
                previous = None
            else:
                schema_reads = set(recorded)
        names = set(environment)
        names.update(k for k in os.environ if any(k.startswith(p) for p in (environment_prefixes or [])))
        def current_inputs() -> list[Path]:
            if schema_level is None:
                return inputs
            from level_schema_inputs import level_schema_inputs
            base = inputs + level_schema_inputs(schema_level)
            return base + [schema_directory / name for name in sorted(schema_reads)
                           if schema_directory / name not in base]
        def current_outputs(strict: bool = False) -> list[Path]:
            if artifact_level is None:
                return outputs
            from level_artifacts import artifacts
            return outputs + artifacts(artifact_level, strict=strict)
        active_inputs = current_inputs()
        active_outputs = current_outputs()
        # Inputs that are also declared outputs may be deliberately refreshed by
        # a recipe. Other explicit inputs must remain stable until it finishes.
        stable_inputs = [path for path in inputs if path not in outputs]
        own_outputs = frozenset(outputs)   # an output inside an input directory is not one of that directory's inputs
        stable_before = fingerprint(stable_inputs, excludes, own_outputs)
        input_details = {str(path): fingerprint([path], excludes, own_outputs) for path in active_inputs}
        identity = {"version": CACHE_FORMAT_VERSION, "command": command,
                    "environment": {k: os.environ.get(k) for k in sorted(names)},
                    "excludes": excludes or [], "inputs": fingerprint(active_inputs, excludes, own_outputs)}
        if schema_level is not None:
            identity["schema_level"] = str(schema_level)
        if artifact_level is not None:
            identity["artifact_level"] = str(artifact_level)
        if trace_schemas:
            identity["trace_schemas"] = True
        def schema_proof() -> dict | None:
            if schema_level is None:
                return None
            from level_schema_inputs import level_schema_inputs
            descriptors = {p for p in level_schema_inputs(schema_level) if p.suffix == ".oad"}
            descriptors.update(schema_directory / name for name in schema_reads)
            return {
                "level": str(schema_level),
                "level_fingerprint": fingerprint([schema_level]),
                "descriptors": [str(p) for p in sorted(descriptors)],
                "outputs": {str(p): fingerprint([p]) for p in active_outputs},
                "environment_names": sorted(environment),
                "environment_prefixes": sorted(environment_prefixes or []),
            }

        fresh = (all(path.is_file() for path in active_outputs) and previous is not None
                 and previous.get("identity") == identity
                 and previous.get("outputs") == fingerprint(active_outputs))
        selection_file = Path("wfsource/source/oas/.wf-schema-selection.json")
        if schema_level is not None and selection_file.is_file():
            from level_schema_inputs import level_schema_inputs
            selection = set(json.loads(selection_file.read_text()))
            needed = {p.stem for p in level_schema_inputs(schema_level)
                      if p.suffix == ".oad" and p.with_suffix(".oas").is_file()}
            schema_only = False
            if not fresh and allow_schema_only and previous:
                from schema_selection import reusable_descriptors
                old_identity = previous.get("identity", {}) if previous else {}
                schema_only = (set(input_details) == set(previous.get("input_details", {}))
                               and {k: v for k, v in identity.items() if k != "inputs"}
                               == {k: v for k, v in old_identity.items() if k != "inputs"}
                               and reusable_descriptors(state, command) is not None)
            unprepared = needed - selection
            if unprepared and trace_schemas:
                raise FullSchemaViewRequired("export references unprepared schemas", unprepared)
            if (not fresh and not schema_only and not trace_schemas) or unprepared:
                raise FullSchemaViewRequired("level changed; retry with a complete schema view")
        if fresh:
            proof = schema_proof()
            if proof is not None and previous.get("schema_proof") != proof:
                previous["schema_proof"] = proof
                tmp = state.with_suffix(state.suffix + ".tmp")
                tmp.write_text(json.dumps(previous, sort_keys=True) + "\n")
                tmp.replace(state)
            print(f"up to date: {state.stem}", flush=True)
            return False
        changed = []
        if previous:
            old_inputs = previous.get("input_details", {})
            changed = sorted(p for p in set(old_inputs) | set(input_details)
                             if old_inputs.get(p) != input_details.get(p))
        print(f"building: {state.stem}" + (" (changed: " + ", ".join(changed) + ")" if changed else ""), flush=True)
        if schema_level is not None and trace_schemas:
            from schema_access import SchemaAccess, SchemaTraceError
            try:
                with SchemaAccess(selection_file.parent) as watch:
                    result = subprocess.run(command)
                    opened = watch.opened()
            except (OSError, SchemaTraceError) as error:
                raise FullSchemaViewRequired("schema access trace failed; retry with a complete view") from error
            from level_schema_inputs import level_schema_inputs
            if selection_file.is_file():
                actual = {Path(name).stem.lower() for name in opened
                          if (selection_file.parent / name).with_suffix(".oas").is_file()}
                actual.update(p.stem.lower() for p in level_schema_inputs(schema_level)
                              if p.suffix == ".oad" and p.with_suffix(".oas").is_file())
                missing = actual - {name.lower() for name in selection}
                if missing:
                    raise FullSchemaViewRequired("new schema reads require a retry", missing)
            result.check_returncode()
            schema_reads = opened
        else:
            subprocess.run(command, check=True)
        active_outputs = current_outputs(strict=True)
        missing = [str(p) for p in active_outputs if not p.is_file()]
        if missing:
            raise RuntimeError("build did not produce: " + ", ".join(missing))
        final_outputs = fingerprint(active_outputs)
        # Recompute after the command: some builders deliberately refresh input
        # assets as part of generation. Capture the final identity before the
        # stability check: a later edit must not be recorded against this output.
        active_inputs = current_inputs()
        final_inputs = fingerprint(active_inputs, excludes, own_outputs)
        final_details = {str(path): fingerprint([path], excludes, own_outputs) for path in active_inputs}
        if fingerprint(stable_inputs, excludes, own_outputs) != stable_before:
            raise RuntimeError("build inputs changed while the command was running; retry")
        if fingerprint(active_outputs) != final_outputs:
            raise RuntimeError("build outputs changed while the result was being recorded; retry")
        identity["inputs"] = final_inputs
        data = {"identity": identity, "outputs": final_outputs,
                "input_details": final_details}
        if trace_schemas:
            data["schema_reads"] = sorted(schema_reads)
        proof = schema_proof()
        if proof is not None:
            data["schema_proof"] = proof
        tmp = state.with_suffix(state.suffix + ".tmp")
        tmp.write_text(json.dumps(data, sort_keys=True) + "\n")
        tmp.replace(state)
        return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--input", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, action="append", required=True)
    parser.add_argument("--env", action="append", default=[])
    parser.add_argument("--env-prefix", action="append", default=[])
    parser.add_argument("--exclude", action="append", default=[], help="ignore matching basenames in input trees")
    parser.add_argument("--schema-level", type=Path, help="discover schema inputs from this generated .lev")
    parser.add_argument("--artifact-level", type=Path, help="verify the exported level and its generated assets")
    parser.add_argument("--trace-schemas", action="store_true", help="trace schema opens in a selective view")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    run(args.state, args.input, args.output, command, args.env, args.env_prefix, args.exclude, args.schema_level,
        args.artifact_level, trace_schemas=args.trace_schemas)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except FullSchemaViewRequired as error:
        sys.exit(report_schema_retry(error))
