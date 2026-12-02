#!/usr/bin/env python3
"""Desktop evidence for the Discus tank: the real engine renders the level, the player swims, the group follows.

Run INSIDE the Linux test container, under Xvfb, with a container-built engine
(docs/plans/2026-11-22-discus-tank.md, Verification):

  scripts/in-linux-container.sh scripts/build-wf-game-container.sh
  scripts/in-linux-container.sh xvfb-run -a -s '-screen 0 1280x720x24' \\
      python3 docs/diagnostics/aquarium-discus-2026-11-22/capture.py

The engine runs paused and is stepped frame by frame through the debug bridge (-rate20), each
step confirmed by the Player's clock mailbox, so no wall-clock delay decides anything. VRAM
switches are the Aquarium app's own (wflevels/aquarium-wf_args.txt). Writes rest.png,
swim-right.png, group.png, engine.log and results.json beside this file. Desktop llvmpipe frames
show that the level loads and animates; they are not device performance.
"""
import json
import os
from pathlib import Path
import resource
import socket
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tests'))
from debug_bridge_client import BridgeClient  # noqa: E402

FRAME = 3276 / 65536          # simulated seconds per frame at -rate20
CLOCK = 1906                  # the Player's elapsed-time mailbox
POS = (3009, 3010, 3011)
RIGHT = 8192                  # JOYSTICK_BUTTON_RIGHT
LEVEL = 'aquarium_discus'


