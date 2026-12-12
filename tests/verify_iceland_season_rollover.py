#!/usr/bin/env python3
"""Check both Yule date transitions in a running desktop engine under Xvfb."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--engine', required=True, type=Path)
parser.add_argument('--port', type=int, default=19000)
args = parser.parse_args()
ids = json.loads((ROOT / 'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices']
director, player = ids['Director'], ids['Player']
shoe, running = (director, 328), (player, 1906)

for index, (date, before, after) in enumerate((('2026-12-10', 0, 1), ('2026-12-24', 1, 0))):
    port = args.port + index
    env = dict(os.environ, WF_WALL_CLOCK=f'{date}T23:58:00@4', WF_REST_PORT='0')
    cmd = [str(args.engine.resolve()), '-L' + str(ROOT / 'wflevels/iceland_cuckoo_village-standalone.iff'),
           '-rate20', '-width=640', '-height=360', '--vram-width=4096', '--vram-height=2048',
           '--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=1024',
           '--vram-perm-height=1024', '--debug-bind', '127.0.0.1', '--debug-port', str(port)]
    with tempfile.TemporaryFile(mode='w+') as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=45)
            try:
                client.watch(*shoe)
                client.watch(*running)
                def state_is(value):
                    return lambda _: (client.mailbox_values.get(running, 0) > .5
                                      and client.mailbox_values.get(shoe) == value)
                if not client.wait_for(state_is(before), timeout=15):
                    raise AssertionError(f'{date}: did not observe shoe={before} before midnight')
                if not client.wait_for(state_is(after), timeout=50):
                    raise AssertionError(f'{date}: did not observe shoe={after} after midnight')
                print(f'{date} rollover: shoe {before} -> {after}', flush=True)
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
