"""Does every Metal and Highlights row change the picture? Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md.

In the linux-test container, with the engine built: python3 settings_pc.py. SKY_LEVEL shows another build of the level, as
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
DAY = {'Time of day': 2, 'Camera drift': 1}       # the still view, which shows every group; close to, the dial is out of sight
FLAT = {**DAY, 'Metal': 2}
EVERY = lambda shader, base=FLAT: {**base, **{g: shader for g in GROUPS}}
jobs, pairs = {'day': DAY, 'flat': FLAT, 'ggx': EVERY(5), 'brushed': EVERY(6), 'cel': EVERY(2, DAY), 'wash': EVERY(3, DAY)}, []


def compare(name, settings, against):
    jobs[name] = settings
    pairs.append((name, against))


compare('metal-1', {**DAY, 'Metal': 1}, 'day')
compare('metal-2', FLAT, 'day')
for n, group in enumerate(GROUPS):
    for shader in range(1, 7):
        compare(f'group{n}-{shader}', {**DAY, group: shader}, 'day')
for key, value, base in (('Highlight strength', 30, 'ggx'), ('Highlight size', 80, 'ggx'), ('Metal colour', 0, 'ggx'),
                         ('Steady small parts', 0, 'ggx'), ('Brushed stretch', 10, 'brushed'), ('Grain', 1, 'brushed'),
                         ('Cel bands', 6, 'cel'), ('Watercolor wash', 30, 'wash')):
    compare(key.lower().replace(' ', '-'), {**jobs[base], key: value}, base)

specs = [f'row-{name}={",".join([STAMP, *(f"{k}={v}" for k, v in settings.items())])}' for name, settings in jobs.items()]
with ThreadPoolExecutor(6) as pool:
    for run in pool.map(lambda part: subprocess.run(['xvfb-run', '-a', sys.executable, str(Path(__file__).with_name('capture_sky.py')), *part],
                                                    capture_output=True, text=True), [specs[i::6] for i in range(6)]):
        assert run.returncode == 0, run.stderr[-2000:]
load = lambda name: np.asarray(Image.open(shots / f'row-{name}.png').convert('RGB')).astype(int)
same = []
for name, against in pairs:
    changed = np.abs(load(name) - load(against)).max(-1)
    print(f'{name} against {against}: {(changed > 0).sum()} pixels change, by up to {changed.max()}')
    if not changed.any():
        same.append(name)
print('FAIL, no change:' if same else f'PASS: all {len(pairs)} change the picture', *same)
sys.exit(bool(same))
