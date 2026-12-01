"""Two desktop frames of each variant, 0.8 s apart, to check it renders and moves (run under xvfb)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tests'))
from debug_bridge_client import BridgeClient
from PIL import Image, ImageChops

out = ROOT/'build-docker/flag-spike'
out.mkdir(parents=True, exist_ok=True)
for i, variant in enumerate(('static', 'deform', 'deformlo', 'pivot', 'segment')):
    port = 17860 + i
    log = out/f'{variant}.log'
    with log.open('w') as handle:
        proc = subprocess.Popen([str(ROOT/'build-docker/wf-game/src/engine/wf_game'), f'-L{ROOT}/wflevels/flag_spike_{variant}-standalone.iff',
                                 '-rate20', '-width=1280', '-height=720', '--no-fps', '--debug-bind', '127.0.0.1', '--debug-port', str(port)],
                                cwd=ROOT/'wfsource/source/game', env=dict(os.environ, WF_WALL_CLOCK='10:00:00@1', WF_REST_PORT='0'),
                                stdout=handle, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=60)
            shots = []
            for n in range(2):
                path = out/f'{variant}-{n}.png'
                client.wait_for(lambda m: False, timeout=2 if n == 0 else .8)    # let the clock advance
                client.send({'op': 'screenshot', 'filename': str(path)})
                reply = client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=60)
                assert reply and reply['op'] == 'screenshot_done', (variant, reply)
                shots.append(Image.open(path).convert('RGB'))
            changed = sum(1 for px in ImageChops.difference(*shots).getdata() if sum(px) > 30)
            print(f'{variant}: {changed} pixels changed between frames', flush=True)
            client.close()
        finally:
            proc.terminate()
            proc.wait(timeout=30)
