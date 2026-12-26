#!/usr/bin/env python3
"""level_producers.py: what builds each level, and how to run one producer.

Shared by scripts/level-census.py (Phase 0: run every producer once and compare with the commit)
and scripts/levels-build.py / scripts/levels-check.py (Phase 2: build every level that can be
rebuilt, and check that it rebuilds the same). Plan: docs/plans/2026-12-18-stop-tracking-built-levels.md.

A producer is a dict:
  name     unique name ("aquarium:aquarium_betta", "wflevels/yak_gait_study/build.sh", "blender:dome", ...)
  levels   the level names it builds (wflevels/<name>.iff, wflevels/<name>-standalone.iff)
  command  argv, run from the repository root (a script that goes into the Blender image itself,
           or scripts/in-linux-container.sh with the Blender image: see env)
  env      extra environment (BLENDER_ENV for the commands that call in-linux-container.sh directly)
  task     the Taskfile task that runs the same recipe, when there is one
  note     why it is run this way, when that is not obvious
  retry    another producer to try when this one fails (the census only)
  roster   True for a roster script (aquarium, clocks, advent) that keeps its own build-node state

Usable as a library (import level_producers) or from the shell:
  python3 scripts/level_producers.py --help
  python3 scripts/level_producers.py list            the producers levels-build runs, one per line
  python3 scripts/level_producers.py outputs         every level file levels-build writes
  python3 scripts/level_producers.py docs-inputs     the files under docs/plans, docs/diagnostics,
                                                     docs/papers and docs/reference that level builds
                                                     may read (for a sparse checkout: scripts/local-ci.sh)
"""
from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "wf-blender:local"
BLENDER_ENV = {"WF_CONTAINER_IMAGE": "blender", "WF_CONTAINER_NETWORK": "host",
               "WF_CONTAINER_ENV": "CARGO_HOME=/build/cargo-home"}
TRACKED_LIST = "wflevels/tracked-levels.txt"


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg: str, prefix: str = "") -> None:
    print(f"{now()} {prefix}{msg}", flush=True)


def git(*args: str, cwd: Path = ROOT, **kw) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, **kw).stdout


# ── Kinds ──────────────────────────────────────────────────────────────────────────────
def kind_of(path: str) -> str:
    """level, standalone, subfolder (a level file inside a level folder), piece, fixture."""
    parts = path.split("/")
    if parts[0] != "wflevels":
        return "fixture"
    if len(parts) == 2:
        return "standalone" if parts[1].endswith("-standalone.iff") else "level"
    stem = parts[-1][:-len(".iff")]
    if len(parts) == 3 and (stem.endswith("-standalone") or stem == parts[1]):
        return "subfolder"
    return "piece"


def is_level_file(path: str) -> bool:
    """A level file (not a mesh piece, a fixture or a bundle)."""
    return path.endswith(".iff") and kind_of(path) in ("level", "standalone", "subfolder") \
        and not path.endswith("cd.iff")


def level_of(path: str) -> str | None:
    """The level name a file belongs to: wflevels/NAME(-standalone).iff, wflevels/NAME/…"""
    parts = path.split("/")
    if parts[0] != "wflevels":
        return None
    if len(parts) == 2:
        stem = parts[1][:-len(".iff")]
        return stem[:-len("-standalone")] if stem.endswith("-standalone") else stem
    return parts[1]


# ── The D2 list: tracked levels that cannot be rebuilt today ───────────────────────────
def read_tracked_list(root: Path = ROOT) -> dict[str, str]:
    """wflevels/tracked-levels.txt: path -> reason (see parse_tracked_list)."""
    return parse_tracked_list((root / TRACKED_LIST).read_text())


def parse_tracked_list(text: str) -> dict[str, str]:
    """Each line is `PATH  # reason`; blank lines and lines that start with # are comments. A line
    without a reason, or a path listed twice, is an error."""
    out: dict[str, str] = {}
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        file, sep, reason = line.partition("#")
        file, reason = file.strip(), reason.strip()
        if not sep or not reason or " " in file:
            raise ValueError(f"{TRACKED_LIST}:{n}: expected `PATH  # reason`, got {line!r}")
        if file in out:
            raise ValueError(f"{TRACKED_LIST}:{n}: {file} is listed twice")
        out[file] = reason
    return out


