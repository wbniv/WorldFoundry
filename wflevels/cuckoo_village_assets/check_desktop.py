#!/usr/bin/env python3
"""Launch the cooked test level and capture the World Foundry renderer."""
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient

with socket.socket() as sock:
    sock.bind(('127.0.0.1', 0))
    port = sock.getsockname()[1]
env = dict(os.environ, LD_LIBRARY_PATH=str(ROOT / 'engine/libs'), WF_REST_PORT='0', ASAN_OPTIONS='detect_leaks=0')
with (OUT / 'engine.log').open('w') as log:
    p = subprocess.Popen([str(ROOT / 'engine/wf_game'), '-L' + str(ROOT / 'wflevels/cuckoo_village_assets-standalone.iff'), '--windowed', '--vram-width=4096', '--vram-height=2048', '--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=1024', '--vram-perm-height=1024', '--debug-port', str(port), '--debug-bind', '127.0.0.1'], cwd=OUT, env=env, stdout=log, stderr=subprocess.STDOUT)
    client = None
    try:
        client = BridgeClient(port=port, timeout=25)
        time.sleep(4)
        actors = json.loads((OUT / 'actor-map.json').read_text())
        def capture(name):
            path = str(OUT / name)
            client.send({'op': 'screenshot', 'filename': path})
            result = client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=15)
            if not result or result.get('op') != 'screenshot_done':
                raise RuntimeError(f'capture failed: {result}')
            print('World Foundry capture:', path)
        client.set_mailbox(200, 0, idx=actors['Director'])
        time.sleep(.5); capture('engine.png')
        client.set_mailbox(200, 1, idx=actors['Director'])
        time.sleep(.5); capture('engine-windows-on.png')
        client.watch(actors['minute_hand'], 3013)
        client.set_mailbox(3013, .25, idx=actors['minute_hand'])
        client.set_mailbox(3014, 0, idx=actors['minute_hand'])
        if not client.wait_for_mailbox(actors['minute_hand'], 3013, .25, timeout=5):
            raise RuntimeError(f"minute hand rotation did not reach target: {client.mailbox_values.get((actors['minute_hand'], 3013))}")
        client.watch(actors['bird_door'], 3014)
        client.set_mailbox(3014, .2, idx=actors['bird_door'])
        if not client.wait_for_mailbox(actors['bird_door'], 3014, .2, timeout=5):
            raise RuntimeError('bird door rotation did not reach target')
        time.sleep(.5); capture('engine-pivots.png')
        from PIL import Image, ImageChops
        a = Image.open(OUT / 'engine.png').convert('RGB')
        b = Image.open(OUT / 'engine-windows-on.png').convert('RGB')
        diff = ImageChops.difference(a,b).crop((170, 120, 560, 360))
        changed = sum(1 for value in diff.getdata() if max(value) > 20)
        if changed < 100:
            raise RuntimeError(f'window visibility switch changed too few scene pixels: {changed}')
        print('Window switch changed scene pixels:', changed)
        print('PASS: window visibility changes and pivot rotations read back')
    finally:
        if client:
            client.close()
        if p.poll() is None:
            p.terminate()
        p.wait(timeout=5)
