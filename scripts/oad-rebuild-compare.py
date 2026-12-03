#!/usr/bin/env python3
"""Rebuild every OAD from its .oas and compare it byte for byte with a reference.

    scripts/oad-rebuild-compare.py [--expect-changed STEM ...] [--reference-tree DIR] [--keep DIR]

Each tracked .oas source (wfsource/source/oas/*.oas, wflevels/**/*.oas) is compiled
with this tree's prep, types3ds.s and oas2oad into a scratch directory. The reference
for each one is:

  * by default, the current build output: the committed .oad beside the .oas (an .oas
    with none beside it, an include-only file, is listed as "no reference");
  * with --reference-tree DIR, the same .oas compiled by the prep, types3ds.s and
    oas2oad found in DIR (a checkout or `git archive` of another revision). DIR's own
    copy of each .oas is used, so a source that changed shows up as changed.

Any difference not named by --expect-changed (a stem, e.g. fieldtypes; repeatable) fails
the run, exit 1. Built from docs/plans/2026-12-03-slider-up-down-steps.md, verification
step 3: adding stepUp/stepDown with defaults of 0 must leave every existing OAD unchanged.
Runs in the Linux container (scripts/in-linux-container.sh), which has g++ and objcopy.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREP_INPUTS = ["wftools/prep", "wfsource/source/pigsys", "wfsource/source/cpplib", "wfsource/source/streams"]


def sources(tree: Path) -> list[Path]:
    """Every .oas under the two source roots, relative to the tree."""
    found = sorted((tree / "wfsource/source/oas").glob("*.oas"))
    found += sorted(p for p in (tree / "wflevels").rglob("*.oas") if "build" not in p.relative_to(tree).parts)
    return [p.relative_to(tree) for p in found]


def toolchain(tree: Path, target: Path) -> tuple[Path, Path]:
    """Build (or bring up to date) a tree's prep and oas2oad; return their paths."""
    prep = tree / "wftools/prep/prep"
    if tree == ROOT:
        env = {**os.environ, "WF_PREP_CXX_VERSION": subprocess.run(
            ["g++", "--version"], capture_output=True, text=True, check=True).stdout}
        command = ["python3", "scripts/build_node.py", "--state", "build-docker/build-nodes/prep.json"]
        for item in PREP_INPUTS:
            command += ["--input", item]
        command += ["--env", "WF_PREP_CXX_VERSION", "--exclude", "__pycache__", "--exclude", "*.pyc",
                    "--exclude", "*.md", "--exclude", "*.log", "--output", "wftools/prep/prep",
                    "--", "bash", "wftools/prep/build.sh"]
        subprocess.run(command, cwd=ROOT, env=env, check=True, stdout=subprocess.DEVNULL)
    else:
        subprocess.run(["bash", str(tree / "wftools/prep/build.sh")], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["cargo", "build", "-q", "--release", "--manifest-path",
                    str(tree / "wftools/oas2oad-rs/Cargo.toml")],
                   env={**os.environ, "CARGO_TARGET_DIR": str(target)}, check=True)
    return prep, target / "release/oas2oad"


def compile_oas(tree: Path, tools: tuple[Path, Path], rel: Path, out: Path, objects_lc: bool = False) -> str | None:
    """Compile tree/rel to out; return an error message, or None.

    objects_lc passes --objects-lc, which sets MovementClass's default to the class's index.
    The committed OADs were built both ways: the actor classes with it (as the oas2oad oracle
    test does), the settings objects without it (as the level builds do).
    """
    prep, oas2oad = tools
    oas_dir = tree / "wfsource/source/oas"
    command = [str(oas2oad), f"--prep={prep}", f"--types={oas_dir / 'types3ds.s'}"]
    if objects_lc:
        command.append(f"--objects-lc={oas_dir / 'objects.lc'}")
    out.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(command + ["-o", str(out), str(tree / rel)], capture_output=True, text=True)
    if result.returncode != 0:
        return (result.stderr.strip().splitlines() or [f"exit {result.returncode}"])[-1]
    return None