# ── Producers ──────────────────────────────────────────────────────────────────────────
def in_blender(script: str) -> list[str]:
    """A bash script run in the Blender image, in the checkout (the repo is /src there)."""
    return ["scripts/in-linux-container.sh", "bash", "-c", "set -euo pipefail\n" + script]


def taskfile_index(root: Path) -> list[tuple[str, str]]:
    """(task name, its text) for every task of Taskfile.yml and its balcony include."""
    tasks: list[tuple[str, str]] = []
    for name, prefix in (("Taskfile.yml", ""), ("Taskfile.balcony.yml", "balcony:")):
        path = root / name
        if not path.is_file():
            continue
        current, body = None, []
        for line in path.read_text().splitlines():
            m = re.match(r"^  ([A-Za-z0-9:_.-]+):\s*$", line)
            if m:
                if current:
                    tasks.append((prefix + current, "\n".join(body)))
                current, body = m.group(1), []
            elif current:
                body.append(line)
        if current:
            tasks.append((prefix + current, "\n".join(body)))
    return tasks


def task_for(tasks, *snippets: str) -> str | None:
    for name, body in tasks:
        if any(s in body for s in snippets):
            return name
    return None


def manifest_ids(root: Path, manifest: str) -> list[str]:
    code = ("import sys; sys.path.insert(0, 'scripts'); import level_manifest; "
            f"print('\\n'.join(level_manifest.read({manifest!r}).ids))")
    return subprocess.run([sys.executable, "-c", code], cwd=root, check=True, capture_output=True,
                          text=True).stdout.split()


# Levels made by a Blender script and then build_level_binary.sh, as their task (or
# scripts/sweep_blender_levels.py) runs them. name -> (task, blender script, blender args, env)
BLENDER_SCRIPT_LEVELS = {
    "moon_site01": (None, "wflevels/moon_site01/blender_create_moon.py", "", ""),
    "qbert_practice": ("build-level", "wflevels/qbert_practice/blender_create_qbert.py", "", ""),
    "smb_w1_1": (None, "wflevels/smb_w1_1/blender_create_smb.py", "", ""),
    "smb_w1_2": (None, "wflevels/smb_w1_2/blender_create_smb_w1_2.py", "", ""),
    "smb_w1_3": (None, "wflevels/smb_w1_3/blender_create_smb_w1_3.py", "", ""),
    "smb_w1_4": (None, "wflevels/smb_w1_4/blender_create_smb_w1_4.py", "", ""),
    "treemap": (None, "wflevels/treemap/blender_treemap.py", "", ""),
    "filesys": (None, "wflevels/filesys/blender_filesys.py", "", ""),
    "filelight": (None, "wflevels/filelight/blender_filelight.py", "", ""),
    "dome": (None, "wflevels/dome/blender_dome.py", "", ""),
    "mm_practice_blender": (None, "wflevels/mm_practice/blender_create_mm_practice.py", "", ""),
    "mm_practice_blender_rt": (None, "wflevels/mm_practice_blender/blender_roundtrip_mm_practice_blender.py", "", ""),
    "pilot_demo": ("pilot-demo-level", "wflevels/pilot_demo/blender_create_pilot_demo.py", "", ""),
    "aquarium_idle": ("aquarium-idle-level", "wflevels/aquarium_idle/blender_create_aquarium_idle.py", "", ""),
    # The condo's source .blend lives outside the repository (~/docs/aircon), as in its tasks.
    "condo_639_640": ("condo-level", "wflevels/condo_639_640/blender_create_condo.py", "{condo_blend}", ""),
    "condo_639_640_touch": ("condo-touch", "wflevels/condo_639_640/blender_create_condo.py", "{condo_blend}",
                            "CONDO_CAMERA_PROFILE=touch CONDO_LEVEL=condo_639_640_touch"),
    "condo_639_640_tour": ("tour-condo-639", "wflevels/condo_639_640/blender_create_condo.py", "{condo_blend}",
                           "CONDO_TOUR=wflevels/condo_639_640/tour-639.path.json CONDO_LEVEL=condo_639_640_tour"),
}

