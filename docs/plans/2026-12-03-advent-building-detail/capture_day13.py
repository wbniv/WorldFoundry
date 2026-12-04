#!/usr/bin/env python3
"""Capture one Advent day (13 by default, --day N) in the desktop engine: wide, front (dollied in), close-up, unlit and lit.

docs/plans/2026-12-03-advent-building-detail.md, "Day 13 fitted front". Uses the Run harness of
scripts/check-advent-24-buildings.py (engine signals only, no fixed delays) on December N at 18:00, door N today:

  wide        the default wide shot after two seconds
  front       holding Up dollies the wide shot in (steering) until the director's distance offset reaches -30 m (below the
              top row the press also moves the focus up a row; a Down tap brings it back to N)
  close       Select flies in to door N: the three-quarter close-up with the plaque shut and the windows dark
  close-lit   after the swing the door is open and the building's windows are lit (the "night" look)
  front-lit   Select flies back out; holding Up again gives the dollied front view with the windows lit

    scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 \\
        docs/plans/2026-12-03-advent-building-detail/capture_day13.py --day 13 --out /build/advent-24/day13 --tag after'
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


def dolly(r: chk.Run, what: str):
    """Hold Up until the steering's distance offset (C_DSU) reaches -30 m: the camera has come in to about 28 m."""
    r.c.inject_input('joystick1_raw', L.BTN_UP, duration_frames=400)
    r.until(L.C_DSU, lambda v: v <= -30.0, what, timeout=120)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--tag', required=True, help='before or after: the capture names start with it')
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--day', type=int, default=13)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    n = args.day
    r = chk.Run('app', f'2026-12-{n:02}T18:00:00', args.out, f'day{n}-{args.tag}', args.size)
    try:
        r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
        r.until(L.C_FOCUS, lambda v: v == n, f'focus on today ({n})')
        r.wait_wall(2.0, 'two seconds')
        r.shot('wide')
        dolly(r, 'the dolly in')
        r.shot('front')
        r.c.inject_input('joystick1_raw', 0, duration_frames=1)          # let go of Up
        r.until(L.C_HU, lambda v: v == 0, 'the Up hold to end')
        if n > 8:
            r.press(L.BTN_DOWN)                                           # the Up press moved the focus up a row: a tap brings it back
            r.until(L.C_FOCUS, lambda v: v == n, f'focus back on {n}')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_OPEN, 'the fly-in to end')
        r.shot('close')
        r.until(L.VIS_WINDOWS0 + n - 1, lambda v: v == 1, f'the windows of {n} to light (the door swings open)')
        r.wait_wall(L.T_SWING, 'the swing to finish')
        r.shot('close-lit')
        r.press(L.BTN_A)
        r.until(L.C_PHASE, lambda v: v == L.PH_WIDE, 'the fly-out to end', timeout=60)
        dolly(r, 'the second dolly in')
        r.shot('front-lit')
    finally:
        r.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
