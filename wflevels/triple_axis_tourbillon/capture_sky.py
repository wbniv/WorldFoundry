"""Desktop captures of the tourbillon's sky. Plan docs/plans/2026-12-24-tourbillon-starry-sky.md, verification 4 to 7.

Run in the linux-test container under xvfb-run:
    python3 capture_sky.py NAME=HH:MM:SS.s[,Setting=value...] ...
Each picture goes to build-docker/tourbillon-captures/sky/NAME.png; the clock is frozen at the given local time.
SKY_LEVEL names another standalone .iff to show instead, for a before-and-after comparison, and SKY_ENGINE another wf_game.
"""
import os
from pathlib import Path
import socket
import subprocess
import sys

root = Path('/src')
sys.path.insert(0, str(root / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

out = root / 'build-docker/tourbillon-captures/sky'
out.mkdir(parents=True, exist_ok=True)
for job in sys.argv[1:]:
    name, spec = job.split('=', 1)
    stamp, *settings = spec.split(',')
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        port = s.getsockname()[1]
    env = dict(os.environ, WF_WALL_CLOCK=f'2026-12-24T{stamp}+00:00@0', WF_REST_PORT='0')
    with (out / f'{name}.log').open('w') as log:
        game = subprocess.Popen(
            [os.environ.get('SKY_ENGINE') or str(root / 'build-docker/tourbillon/src/engine/wf_game'),
             f'-L{os.environ.get("SKY_LEVEL") or root / "wflevels/triple_axis_tourbillon-standalone.iff"}', '--debug-port', str(port), '--debug-bind', '127.0.0.1',
             '-width=1280', '-height=720', '--no-fps', '-rate20',   # a fixed clock: the camera eases the same way every run
             '--vram-width=4096', '--vram-height=2048', '--vram-slot-width=2048',
             '--vram-slot-height=1024', '--vram-perm-width=2048', '--vram-perm-height=1024',
             '--property=TourbillonSettings.Show framerate=0',
             *(f'--property=TourbillonSettings.{setting}' for setting in settings)],
            env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=240)
            frames = []             # the engine reports every sixth frame; wait until the level has drawn sixty
            assert client.wait_for(lambda m: m.get('op') == 'perf' and (frames.append(m) or len(frames) >= 10), timeout=240), name
            # The camera eases to its place over real time: a frozen clock's picture is ready when it stops changing.
            seen = b''
            for _ in range(200):
                client.send({'op': 'screenshot', 'filename': str(out / f'{name}.png')})
                assert client.wait_for(lambda m: m.get('op') == 'screenshot_done', timeout=240), name
                if (out / f'{name}.png').read_bytes() == seen:
                    break
                seen = (out / f'{name}.png').read_bytes()
            else:
                raise AssertionError((name, 'the picture never settled'))
            client.close()
            assert game.poll() is None, (name, 'engine exited')
            print('shot', name, flush=True)
        finally:
            if game.poll() is None:
                game.terminate()
            game.wait(timeout=30)