# Producers levels-build does not run, and why. Their levels were never tracked: each is built by
# its own APK task or is an experiment, so nothing downstream of the committed levels reads them.
# (The census runs them only when a level of theirs is tracked.)
NOT_BUILT = {
    "wflevels/crab_choir/build.sh": "separate Crab Choir app build",
    "wflevels/signal_cathedral/build.sh": "separate Signal Cathedral app build",
    "wflevels/beech_bench/build.py": "standalone benchmark",
    "wflevels/walden_duck_assets/build.sh": "source artwork and review sheet, not a level",
    "advent": "never tracked; task advent-update builds it with the Advent APK's assets",
    "wflevels/planted_tank_screensaver/build.sh": "never tracked; the Planted Tank screensaver APK task builds it",
    "wflevels/flag_spike/build.sh": "never tracked; a prayer-flag spike (experiment)",
    "wflevels/tide_spike/build.sh": "never tracked; the Tide Harbour spike levels (experiment)",
    "wflevels/aquarium_cichlid/build.py": "not a level: it writes the cichlid mesh, textures, renders and poster",
}

# The level files a level's producer writes, when not both wflevels/NAME.iff and
# wflevels/NAME-standalone.iff (from the census: what each producer wrote).
STANDALONE_ONLY = {"crabs", "style_flat_anime", "style_flat_realistic", "style_geom_anime", "style_geom_realistic",
                   "yak_gait_study"}


def level_outputs(level: str) -> list[str]:
    s = f"wflevels/{level}-standalone.iff"
    return [s] if level in STANDALONE_ONLY else [f"wflevels/{level}.iff", s]


def build_sh(root: Path, level: str, task: str, prefix=()) -> dict | None:
    """A roster's regenerate route for one level, tried when its update route fails.
    PREFIX is what that route puts before build.sh (the clocks' WF_ROTATION_TIMER=1)."""
    rel = f"wflevels/{level}/build.sh"
    if not (root / rel).is_file():
        return None
    return {"name": rel, "levels": [level], "command": [*prefix, "bash", rel], "task": task, "env": {},
            "note": "retry: the update route failed; this is the regenerate route's per-level step",
            "retry": None, "roster": False}


