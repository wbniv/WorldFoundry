#!/usr/bin/env python3
"""Drive Gompa's About viewer and capture an offscreen Metal frame on macOS."""
import argparse
from pathlib import Path
import subprocess
import time

from debug_bridge_client import BridgeClient

ROOT = Path(__file__).resolve().parents[1]
OK, DOWN, RIGHT, LEFT = 1, 1 << 12, 1 << 13, 1 << 14


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--log', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.unlink(missing_ok=True)
    level = ROOT / 'wflevels/monastery_village-standalone.iff'
    with args.log.open('w') as log:
        proc = subprocess.Popen([str(args.binary.resolve()), '-L' + str(level),
                                 '--debug-port', '7797', '--debug-bind', '127.0.0.1',
                                 '-width=1280', '-height=720', '--no-fps',
                                 '--capture-frame=1200=' + str(out)],
                                cwd=ROOT / 'wfsource/source/game', stdout=log, stderr=subprocess.STDOUT)
        bridge = None
        try:
            bridge = BridgeClient('127.0.0.1', 7797, timeout=60)
            bridge.watch(idx=3, mailbox=1906)
            deadline = time.monotonic() + 90
            while (3, 1906) not in bridge.mailbox_values:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError('level did not start; see ' + str(args.log))
                time.sleep(.05)

            def press(bits, duration=.4):
                bridge.inject_input('joystick1_raw', bits, -1)
                time.sleep(duration)
                bridge.inject_input('joystick1_raw', 0, -1)
                time.sleep(.4)

            press(OK, 3)
            press(LEFT)
            press(DOWN)
            press(DOWN)
            press(RIGHT)
            press(OK)
            deadline = time.monotonic() + 90
            while True:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError('Metal frame was not captured; see ' + str(args.log))
                if out.exists() and 'capture frame 1200 ->' in args.log.read_text(errors='replace'):
                    break
                time.sleep(.2)
            print('Captured viewer candidate:', out, flush=True)
        finally:
            if bridge:
                bridge.close()
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == '__main__':
    main()