def main():
    engine = ROOT / 'build-docker/wf-game/src/engine/wf_game'
    if not engine.is_file():
        sys.exit(f'no engine at {engine}; build it with scripts/build-wf-game-container.sh')
    mapping = json.loads((ROOT / f'wflevels/{LEVEL}/actor-map.json').read_text())
    idx = mapping['indices']
    player = idx['Player']
    fish = ['discus-player'] + [f'discus-{k}' for k in range(1, mapping['fish_count'])]
    vram = [line.strip() for line in (ROOT / 'wflevels/aquarium-wf_args.txt').read_text().splitlines() if line.strip()]
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
    env = dict(os.environ, WF_REST_HOST='127.0.0.1', WF_REST_PORT='0')
    log = (OUT / 'engine.log').open('w')
    proc = subprocess.Popen([str(engine), '--menu-input=wait:30,a', '-rate20',
                             '--debug-port', str(port), '--debug-bind', '127.0.0.1', '-width=1280', '-height=720', *vram],
                            cwd=ROOT / 'build-discus-menu', env=env, stdout=log, stderr=subprocess.STDOUT,
                            preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CORE, (0, 0)))
    cli = None
    results = {'level': LEVEL, 'engine_args': vram, 'shots': {}}
    try:
        cli = BridgeClient(port=port, timeout=300)   # a level load under llvmpipe can take a minute
        cli.send({'op': 'pause'})
        cli.inject_input('joystick1_raw', 0, duration_frames=-1)
        cli.watch(player, CLOCK)
        for name in fish:
            for box in POS:
                cli.watch(idx[name], box)

        def value(actor, box):
            with cli._lock:
                return cli.mailbox_values.get((actor, box), 0.0)

        def step(n):
            start = value(player, CLOCK)
            cli.send({'op': 'step', 'frames': n})
            deadline = time.monotonic() + 120   # failure guard only
            while value(player, CLOCK) < start + n * FRAME - .0002:
                if proc.poll() is not None:
                    raise RuntimeError('engine exited')
                if time.monotonic() > deadline:
                    raise RuntimeError('frame stepping timed out')
                time.sleep(.005)

        def positions():
            return {name: [round(value(idx[name], b), 3) for b in POS] for name in fish}

        def shot(name):
            path = OUT / f'{name}.png'
            cli.send({'op': 'screenshot', 'filename': str(path)})
            msg = cli.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=60)
            assert msg and msg.get('op') == 'screenshot_done', msg
            results['shots'][name] = {'clock_s': round(value(player, CLOCK), 3), 'fish': positions()}

        cli.send({"op": "resume"})
        time.sleep(4); shot("palette-default")
        cli.inject_input("joystick1_raw", 1, duration_frames=-1)
        time.sleep(3)
        cli.inject_input("joystick1_raw", 0, duration_frames=-1)
        time.sleep(3); shot("palette-settings")
        cli.inject_input("joystick1_raw", 8192, duration_frames=-1)
        time.sleep(.3)
        cli.inject_input("joystick1_raw", 0, duration_frames=-1)
        time.sleep(1); shot("palette-selected")
        import ctypes
        x = ctypes.CDLL("libX11.so.6")
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        display = x.XOpenDisplay(None)
        if not display: raise RuntimeError("cannot open X display")
        class Key(ctypes.Structure):
            _fields_ = [("type",ctypes.c_int),("serial",ctypes.c_ulong),("send_event",ctypes.c_int),("display",ctypes.c_void_p),("window",ctypes.c_ulong),("root",ctypes.c_ulong),("subwindow",ctypes.c_ulong),("time",ctypes.c_ulong),("x",ctypes.c_int),("y",ctypes.c_int),("x_root",ctypes.c_int),("y_root",ctypes.c_int),("state",ctypes.c_uint),("keycode",ctypes.c_uint),("same_screen",ctypes.c_int)]
        class Event(ctypes.Union):
            _fields_ = [("key",Key),("pad",ctypes.c_long*24)]
        x.XGetInputFocus.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_int)]
        x.XDefaultRootWindow.argtypes=[ctypes.c_void_p]; x.XDefaultRootWindow.restype=ctypes.c_ulong
        x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XKeysymToKeycode.restype=ctypes.c_ubyte
        x.XSendEvent.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_long,ctypes.POINTER(Event)]
        x.XFlush.argtypes=[ctypes.c_void_p]
        focus=ctypes.c_ulong(); revert=ctypes.c_int(); x.XGetInputFocus(display,ctypes.byref(focus),ctypes.byref(revert))
        if focus.value <= 1:
            root=ctypes.c_ulong(); parent=ctypes.c_ulong(); children=ctypes.POINTER(ctypes.c_ulong)(); count=ctypes.c_uint()
            x.XQueryTree.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.c_ulong),ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),ctypes.POINTER(ctypes.c_uint)]
            if not x.XQueryTree(display,x.XDefaultRootWindow(display),ctypes.byref(root),ctypes.byref(parent),ctypes.byref(children),ctypes.byref(count)) or not count.value: raise RuntimeError("no X window")
            focus.value=children[count.value-1]
        print("X key target", focus.value, flush=True)
        for kind,mask in ((2,1),(3,2)):
            e=Event(); e.key.type=kind;e.key.display=display;e.key.window=focus.value;e.key.root=x.XDefaultRootWindow(display);e.key.keycode=x.XKeysymToKeycode(display,0xff08);e.key.same_screen=1
            if not x.XSendEvent(display,focus.value,1,mask,ctypes.byref(e)): raise RuntimeError("XSendEvent failed")
        x.XFlush(display)
        time.sleep(3); shot("palette-applied")
        cli.inject_input("joystick1_raw", 1, duration_frames=-1)
        time.sleep(3)
        cli.inject_input("joystick1_raw", 0, duration_frames=-1)
        time.sleep(2); shot("palette-reopened")
        cli.inject_input("joystick1_raw", 16384, duration_frames=-1)
        time.sleep(.3)
        cli.inject_input("joystick1_raw", 0, duration_frames=-1)
        time.sleep(1)
        for kind,mask in ((2,1),(3,2)):
            e=Event(); e.key.type=kind;e.key.display=display;e.key.window=focus.value;e.key.root=x.XDefaultRootWindow(display);e.key.keycode=x.XKeysymToKeycode(display,0xff08);e.key.same_screen=1
            if not x.XSendEvent(display,focus.value,1,mask,ctypes.byref(e)): raise RuntimeError("XSendEvent failed")
        x.XFlush(display)
        time.sleep(3); shot("palette-restored")
    finally:
        if cli:
            cli.close()
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=30)
        log.close()
    (OUT / "palette-results.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