def producers(root: Path, per_level_rosters: bool = True) -> list[dict]:
    """Every candidate producer, in the order to run them. With per_level_rosters (the census), each
    Aquarium tank and each clock is its own producer with a build.sh retry; without (levels-build),
    one `update` of each roster builds all of its levels (and its bundle) through its build nodes."""
    tasks = taskfile_index(root)
    out: list[dict] = []
    covered: set[str] = set()

    def add(name, levels, command, task=None, env=None, note=None, retry=None, roster=False):
        out.append({"name": name, "levels": levels, "command": command, "task": task,
                    "env": env or {}, "note": note, "retry": retry, "roster": roster})

    aquarium = manifest_ids(root, "wflevels/aquarium-menu.manifest")
    clocks = manifest_ids(root, "wflevels/clocks-menu.manifest")
    if per_level_rosters:
        for t in aquarium:
            add(f"aquarium:{t}", [t], ["bash", "scripts/aquarium-levels.sh", "update", t],
                task="aquarium-update" if t != "aquarium" else "aquarium-level",
                retry=build_sh(root, t, "aquarium-regenerate"), roster=True)
        for c in clocks:
            add(f"clocks:{c}", [c], ["bash", "scripts/clocks-levels.sh", "update", c], task="clocks-update",
                # scripts/clocks-levels.sh runs each clock's build.sh with the screensaver rotation timer
                # injected (WF_ROTATION_TIMER=1); without it the level lacks wf-rotation-tick.
                retry=build_sh(root, c, "clocks-regenerate", ("env", "WF_ROTATION_TIMER=1")), roster=True)
    else:
        add("aquarium", list(aquarium), ["bash", "scripts/aquarium-levels.sh", "update"],
            task="aquarium-update", roster=True)
        add("clocks", list(clocks), ["bash", "scripts/clocks-levels.sh", "update"], task="clocks-update",
            roster=True)
    covered |= set(aquarium) | set(clocks)
    if (root / "scripts/advent-levels.sh").is_file():
        add("advent", ["advent_24_buildings", "advent_24_buildings_screensaver"],
            ["bash", "scripts/advent-levels.sh", "update"], task="advent-update", roster=True)
        covered |= {"advent_24_buildings", "advent_24_buildings_screensaver"}
    for build in (root / path for path in git("ls-files", ":(glob)wflevels/*/build.sh", cwd=root).splitlines()):
        name = build.parent.name
        if name in covered:
            continue
        rel = f"wflevels/{name}/build.sh"
        add(rel, [name], ["bash", rel], task=task_for(tasks, rel))
        covered.add(name)
    for build in (root / path for path in git("ls-files", ":(glob)wflevels/*/build.py", cwd=root).splitlines()):
        name = build.parent.name
        if name in covered:
            continue
        rel = f"wflevels/{name}/build.py"
        add(rel, [name], in_blender(f"python3 {rel}"), task=task_for(tasks, rel), env=BLENDER_ENV)
        covered.add(name)
    if (root / "wflevels/snowgoons-blender/make_yard.py").is_file():
        add("snowgoons", ["snowgoons"], in_blender(
            "python3 wflevels/snowgoons-blender/make_yard.py --lev\n"
            "python3 wflevels/snowgoons-blender/make_snowgoon.py\n"
            "WF_LEVEL_DIR=wflevels/snowgoons-blender WF_TEXTILE_OUT_DIR=classic-atlas "
            "bash wftools/wf_blender/build_level_binary.sh snowgoons"), task="snowgoons-level", env=BLENDER_ENV)
        covered.add("snowgoons")
    condo_blend = os.path.expanduser("~/docs/aircon/units-639-640.blend")
    for name, (task, script, args, env) in BLENDER_SCRIPT_LEVELS.items():
        if name in covered or not (root / script).is_file():
            continue
        args = args.format(condo_blend=condo_blend)
        # task condo-textures, a dependency of the condo tasks
        pre = ("python3 wflevels/condo_639_640/make_site_textures.py render\n"
               if name.startswith("condo_") and (root / "wflevels/condo_639_640/make_site_textures.py").is_file() else "")
        add(f"blender:{name}", [name], in_blender(
            f"{pre}{env + ' ' if env else ''}blender --background --python-exit-code 1 --python {script}"
            f"{' -- ' + args if args else ''}\n"
            f"bash wftools/wf_blender/build_level_binary.sh {name}"),
            task=task or task_for(tasks, script), env=BLENDER_ENV,
            note="scripts/sweep_blender_levels.py recipe" if not task else None)
        covered.add(name)
    if "seahorse_grid" not in covered and (root / "scripts/build-seahorse-grid-level.py").is_file():
        add("scripts/build-seahorse-grid-level.py", ["seahorse_grid"],
            in_blender("python3 scripts/build-seahorse-grid-level.py"),
            task=task_for(tasks, "build-seahorse-grid-level.py"), env=BLENDER_ENV)
        covered.add("seahorse_grid")
    if (root / "scripts/build-style-flat-scene.py").is_file():
        levels = ["style_geom_realistic", "style_geom_anime", "style_flat_realistic", "style_flat_anime"]
        add("scripts/build-style-*-scene.py", levels, in_blender(
            "python3 scripts/build-style-geometry-scene.py --build\n"
            "python3 scripts/build-style-flat-scene.py --build"),
            task=task_for(tasks, "build-style-geometry-scene.py"), env=BLENDER_ENV)
        covered |= set(levels)
    return out


def build_level_producer(name: str, note: str) -> dict:
    """task build-level's recipe (wftools/wf_blender/build_level_binary.sh) for a committed NAME/NAME.lev."""
    return {"name": f"build-level:{name}", "levels": [name], "task": "build-level",
            "command": in_blender(f"bash wftools/wf_blender/build_level_binary.sh {name}"),
            "env": BLENDER_ENV, "note": note, "retry": None, "roster": False}


