"""Does every Metal, Highlights and Lighting row change the picture? Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md.

In the linux-test container, with the engine built: python3 settings_pc.py [metal] [lighting], both by default. SKY_LEVEL shows another build of the level, as
in capture_sky.py. Prints one line a value and fails when a picture is the same as the one it is compared with.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image

root = Path('/src')
shots = root / 'build-docker/tourbillon-captures/sky'
STAMP = '10:08:27.0'
SHADERS = ('Plain', 'Phong', 'Cel', 'Watercolor', 'Blinn-Phong', 'GGX', 'Brushed')
GROUPS = ('Rings', 'Wheels', 'Base and arms', 'Dial')
# The still view, which shows every group (close to, the dial is out of sight), as the clock was before it got its lamp.
DAY = {'Time of day': 2, 'Camera drift': 1, 'Lighting': 0, 'Reflections': 0, **{g: 0 for g in GROUPS}}
EVERY = lambda shader, base=DAY: {**base, **{g: shader for g in GROUPS}}
jobs, pairs = {'day': DAY, 'ggx': EVERY(5), 'brushed': EVERY(6), 'cel': EVERY(2), 'wash': EVERY(3)}, []


def compare(name, settings, against):
    jobs[name] = settings
    pairs.append((name, against))


wanted = sys.argv[1:] or ['metal', 'lighting']
if 'metal' in wanted:
    for n, group in enumerate(GROUPS):
        for shader in range(1, 7):
            compare(f'group{n}-{shader}', {**DAY, group: shader}, 'day')
    for key, value, base in (('Highlight strength', 30, 'ggx'), ('Highlight size', 80, 'ggx'), ('Metal colour', 0, 'ggx'),
                             ('Steady small parts', 0, 'ggx'), ('Brushed stretch', 10, 'brushed'), ('Reflections', 100, 'brushed'), ('Grain', 1, 'brushed'),
                             ('Cel bands', 6, 'cel'), ('Watercolor wash', 30, 'wash')):
        compare(key.lower().replace(' ', '-'), {**jobs[base], key: value}, base)

if 'lighting' in wanted:
    # The Lighting sheet, on one lamp, where every row has something to do; the movements at two moments, each against Still.
    LATER = '10:38:41.0'
    LAMP = {**DAY, 'Lighting': 1}
    jobs['lamp'] = LAMP
    for scene in range(1, 6):
        for other in range(scene):
            compare(f'lighting-{scene}', {**DAY, 'Lighting': scene}, f'lighting-{other}' if other else 'day')
    for key, low, high in (('Turn', -90, 90), ('Turn', -180, 180), ('Raise', -90, 90), ('Brightness', 0, 200), ('Warmth', -100, 100), ('Room light', 0, 100)):
        for value in (low, high):
            if value != 100 or key == 'Warmth':
                compare(f'{key.lower().replace(" ", "-")}{value}', {**LAMP, key: value}, 'lamp')
    jobs['lamp-night'] = {**LAMP, 'Time of day': 4}
    pairs.append(('lamp-night', 'lamp'))
    for value in (0, 100):
        compare(f'night-lamps{value}', {**jobs['lamp-night'], 'Night lamps': value}, 'lamp-night')
    jobs['lamp-later'] = {**LAMP, 'at': LATER}
    for movement in range(1, 5):
        compare(f'movement-{movement}', {**LAMP, 'Movement': movement}, 'lamp')
        compare(f'movement-{movement}-later', {**LAMP, 'Movement': movement, 'at': LATER}, 'lamp-later')
    # The first lamp in a place. Spread needs it near; a strip shows only in a highlight.
    near = jobs['near'] = {**LAMP, 'Lamp distance': 0}
    pairs.append(('near', 'lamp'))
    compare('halfway', {**LAMP, 'Lamp distance': 50}, 'near')
    compare('spread10', {**near, 'Spread': 10}, 'near')
    compare('spread60', {**near, 'Spread': 60}, 'spread10')
    compare('ring-shadows', {**LAMP, 'Ring shadows': 1}, 'lamp')
    compare('ring-shadows-near', {**near, 'Ring shadows': 1}, 'near')
    jobs['shiny'], jobs['shiny-near'] = (EVERY(6, base) for base in (LAMP, near))
    compare('strip', {**jobs['shiny'], 'Lamp shape': 1}, 'shiny')
    compare('strip-near', {**jobs['shiny-near'], 'Lamp shape': 1}, 'shiny-near')
    for name in ('left', 'right'):                    # the lamp 45 degrees to one side
        jobs[name] = {**LAMP, 'Turn': {'left': -5, 'right': 85}[name]}

used = {name for pair in pairs for name in pair} | ({'left', 'right'} & set(jobs))
specs = [f'row-{name}={",".join([settings.get("at", STAMP), *(f"{k}={v}" for k, v in settings.items() if k != "at")])}' for name, settings in jobs.items() if name in used]
with ThreadPoolExecutor(6) as pool:
    for run in pool.map(lambda part: subprocess.run(['xvfb-run', '-a', sys.executable, str(Path(__file__).with_name('capture_sky.py')), *part],
                                                    capture_output=True, text=True), [specs[i::6] for i in range(6)]):
        assert run.returncode == 0, f'exit {run.returncode}: {run.stdout[-500:]} {run.stderr[-2000:]}'
load = lambda name: np.asarray(Image.open(shots / f'row-{name}.png').convert('RGB')).astype(int)
same = []
for name, against in pairs:
    changed = np.abs(load(name) - load(against)).max(-1)
    print(f'{name} against {against}: {(changed > 0).sum()} pixels change, by up to {changed.max()}')
    if not changed.any():
        same.append(name)
if 'lighting' in wanted:
    # A lamp turned right lights the right side. Not each half of the picture: a ring's or a pillar's inner face looks the
    # other way. The base has a corner cut off at each side, one facing left and one right, which is what tells.
    corner = {'left': (slice(572, 624), slice(376, 402)), 'right': (slice(572, 624), slice(880, 904))}
    lit = {(lamp, side): load(lamp)[corner[side]].mean() for lamp in corner for side in corner}
    print(', '.join(f'lamp on the {lamp}: {side} corner {value:.1f}' for (lamp, side), value in lit.items()))
    if not (lit['right', 'right'] > 1.05 * lit['left', 'right'] and lit['left', 'left'] > 1.05 * lit['right', 'left']):
        same.append('a lamp turned right does not light the right side')
print('FAIL, no change:' if same else f'PASS: all {len(pairs)} change the picture', *same)
sys.exit(bool(same))
