#!/usr/bin/env python3
"""Prepare an isolated schema directory populated from the incremental cache.

The returned directory is a private snapshot under build-docker/schema-views.
It can be mounted read-only over /src/wfsource/source/oas for one container
invocation. APK build entry points prepare and mount it automatically.
"""
from __future__ import annotations

import importlib.util
import argparse
from contextlib import redirect_stdout
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

import build_node

ROOT = Path(__file__).resolve().parent.parent
OAS = ROOT / "wfsource/source/oas"
VIEWS = ROOT / "build-docker/schema-views"
spec = importlib.util.spec_from_file_location("schema_cache", ROOT / "scripts/update-schema-cache.py")
assert spec and spec.loader
schema_cache = importlib.util.module_from_spec(spec)
spec.loader.exec_module(schema_cache)


def prepare(required: set[str] | None = None) -> Path:
    """Return a reusable frozen view; reject concurrent source changes.

    If required is supplied, regenerate only those descriptors and leave the
    remaining checked-in descriptors in the view. The caller must ensure all
    schemas actually read by the build are included; the default is the safe
    complete view.
    """
    VIEWS.mkdir(parents=True, exist_ok=True)
    with (VIEWS / ".prepare.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        sources = {p.stem for p in OAS.glob("*.oas")}
        available = {name for name in sources if (OAS / f"{name}.oad").is_file()}
        if not sources:
            raise ValueError("no schema sources found")
        if required is not None:
            unknown = required - sources
            if unknown:
                raise ValueError(f"unknown generated schemas: {', '.join(sorted(unknown))}")
        schemas = sorted(sources if required is None else required)
        generated_headers = [f"{name}.ht" for name in schemas]
        original_inputs = build_node.fingerprint([OAS], excludes=generated_headers)
        unchanged = 0
        for name in schemas:
            status = io.StringIO()
            with redirect_stdout(status):
                changed = schema_cache.update(name)
            if changed:
                sys.stderr.write(status.getvalue())
            else:
                unchanged += 1
        if unchanged:
            print(f"up to date: {unchanged} schemas", file=sys.stderr)
        if build_node.fingerprint([OAS], excludes=generated_headers) != original_inputs:
            raise RuntimeError("schema sources changed while preparing view; retry")
        original = build_node.fingerprint([OAS])
        cached = [schema_cache.CACHE / f"{name}.oad" for name in schemas]
        selection = None if required is None else sorted(required)
        key = hashlib.sha256((original + build_node.fingerprint(cached) + json.dumps(selection)).encode()).hexdigest()
        destination = VIEWS / ("view-" + key)
        stamp = VIEWS / ("view-" + key + ".json")
        try:
            old = json.loads(stamp.read_text())
            if destination.is_dir() and old["fingerprint"] == build_node.fingerprint([destination]):
                return destination
        except (OSError, ValueError, KeyError, TypeError):
            pass
        # Never replace a view that another build might currently have mounted.
        # A damaged view gets a new unique path rather than in-place repair.
        view = Path(tempfile.mkdtemp(prefix="view-", dir=VIEWS))
        try:
            shutil.copytree(OAS, view, dirs_exist_ok=True)
            for name in schemas:
                shutil.copyfile(schema_cache.CACHE / f"{name}.oad", view / f"{name}.oad")
            if selection is not None:
                # A newly introduced source may not have a checked-in OAD yet.
                # An empty sentinel makes attempted opens visible to the trace;
                # the result is rejected until the real descriptor is generated.
                for name in sources - available - set(schemas):
                    (view / f"{name}.oad").touch()
                (view / ".wf-schema-selection.json").write_text(json.dumps(selection) + "\n")
            if build_node.fingerprint([OAS]) != original:
                raise RuntimeError("schema sources changed while preparing view; retry")
            if destination.exists():
                destination = view
                stamp = VIEWS / (view.name + ".json")
            else:
                os.replace(view, destination)
            stamp.write_text(json.dumps({"fingerprint": build_node.fingerprint([destination])}) + "\n")
            return destination
        except BaseException:
            if view.exists():
                shutil.rmtree(view)
            raise


def required_for_profile(profile: str, allow_stale: bool = False) -> set[str] | None:
    from schema_selection import previous_descriptors, reusable_descriptors
    if profile == "planted":
        nodes = [("planted-dream", ["env", "WF_PLANTED_SKIP_BUNDLE=1", "bash", "wflevels/planted_tank_screensaver/build.sh"])]
        direct = {"plantedtanksettings", "actor"}  # settings-catalog generator
    elif profile == "advent":
        nodes = [(f"advent-{mode}", ["bash", f"wflevels/{level}/build.sh"])
                 for mode, level in (("app", "advent_24_buildings"), ("dream", "advent_24_buildings_screensaver"))]
        direct = {"adventsettings"}  # settings-catalog generator
    elif profile == "clocks":
        import level_manifest
        ids = level_manifest.read("wflevels/clocks-menu.manifest").ids
        nodes = [(f"clock-{name}", ["bash", f"wflevels/{name}/build.sh"]) for name in ids]
        if not nodes:
            return None
        direct = {"actor", "platform"}
    elif profile == "seahorse":
        nodes = [("seahorse-grid", ["python3", "/src/scripts/build-seahorse-grid-level.py"])]
        direct = set()
    elif profile == "aquarium-dream":
        import level_manifest
        ids = level_manifest.read().ids
        nodes = [(f"dream-{name}", ["python3", "/src/scripts/build-aquarium-screensaver-levels.py", name])
                 for name in ids]
        if not nodes:
            return None
        direct = set()
    elif profile == "aquarium" or profile.startswith("aquarium:"):
        import level_manifest
        ids = level_manifest.read().ids
        if profile != "aquarium":
            selected = profile.partition(":")[2]
            if selected not in ids:
                return None
            ids = [selected]
        clownfish = ("set -e; AQUARIUM_PROFILE=keyboard blender --background --python-exit-code 1 "
                     "--python wflevels/aquarium/blender_create_aquarium.py; test -s "
                     "wflevels/aquarium/aquarium.lev; bash wftools/wf_blender/build_level_binary.sh aquarium; "
                     "python3 scripts/aquarium_about.py aquarium wflevels/aquarium-standalone.iff "
                     "wflevels/aquarium-standalone.iff")
        nodes = [(f"tank-{name}", ["bash", "-c", clownfish] if name == "aquarium"
                  else ["bash", "wflevels/crabs/aquarium.sh"] if name == "crabs"
                  else ["bash", f"wflevels/{name}/build.sh"]) for name in ids if name != "seahorse_grid"]
        if "seahorse_grid" in ids:
            nodes.append(("seahorse-grid", ["python3", "/src/scripts/build-seahorse-grid-level.py"]))
        if not nodes:
            return None
        direct = {"actor", "platform"}
        if "aquarium_discus" in ids:
            direct.add("discussettings")
    else:
        return None
    descriptors = set()
    for name, command in nodes:
        state = Path(f"build-docker/build-nodes/{name}.json")
        selected = reusable_descriptors(state, command)
        if selected is None and allow_stale:
            selected = previous_descriptors(state, command)
        if selected is None:
            return None
        descriptors.update(selected)
    descriptors.update(Path("wfsource/source/oas") / f"{name}.oad" for name in direct)
    return {p.stem for p in descriptors if p.with_suffix(".oas").is_file() and p.is_file()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile")
    args = parser.parse_args()
    selection = os.environ.get("WF_SCHEMA_EXTRA")
    if selection:
        names = selection.split(",")
        if any(not name or not name.replace("_", "").isalnum() for name in names):
            raise ValueError("invalid retry schema name")
        required = set(names)
    else:
        required = required_for_profile(args.profile, os.environ.get("WF_SCHEMA_TRACE_DIRTY") == "1") if args.profile else None
    print(prepare(required))
