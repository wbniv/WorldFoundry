#!/usr/bin/env python3
"""Screenshots for the 'Engine' section of docs/investigations/2026-12-18-world-foundry-2026-new-features.md.

Runs the desktop engine in the Linux container under xvfb-run, waits on the engine's own mailboxes (never a fixed
delay) and captures frames through the debug bridge:

  --lod-scan      the Advent Dream level at the tour's clocks: prints, for each, which of the 24 houses have drawn detail
                  (mailboxes VIS_DETAIL0 + i, set by the level's distance LOD), and captures the view; with Detail LOD
                  ticked and unticked, so the same view shows what the LOD removed
  --lod-far       the app level with the camera steered to the far end, Detail LOD ticked and unticked

    scripts/in-linux-container.sh bash -c 'timeout 900 xvfb-run -a -s "-screen 0 1920x1080x24" python3 scripts/capture-engine-feature-shots.py --lod-scan --out /build/engine-shots'
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('advent_check', ROOT / 'scripts/check-advent-24-buildings.py')
adv = importlib.util.module_from_spec(spec)
sys.modules['advent_check'] = adv
spec.loader.exec_module(adv)
L = adv.L


def lod_scan(args):
    for name, clock in args.clocks:
        for lod in (1, 0):
            r = adv.Run('dream', clock + 'Z', args.out, f'lod-{name}-lod{lod}', args.size,
                        [f'--property=AdventSettings.{k}={v}' for k, v in {'Show framerate': 0, 'Detail LOD': lod}.items()])
            try:
                r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
                r.wait_wall(1.0, 'one second')
                drawn = [int(r.value(L.VIS_DETAIL0 + i)) for i in range(24)]
                print(f'{name} Detail LOD={lod}: houses with detail {sum(drawn)}/24: {drawn}', flush=True)
                r.shot('view')
            finally:
                r.close()


def lod_far(args):
    """The app level with its camera steered to the far end (held Down and Right: distance offset up to +12 m, the farthest the remote goes)."""
    for lod in (1, 0):
        r = adv.Run('app', '2026-12-12T18:00:00Z', args.out, f'lod-far-lod{lod}', args.size,
                    [f'--property=AdventSettings.{k}={v}' for k, v in {'Show framerate': 0, 'Detail LOD': lod}.items()])
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            r.c.inject_input('joystick1_raw', L.BTN_DOWN | L.BTN_RIGHT, duration_frames=-1)   # hold Down and Right: the camera backs away and turns to its limit
            r.until(L.C_DSU, lambda v: v >= args.dsu, f'the camera {args.dsu} m back', timeout=120)
            r.until(L.C_AZU, lambda v: abs(v) >= args.az / 360.0, f'the camera turned {args.az} degrees', timeout=180)
            # the wide shot also drifts with the level's clock, so both runs shoot at the same second of it
            r.until(adv.WALL['WALL_SECOND'], lambda _v: r.wall() >= 18 * 3600 + args.at, f'the level clock at 18:00:{args.at:02}', timeout=300)
            drawn = [int(r.value(L.VIS_DETAIL0 + i)) for i in range(24)]
            print(f'far, Detail LOD={lod}: houses with detail {sum(drawn)}/24: {drawn}', flush=True)
            r.shot('view')
        finally:
            r.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path, default=Path('/build/engine-shots'))
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--lod-scan', action='store_true')
    ap.add_argument('--lod-far', action='store_true')
    ap.add_argument('--dsu', type=float, default=11.9)
    ap.add_argument('--az', type=float, default=39.0)
    ap.add_argument('--at', type=int, default=40, help='seconds after 18:00:00 on the level clock to take the shot at')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.clocks = [(n, f'2026-12-20T{t}') for n, t in (('orbit-right', '23:00:54'), ('orbit-left', '23:01:30'),
                                                       ('tour-start', '23:15:05'), ('tour-middle', '23:15:12'), ('tour-end', '23:15:18'))]
    if args.lod_scan:
        lod_scan(args)
    if args.lod_far:
        lod_far(args)


if __name__ == '__main__':
    main()