def committed_levs(root: Path) -> list[str]:
    """Level names with a committed wflevels/NAME/NAME.lev."""
    names = []
    for lev in git("ls-files", ":(glob)wflevels/*/*.lev", cwd=root).split():
        folder, fname = lev.split("/")[1:]
        if fname[:-len(".lev")] == folder:
            names.append(folder)
    return names


def build_plan(root: Path) -> tuple[list[dict], list[tuple[str, str]]]:
    """What levels-build runs: (producers, [(name, reason)] of those it does not run).

    Every producer of producers(root, per_level_rosters=False), then task build-level for each
    committed wflevels/NAME/NAME.lev that no producer builds. A producer is not run when it is in
    NOT_BUILT, or when any level file it writes is listed in wflevels/tracked-levels.txt (D2)."""
    d2 = read_tracked_list(root)
    plan: list[dict] = []
    skipped: list[tuple[str, str]] = []
    prods = producers(root, per_level_rosters=False)
    covered = {lvl for p in prods for lvl in p["levels"]}
    for name in committed_levs(root):
        if name not in covered:
            prods.append(build_level_producer(name, "committed .lev, no other producer"))
            covered.add(name)
    for p in prods:
        if p["name"] in NOT_BUILT:
            skipped.append((p["name"], NOT_BUILT[p["name"]]))
            continue
        listed = [f for lvl in p["levels"] for f in level_outputs(lvl) if f in d2]
        if p["roster"] and listed:
            raise ValueError(f"{p['name']}: a roster level is listed in {TRACKED_LIST}: {', '.join(listed)}")
        if listed:
            skipped.append((p["name"], f"{TRACKED_LIST}: {d2[listed[0]]}"))
            continue
        # A build-level fallback whose level writes no top-level file (a 1990s conversion that only
        # has wflevels/NAME/NAME.iff) is listed by that file instead.
        own = f"wflevels/{p['levels'][0]}/{p['levels'][0]}.iff"
        if p["name"].startswith("build-level:") and own in d2:
            skipped.append((p["name"], f"{TRACKED_LIST}: {d2[own]}"))
            continue
        p["outputs"] = [f for lvl in p["levels"] for f in level_outputs(lvl)]
        plan.append(p)
    # The two Snowgoons producers write into wflevels/snowgoons-blender/ (.lvl, textile pages,
    # pieces), which every Aquarium tank and clock node lists as an input. Run after the rosters,
    # they changed the rosters' inputs, so the next levels-build rebuilt every tank and clock once
    # more (seen 2026-12-19: "building: tank-aquarium_arowana (changed: wflevels/snowgoons-blender)").
    # Run first, the rosters see the folder already settled.
    plan.sort(key=lambda p: p["name"] not in SETTLE_FIRST)
    return plan, skipped


SETTLE_FIRST = {"snowgoons", "build-level:snowgoons-blender"}


# ── Running one producer ───────────────────────────────────────────────────────────────
def run(prod: dict, cwd: Path, logf: Path, timeout: float | None = None, labels: str | None = None,
        extra_env: dict | None = None) -> int | str:
    """Run one producer from CWD (the repository root), its output in LOGF. Returns the exit code,
    or "timeout" (the process group and any container labelled LABELS are killed)."""
    env = dict(os.environ, **prod["env"], **(extra_env or {}))
    if labels:
        env["WF_CONTAINER_LABELS"] = labels
    env.pop("WF_IN_CONTAINER", None)
    rc: int | str
    with open(logf, "w") as f:
        f.write(f"{now()} {prod['name']}: {' '.join(prod['command'])}\n")
        f.flush()
        proc = subprocess.Popen(prod["command"], cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            rc = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)
            if labels:
                ids = subprocess.run(["docker", "ps", "-q", "--filter", f"label={labels}"],
                                     capture_output=True, text=True).stdout.split()
                if ids:
                    subprocess.run(["docker", "kill", *ids], capture_output=True)
            proc.wait()
            rc = "timeout"
        f.write(f"\n{now()} exit {rc}\n")
    return rc


