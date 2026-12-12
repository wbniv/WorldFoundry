#!/usr/bin/env python3
"""Capture Cloudgate Gompa's real Level Settings form on its About sheet (plan 2026-12-12-gompa-about-sheet.md).

Runs the engine under a display (Xvfb in the container), holds OK to open the form, moves to the About sheet and
saves the screenshot:

  scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1920x1080x24" python3 tests/capture_gompa_about_sheet.py \
      --binary /build/wf-game/src/engine/wf_game --level wflevels/monastery_village-standalone.iff --out about-real.png
"""
import argparse
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

from PIL import Image  # noqa: E402

OK, DOWN, RIGHT, LEFT = 1, 1 << 12, 1 << 13, 1 << 14
PANEL = (0x14, 0x2d, 0x25)                  # the form's panel colour


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--binary', required=True, type=Path)
    ap.add_argument('--level', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--port', type=int, default=7797)
    ap.add_argument('--log', type=Path, default=Path('/tmp/gompa-about-capture.log'))
    args = ap.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.log.open('w') as log:
        proc = subprocess.Popen([str(args.binary.resolve()), '-L' + str(args.level.resolve()), '--debug-port', str(args.port),
                                 '--debug-bind', '127.0.0.1', '-width=1920', '-height=1080'],
                                cwd=ROOT / 'wfsource/source/game', stdout=log, stderr=subprocess.STDOUT)
        bridge = None
        try:
            bridge = BridgeClient('127.0.0.1', args.port, timeout=60)

            bridge.watch(idx=3, mailbox=1906)        # the director's level time: the level is running once it reports
            deadline = time.monotonic() + 90
            while (3, 1906) not in bridge.mailbox_values:
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError('the level never reported; see ' + str(args.log))
                time.sleep(.05)

            def shot():
                args.out.unlink(missing_ok=True)
                bridge.send(dict(op='screenshot', filename=str(args.out.resolve())))
                if not bridge.wait_for(lambda m: m.get('op') == 'screenshot_done', timeout=15) or not args.out.exists():
                    raise RuntimeError('no screenshot')
                return Image.open(args.out).convert('RGB')

            # Frames, not seconds: the bridge drains its queue at the start of a frame and a screenshot is taken at
            # the end of one, so a key pressed and then photographed was down for at least one whole frame, and a
            # release photographed was up for one. Wall-clock holds failed under load: at about 1.6 fps on a busy
            # host a 1.2 s hold spans two frames, and the hold-A gesture adds at most 0.2 s a frame.
            def press(bits):
                bridge.inject_input('joystick1_raw', bits, -1)
                shot()
                bridge.inject_input('joystick1_raw', 0, -1)
                return shot()

            def hold_until(bits, check, what, frames=600):
                """Hold the keys and photograph until the screen shows `what`, then let go."""
                bridge.inject_input('joystick1_raw', bits, -1)
                try:
                    for _ in range(frames):
                        if check(shot()):
                            return
                    raise RuntimeError('never saw ' + what + '; see ' + str(args.out))
                finally:
                    bridge.inject_input('joystick1_raw', 0, -1)
                    shot()

            form_open = lambda im: im.getpixel((200, 500)) == PANEL
            has_card = lambda im: len({im.getpixel((x, y)) for x in range(1280, 1600, 40) for y in range(300, 440, 20)}) > 8
            hold_until(OK, form_open, 'the settings form (hold OK)')
            press(LEFT)                     # first row, first option: Left goes to the section rail
            for _ in range(3):              # Down in the rail until the About card's picture shows
                if has_card(press(DOWN)):
                    break
            else:
                raise RuntimeError('never saw the About card; see ' + str(args.out))
            shot()
            print('captured', args.out)
        finally:
            if bridge:
                bridge.close()
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
    return 0


if __name__ == '__main__':
    sys.exit(main())
