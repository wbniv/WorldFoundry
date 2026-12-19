#!/usr/bin/env python3
"""level-census.py: what writes each tracked .iff, and does it rebuild byte for byte?

    python3 scripts/level-census.py [--ref REF] [--only NAME,...] [--reuse-clone] [--keep-clone]
    task levels-census [-- ARGS]

Phase 0 of docs/plans/2026-12-18-stop-tracking-built-levels.md. It changes nothing in Git.

1. Clones REF (default HEAD) with `git clone --local --no-checkout` into
   build-docker/level-census/clone-<sha12>/ and checks it out in full (the local CI's
   pattern, scripts/local-ci.sh, without its sparse rules: some generators read docs/).
2. Records every tracked .iff: kind, size, sha256 of the committed copy.
3. Runs every candidate producer once, one after another, in the clone. Each runs in the
   Blender image (wf-blender:local) through scripts/in-linux-container.sh, either directly
   or through the build script that already goes there (wflevels/<level>/build.sh,
   scripts/aquarium-levels.sh, scripts/clocks-levels.sh). Before each one the clone is reset
   to REF (`git reset --hard`; untracked tool builds stay) and every tracked .iff gets the
   same old mtime; afterwards a file whose mtime moved was written by that producer, and its
   sha256 is compared with the committed copy (scripts/check-bundle-reproducibility.py's
   comparison, against the commit instead of a second build). So the producer map comes
   from what the producers do, not from searching for file names.
4. A last pass runs `task build-level`'s recipe (wftools/wf_blender/build_level_binary.sh)
   for every level folder with a committed <name>/<name>.lev whose level no earlier
   producer wrote.
5. Writes build-docker/level-census/census.json and prints the report: every tracked .iff
   in exactly one of four rows (rebuilds identical, rebuilds different, producer failed, no
   producer found), the files in the last three, the slowest producers and the total time.

A roster producer (scripts/aquarium-levels.sh or scripts/clocks-levels.sh `update LEVEL`) that
fails is retried once through that level's build.sh (the `regenerate` route), and both runs
are recorded. A file written by several producers rebuilds identical only when every successful writer
wrote the committed bytes. A file no successful producer wrote counts as "producer failed"
when a failed producer wrote it or is that file's level's producer, else "no producer".
Candidates whose level has no tracked .iff are skipped and listed in census.json.

Options:
  --ref REF          commit to census (default HEAD)
  --only NAMES       run only these producers (comma-separated; for trying the script)
  --reuse-clone      keep an existing clone of the same commit instead of re-cloning
  --keep-clone       keep the clone afterwards (default: removed; census.json and logs stay)
  --timeout SECONDS  per-producer limit (default 5400); a producer past it is killed and failed
  --min-free-gb N    stop when free space on the build-docker filesystem drops below N GB
                     (default 100)
  --update           with --only: run those producers again (same commit, usually with
                     --reuse-clone) and replace only their results in the existing census.json
Exit status: 0 when the four rows add up to the tracked .iff count of REF, 1 otherwise,
2 on a usage or setup error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build-docker" / "level-census"
FIXED_NS = 946_684_800 * 1_000_000_000  # 2000-01-01T00:00:00Z: "not written by this producer"
IMAGE = "wf-blender:local"
GLYPH = {"identical": "●", "different": "◆", "failed": "✗", "none": "○"}
LABEL = {"identical": "rebuilds identical", "different": "rebuilds different",
         "failed": "producer failed", "none": "no producer"}
KIND_LABEL = {"level": "level", "standalone": "standalone level", "subfolder": "level in subfolder",
              "piece": "mesh piece", "fixture": "fixture"}


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg: str) -> None:
    print(f"{now()} {msg}", flush=True)


def git(*args: str, cwd: Path = ROOT, **kw) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, **kw).stdout


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fingerprint(path: Path) -> str:
    """sha256 of a file's bytes, or of a symlink's target text (what Git stores for it)."""
    if path.is_symlink():
        return hashlib.sha256(os.readlink(path).encode()).hexdigest()
    return sha256(path)


def duration(seconds: float) -> str:
    s = int(round(seconds))
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h} h {m:02d} min {s:02d} s" if h else f"{m} min {s:02d} s"


def mb(n: int) -> str:
    return f"{n / 1e6:,.1f} MB"


# ── Kinds ──────────────────────────────────────────────────────────────────────────────
def kind_of(path: str) -> str:
    parts = path.split("/")
    if parts[0] != "wflevels":
        return "fixture"
    if len(parts) == 2:
        return "standalone" if parts[1].endswith("-standalone.iff") else "level"
    stem = parts[-1][:-len(".iff")]
    if len(parts) == 3 and (stem.endswith("-standalone") or stem == parts[1]):
        return "subfolder"
    return "piece"


def level_of(path: str) -> str | None:
    """The level name a file belongs to: wflevels/NAME(-standalone).iff, wflevels/NAME/…"""
    parts = path.split("/")
    if parts[0] != "wflevels":
        return None
    if len(parts) == 2:
        stem = parts[1][:-len(".iff")]
        return stem[:-len("-standalone")] if stem.endswith("-standalone") else stem
    return parts[1]


# ── Producers ──────────────────────────────────────────────────────────────────────────
def in_blender(script: str) -> list[str]:
    """A bash script run in the Blender image, in the clone (the repo is /src there)."""
    return ["scripts/in-linux-container.sh", "bash", "-c", "set -euo pipefail\n" + script]


BLENDER_ENV = {"WF_CONTAINER_IMAGE": "blender", "WF_CONTAINER_NETWORK": "host",
               "WF_CONTAINER_ENV": "CARGO_HOME=/build/cargo-home"}


def taskfile_index(clone: Path) -> list[tuple[str, str]]:
    """(task name, its text) for every task of Taskfile.yml and its balcony include."""
    tasks: list[tuple[str, str]] = []
    for name, prefix in (("Taskfile.yml", ""), ("Taskfile.balcony.yml", "balcony:")):
        path = clone / name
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


def manifest_ids(clone: Path, manifest: str) -> list[str]:
    code = ("import sys; sys.path.insert(0, 'scripts'); import level_manifest; "
            f"print('\\n'.join(level_manifest.read({manifest!r}).ids))")
    return subprocess.run([sys.executable, "-c", code], cwd=clone, check=True, capture_output=True,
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


def candidates(clone: Path, tracked: dict) -> tuple[list[dict], list[dict]]:
    """The producers to run, in order, and the candidates skipped (with the reason)."""
    tasks = taskfile_index(clone)
    tracked_levels = {level_of(p) for p in tracked} - {None}
    out: list[dict] = []
    skipped: list[dict] = []
    covered: set[str] = set()

    def add(name, levels, command, task=None, env=None, note=None, retry=None):
        if not set(levels) & tracked_levels:
            skipped.append({"name": name, "levels": levels, "reason": "no tracked .iff of its level"})
            return
        out.append({"name": name, "levels": levels, "command": command, "task": task,
                    "env": env or {}, "note": note, "retry": retry})

    def build_sh(level, task, prefix=()):
        """The roster's regenerate route for one level, tried when its update route fails.
        PREFIX is what that route puts before build.sh (the clocks' WF_ROTATION_TIMER=1)."""
        rel = f"wflevels/{level}/build.sh"
        if not (clone / rel).is_file():
            return None
        return {"name": rel, "levels": [level], "command": [*prefix, "bash", rel], "task": task, "env": {},
                "note": "retry: the update route failed; this is the regenerate route's per-level step"}

    aquarium = manifest_ids(clone, "wflevels/aquarium-menu.manifest")
    for t in aquarium:
        add(f"aquarium:{t}", [t], ["bash", "scripts/aquarium-levels.sh", "update", t],
            task="aquarium-update" if t != "aquarium" else "aquarium-level",
            retry=build_sh(t, "aquarium-regenerate"))
    clocks = manifest_ids(clone, "wflevels/clocks-menu.manifest")
    for c in clocks:
        add(f"clocks:{c}", [c], ["bash", "scripts/clocks-levels.sh", "update", c], task="clocks-update",
            # scripts/clocks-levels.sh runs each clock's build.sh with the screensaver rotation timer
            # injected (WF_ROTATION_TIMER=1); without it the level lacks wf-rotation-tick.
            retry=build_sh(c, "clocks-regenerate", ("env", "WF_ROTATION_TIMER=1")))
    covered |= set(aquarium) | set(clocks)
    if (clone / "scripts/advent-levels.sh").is_file():
        add("advent", ["advent_24_buildings", "advent_24_buildings_screensaver"],
            ["bash", "scripts/advent-levels.sh", "update"], task="advent-update")
        covered |= {"advent_24_buildings", "advent_24_buildings_screensaver"}
    for build in sorted(clone.glob("wflevels/*/build.sh")):
        name = build.parent.name
        if name in covered:
            continue
        rel = f"wflevels/{name}/build.sh"
        add(rel, [name], ["bash", rel], task=task_for(tasks, rel))
        covered.add(name)
    for build in sorted(clone.glob("wflevels/*/build.py")):
        name = build.parent.name
        if name in covered:
            continue
        rel = f"wflevels/{name}/build.py"
        add(rel, [name], in_blender(f"python3 {rel}"), task=task_for(tasks, rel), env=BLENDER_ENV)
        covered.add(name)
    if (clone / "wflevels/snowgoons-blender/make_yard.py").is_file():
        add("snowgoons", ["snowgoons"], in_blender(
            "python3 wflevels/snowgoons-blender/make_yard.py --lev\n"
            "python3 wflevels/snowgoons-blender/make_snowgoon.py\n"
            "WF_LEVEL_DIR=wflevels/snowgoons-blender WF_TEXTILE_OUT_DIR=classic-atlas "
            "bash wftools/wf_blender/build_level_binary.sh snowgoons"), task="snowgoons-level", env=BLENDER_ENV)
        covered.add("snowgoons")
    condo_blend = os.path.expanduser("~/docs/aircon/units-639-640.blend")
    for name, (task, script, args, env) in BLENDER_SCRIPT_LEVELS.items():
        if name in covered or not (clone / script).is_file():
            continue
        args = args.format(condo_blend=condo_blend)
        # task condo-textures, a dependency of the condo tasks
        pre = ("python3 wflevels/condo_639_640/make_site_textures.py render\n"
               if name.startswith("condo_") and (clone / "wflevels/condo_639_640/make_site_textures.py").is_file() else "")
        add(f"blender:{name}", [name], in_blender(
            f"{pre}{env + ' ' if env else ''}blender --background --python-exit-code 1 --python {script}"
            f"{' -- ' + args if args else ''}\n"
            f"bash wftools/wf_blender/build_level_binary.sh {name}"),
            task=task or task_for(tasks, script), env=BLENDER_ENV,
            note="scripts/sweep_blender_levels.py recipe" if not task else None)
        covered.add(name)
    if (clone / "scripts/build-seahorse-grid-level.py").is_file():
        add("scripts/build-seahorse-grid-level.py", ["seahorse_grid"],
            in_blender("python3 scripts/build-seahorse-grid-level.py"),
            task=task_for(tasks, "build-seahorse-grid-level.py"), env=BLENDER_ENV)
        covered.add("seahorse_grid")
    if (clone / "scripts/build-style-flat-scene.py").is_file():
        levels = ["style_geom_realistic", "style_geom_anime", "style_flat_realistic", "style_flat_anime"]
        add("scripts/build-style-*-scene.py", levels, in_blender(
            "python3 scripts/build-style-geometry-scene.py --build\n"
            "python3 scripts/build-style-flat-scene.py --build"),
            task=task_for(tasks, "build-style-geometry-scene.py"), env=BLENDER_ENV)
        covered |= set(levels)
    return out, skipped


def fallback(clone: Path, tracked: dict, written_ok: set[str]) -> list[dict]:
    """task build-level for level folders with a committed NAME/NAME.lev no producer built."""
    out = []
    for lev in git("ls-files", ":(glob)wflevels/*/*.lev", cwd=clone).split():
        folder, fname = lev.split("/")[1:]
        name = fname[:-len(".lev")]
        if name != folder:
            continue
        own = [p for p in tracked if level_of(p) == name and kind_of(p) != "piece"]
        if not own or any(p in written_ok for p in own):
            continue
        out.append({"name": f"build-level:{name}", "levels": [name], "task": "build-level",
                    "command": in_blender(f"bash wftools/wf_blender/build_level_binary.sh {name}"),
                    "env": BLENDER_ENV, "note": "fallback: committed .lev, no producer built this level"})
    return out


# ── Running ────────────────────────────────────────────────────────────────────────────
def reset(clone: Path, tracked: dict) -> None:
    git("reset", "-q", "--hard", cwd=clone)
    # Content-addressed build state (scripts/build_node.py) from an earlier producer would let a
    # later one skip a node and leave its outputs unwritten; every producer starts without it.
    shutil.rmtree(clone / "build-docker" / "build-nodes", ignore_errors=True)
    for path in tracked:
        p = clone / path
        if os.path.lexists(p):
            os.utime(p, ns=(FIXED_NS, FIXED_NS), follow_symlinks=False)


def first_difference(a: Path, b: bytes) -> int | None:
    data = a.read_bytes()
    for i, (x, y) in enumerate(zip(data, b)):
        if x != y:
            return i
    return None if len(data) == len(b) else min(len(data), len(b))


def run_producer(prod: dict, clone: Path, tracked: dict, sha: str, args, run_id: str) -> dict:
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "_", prod["name"])
    logf = OUT / "logs" / f"{slug}.log"
    reset(clone, tracked)
    env = dict(os.environ, **prod["env"], WF_CONTAINER_LABELS=f"wf-level-census={run_id}")
    env.pop("WF_IN_CONTAINER", None)
    t0 = time.monotonic()
    rc: int | str
    with open(logf, "w") as f:
        f.write(f"{now()} {prod['name']}: {' '.join(prod['command'])}\n")
        f.flush()
        proc = subprocess.Popen(prod["command"], cwd=clone, env=env, stdout=f, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        try:
            rc = proc.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)
            ids = subprocess.run(["docker", "ps", "-q", "--filter", f"label=wf-level-census={run_id}"],
                                 capture_output=True, text=True).stdout.split()
            if ids:
                subprocess.run(["docker", "kill", *ids], capture_output=True)
            proc.wait()
            rc = "timeout"
        f.write(f"\n{now()} exit {rc}\n")
    seconds = time.monotonic() - t0
    identical, different, deleted = [], [], []
    diffs = {}
    for path, info in tracked.items():
        p = clone / path
        if not os.path.lexists(p):
            deleted.append(path)
            continue
        if p.lstat().st_mtime_ns == FIXED_NS:
            continue
        built = fingerprint(p)
        if built == info["sha256"]:
            identical.append(path)
        else:
            different.append(path)
            committed = subprocess.run(["git", "show", f"{sha}:{path}"], cwd=clone, capture_output=True,
                                       check=True).stdout
            link = p.is_symlink()
            diffs[path] = {"built_sha256": built, "built_size": p.lstat().st_size,
                           "built_symlink": os.readlink(p) if link else None,
                           "first_difference": None if link or info["symlink"] else first_difference(p, committed)}
    status = git("status", "--porcelain", "--untracked-files=all", cwd=clone).splitlines()
    new_iff = sum(1 for s in status if s.startswith("??") and s.endswith(".iff"))
    other_modified = sorted(s[3:] for s in status if not s.startswith("??") and not s.endswith(".iff"))
    # Keep what the producer built for every file that differs from the commit (the .iff and the
    # other tracked outputs beside it: .lev, .lvl, .blend, actor maps), so the differences can be
    # read chunk by chunk after the clone is reset: build-docker/level-census/built/<producer>/<path>.
    keep = OUT / "built" / slug
    shutil.rmtree(keep, ignore_errors=True)
    for path in different + [p for p in other_modified if os.path.isfile(clone / p)]:
        dest = keep / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(clone / path, dest, follow_symlinks=False)
    tail = ""
    if rc != 0:
        lines = [l for l in logf.read_text(errors="replace").splitlines() if l.strip()]
        hits = [l for l in lines if re.search(r"Error|error:|Traceback|FAILED|No such file|not found", l)]
        tail = (hits[-1] if hits else (lines[-2] if len(lines) > 1 else "")).strip()[:300]
    return {**{k: prod.get(k) for k in ("name", "levels", "task", "note")}, "command": prod["command"],
            "status": "ok" if rc == 0 else "failed", "rc": rc, "seconds": round(seconds, 1),
            "log": str(logf.relative_to(ROOT)), "error": tail,
            "wrote_identical": sorted(identical), "wrote_different": sorted(different), "diffs": diffs,
            "deleted": sorted(deleted), "untracked_new_iff": new_iff,
            "other_tracked_changed": len(other_modified), "other_tracked_changed_paths": other_modified,
            "built_copies": str(keep.relative_to(ROOT)) if (different or other_modified) else None}


