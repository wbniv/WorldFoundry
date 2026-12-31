#!/usr/bin/env python3
"""levels-build.py: build every level that can be rebuilt, into this tree, in the Blender image.

    python3 scripts/levels-build.py [--only NAME,...] [--list]
    task levels-build [-- ARGS]
    task levels-build -- --bundle main-cd --output build-docker/demo/cd.iff

wflevels/build-levels.json declares the producers and prerequisite levels.
scripts/level_graph.py checks them against the producer map and bundle manifests.

  1. The tools (iffcomp, levcomp, textile, wf_core, catalog, cdpack), in the Blender image.
  2. The rosters: scripts/aquarium-levels.sh update and scripts/clocks-levels.sh update. Each keeps
     its own content-based build nodes (scripts/build_node.py, build-docker/build-nodes/) with
     audited dependency lists, and also repacks its bundle.
  3. Every other producer (a level's build.sh or build.py, a Blender script, task build-level for a
     committed .lev), each wrapped in a build node of its own,
     build-docker/build-nodes/level-<name>.json. Its inputs are the files Git knows (tracked, or
     untracked and not ignored) under: the level's folder and any wflevels/<dir>/ or docs/ path
     its scripts name; scripts/, wftools/wf_blender, wfsource/source/oas,
     wftools/wf_oad/tests/fixtures and docker/Dockerfile.blender; the tool binaries. Built files
     are left out (mesh pieces, .lvl, textile's Room*/Perm pages, .blend, logs, and the
     producer's own <level>.lev, except for task build-level, whose input it is; a link to a piece
     the producer writes itself). The node's identity also holds the Blender image's ID. This is
     coarser than the rosters' audited lists: a change to anything under scripts/ rebuilds every
     one, and a file a script reaches by a path it builds at run time is not seen.

A producer whose inputs, command, environment and outputs are unchanged is skipped
(`up to date`); a missing output always rebuilds. A producer that writes a level file listed in
wflevels/tracked-levels.txt (decision D2: it cannot be rebuilt today) is not run, and neither are
the producers in level_producers.NOT_BUILT; each is printed with its reason. A failed producer, or
one that does not write every level file it should, fails the run (exit 1) after the others have
run. Logs: build-docker/levels-build/logs/<producer>.log.

Options:
  --only NAMES   selected targets and their prerequisites, comma-separated
  --bundle NAME  update the levels in NAME.manifest then pack them in order
  --output PATH  required destination for --bundle
  --list         print the plan (producer, levels, or why it is not built) and exit
Exit: 0 every producer built or up to date; 1 a producer failed; 2 usage or setup error.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import level_graph  # noqa: E402
import build_node  # noqa: E402
from level_producers import (BLENDER_ENV, IMAGE, ROOT, build_plan, error_line, in_blender,  # noqa: E402
                             log as _log, run as run_one)

OUT = ROOT / "build-docker" / "levels-build"
TOOL_INPUTS = ["wftools/iffcomp-rs/target/release/iffcomp", "wftools/levcomp-rs/target/release/levcomp",
               "wftools/textile-rs/target/release/textile", "wftools/wf_py/target/release/libwf_core.so",
               "wftools/wf_attr_edit/target/release/catalog"]
# Basenames that are build output or noise wherever they appear (a symlinked .iff is kept when it
# links to a piece of a folder outside the producer's own: its target's bytes are what the build reads).
BUILT = re.compile(r"(\.iff|\.lvl|\.blend|\.blend1|\.log|\.log\.htm|\.pyc|\.md)$"
                   r"|(^|/)(Room\d+|Perm)\.(tga|ruv|cyc)$")   # textile-rs's room and perm pages
ENVIRONMENT = ["WF_LEVELS_BLENDER_IMAGE", "WF_LEVCOMP_ARGS"]


def log(msg: str) -> None:
    _log(msg, "levels-build: ")


def slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name).strip("_")


def referenced_paths(root: Path, prod: dict) -> list[str]:
    """The level folders and docs/ paths a producer's command and the scripts of its folders name."""
    texts = [" ".join(prod["command"])]
    dirs = {f"wflevels/{lvl}" for lvl in prod["levels"] if (root / "wflevels" / lvl).is_dir()}
    dirs |= {f"wflevels/{d}" for d in re.findall(r"wflevels/([A-Za-z0-9_.-]+)/", texts[0])}
    for d in sorted(dirs):
        for f in (root / d).glob("*"):
            if f.suffix in (".py", ".sh") and f.is_file():
                texts.append(f.read_text(errors="replace"))
    found = set(dirs)
    for text in texts:
        found |= {f"wflevels/{d}" for d in re.findall(r"wflevels/([A-Za-z0-9_.-]+)/", text)}
        found |= {f"wflevels/{d}" for d in re.findall(r"""['"]wflevels['"],\s*['"]([A-Za-z0-9_.-]+)['"]""", text)}
        found |= set(re.findall(r"(docs/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+)", text))
    return sorted(p for p in found if (root / p).exists())


