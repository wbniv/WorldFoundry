#!/usr/bin/env python3
"""The Depth haze checkbox in the desktop engine: the village's wide shot with the haze ticked (the normal level) and unticked (the
review build advent_24_buildings_nohaze), at 12 December 18:00. The director writes the fog distances each frame to the FOG_NEAR and
FOG_FAR system mailboxes; the two PNGs differ only in the fog.

    WF_CONTAINER_ENV="WF_GAME=/build/wf-game-dev/src/engine/wf_game" scripts/in-linux-container.sh bash -c \
      'xvfb-run -a -s "-screen 0 1280x720x24" python3 docs/diagnostics/advent-haze-2026-12-04/capture_haze.py --out /build/advent-24/haze'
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
SLOT = ['--vram-slot-width=2048', '--vram-slot-height=2048', '--vram-perm-width=1024', '--vram-perm-height=1024', '--vram-width=4096', '--vram-height=2048']


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--size', default='1280x720')
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for level, tag in (('app', 'haze-on'), ('advent_24_buildings_nohaze', 'haze-off')):
        r = chk.Run(level, '2026-12-12T18:00:00', args.out, f'day12-{tag}', args.size, extra=SLOT if level != 'app' else ())
        try:
            r.until(L.C_STARTED, lambda v: v == 1, 'the director to start')
            r.until(L.C_FOCUS, lambda v: v == 12, 'focus on today (12)')
            r.wait_wall(2.0, 'two seconds')
            r.shot('wide')
            near, far = r.value(L.C_FOGN), r.value(L.C_FOGF)       # the fog distances the engine reports after the director wrote them
            print(f'  {tag}: the engine reports fog near {near:g} m, far {far:g} m')
            (args.out / f'{tag}-fog.txt').write_text(f'{near:g} {far:g}\n')
        finally:
            r.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
