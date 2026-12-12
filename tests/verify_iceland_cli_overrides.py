#!/usr/bin/env python3
"""Exercise Yule Lads' Cove's desktop --property path against the real engine.

Run under Xvfb after building the level and a desktop engine, for example:
  python3 tests/verify_iceland_cli_overrides.py --engine /build/wf-game/src/engine/wf_game
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument('--engine', type=Path, required=True)
parser.add_argument('--port', type=int, default=18080)
args = parser.parse_args()
ids = json.loads((ROOT / 'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices']
director, player = ids['Director'], ids['Player']

for i, (label, override, count) in enumerate((('default', None, 13), ('valid', '6', 6), ('invalid', '999', 13))):
    cmd = [str(args.engine.resolve()), '-L' + str(ROOT / 'wflevels/iceland_cuckoo_village-standalone.iff'),
           '-rate20', '-width=640', '-height=360', '--vram-width=4096', '--vram-height=2048',
           '--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=1024',
           '--vram-perm-height=1024', '--debug-bind', '127.0.0.1', '--debug-port', str(args.port + i)]
    if override is not None:
        cmd.append(f'--property=IcelandVillageSettings.Houses={override}')
    with tempfile.TemporaryFile(mode='w+') as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / 'wfsource/source/game', stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=args.port + i, timeout=45)
            try:
                cells = [(director, 200 + j) for j in range(24)]
                for actor, mailbox in cells + [(player, 1906)]:
                    client.watch(actor, mailbox)
                def ready(_):
                    values = client.mailbox_values
                    return values.get((player, 1906), 0) > .5 and all(k in values for k in cells)
                if not client.wait_for(ready, timeout=45):
                    raise RuntimeError(f'{label}: level did not produce all watched values')
                actual = [round(client.mailbox_values[k]) for k in cells]
                if actual != [1] * count + [0] * (24 - count):
                    raise AssertionError(f'{label}: expected {count} houses, got {actual}')
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
        log.seek(0)
        output = log.read()
        rejected = 'PROPERTIES launch-override rejected: IcelandVillageSettings.Houses=999' in output
        if rejected != (label == 'invalid'):
            raise AssertionError(f'{label}: unexpected override rejection status {rejected}')
        print(f'{label}: {count} houses; invalid value rejected={rejected}', flush=True)