def error_line(logf: Path) -> str:
    """The most telling line of a failed producer's log."""
    lines = [l for l in logf.read_text(errors="replace").splitlines() if l.strip()]
    hits = [l for l in lines if re.search(r"Error|error:|Traceback|FAILED|No such file|not found", l)]
    return (hits[-1] if hits else (lines[-2] if len(lines) > 1 else "")).strip()[:300]


DOCS_PATTERN = r"docs/(plans|diagnostics|papers|reference)/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+"


EXCLUDED_DOCS = ("docs/plans", "docs/diagnostics", "docs/papers", "docs/reference")


def docs_inputs(root: Path, rev: str = "HEAD") -> list[str]:
    """Files of REV under the docs/ folders a sparse checkout leaves out (EXCLUDED_DOCS) that a level
    build may read, for scripts/local-ci.sh:

    - every Python file there: generators import a plan's modules after a sys.path insert of the
      plan's folder (wflevels/mexican_cuckoo_village/layout.py: `import layout_data` from
      docs/plans/2026-12-12-mexican-cuckoo-village/), which no text search follows; 358 files, 2.7 MB;
    - every file there that the scripts, the level generators, the exporter, the village HOWTO
      modules or those Python files name by path with its extension (the About cards' concept art,
      layout data, reference pictures).
    - every file there that the rosters' dependency audits report (scripts/tank_dependencies.py for
      each tank, scripts/clock_dependencies.py for each clock): the audits know the paths a
      generator builds at run time, such as the tanks' About art (`ART + "blue-shrimp.png"` in
      scripts/aquarium_about.py), which local CI's first run missed.
    A superset is harmless. The audits read the work tree, so in a sparse clone call this again
    after adding what it printed, until it adds nothing (scripts/local-ci.sh does).
    tests/test_level_producers.py checks the result against the audits and the plan modules."""
    files = set(git("ls-tree", "-r", "--name-only", rev, "--", *EXCLUDED_DOCS, cwd=root).split("\n")) - {""}
    audited = set(audited_reads(root))
    python = {f for f in files if f.endswith(".py")}
    named = subprocess.run(["git", "grep", "-ohE", DOCS_PATTERN, rev, "--", "scripts/*.py", "scripts/*.sh",
                            "wflevels/*.py", "wflevels/*.sh", "wftools/wf_blender/*.py", "docs/*.py"],
                           cwd=root, capture_output=True, text=True)
    if named.returncode not in (0, 1):
        raise RuntimeError(f"git grep failed: {named.stderr.strip()}")
    return sorted(python | (({p.split(":", 1)[-1] for p in named.stdout.split()} | audited) & files))


def audited_reads(root: Path) -> list[str]:
    """Every path the dependency audits of the Aquarium tanks and the clocks report as an input."""
    out: set[str] = set()
    for script, manifest in (("scripts/tank_dependencies.py", "wflevels/aquarium-menu.manifest"),
                             ("scripts/clock_dependencies.py", "wflevels/clocks-menu.manifest")):
        if not (root / script).is_file():
            continue
        for level in manifest_ids(root, manifest):
            if level == "seahorse_grid":  # separate build node in update-seahorse-grid.py
                continue
            r = subprocess.run([sys.executable, script, level], cwd=root, capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"{script} {level} failed: {r.stderr.strip()[-300:]}")
            out.update(line.strip() for line in r.stdout.splitlines() if line.strip())
    return sorted(out)


def main() -> int:
    if sys.argv[1:2] == ["docs-inputs"]:
        print("\n".join(docs_inputs(ROOT)))
        return 0
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help") or sys.argv[1] not in ("list", "outputs"):
        print(__doc__)
        return 0 if len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help") else 2
    plan, skipped = build_plan(ROOT)
    if sys.argv[1] == "list":
        for p in plan:
            print(f"{p['name']}\t{' '.join(p['levels'])}")
        for name, reason in skipped:
            print(f"{name}\tnot built: {reason}")
    else:
        for p in plan:
            print("\n".join(p["outputs"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