def node_inputs(root: Path, prod: dict) -> list[Path]:
    """The files a wrapped producer's node fingerprints (see the module docstring)."""
    own = referenced_paths(root, prod)
    shared = prod["shared_inputs"] if "shared_inputs" in prod else level_graph.read_manifest(root)["shared_inputs"]
    paths = shared + own
    own_dirs = [(root / d).resolve() for d in own if (root / d).is_dir()]
    listed = subprocess.run(["git", "ls-files", "-z", "-co", "--exclude-standard", "--", *paths], cwd=root,
                            check=True, capture_output=True, text=True).stdout.split("\0")
    keep_lev = prod["name"].startswith("build-level:")
    files = set()
    for rel in listed:
        if not rel or "__pycache__/" in rel:
            continue
        p = root / rel
        if not os.path.lexists(p):
            continue      # deleted in the work tree
        if BUILT.search(rel) and not (rel.endswith(".iff") and p.is_symlink()
                                      and not any(p.resolve().is_relative_to(d) for d in own_dirs)):
            continue      # built, or a link to a piece this producer writes itself
        if rel.endswith(".lev") and not keep_lev and Path(rel).stem in prod["levels"]:
            continue      # the .lev this producer generates
        files.add(rel)
    # levcomp writes these beside the level. The standalone wrapper is an input.
    for level in prod["levels"]:
        files.difference_update(f"wflevels/{level}/{level}{suffix}" for suffix in
                                (".ini", ".iff.txt", ".lev.bin"))
    if prod["name"] == "snowgoons":
        files.difference_update(f"wflevels/snowgoons-blender/snowgoons{suffix}"
                                for suffix in (".ini", ".iff.txt", ".lev.bin"))
    if "balcony_window" in prod["levels"]:
        # build_window.py exports the script and field table along with the scene.
        files.difference_update("wflevels/balcony_window/" + name for name in
                                ("actor-map.json", "scripts/window.fth", "settings-fields.json"))
    for level in prod.get("requires", []):
        files.update((f"wflevels/{level}/{level}.lev", f"wflevels/{level}/{level}-standalone.iff.txt",
                      f"wflevels/{level}-standalone.iff"))
    files.update(prod.get("extra_inputs", []))
    files -= set(prod["outputs"])
    return [Path(f) for f in sorted(files)] + [Path(t) for t in TOOL_INPUTS]


class Redirect:
    """Send this process's stdout and stderr (and its children's) to a log file for a while."""

    def __init__(self, path: Path):
        self.path = path

    def __enter__(self):
        sys.stdout.flush(); sys.stderr.flush()
        self.saved = os.dup(1), os.dup(2)
        self.f = open(self.path, "w")
        os.dup2(self.f.fileno(), 1); os.dup2(self.f.fileno(), 2)
        return self

    def __exit__(self, *exc):
        sys.stdout.flush(); sys.stderr.flush()
        os.dup2(self.saved[0], 1); os.dup2(self.saved[1], 2)
        os.close(self.saved[0]); os.close(self.saved[1])
        self.f.close()


