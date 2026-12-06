#!/usr/bin/env python3
"""Exercise Gompa's actual settings UI and verify level time pauses and resumes.

Example: python3 tests/verify_gompa_settings_pause.py --binary engine/wf_game \
    --level /tmp/gompa/monastery_village-standalone.iff
Requires a graphical desktop and a level built for the supplied engine.
"""
import argparse
import json
import signal
import subprocess
import time
from pathlib import Path

from debug_bridge_client import BridgeClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--level', required=True, type=Path)
    parser.add_argument('--director-index', type=int, default=3)
    parser.add_argument('--port', type=int, default=7799)
    parser.add_argument('--log', type=Path, default=Path('/tmp/gompa-settings-pause.log'))
    parser.add_argument('--screenshot', type=Path, default=Path('/tmp/gompa-settings-open.png'))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    key = (args.director_index, 1906)
    with args.log.open('w') as log:
        proc = subprocess.Popen([
            str(args.binary.resolve()), '-L' + str(args.level.resolve()),
            '--debug-port', str(args.port), '--debug-bind', '127.0.0.1',
            '--menu-input=wait:1000,back,wait:5,back,wait:5,back,wait:1000,quit',
            '-width=640', '-height=360',
        ], cwd=root / 'wfsource/source/game', stdout=log, stderr=subprocess.STDOUT)
        client = None
        try:
            client = BridgeClient('127.0.0.1', args.port, timeout=30)
            client.watch(idx=key[0], mailbox=key[1])
            deadline = time.monotonic() + 20
            while key not in client.mailbox_values and time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError('game exited before the director was observed')
                time.sleep(.1)
            before = client.mailbox_values.get(key)
            if before is None:
                raise RuntimeError('no level time from director')
            client.inject_input('joystick1_raw', 1, -1)
            time.sleep(3)
            client.inject_input('joystick1_raw', 0, -1)
            time.sleep(1)
            paused = client.mailbox_values.get(key)
            time.sleep(3)
            still_paused = client.mailbox_values.get(key)
            client.send({'op': 'screenshot', 'filename': str(args.screenshot.resolve())})
            if proc.poll() is not None or paused is None or still_paused is None:
                raise RuntimeError('game exited before the pause could be verified')
            if abs(still_paused - paused) > .001:
                raise RuntimeError('level time advanced while settings were open')
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                resumed = client.mailbox_values.get(key)
                if resumed is not None and resumed > still_paused + .2:
                    print(json.dumps({'before': before, 'paused': paused,
                                      'still_paused': still_paused, 'resumed': resumed}))
                    return
                if proc.poll() is not None:
                    raise RuntimeError('game exited before level time resumed')
                time.sleep(.1)
            raise RuntimeError('level time did not resume after closing settings')
        finally:
            if client:
                client.close()
            if proc.poll() is None:
                proc.send_signal(signal.SIGTERM)
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__ == '__main__':
    main()