def first_difference(a: bytes, b: bytes) -> str:
    if len(a) != len(b):
        return f"{len(a)} bytes, reference {len(b)} bytes"
    at = next(i for i in range(len(a)) if a[i] != b[i])
    count = sum(1 for x, y in zip(a, b) if x != y)
    if at >= 80:
        entry, offset = divmod(at - 80, 1491)
        name = b[80 + entry * 1491 + 1:80 + entry * 1491 + 65].split(b"\0", 1)[0].decode("latin-1")
        return f"{count} bytes differ, first in entry {entry} ('{name}') at byte {offset}"
    return f"{count} bytes differ, first in the header at byte {at}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    parser.add_argument("--expect-changed", action="append", default=[], metavar="STEM",
                        help="an .oas stem allowed to differ, hyphens and underscores ignored (repeatable)")
    parser.add_argument("--reference-tree", type=Path,
                        help="build the references with this tree's toolchain and sources")
    parser.add_argument("--keep", type=Path, help="write the rebuilt OADs here instead of a temporary dir")
    args = parser.parse_args()

    scratch = Path(tempfile.mkdtemp(prefix="oad-rebuild-", dir=ROOT / "build-docker")) if not args.keep else args.keep
    scratch.mkdir(parents=True, exist_ok=True)
    try:
        ours = toolchain(ROOT, scratch / "target-ours")
        reference_tree = args.reference_tree.resolve() if args.reference_tree else None
        theirs = toolchain(reference_tree, scratch / "target-reference") if reference_tree else None

        rels = sources(ROOT)
        if reference_tree:
            rels = sorted(set(rels) | set(sources(reference_tree)))

        def one(rel: Path) -> tuple[Path, str, str]:
            stem = rel.stem
            new = scratch / "new" / rel.with_suffix(".oad")
            if not (ROOT / rel).exists():
                return rel, "changed", "removed from this tree"
            error = compile_oas(ROOT, ours, rel, new)
            if reference_tree:
                if not (reference_tree / rel).exists():
                    return rel, "changed" if not error else "error", error or "new in this tree"
                ref = scratch / "reference" / rel.with_suffix(".oad")
                ref_error = compile_oas(reference_tree, theirs, rel, ref)
                if ref_error and error:
                    return rel, "skipped", f"neither tree compiles it (include-only): {error}"
                if ref_error:
                    return rel, "changed", f"the reference tree cannot compile it: {ref_error}"
            else:
                ref = (ROOT / rel).with_suffix(".oad")
                if not ref.exists():
                    return rel, "skipped", "no reference (no committed .oad beside it)"
            if error:
                return rel, "error", error
            a, b = new.read_bytes(), ref.read_bytes()
            if a == b:
                return rel, "same", f"{len(a)} bytes"
            if not reference_tree and rel.parts[:3] == ("wfsource", "source", "oas"):
                alt = scratch / "new-objects-lc" / rel.with_suffix(".oad")
                if compile_oas(ROOT, ours, rel, alt, objects_lc=True) is None and alt.read_bytes() == b:
                    return rel, "same", f"{len(b)} bytes (built with --objects-lc)"
            return rel, "changed", first_difference(a, b)

        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            results = list(pool.map(one, rels))

        # A stem matches without its hyphens and underscores, so "fieldtypes" names both the actor
        # schema (fieldtypes.oas) and the baseline's catalog fixture (field-types.oas).
        squash = lambda stem: stem.replace("-", "").replace("_", "")
        expected = {squash(stem) for stem in args.expect_changed}
        failures = 0
        counts: dict[str, int] = {}
        for rel, status, detail in results:
            label = status
            if status == "changed" and squash(rel.stem) in expected:
                label = "expected"
            elif status in ("changed", "error"):
                failures += 1
            counts[label] = counts.get(label, 0) + 1
            if label != "same":
                print(f"{label:9} {rel}: {detail}")
        unchanged_expected = expected - {squash(rel.stem) for rel, status, _ in results if status == "changed"}
        for stem in sorted(unchanged_expected):
            print(f"note      --expect-changed {stem}: it did not change")
        reference = f"OADs built from {args.reference_tree}" if reference_tree else "the committed .oad files"
        summary = ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
        print(f"{len(results)} .oas compared with {reference}: {summary}")
        if failures:
            print(f"FAIL: {failures} unexpected difference(s) or build error(s)")
            return 1
        print("PASS: every difference is expected")
        return 0
    finally:
        if not args.keep:
            shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
