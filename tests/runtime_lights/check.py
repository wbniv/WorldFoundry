"""Does every runtime light change the picture of a level that is not the tourbillon? Started by run.sh, in the linux-test container."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import socket
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

BUILD = ROOT / 'build-docker'
OUT = BUILD / 'runtime-lights'
ENGINE = os.environ.get('RUNTIME_LIGHTS_ENGINE') or str(BUILD / 'wf-game/src/engine/wf_game')
PLAIN = {'Shield': 0, 'Beads': 0}
# name: which level, which rows, and what it is compared with
SHOTS = {
    'near': ('near', {}, None), 'plain': ('near', PLAIN, 'near'),
    'shield-plain': ('near', {'Shield': 0}, 'near'), 'beads-plain': ('near', {'Beads': 0}, 'near'),
    **{f'shield-{n}': ('near', {'Shield': n}, 'shield-plain') for n in range(1, 6)},
    **{f'beads-{n}': ('near', {'Beads': n}, 'beads-plain') for n in (1, 2, 3, 4, 6)},
    'relief': ('near', {'Relief': 100}, 'near'), 'reflections': ('near', {'Reflections': 100}, 'near'),
    'strength': ('near', {'Highlight strength': 20}, 'near'), 'size': ('near', {'Highlight size': 80}, 'near'),
    'stretch': ('near', {'Brushed stretch': 5}, 'near'), 'grain': ('near', {'Grain': 1}, 'near'), 'colour': ('near', {'Metal colour': 0}, 'near'),
    'sun': ('sun', {}, 'near'), 'spot': ('spot', {}, 'near'), 'strip': ('strip', {}, 'near'), 'shadow': ('shadow', {}, 'near'),
    'everything': ('shadow', {'Relief': 100, 'Reflections': 100}, 'shadow'),
}


def shoot(item):
    name, (level, rows, _) = item
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
    picture = OUT / f'{name}.png'
    picture.unlink(missing_ok=True)
    with (OUT / f'{name}.engine.log').open('w') as log:
        game = subprocess.Popen(
            ['xvfb-run', '-a', '-s', '-screen 0 1280x720x24 -noreset', ENGINE, f'-L{OUT / level / "runtime_lights-standalone.iff"}', '-width=960', '-height=540', '--no-fps', '-rate20',
             '--debug-port', str(port), '--debug-bind', '127.0.0.1', '--vram-width=2048', '--vram-height=2048', '--vram-slot-width=1024',
             '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024', '--property=TourbillonSettings.Show framerate=0',
             *(f'--property=TourbillonSettings.{key}={value}' for key, value in rows.items())],
            env=dict(os.environ, WF_WALL_CLOCK='2026-12-24T10:08:27+00:00@0', WF_REST_PORT='0'), stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=120)
            frames = []
            assert client.wait_for(lambda m: m.get('op') == 'perf' and (frames.append(m) or len(frames) >= 5), timeout=120), name
            client.send({'op': 'screenshot', 'filename': str(picture)})
            assert client.wait_for(lambda m: m.get('op') == 'screenshot_done', timeout=60), name
            client.close()
            assert game.poll() is None, (name, 'engine exited')
        finally:
            if game.poll() is None:
                game.terminate()
            game.wait(timeout=30)
    return name, np.asarray(Image.open(picture).convert('RGB')).astype(int)


with ThreadPoolExecutor(6) as pool:
    pictures = dict(pool.map(shoot, SHOTS.items()))
wrong = []
for name, (_, rows, against) in SHOTS.items():
    if against is None:
        continue
    changed = np.abs(pictures[name] - pictures[against]).max(-1)
    left, right = (changed[:, :480] > 0).sum(), (changed[:, 480:] > 0).sum()
    # A group's row changes that group only: the shield is in the left half, the beads in the right.
    # Two pixels by one level may round the other way where a second program joins in.
    groups, stray = set(rows) & set(PLAIN), lambda half: (half > 1).any() or (half > 0).sum() > 2
    bad = not stray(changed) or ('Shield' not in groups and groups and stray(changed[:, :480])) or ('Beads' not in groups and groups and stray(changed[:, 480:]))
    if name == 'shield-1':                    # Phong lights a flat face as Plain does under a lamp: per pixel, one normal
        bad = changed.any()
    print(f'{"FAIL" if bad else "ok  "} {name} against {against}: shield side {left}, beads side {right} pixels, by up to {changed.max()}')
    wrong += [name] * bool(bad)
print('FAIL:' if wrong else f'PASS: all {len(SHOTS) - 1}', *wrong)
sys.exit(bool(wrong))
