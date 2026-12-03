#!/usr/bin/env python3
"""How much of zForth's 128 KB dictionary (engine/stubs/zfconf.h ZF_DICT_SIZE) the Cloudgate Gompa director uses once
loaded: builds the verifier's VM host, loads the bootstrap and the director, and prints `here` before and after.

    python3 tests/forth_dict_usage.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import verify_monastery_village_forth as V  # noqa: E402


def usage() -> tuple[int, int]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        V.build(tmp)
        director = (tmp / "director.fth").read_text()
        # the probe redefines the tick to report `here` as a write (actor 0, mailbox 0), so the host's own protocol carries it
        probe = "\n: mg-tick here 0 0 write-actor-mailbox ;\n"
        (tmp / "probe0.fth").write_text(": mg! write-mailbox ;" + probe)
        (tmp / "probe1.fth").write_text(director + probe)
        out = []
        for name in ("probe0.fth", "probe1.fth"):
            p = subprocess.run([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / name)], input="T\n",
                               capture_output=True, text=True, timeout=60)
            line = next(x for x in p.stdout.splitlines() if x.startswith("W 0 0 "))
            out.append(int(float(line.split()[3])))
        return out[0], out[1]


if __name__ == "__main__":
    before, after = usage()
    print(f"dictionary: {before} bytes before the director, {after} after; director {after - before} bytes; "
          f"{131072 - after} of 131072 left")