def run_node(root: Path, prod: dict, logf: Path) -> tuple[str, str]:
    """A wrapped producer through build_node: ('built'|'up to date'|'failed', error)."""
    command = ["env", *[f"{k}={v}" for k, v in sorted(prod["env"].items())], *prod["command"]]
    state = root / "build-docker" / "build-nodes" / f"level-{slug(prod['name'])}.json"
    try:
        with Redirect(logf):
            print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {prod['name']}: {' '.join(command)}",
                  flush=True)
            outputs = [Path(o) for o in prod["outputs"]]
            assets = None
            for level in prod["levels"]:
                directory = Path("wflevels") / level
                if level in {"filesys", "qbert_practice", "balcony_window"} or level.startswith("smb_w1_"):
                    assets = directory / f"{level}.lev"
                if prod["name"].startswith(("blender:", "build-level:")):
                    outputs.append(directory / f"{level}.lvl")
                if level == "wind_orchard":
                    outputs.append(directory / "settings-capabilities.json")
                if level == "snowgoons":
                    outputs.extend(Path("wflevels/snowgoons-blender") / name for name in
                                   ("snowgoons.lvl", "snowgoons.lev.bin", "snowgoon.iff", "yard01.iff"))
                if level.startswith("style_"):
                    outputs.extend([directory / f"{level}.lev", directory / f"{level}-standalone.iff.txt"])
                if level in {"style_flat_anime", "style_flat_realistic"}:
                    outputs.append(directory / "style_flat_shell.iff")
            ran = build_node.run(state.relative_to(root), node_inputs(root, prod),
                                 outputs, command, ENVIRONMENT + ["WF_ROTATION_TIMER", "FAERY_PLACEMENT"],
                                 environment_prefixes=["TANK_", "AQUARIUM_", "LIONFISH_", "BETTA_", "PLANTED_",
                                                       "SHRIMP_", "ADVENT_", "LANTERN_", "DUTCH_", "GOMPA_", "TOURBILLON_"],
                                 artifact_level=assets)
    except (subprocess.CalledProcessError, RuntimeError, ValueError, OSError) as e:
        return "failed", f"{type(e).__name__}: {e}"[:300]
    return ("built" if ran else "up to date"), ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--only")
    mode.add_argument("--bundle")
    ap.add_argument("--output", type=Path)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    os.chdir(ROOT)
    if bool(args.bundle) != bool(args.output):
        ap.error("--bundle and --output must be used together")
    only = args.only.split(",") if args.only is not None else None
    pack = None
    try:
        plan, skipped = build_plan(ROOT)
        if args.bundle:
            only, binaries, pack = level_graph.bundle(ROOT, args.bundle, str(args.output))
            for path in binaries:
                print(f"using supplied standalone: {path}", file=sys.stderr)
        plan = level_graph.resolve(ROOT, plan, only)
    except (OSError, ValueError) as e:
        print(f"levels-build: {e}", file=sys.stderr)
        return 2
    if only is not None:
        skipped = []
    if args.list:
        for p in plan:
            print(f"{p['name']}\t{' '.join(p['outputs'])}")
        for name, reason in skipped:
            print(f"{name}\tnot built: {reason}")
        return 0

    if pack and not plan:
        # Binary-only bundles need the packer, not a Blender or Docker build.
        tools = subprocess.run([sys.executable, "scripts/level_tools.py", "cdpack-rs"])
        if tools.returncode:
            return tools.returncode
        args.output.parent.mkdir(parents=True, exist_ok=True)
        return subprocess.run(pack).returncode

    image = subprocess.run(["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"],
                           capture_output=True, text=True)
    if image.returncode:
        print(f"levels-build: the Blender image {IMAGE} is missing; build it with task blender-image",
              file=sys.stderr)
        return 2
    os.environ["WF_LEVELS_BLENDER_IMAGE"] = image.stdout.strip()
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    t_start = time.monotonic()
    for name, reason in skipped:
        log(f"not built: {name}: {reason}")

    log(f"tools, in the Blender image {IMAGE} ({image.stdout.strip()[7:19]})")
    t0 = time.monotonic()
    tools = {"name": "tools", "env": BLENDER_ENV, "command": in_blender(
        "source scripts/level-build.sh\nwf_level_build_tools /src\n")}
    rc = run_one(tools, ROOT, OUT / "logs" / "tools.log")
    if rc != 0:
        log(f"tools FAILED ({rc}) in {time.monotonic() - t0:.0f} s: {error_line(OUT / 'logs' / 'tools.log')}")
        return 1
    log(f"tools: ok in {time.monotonic() - t0:.0f} s")

    results = []
    failed_levels = set()
    for i, prod in enumerate(plan, 1):
        logf = OUT / "logs" / f"{slug(prod['name'])}.log"
        log(f"[{i}/{len(plan)}] {prod['name']}" + (f" (task {prod['task']})" if prod.get("task") else ""))
        t0 = time.monotonic()
        blocked = failed_levels.intersection(prod.get("requires", []))
        if blocked:
            status, error = "failed", f"failed prerequisites: {sorted(blocked)}"
        elif prod["roster"]:
            rc = run_one(prod, ROOT, logf)
            status, error = ("ran", "") if rc == 0 else ("failed", f"exit {rc}: {error_line(logf)}")
        else:
            status, error = run_node(ROOT, prod, logf)
        missing = [o for o in prod["outputs"] if not (ROOT / o).is_file()]
        if status != "failed" and missing:
            status, error = "failed", f"did not write {', '.join(missing)}"
        if status == "failed":
            failed_levels.update(prod["levels"])
        seconds = time.monotonic() - t0
        results.append((prod["name"], status, seconds, error))
        log(f"    {status} in {seconds:.0f} s" + (f": {error}" if error else "") +
            (f" (log {logf.relative_to(ROOT)})" if status == "failed" else ""))

    failed = [r for r in results if r[1] == "failed"]
    counts = {s: sum(1 for r in results if r[1] == s) for s in ("built", "up to date", "ran", "failed")}
    log(f"{len(results)} producers in {time.monotonic() - t_start:.0f} s: {counts['built']} built, "
        f"{counts['up to date']} up to date, {counts['ran']} rosters run, {counts['failed']} failed; "
        f"{len(skipped)} not built (listed above)")
    for name, _, _, error in failed:
        log(f"FAILED {name}: {error}")
    if failed:
        return 1
    if pack:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        return subprocess.run(pack, cwd=ROOT).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