# ── Report ─────────────────────────────────────────────────────────────────────────────
def group(paths: list[str]) -> list[str]:
    """Pieces grouped by folder, fixtures by top directory; levels one per line."""
    rows, groups = [], defaultdict(list)
    for p in sorted(paths):
        k = kind_of(p)
        if k == "piece":
            groups["/".join(p.split("/")[:2]) + "/*.iff"].append(p)
        elif k == "fixture":
            groups["/".join(p.split("/")[:2]) + "/…"].append(p)
        else:
            rows.append(p)
    rows += [f"{g}  ({len(v)} file{'s' if len(v) != 1 else ''})" for g, v in sorted(groups.items())]
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--only", default="")
    ap.add_argument("--reuse-clone", action="store_true")
    ap.add_argument("--keep-clone", action="store_true")
    ap.add_argument("--timeout", type=int, default=5400)
    ap.add_argument("--min-free-gb", type=float, default=100.0)
    ap.add_argument("--update", action="store_true")
    args = ap.parse_args()
    if args.update and not args.only:
        print("level-census: --update needs --only (the producers to run again)", file=sys.stderr)
        return 2

    try:
        sha = git("rev-parse", "--verify", f"{args.ref}^{{commit}}").strip()
    except subprocess.CalledProcessError:
        print(f"level-census: no such commit: {args.ref}", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    previous = None
    if args.update:
        try:
            previous = json.loads((OUT / "census.json").read_text())
        except (OSError, ValueError) as e:
            print(f"level-census: --update needs an earlier census.json: {e}", file=sys.stderr)
            return 2
        if previous.get("commit") != sha:
            print(f"level-census: census.json is of {str(previous.get('commit'))[:12]}, not {sha[:12]}; "
                  "--update only replaces producers of the same commit", file=sys.stderr)
            return 2
    else:
        # Logs and built copies describe one run; an earlier run's would be read as this one's.
        for stale in ("logs", "built"):
            shutil.rmtree(OUT / stale, ignore_errors=True)
    (OUT / "logs").mkdir(exist_ok=True)
    clone = OUT / f"clone-{sha[:12]}"
    run_id = f"{os.getpid()}-{int(time.time())}"
    started, t_start = now(), time.monotonic()

    if clone.exists() and not args.reuse_clone:
        shutil.rmtree(clone)
    if not clone.exists():
        log(f"fresh clone of {sha[:12]} ({args.ref}) in {clone.relative_to(ROOT)}")
        subprocess.run(["git", "clone", "-q", "--local", "--no-checkout", str(ROOT), str(clone)], check=True)
        subprocess.run(["git", "-C", str(clone), "checkout", "-q", "--detach", sha], check=True)
    else:
        log(f"reusing the clone of {sha[:12]} in {clone.relative_to(ROOT)}")
    # Seed the container's crate cache from this checkout's (or the main checkout's), so the
    # clone does not download every crate again. Cargo still fetches anything missing.
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent
    for cache in (ROOT / "build-docker/cargo-home", common / "build-docker/cargo-home"):
        if cache.is_dir() and not (clone / "build-docker/cargo-home").exists():
            (clone / "build-docker").mkdir(exist_ok=True)
            shutil.copytree(cache, clone / "build-docker/cargo-home", symlinks=True)
            log(f"seeded the crate cache from {cache}")
    image = subprocess.run(["docker", "image", "inspect", IMAGE, "--format", "{{.Id}}"],
                           capture_output=True, text=True)
    if image.returncode:
        print(f"level-census: the Blender image {IMAGE} is missing; build it with task blender-image",
              file=sys.stderr)
        return 2
    image_id = image.stdout.strip()
    log(f"Blender image {IMAGE} ({image_id[7:19]})")

    tracked: dict[str, dict] = {}
    for path in git("ls-files", "-z", "*.iff", cwd=clone).split("\0"):
        if path:
            p = clone / path
            # A tracked .iff may be a relative symlink to another level's piece (the style scenes,
            # the Android asset links): Git stores its target text, so that is what is compared.
            link = os.readlink(p) if p.is_symlink() else None
            tracked[path] = {"kind": kind_of(path), "symlink": link,
                             "size": 0 if link else p.stat().st_size, "sha256": fingerprint(p)}
    n_commit = len([p for p in git("ls-tree", "-r", "--name-only", "-z", sha).split("\0") if p.endswith(".iff")])
    log(f"{len(tracked)} tracked .iff ({mb(sum(v['size'] for v in tracked.values()))}); "
        f"git ls-tree of {sha[:12]} lists {n_commit}")

    log("tools: the level tools, cdpack, wf_attr_edit, oas2oad and prep in the Blender image")
    t0 = time.monotonic()
    tools = subprocess.run(in_blender(
        "source scripts/level-build.sh\nwf_level_build_tools /src\n"
        "for c in cdpack-rs wf_attr_edit oas2oad-rs; do\n"
        "  [ -f wftools/$c/Cargo.toml ] && cargo build -q --release --locked --manifest-path wftools/$c/Cargo.toml\n"
        "done\n"
        "[ -x wftools/prep/prep ] || (cd wftools/prep && bash build.sh) || echo 'prep: build failed (optional)'\n"),
        cwd=clone, env=dict(os.environ, **BLENDER_ENV), stdout=open(OUT / "logs" / "tools.log", "w"),
        stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    tools_seconds = time.monotonic() - t0
    log(f"tools: {'ok' if tools.returncode == 0 else 'FAILED (' + str(tools.returncode) + ')'} "
        f"in {duration(tools_seconds)}")
    if tools.returncode:
        print(f"level-census: the tool build failed; see {OUT / 'logs/tools.log'}", file=sys.stderr)
        return 2

    plan, skipped = candidates(clone, tracked)
    only = {s for s in args.only.split(",") if s}
    if only:
        plan = [p for p in plan if p["name"] in only]
    log(f"{len(plan)} candidate producers; {len(skipped)} skipped (no tracked .iff of their level)")

    results: list[dict] = []
    stopped = None
    if previous:
        # Keep the earlier run's results except those of the producers run again (and their retries).
        again = {p["name"] for p in plan} | {p["retry"]["name"] for p in plan if p.get("retry")}
        results = [r for r in previous["producers"] if r["name"] not in again]
        log(f"--update: {len(results)} results kept from the run started {previous['started']}; "
            f"running again: {', '.join(sorted(again))}")

    def run_all(producers):
        nonlocal stopped
        for i, prod in enumerate(producers, 1):
            free = shutil.disk_usage(OUT).free / 1e9
            if free < args.min_free_gb:
                stopped = f"free space {free:.0f} GB < {args.min_free_gb:.0f} GB before {prod['name']}"
                log(f"STOP: {stopped}")
                return
            attempts = [prod]
            while attempts:
                p = attempts.pop(0)
                log(f"[{i}/{len(producers)}] {p['name']}" + (f" (task {p['task']})" if p["task"] else ""))
                r = run_producer(p, clone, tracked, sha, args, run_id)
                results.append(r)
                log(f"    {r['status']}{'' if r['rc'] == 0 else ' (' + str(r['rc']) + ')'} in {duration(r['seconds'])}: "
                    f"{len(r['wrote_identical'])} identical, {len(r['wrote_different'])} different"
                    + (f", {len(r['deleted'])} deleted" if r["deleted"] else "")
                    + (f"; {r['error']}" if r["error"] else ""))
                if r["status"] != "ok" and p.get("retry"):
                    attempts.append(p["retry"])

    run_all(plan)
    if not stopped and not only:
        written_ok = {p for r in results if r["status"] == "ok" for p in r["wrote_identical"] + r["wrote_different"]}
        extra = fallback(clone, tracked, written_ok)
        log(f"fallback pass: {len(extra)} level folders with a committed .lev and no built level")
        run_all(extra)
    reset(clone, tracked)

    # ── Aggregate per file ──
    files = {}
    for path, info in sorted(tracked.items()):
        ok_writers = [r for r in results if r["status"] == "ok" and path in r["wrote_identical"] + r["wrote_different"]]
        failed_writers = [r for r in results if r["status"] != "ok" and path in r["wrote_identical"] + r["wrote_different"]]
        failed_owners = [r for r in results if r["status"] != "ok" and level_of(path) in r["levels"]]
        entry = dict(info, producers=[r["name"] for r in ok_writers],
                     failed_producers=sorted({r["name"] for r in failed_writers + failed_owners}))
        if ok_writers:
            diff = [r for r in ok_writers if path in r["wrote_different"]]
            entry["result"] = "different" if diff else "identical"
            if diff:
                entry["different_from"] = {r["name"]: r["diffs"][path] for r in diff}
        elif failed_writers or failed_owners:
            entry["result"] = "failed"
        else:
            entry["result"] = "none"
        deleters = [r["name"] for r in results if path in r["deleted"]]
        if deleters:
            entry["deleted_by"] = deleters
        files[path] = entry

    counts = {k: sum(1 for f in files.values() if f["result"] == k) for k in LABEL}
    total_seconds = time.monotonic() - t_start
    producer_seconds = sum(r["seconds"] for r in results)
    adds_up = sum(counts.values()) == len(tracked) == n_commit
    uncovered = [p for p, f in files.items() if f["result"] == "none" and f["kind"] != "fixture"]
    census = {
        "plan": "docs/plans/2026-12-18-stop-tracking-built-levels.md",
        "ref": args.ref, "commit": sha, "started": previous["started"] if previous else started, "finished": now(),
        "updates": (previous.get("updates", []) if previous else [])
                   + ([{"started": started, "only": sorted(only)}] if previous else []),
        "image": {"tag": IMAGE, "id": image_id}, "clone": str(clone.relative_to(ROOT)),
        "stopped": stopped, "tools_seconds": round(tools_seconds, 1),
        "total_seconds": round(total_seconds, 1), "producer_seconds": round(producer_seconds, 1),
        "tracked_iff": len(tracked), "tracked_iff_in_commit": n_commit, "counts": counts, "adds_up": adds_up,
        "levels_and_pieces_without_producer": uncovered,
        "producers": results, "skipped_candidates": skipped, "files": files,
    }
    (OUT / "census.json").write_text(json.dumps(census, indent=1) + "\n")

    # ── Terminal report ──
    failed = [r for r in results if r["status"] != "ok"]
    log(f"{len(results)} producers run in {duration(producer_seconds)}"
        + (f", {len(failed)} failed" if failed else "") + f"; total {duration(total_seconds)}")
    print()
    print(f"  {'Kind':<20}{'Files':>7}{'Size':>13}")
    for k, label in KIND_LABEL.items():
        sel = [f for f in files.values() if f["kind"] == k]
        print(f"  {label:<20}{len(sel):>7,}{mb(sum(f['size'] for f in sel)):>13}")
    print("  " + "─" * 40)
    print(f"  {'tracked .iff':<20}{len(files):>7,}{mb(sum(f['size'] for f in files.values())):>13}")
    links = sum(1 for f in files.values() if f["symlink"])
    if links:
        print(f"  (of which {links:,} are symlinks to other files; size 0 here)")
    print()
    print(f"  {'Result':<27}{'Files':>7}")
    for k, label in LABEL.items():
        print(f"  {GLYPH[k]} {label:<25}{counts[k]:>7,}")
    print("  " + "─" * 34)
    print(f"  {'accounted for':<25}{sum(counts.values()):>9,} / {n_commit:,}")
    for k in ("different", "failed", "none"):
        paths = [p for p, f in files.items() if f["result"] == k]
        if not paths:
            continue
        print(f"\n{GLYPH[k]} {LABEL[k]}")
        if k == "failed":
            for r in failed:
                print(f"  {r['name']:<40} exit {r['rc']}: {r['error'][:120]}")
            print("  files:")
        for row in group(paths):
            extra = ""
            if k == "different" and row in files:
                d = next(iter(files[row]["different_from"].values()))
                extra = (f"   committed {files[row]['sha256'][:8]} built {d['built_sha256'][:8]}"
                         f", first difference at byte {d['first_difference']:,}" if d["first_difference"] is not None else "")
            print(f"  {row}{extra}")
    print("\n  slowest:")
    for r in sorted(results, key=lambda r: -r["seconds"])[:8]:
        print(f"    {r['name']:<44}{duration(r['seconds']):>16}")
    print(f"  tools build: {duration(tools_seconds)}; producers: {duration(producer_seconds)}; "
          f"total: {duration(total_seconds)}")
    print(f"  report:  {(OUT / 'census.json').relative_to(ROOT)}")
    if stopped:
        print(f"  STOPPED early: {stopped}")
    print(("✓" if adds_up else "✗") + f" the four rows add up to {sum(counts.values()):,} of {n_commit:,} tracked .iff"
          + (f"; {len(uncovered)} levels and pieces have no producer (exception candidates)" if uncovered else ""))

    if not args.keep_clone:
        shutil.rmtree(clone, ignore_errors=True)
        log(f"removed the clone; census.json and logs/ stay in {OUT.relative_to(ROOT)}")
    return 0 if adds_up else 1


if __name__ == "__main__":
    sys.exit(main())
