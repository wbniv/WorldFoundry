#!/usr/bin/env python3
"""Run the yak gait study's director in the engine's real zForth VM and compare every write with gait.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py) with this director's tick word.
Cases: two whole gait cycles frame by frame (25 fps), both lap wraps and the shot change, entry at odd instants, the hour
rollover; the stacks stay balanced every frame. Plan docs/plans/2026-12-03-yak-gait-study.md (HOWTO T4).

    python3 tests/verify_yak_gait_study_forth.py
"""
from __future__ import annotations

import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

gait = level_modules.load("yak_gait_study", "gait")
HOST = mm.HOST.replace('eval("mm-tick")', 'eval("yg-tick")')
assert HOST.count("yg-tick") == 1, "the Minute Machine host changed: patch point not found"
CONSTANTS = ["X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C", "WALL_HOUR", "WALL_MINUTE", "WALL_SECOND"]
AXES = {"x": "X_POS", "y": "Y_POS", "z": "Z_POS", "a": "ROTATION_A", "b": "ROTATION_B", "c": "ROTATION_C"}


def cases():
    out = [10 * 3600 + 7 * 60 + 0.013 + 0.04 * i for i in range(round(2 * gait.CYCLE * 25) + 1)]   # two cycles at 25 fps
    for edge in (gait.LAP, 2 * gait.LAP, 125 * 2 * gait.LAP):                                      # lap wraps, the shot change, the hour
        out += [10 * 3600 + edge + d for d in (-0.02, -0.001, 0.001, 0.02)]     # not the instant itself: float32 may round it either way
    out += [9 * 3600 + 59 * 60 + 59.99, 10 * 3600 + 0.0, 23 * 3600 + 59 * 60 + 59.5, 0.0, 13 * 3600 + 31 * 60 + 41.7]
    return out


def run(tmp: Path):
    ix = {name: 100 + i for i, name in enumerate(gait.ACTORS + ["Director"])}
    shim = types.SimpleNamespace(definitions=gait.script, default_indices=lambda: ix)
    ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
    host = mm.Host(tmp, ids)
    bad, worst, count = [], {"pos": 0.0, "rot": 0.0}, 0
    try:
        for sod in cases():
            count += 1
            r, dsp, rsp, writes = host.frame(sod)
            tag = f"{sod:.3f}"
            if r or dsp or rsp:
                bad.append(f"{tag}: VM result {r}, data stack {dsp}, return stack {rsp}")
                continue
            h, m = int(sod // 3600) % 24, int(sod // 60) % 60
            want, _ = gait.frame(h, m, sod % 60.0)
            for (name, axis), value in want.items():
                key = (ix[name], ids[AXES[axis]] if isinstance(axis, str) else axis)
                if key not in writes:
                    bad.append(f"{tag} {name}.{axis}: not written")
                    continue
                have = writes[key]
                if axis in ("a", "b", "c"):
                    d, kind, lim = abs((have - value + .5) % 1.0 - .5), "rot", 2e-4
                else:
                    d, kind, lim = abs(have - value), "pos", 2e-3     # float32 clock second near 3600: 0.1 mm of walk
                    if name in (gait.YAK, "Camera", "cs_wide", "LookAt", *gait.LEGS) and axis == "x":
                        d = min(d, abs(abs(have - value) - gait.TRACK))   # either side of a lap wrap, a float32 instant apart
                worst[kind] = max(worst[kind], d)
                if d > lim:
                    bad.append(f"{tag} {name}.{axis}: forth {have:.6f} reference {value:.6f}")
    finally:
        host.proc.stdin.close()
        host.proc.wait(timeout=10)
    return count, worst, bad


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = run(Path(tmp))
    for line in bad[:40]:
        print("FAIL", line)
    print(f"{count} frames; worst position {worst['pos'] * 1000:.3f} mm, rotation {worst['rot']:.2e} rev; {len(bad)} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
