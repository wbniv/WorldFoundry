"""Capture real desktop frames of Yule Lads' Cove at arbitrary device-local times, and check the engine's poses.

Each stamp starts the engine with the wall clock frozen there (WF_WALL_CLOCK=HH:MM:SS[.mmm]@0), sets the settings
holder's fields with --property (IcelandVillageSettings.<field>=value, Numerals included), waits until the camera
reaches the pose timeline.py gives for that clock, checks every lad, the puffin and the hatch against timeline.py,
and only then takes the screenshot. Run it in the linux-test container under Xvfb (see README.md).

    python3 wflevels/iceland_cuckoo_village/capture.py --engine /build/wf-game/src/engine/wf_game OUT 10:08:00 ...
"""
import argparse
import datetime
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'tests'), str(HERE)]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402
import numerals as N  # noqa: E402
import timeline as tl  # noqa: E402

AXES = {'x': 3009, 'y': 3010, 'z': 3011}
TIME = 1906

parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
parser.add_argument('out', type=Path)
parser.add_argument('times', nargs='+', metavar='HH:MM:SS[.mmm]')
parser.add_argument('--still', action='store_true', help='Camera motion: Still')
parser.add_argument('--houses', type=int, default=L.DEFAULT_HOUSES, help='Houses, 0 to 24')
parser.add_argument('--lights-off', action='store_true', help='Window lights: Off')
parser.add_argument('--seasonal-off', action='store_true', help='Seasonal events: Off')
parser.add_argument('--sky-detail', choices=('full', 'reduced'), default=None,
                    help='Override sky mesh detail (default: authored setting)')
parser.add_argument('--time-of-day', choices=('local', 'dawn', 'day', 'dusk', 'night'), default='local',
                    help='preview sky and lighting; the clock stays at the supplied time')
parser.add_argument('--date', type=datetime.date.fromisoformat, default=datetime.date.today(),
                    help='device-local calendar date YYYY-MM-DD (default: today)')
parser.add_argument('--numerals', choices=N.STYLES, default=N.STYLES[N.DEFAULT], help='Numerals: the dial labels')
parser.add_argument('--size', default='1280x720', help='window WIDTHxHEIGHT (cast1 runs 1920x1080)')
parser.add_argument('--tag', default='', help='suffix for the file names')
parser.add_argument('--engine', type=Path, default=ROOT / 'engine/wf_game')
parser.add_argument('--port', type=int, default=17991)
parser.add_argument('--tolerance', type=float, default=0.02, help='metres between engine and reference poses')
args = parser.parse_args()
args.out = args.out.resolve()
args.out.mkdir(parents=True, exist_ok=True)
indices = json.loads((HERE / 'actor-map.json').read_text())['indices']
properties = [f'--property={L.SETTINGS_TYPE}.Camera motion={1 if args.still else 0}',
              f'--property={L.SETTINGS_TYPE}.Window lights={0 if args.lights_off else 1}',
              f'--property={L.SETTINGS_TYPE}.Houses={args.houses}',
              f'--property={L.SETTINGS_TYPE}.Seasonal events={0 if args.seasonal_off else 1}',
              f'--property={L.SETTINGS_TYPE}.Time of day={("local", "dawn", "day", "dusk", "night").index(args.time_of_day)}',
              f'--property={L.SETTINGS_TYPE}.Numerals={N.STYLES.index(args.numerals)}']
if args.sky_detail is not None:
    properties.append(f'--property={L.SETTINGS_TYPE}.Sky detail={int(args.sky_detail == "reduced")}')
width, height = (int(v) for v in args.size.split('x'))
DIAL_RINGS = [c for style in N.STYLES for c in L.DIAL_CELLS[style]]
# what the frame must show before it is taken: the camera, every lad and prop, the puffin and the hatch
CHECKED = (['Camera'] + [f'Lad{k + 1}' for k in range(L.N)] + [f'Prop{k + 1}' for k in range(L.N)] + ['Puffin'])

