"""Check whether a successful node proves its exported schema set is reusable.

This is deliberately fail-closed. Callers must separately ensure generated
descriptors are fresh and account for any schemas read directly by generators.
"""
from pathlib import Path
import json
import os

import build_node


def previous_descriptors(state: Path, command: list[str]) -> set[Path] | None:
    """Return last successful classes as hints for a traced, dirty build.

    The caller must trace schema reads and reject unprepared classes; this is
    not sufficient evidence to skip a build or to use an untraced generator.
    """
    try:
        data = json.loads(state.read_text())
        identity, proof = data["identity"], data["schema_proof"]
        if identity["version"] != build_node.CACHE_FORMAT_VERSION or identity["command"] != command:
            return None
        level = Path(proof["level"])
        if not level.is_file() or build_node.fingerprint([level]) != proof["level_fingerprint"]:
            return None
        descriptors = {Path(path) for path in proof["descriptors"]}
        if not descriptors or any(path.suffix != ".oad" for path in descriptors):
            return None
        return descriptors
    except (OSError, ValueError, KeyError, TypeError):
        return None


def reusable_descriptors(state: Path, command: list[str]) -> set[Path] | None:
    try:
        data = json.loads(state.read_text())
        identity = data["identity"]
        proof = data["schema_proof"]
        if identity["version"] != build_node.CACHE_FORMAT_VERSION or identity["command"] != command:
            return None
        level = Path(proof["level"])
        if not level.is_file() or build_node.fingerprint([level]) != proof["level_fingerprint"]:
            return None
        names = set(proof["environment_names"])
        prefixes = proof["environment_prefixes"]
        names.update(name for name in os.environ if any(name.startswith(p) for p in prefixes))
        if {name: os.environ.get(name) for name in sorted(names)} != identity["environment"]:
            return None
        descriptors = {Path(path) for path in proof["descriptors"]}
        if not descriptors or any(path.suffix != ".oad" for path in descriptors):
            return None
        excludes = identity["excludes"]
        for path, digest in data["input_details"].items():
            if Path(path) not in descriptors and build_node.fingerprint([Path(path)], excludes) != digest:
                return None
        if not proof["outputs"]:
            return None
        for path, digest in proof["outputs"].items():
            output = Path(path)
            if not output.is_file() or build_node.fingerprint([output]) != digest:
                return None
        return descriptors
    except (OSError, ValueError, KeyError, TypeError):
        return None
