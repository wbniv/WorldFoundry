#!/usr/bin/env python3
"""Where the Cloudgate Gompa director's bytes go in zForth's 128 KB dictionary (engine/stubs/zfconf.h ZF_DICT_SIZE).

    python3 tests/forth_dict_breakdown.py

Builds the verifier's VM host and the director, then loads the director a prefix at a time and reads `here` after each
top-level piece: the helper words, the route and wheel tables (one `here ... ,j` block), and each of the generated
`mg-s<n>` chunks (a run of actors' statements). Prints the bytes each piece compiles to and the actors it writes,
so a chunk can be read as "mostly wheels" or "mostly the caravan". tests/forth_dict_usage.py gives the one total.
Plan: docs/plans/2026-12-03-gompa-layout-and-paths.md, "Why the director is 74 KB".
"""
from __future__ import annotations

import collections
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import verify_monastery_village_forth as V  # noqa: E402

PROBE = "\n: mg-tick here 0 0 write-actor-mailbox ;\n"      # the host's own protocol carries `here` back as a write


def measure(tmp: Path, lines: list[str], cut: int) -> int:
    (tmp / "prefix.fth").write_text("\n".join(lines[:cut]) + PROBE)
    p = subprocess.run([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / "prefix.fth")], input="T\n",
                       capture_output=True, text=True, timeout=60)
    return int(float(next(x for x in p.stdout.splitlines() if x.startswith("W 0 0 ")).split()[3]))


def main() -> None:
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        ids, ix = V.build(tmp)
        names = {v: k for k, v in ix.items()}
        lines = (tmp / "director.fth").read_text().split("\n")
        chunks = [i for i, l in enumerate(lines) if re.fullmatch(r": mg-s\d+", l)]
        end = len(lines) - 3                                      # the last three lines define mg-tick
        table = next(i for i, l in enumerate(lines) if l.startswith("here 599 mg!"))
        bootstrap = measure(tmp, lines, 1)
        pieces = [("helpers and lookups", table, 0), ("tables", chunks[0], 0)]
        pieces += [(f"mg-s{n}", b, a) for n, (a, b) in enumerate(zip(chunks, chunks[1:] + [end]))]
        pieces.append(("mg-tick", len(lines), 0))
        print(f"bootstrap (before the director): {bootstrap} bytes")
        prev = bootstrap
        total = 0
        for label, cut, first in pieces:
            h = measure(tmp, lines, cut)
            who = collections.Counter()
            if label.startswith("mg-s"):
                toks = " ".join(lines[first:cut]).split()
                for i, w in enumerate(toks):
                    if re.fullmatch(r"mg-w[xyzabc]", w) and i and re.fullmatch(r"\d+", toks[i - 1]):
                        who[names.get(int(toks[i - 1]), "#" + toks[i - 1])] += 1
            show = ", ".join(sorted(who, key=who.get, reverse=True)[:4]) + (" ..." if len(who) > 4 else "")
            print(f"{label:22s} {h - prev:6d} bytes   {show}")
            total += h - prev
            prev = h
        print(f"director total {total} bytes; {131072 - prev} of 131072 left")


if __name__ == "__main__":
    main()
