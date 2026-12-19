#!/usr/bin/env python3
"""levels-check.py: does every level rebuild byte for byte, and is no built level tracked?

    python3 scripts/levels-check.py [--ref REF] [--only NAME,...] [--keep] [--min-free-gb N]
    task levels-check [-- ARGS]

Phase 2 of docs/plans/2026-12-18-stop-tracking-built-levels.md, as task bundles-check
(scripts/check-bundle-reproducibility.py) is for the bundles:

1. The tracked-level guard, on REF (default HEAD). A level file (wflevels/NAME.iff,
   wflevels/NAME-standalone.iff, wflevels/NAME/NAME.iff and the like; not pieces or bundles) fails
   when REF tracks it, wflevels/tracked-levels.txt does not list it, and REF's .gitignore ignores
   it: it was force-added over the ignore rules. The guard is armed by those rules: until Phase 2
   step 6 adds the level rules, every level is still tracked on purpose, and the check only counts
   them. A listed file that REF does not track fails too (the list is stale).
2. Two fresh clones of REF (`git clone --local`, full checkout) under build-docker/levels-check/.
   In each, every level file levels-build writes is deleted, and that clone's own
   scripts/levels-build.py builds them all (with --only, those producers' levels).
3. sha256 of every level file of the two builds. A file that differs, or that one build did not
   write, fails the check and is named. For information it also says how many built files match the
   copy REF tracks, and lists those that do not (stale committed copies: Phase 0 results).

Options:
  --ref REF          the commit to check (default HEAD)
  --only NAMES       only these producers or levels (passed to levels-build); the guard always runs
  --keep             keep both clones (default: removed at the end)
  --min-free-gb N    stop before a clone when the build-docker filesystem has less than N GB free
                     (default 40; a clone and its builds take about 9 GB)
  --guard-only       run only step 1
Exit: 0 reproducible and no stray tracked level; 1 a level differs, is missing, or is tracked
without being listed; 2 usage or setup error.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from level_producers import (ROOT, TRACKED_LIST, git, is_level_file, log as _log,  # noqa: E402
                             parse_tracked_list)

OUT = ROOT / "build-docker" / "levels-check"


def log(msg: str) -> None:
    _log(msg, "levels-check: ")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def guard(checkout: Path, sha: str) -> list[str]:
    """Problems with the tracked levels of SHA (checked out in CHECKOUT, whose .gitignore is SHA's)."""
    tracked = [p for p in git("ls-tree", "-r", "--name-only", "-z", sha, cwd=checkout).split("\0")
               if p and is_level_file(p)]
    try:
        listed = parse_tracked_list(git("show", f"{sha}:{TRACKED_LIST}", cwd=checkout))
    except subprocess.CalledProcessError:
        return [f"{TRACKED_LIST} is missing from {sha[:12]}"]
    except ValueError as e:
        return [str(e)]
    unlisted = [p for p in tracked if p not in listed]
    ignored = set()
    if unlisted:
        r = subprocess.run(["git", "check-ignore", "--no-index", "--stdin"], cwd=checkout,
                           input="\n".join(unlisted) + "\n", capture_output=True, text=True)
        if r.returncode not in (0, 1):
            raise RuntimeError(f"git check-ignore failed: {r.stderr.strip()}")
        ignored = set(r.stdout.split())
    problems = [f"tracked but not listed in {TRACKED_LIST}: {p} (git rm --cached it, or list it with a reason)"
                for p in unlisted if p in ignored]
    problems += [f"listed in {TRACKED_LIST} but not tracked: {p}" for p in sorted(set(listed) - set(tracked))]
    log(f"guard: {len(tracked)} tracked level files; {len(listed)} listed (D2); "
        f"{len(unlisted) - len(ignored)} tracked and not yet ignored (untracked by Phase 2 step 6); "
        f"{len(problems)} problems")
    return problems


def clone(sha: str, dest: Path) -> None:
    shutil.rmtree(dest, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", "--local", "--no-checkout", str(ROOT), str(dest)], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "-q", "--detach", sha], check=True)
    # Seed the container's crate cache, as the census does, so the clone does not download every
    # crate again. Cargo still fetches anything missing.
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").strip()).parent
    for cache in (ROOT / "build-docker/cargo-home", common / "build-docker/cargo-home"):
        if cache.is_dir():
            (dest / "build-docker").mkdir(exist_ok=True)
            shutil.copytree(cache, dest / "build-docker/cargo-home", symlinks=True)
            break


def build(checkout: Path, only: str, logf: Path) -> tuple[int, list[str]]:
    """Delete the level files levels-build writes in CHECKOUT, then build them; (exit code, files)."""
    extra = ["--only", only] if only else []
    listing = subprocess.run([sys.executable, "scripts/levels-build.py", "--list", *extra], cwd=checkout,
                             check=True, capture_output=True, text=True).stdout
    outputs = sorted({o for line in listing.splitlines() if "\tnot built:" not in line
                      for o in line.split("\t", 1)[1].split()})
    for o in outputs:
        (checkout / o).unlink(missing_ok=True)
    with open(logf, "w") as f:
        rc = subprocess.run([sys.executable, "scripts/levels-build.py", *extra], cwd=checkout,
                            stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode
    return rc, outputs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--only", default="")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--min-free-gb", type=float, default=40.0)
    ap.add_argument("--guard-only", action="store_true")
    args = ap.parse_args()
    try:
        sha = git("rev-parse", "--verify", f"{args.ref}^{{commit}}").strip()
    except subprocess.CalledProcessError:
        print(f"levels-check: no such commit: {args.ref}", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    t_start = time.monotonic()
    a, b = OUT / f"{sha[:12]}-a", OUT / f"{sha[:12]}-b"
    problems: list[str] = []
    try:
        built = {}
        for name, dest in (("a", a), ("b", b)):
            free = shutil.disk_usage(OUT).free / 1e9
            if free < args.min_free_gb:
                print(f"levels-check: only {free:.0f} GB free on {OUT} (--min-free-gb {args.min_free_gb:.0f})",
                      file=sys.stderr)
                return 2
            log(f"clone {name}: {sha[:12]} ({args.ref}) in {dest.relative_to(ROOT)}")
            clone(sha, dest)
            if name == "a":
                problems += guard(a, sha)
                if args.guard_only:
                    break
            t0 = time.monotonic()
            logf = OUT / f"{sha[:12]}-{name}.log"
            rc, outputs = build(dest, args.only, logf)
            log(f"build {name}: exit {rc} in {time.monotonic() - t0:.0f} s, {len(outputs)} level files "
                f"(log {logf.relative_to(ROOT)})")
            if rc != 0:
                tail = [l for l in logf.read_text(errors="replace").splitlines() if "FAILED" in l]
                problems += [f"build {name} failed (exit {rc}): {l}" for l in tail] or [f"build {name} failed (exit {rc})"]
            built[name] = {o: (sha256(dest / o) if (dest / o).is_file() else None) for o in outputs}
        if not args.guard_only:
            same = 0
            for o in sorted(set(built["a"]) | set(built["b"])):
                ha, hb = built["a"].get(o), built["b"].get(o)
                if ha is None or hb is None:
                    problems.append(f"not written by build {'a' if ha is None else 'b'}: {o}")
                elif ha != hb:
                    problems.append(f"not reproducible: {o} (a {ha[:12]}, b {hb[:12]})")
                else:
                    same += 1
            log(f"compare: {same} of {len(set(built['a']) | set(built['b']))} level files identical in both builds")
            stale = []
            matches = 0
            for o, h in sorted(built["a"].items()):
                committed = subprocess.run(["git", "rev-parse", "-q", "--verify", f"{sha}:{o}"], cwd=ROOT,
                                           capture_output=True, text=True)
                if committed.returncode or h is None:
                    continue
                blob = subprocess.run(["git", "cat-file", "blob", committed.stdout.strip()], cwd=ROOT,
                                      capture_output=True, check=True).stdout
                if hashlib.sha256(blob).hexdigest() == h:
                    matches += 1
                else:
                    stale.append(o)
            log(f"for information: {matches} built level files match the copy {sha[:12]} tracks, "
                f"{len(stale)} do not" + (": " + " ".join(stale) if stale else ""))
    finally:
        if not args.keep:
            for dest in (a, b):
                shutil.rmtree(dest, ignore_errors=True)
    for p in problems:
        log(f"FAIL {p}")
    log(("✓ levels reproducible, no stray tracked level" if not problems else f"✗ {len(problems)} problems")
        + f" ({time.monotonic() - t_start:.0f} s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
