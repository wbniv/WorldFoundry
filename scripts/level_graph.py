"""Resolve the checked-in level inventory into independent standalone build jobs."""
import json
import shlex
import sys
from pathlib import Path

import level_manifest
from level_producers import BLENDER_ENV, git, in_blender, level_outputs, read_tracked_list


def read_manifest(root: Path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate key in build-levels.json: {key}")
            result[key] = value
        return result

    return json.loads((root / "wflevels/build-levels.json").read_text(), object_pairs_hook=unique)


def optional_job(name, recipe):
    command = recipe["command"]
    directory = recipe.get("output_dir", "wflevels")
    if recipe.get("container"):
        command = in_blender(shlex.join(command))
    return dict(name="optional:" + name, levels=[name], command=command,
                outputs=[f"{directory}/{name}{suffix}" for suffix in (".iff", "-standalone.iff")],
                env=BLENDER_ENV if recipe.get("container") else {}, roster=recipe.get("incremental", False))


def binary_inputs(root):
    return {Path(p).name.removesuffix(level_manifest.SUFFIX): reason
            for p, reason in read_tracked_list(root).items()
            if Path(p).parent == Path("wflevels") and p.endswith(level_manifest.SUFFIX)}


def bundle(root, name, output):
    """Return source targets, prebuilt inputs and the pack command in manifest order."""
    if not name or Path(name).name != name:
        raise ValueError("expected a bundle name")
    manifest = root / "wflevels" / (("smb-menu" if name == "smb" else name) + ".manifest")
    roster = level_manifest.read(manifest)
    imported = binary_inputs(root)
    targets, binaries = [], []
    for entry in roster.entries:
        if entry.id in imported:
            path = manifest.parent / entry.file
            if not path.is_file():
                raise ValueError(f"missing required binary {path}: {imported[entry.id]}")
            binaries.append(entry.file)
        else:
            targets.append(entry.id)
    if name == "main-cd":
        command = ["scripts/build-main-cd.py", "--output", output]
    elif name == "clocks-menu":
        command = ["scripts/pack-clocks-bundle.py", "--no-link", "--output", output]
    else:
        command = ["scripts/pack-game-bundle.py", name, output]
    return targets, binaries, [sys.executable, *command]


def resolve(root, plan, only, manifest=None):
    """Validate all owners, then select targets and their transitive prerequisites."""
    manifest = manifest or read_manifest(root)
    entries = manifest["levels"]
    jobs = {}
    aliases = {}
    for producer in plan:
        names = producer["levels"]
        if len(names) != 1 and not producer["roster"]:
            raise ValueError(f"{producer['name']}: split the producer into one job per level")
        aliases[producer["name"]] = names
        for name in names:
            if name in jobs:
                raise ValueError(f"{name}: multiple standalone producers")
            if entries.get(name, {}).get("producer") != producer["name"]:
                raise ValueError(f"{name}: register {producer['name']} in wflevels/build-levels.json")
            job = producer
            if producer["roster"]:
                job = dict(producer, name=f"{producer['name']}:{name}", levels=[name],
                           outputs=level_outputs(name), command=[*producer["command"], name])
            jobs[name] = job
    if entries.keys() - jobs.keys():
        raise ValueError(f"missing producers: {sorted(entries.keys() - jobs.keys())}")

    optional = dict(manifest["optional"])
    for tank in level_manifest.read(root / "wflevels/aquarium-menu.manifest").ids:
        if tank + "_screensaver" in optional:
            raise ValueError(f"{tank}: duplicate screensaver recipe")
        optional[tank + "_screensaver"] = dict(
            command=["python3", "scripts/build-aquarium-screensaver-levels.py", "--incremental", tank],
            container=True, incremental=True, requires=[tank])
    for name, recipe in optional.items():
        if name in jobs or not (root / recipe["command"][1]).is_file():
            raise ValueError(f"{name}: duplicate or missing optional recipe")
        jobs[name] = optional_job(name, recipe)
    rules = {**entries, **optional}
    imported = binary_inputs(root)
    if jobs.keys() & imported.keys():
        raise ValueError("a level cannot be both generated and supplied as a binary")
    known = jobs.keys() | imported.keys()
    for path in sorted((root / "wflevels").glob("*.manifest")):
        missing = set(level_manifest.read(path).ids) - known
        if missing:
            raise ValueError(f"{path.name}: undeclared levels {sorted(missing)}")
    for path in git("ls-files", ":(glob)wflevels/*-standalone.iff", cwd=root).splitlines():
        if Path(path).name.removesuffix(level_manifest.SUFFIX) not in known:
            raise ValueError(f"{path}: missing standalone build declaration")

    ordered = {}
    visiting = set()

    def visit(name):
        if name in visiting:
            raise ValueError(f"{name}: cyclic level dependency")
        if name not in jobs:
            raise ValueError(f"{name}: {imported.get(name, 'unknown level or prerequisite')}")
        if name in ordered:
            return
        visiting.add(name)
        deps = rules[name].get("requires", [])
        for dep in deps:
            visit(dep)
        visiting.remove(name)
        ordered[name] = dict(jobs[name], requires=deps, shared_inputs=manifest["shared_inputs"],
                             extra_inputs=rules[name].get("inputs", []))

    # Check disconnected and optional targets even on a single-level request.
    for name in jobs:
        visit(name)
    if only is None:
        # The two roster drivers already execute one content-based node per
        # level. Keep their shared setup and bundle step for a full build.
        by_name = {p["name"]: p for p in plan}
        emitted = set()
        result = []
        for name, job in ordered.items():
            if name not in entries:
                continue
            owner = entries[name]["producer"]
            if owner not in emitted:
                emitted.add(owner)
                result.append(by_name[owner] if job["roster"] else job)
        return result

    ordered.clear()
    for key in only:
        if key in jobs or key in imported:
            visit(key)
        elif key in aliases:
            for name in aliases[key]:
                visit(name)
        else:
            raise ValueError(f"no such producer or level: {key}")
    return list(ordered.values())