for i, stamp in enumerate(args.times):
    hh, mm, ss = stamp.split(':')
    hour, minute, second = int(hh), int(mm), float(ss)
    want, cells = tl.frame(hour, minute, second, still=int(args.still), lights=0 if args.lights_off else 1,
                           houses=args.houses, numerals=N.STYLES.index(args.numerals),
                           wall_day=(args.date - datetime.date(2000, 1, 1)).days,
                           sky_detail=1 if args.sky_detail is None else int(args.sky_detail == 'reduced'),
                           time_of_day=('local', 'dawn', 'day', 'dusk', 'night').index(args.time_of_day),
                           seasonal_events=0 if args.seasonal_off else 1)
    path = args.out / (stamp.replace(':', '-') + ('-still' if args.still else '') + args.tag + '.png')
    port = args.port + i
    env = dict(os.environ, WF_WALL_CLOCK=f'{args.date.isoformat()}T{stamp}@0', WF_REST_PORT='0')
    cmd = [str(args.engine.resolve()), '-L' + str(ROOT / 'wflevels/iceland_cuckoo_village-standalone.iff'),
           '-rate20', f'-width={width}', f'-height={height}', '--no-fps',
           '--vram-width=4096', '--vram-height=2048',
           '--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024',
           '--debug-bind', '127.0.0.1', '--debug-port', str(port)] + properties
    with path.with_suffix('.log').open('w') as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=45)
            try:
                watches = [(indices[name], AXES[a]) for name in CHECKED for a in 'xyz']
                watches += [(indices['Director'], L.HOUSE_CELL0 + j) for j in range(L.MAX_HOUSES)]
                watches += [(indices['Director'], L.LIT_CELL0 + j) for j in range(L.MAX_HOUSES)]
                watches += [(indices['Director'], c) for c in DIAL_RINGS]
                watches += [(indices['Director'], c) for c in L.SKY_CELLS + L.LOW_SKY_CELLS]
                watches.append((indices['Director'], L.YULE_SHOE_CELL))
                for idx, mbx in watches + [(indices['Player'], TIME)]:
                    client.watch(idx, mbx)

                def error(values):
                    """Largest distance between the engine's pose and the reference, inf until every value arrives."""
                    if not all(key in values for key in watches):
                        return math.inf
                    worst = 0.0
                    for name in CHECKED:
                        for a in 'xyz':
                            ref = want.get((name, a), None)
                            if ref is not None:
                                worst = max(worst, abs(values[indices[name], AXES[a]] - ref))
                    for j in range(L.MAX_HOUSES):
                        worst = max(worst, abs(values[indices['Director'], L.HOUSE_CELL0 + j] - cells[L.HOUSE_CELL0 + j]))
                        worst = max(worst, abs(values[indices['Director'], L.LIT_CELL0 + j] - cells[L.LIT_CELL0 + j]))
                    for c in DIAL_RINGS:                    # the Numerals style's ring for this half of the day, alone
                        worst = max(worst, abs(values[indices['Director'], c] - cells[c]))
                    for c in L.SKY_CELLS + L.LOW_SKY_CELLS:
                        worst = max(worst, abs(values[indices['Director'], c] - cells[c]))
                    worst = max(worst, abs(values[indices['Director'], L.YULE_SHOE_CELL] - cells[L.YULE_SHOE_CELL]))
                    return worst

                def settled(_):
                    values = client.mailbox_values
                    return values.get((indices['Player'], TIME), 0) > .5 and error(values) < args.tolerance

                if not client.wait_for(settled, timeout=40):
                    raise RuntimeError(f'{stamp}: the engine never matched timeline.py (worst {error(client.mailbox_values):.3f} m); '
                                       f'see {path.with_suffix(".log")}')
                if proc.poll() is not None:
                    raise RuntimeError(f'Engine exited; see {log.name}')
                worst = error(client.mailbox_values)
                client.send({'op': 'screenshot', 'filename': str(path)})
                if not client.wait_for(lambda m: m.get('op') == 'screenshot_done', timeout=20):
                    raise RuntimeError(f'Capture timed out; see {log.name}')
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
    extrema = Image.open(path).convert('RGB').getextrema()
    if max(high - low for low, high in extrema) < 30:
        raise RuntimeError(f'Frame at {stamp} has no visible scene: {extrema}')
    print(f'{path}  engine vs timeline.py: {worst * 1000:.1f} mm worst over camera, 13 lads, 13 props, puffin, houses, '
          f'dial rings ({args.numerals}), seasonal shoe',
          flush=True)
