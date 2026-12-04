#!/usr/bin/env python3
"""Capture one Advent day dollied in and steered to both ends of the azimuth range (hold Left, hold Right), unlit.

    scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 \\
        docs/plans/2026-12-03-advent-building-detail/capture_steer.py --day 3 --out /build/advent-24/steer3 --tag now'
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('check_advent', ROOT / 'scripts/check-advent-24-buildings.py')
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)
L = chk.L


def hold(r, btn, cell, pred, what):
    r.c.inject_input('joystick1_raw', btn, duration_frames=900)
    r.until(cell, pred, what, timeout=120)
    r.c.inject_input('joystick1_raw', 0, duration_frames=1)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--day', type=int, default=3)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    n = args.day
    r = chk.Run('app', f'2026-12-{n:02}T18:00:00', args.out, f'day{n}-{args.tag}', args.size)
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.until(L.C_FOCUS, lambda v: v == n, f'focus on today ({n})')
        r.wait_wall(2.0, 'two seconds')
        hold(r, L.BTN_UP, L.C_DSU, lambda v: v <= -30.0, 'the dolly in')
        r.until(L.C_HU, lambda v: v == 0, 'the Up hold to end')
        if n > 8:
            r.press(L.BTN_DOWN)
            r.until(L.C_FOCUS, lambda v: v == n, f'focus back on {n}')
        hold(r, L.BTN_LEFT, L.C_AZU, lambda v: abs(v) >= L.STEER_AZ_MAX * 0.95, 'the turn to one end')
        r.until(L.C_HL, lambda v: v == 0, 'the Left hold to end')
        r.shot('end-a')
        sign = 1.0 if r.value(L.C_AZU) > 0 else -1.0
        hold(r, L.BTN_RIGHT, L.C_AZU, lambda v: v * -sign >= L.STEER_AZ_MAX * 0.95, 'the turn to the other end')
        r.until(L.C_HR, lambda v: v == 0, 'the Right hold to end')
        r.shot('end-b')
    finally:
        r.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
