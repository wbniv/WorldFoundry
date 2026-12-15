#!/usr/bin/env python3
"""Change a clock level's Time of day in one running engine and capture every choice.

    WF_CONTAINER_IMAGE=linux-test scripts/in-linux-container.sh \\
        xvfb-run -a -s "-screen 0 1280x720x24" \\
        python3 scripts/capture-clock-looks.py LEVEL [--at STAMP ...] [--out DIR] [--local-only] [--sheet FILE]

The clock is frozen at each --at (default 10:08:30 and 22:08:30), the camera is held still, and the
setting is changed the way a viewer changes it: hold OK until the form opens, go to Time of day, press
Right, and press Back to apply. One process goes Local, Dawn, Day, Dusk, Night and back to Local, so a
run proves three things at once:

  live      each choice shows without a restart
  distinct  every choice differs from Local and from the other choices (mean channel difference)
  restored  the last Local frame is the first one again

Writes <out>/<level>-<HHMM>-<look>.png, and with --sheet one labelled contact sheet of them all.
The Local frame is taken once the picture has stopped moving: some cameras ease into place, and a busy
machine is slower to get there.
--local-only takes the Local frame alone, which also works on a level that has no such setting yet:
run it before and after a rebuild and compare with --compare BEFORE_DIR.

Environment: WF_GAME, the engine (default /build/wf_game).
Exit status 1 when a check fails. Plan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md
"""
import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

LOOKS = ("local", "dawn", "day", "dusk", "night")
OK, UP, DOWN, RIGHT, LEFT = 1, 1 << 11, 1 << 12, 1 << 13, 1 << 14       # wfsource/source/hal/sjoystic.h
TIME_MBX = 1906                      # the level clock: it stops while the settings form is open
SPARE_CELL = 1899                    # a global user cell no clock's director uses: the frame counter below
DISTINCT = 1.0                       # mean channel difference (0 to 255) that counts as another look
SAME = 0.35                          # and the most two frames of one look may differ (water and lanterns move), unless
MOVED = 0.01                         # no more than this share of the pixels changed (the Lava lamp's wax drifts)


def settings_type(level):
    lev = (ROOT / "wflevels" / level / f"{level}.lev").read_text(errors="replace")
    names = set(re.findall(r'"(\w+)settings\.oad"', lev, re.I)) | set(re.findall(r'"Class Name" \} \{ \'DATA\' "(\w+)settings"', lev))
    registry = re.findall(r"^\s*OBJECTENTRY\((\w+Settings),", (ROOT / "wfsource/source/oas/objects.mac").read_text(), re.M)
    found = [t for t in registry if t[:-len("Settings")].lower() in names and t not in ("LevelRenderSettings", "LevelSettings")]
    assert len(found) == 1, (level, names, found)
    return found[0]


def time_section(level):
    """Which section of the form Time of day is in, from the phone form: the same type, so the same order."""
    asset = ROOT / "android/screensaver/src/clocks/assets" / f"{level.replace('_', '-')}-settings.json"
    (owner,) = [o for o in json.loads(asset.read_text())["objects"] if o["type"] == settings_type(level)]
    groups = list(dict.fromkeys(s.get("group") for s in owner["settings"]))
    (group,) = [s["group"] for s in owner["settings"] if s["key"] == "Time of day"]
    assert next(s["key"] for s in owner["settings"] if s.get("group") == group) == "Time of day", "not the first field of its section"
    return groups.index(group)


class Keyboard:
    """Backspace for the engine's window: plain Xlib events, no XTest in the image."""

    class KeyEvent(ctypes.Structure):
        _fields_ = [("type", ctypes.c_int), ("serial", ctypes.c_ulong), ("send_event", ctypes.c_int), ("display", ctypes.c_void_p),
                    ("window", ctypes.c_ulong), ("root", ctypes.c_ulong), ("subwindow", ctypes.c_ulong), ("time", ctypes.c_ulong),
                    ("x", ctypes.c_int), ("y", ctypes.c_int), ("x_root", ctypes.c_int), ("y_root", ctypes.c_int),
                    ("state", ctypes.c_uint), ("keycode", ctypes.c_uint), ("same_screen", ctypes.c_int), ("pad", ctypes.c_long * 24)]

    def __init__(self):
        x = self.x = ctypes.CDLL("libX11.so.6")
        x.XOpenDisplay.restype = ctypes.c_void_p
        x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        x.XDefaultRootWindow.restype = ctypes.c_ulong
        x.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        x.XQueryTree.argtypes = [ctypes.c_void_p, ctypes.c_ulong] + [ctypes.c_void_p] * 4
        x.XSendEvent.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_long, ctypes.c_void_p]
        x.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.display = x.XOpenDisplay(None)
        assert self.display, "no X display; run under xvfb-run"
        self.root = x.XDefaultRootWindow(self.display)

    def windows(self):
        root, parent, kids, count = ctypes.c_ulong(), ctypes.c_ulong(), ctypes.POINTER(ctypes.c_ulong)(), ctypes.c_uint()
        self.x.XQueryTree(self.display, self.root, ctypes.byref(root), ctypes.byref(parent), ctypes.byref(kids), ctypes.byref(count))
        return [kids[i] for i in range(count.value)]

    def backspace(self):
        code = self.x.XKeysymToKeycode(self.display, 0xff08)
        for window in self.windows():
            for kind, mask in ((2, 1), (3, 2)):                          # KeyPress, KeyRelease
                event = self.KeyEvent(type=kind, display=self.display, window=window, root=self.root, keycode=code, same_screen=1)
                self.x.XSendEvent(self.display, window, 1, mask, ctypes.byref(event))
        self.x.XSync(self.display, 0)


class Engine:
    def __init__(self, level, stamp, iff, port, log, extra=(), size=(1280, 720)):
        kind = settings_type(level)
        self.level = level
        source = "".join((ROOT / "wfsource/source/oas" / f"{kind.lower()}.oas").read_text())
        camera = "Camera drift" if "clocksettings.inc" in source else "Camera motion"
        env = dict(os.environ, WF_WALL_CLOCK=f"{stamp}@0", WF_REST_PORT="0")
        self.log = open(log, "w")
        self.proc = subprocess.Popen(
            [os.environ.get("WF_GAME", "/build/wf_game"), f"-L{iff}", "--debug-port", str(port), "--debug-bind", "127.0.0.1",
             f"-width={size[0]}", f"-height={size[1]}", "-rate20", "--no-fps", "--vram-slot-width=2048", "--vram-slot-height=1024",
             f"--property={kind}.{camera}=1", *extra],
            cwd=ROOT / "wfsource/source/game", env=env, stdout=self.log, stderr=subprocess.STDOUT,
            preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CORE, (0, 0)))
        self.client = BridgeClient(port=port, timeout=120)
        self.count = 0
        self.section = None
        self.player = json.loads((ROOT / "wflevels" / level / "actor-map.json").read_text())["indices"]["Player"]
        self.client.watch(idx=self.player, mailbox=SPARE_CELL)
        self.client.watch(idx=self.player, mailbox=TIME_MBX)
        self.frames(1)

    def shot(self, path):
        with self.client._lock:
            self.client._inbox.clear()
        self.client.send({"op": "screenshot", "filename": str(path)})
        answer = self.client.wait_for(lambda m: m.get("op") in ("screenshot_done", "error"), timeout=120)
        if self.proc.poll() is not None or not answer or answer.get("op") != "screenshot_done":
            raise RuntimeError(f"screenshot failed: {answer}; engine {self.proc.poll()}; see {self.log.name}")

    def frames(self, n):
        """Let at least n frames pass: the engine applies a bridge write and reports watched cells once a frame, so
        seeing the number just written to a spare global cell is the sign that a frame has gone by."""
        for _ in range(n):
            self.count += 1
            self.client.set_mailbox(SPARE_CELL, self.count)
            limit = time.monotonic() + 120
            while self.client.mailbox_values.get((self.player, SPARE_CELL)) != self.count:
                assert time.monotonic() < limit and self.proc.poll() is None, f"no frame; engine {self.proc.poll()}; see {self.log.name}"
                time.sleep(0.002)

    def seconds(self):
        return self.client.mailbox_values.get((self.player, TIME_MBX), 0.0)

    def run_for(self, level_seconds):
        until, limit = self.seconds() + level_seconds, time.monotonic() + 240
        while self.seconds() < until:
            assert time.monotonic() < limit, f"the level clock stopped at {self.seconds()}"
            self.frames(1)

    def settled(self, path, level_seconds, step=2, most=30):
        """Write the first frame that looks like the one `step` level seconds before it. Some cameras ease into place,
        and a busy machine, which draws few frames a second, takes longer over it: wait for the picture, not for a time."""
        self.run_for(level_seconds)
        earlier, waited = path.with_suffix(".moving.png"), level_seconds
        self.shot(path)
        while True:
            path.replace(earlier)
            self.run_for(step)
            waited += step
            self.shot(path)
            if difference(earlier, path) <= SAME and changed(earlier, path) <= MOVED:
                earlier.unlink()
                return waited
            assert waited < most, f"the picture still moves after {waited} level seconds: {path}"

    def press(self, button):
        # Down for one frame. The form repeats a direction held for 400 ms, and on a loaded machine two frames are longer.
        self.client.inject_input("joystick1_raw", button, duration_frames=1)
        self.frames(3)

    def form_is_open(self):
        before = self.seconds()
        self.frames(3)
        return self.seconds() == before

    def choose(self, presses, form_shot=None):
        """Open the form, press `presses` on Time of day, and apply with Back."""
        if self.section is None:
            self.section = time_section(self.level)
        self.client.inject_input("joystick1_raw", OK, duration_frames=-1)
        limit = time.monotonic() + 120
        while not self.form_is_open():
            assert time.monotonic() < limit, "the settings form did not open"
        self.client.inject_input("joystick1_raw", 0, duration_frames=-1)
        self.frames(2)
        for button in [UP] + [DOWN] * self.section + [RIGHT] + list(presses):
            self.press(button)
        if form_shot:
            self.shot(form_shot)
        self.keyboard.backspace()
        while self.form_is_open():
            assert time.monotonic() < limit, "Back did not close the settings form"
        self.run_for(0.5)

    def close(self):
        try:
            self.client.close()
        finally:
            if self.proc.poll() is None:
                self.proc.terminate()
            self.proc.wait(timeout=30)
            self.log.close()


def pixels(path):
    """The frame without the engine's frame-rate counter in the bottom right corner."""
    frame = np.asarray(Image.open(path).convert("RGB"), dtype=np.int16).copy()
    h, w = frame.shape[:2]
    frame[int(h * .93):int(h * .99), int(w * .92):int(w * .99)] = 0
    return frame


def difference(a, b):
    return float(np.abs(pixels(a) - pixels(b)).mean())


def changed(a, b):
    """The share of pixels that differ by more than 8: finds a small part that changed, which the mean hides."""
    return float((np.abs(pixels(a) - pixels(b)).max(axis=2) > 8).mean())


def sheet(rows, target, width=384, across=3):
    """rows: [(clock time, [(look, path)])]. Every look at the first time, then Local at the others: a choice looks the
    same at any hour."""
    frames = [(f"{rows[0][0]} {name}", path) for name, path in rows[0][1]] + [(f"{label} {r[0][0]}", r[0][1]) for label, r in rows[1:]]
    height = width * 9 // 16
    out = Image.new("RGB", (width * across, (height + 16) * -(-len(frames) // across)), (16, 16, 16))
    draw = ImageDraw.Draw(out)
    for i, (label, path) in enumerate(frames):
        x, y = i % across * width, i // across * (height + 16)
        out.paste(Image.open(path).convert("RGB").resize((width, height), Image.LANCZOS), (x, y + 16))
        draw.text((x + 4, y + 2), label, fill=(230, 230, 230))
    out.quantize(128, dither=Image.Dither.NONE).save(target, optimize=True)      # a small PNG: these are committed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("level")
    ap.add_argument("--at", action="append", help="YYYY-MM-DDTHH:MM:SS+HH:MM; repeatable")
    ap.add_argument("--out", type=Path, default=Path("/build/clock-looks"))
    ap.add_argument("--iff", type=Path, help="the built level (default wflevels/LEVEL-standalone.iff)")
    ap.add_argument("--local-only", action="store_true", help="the Local frame alone; needs no Time of day field")
    ap.add_argument("--compare", type=Path, metavar="DIR", help="report the Local frames' difference from DIR's")
    ap.add_argument("--sheet", type=Path, help="write a contact sheet here")
    ap.add_argument("--form", type=Path, help="also capture the open settings form here")
    ap.add_argument("--settle", type=float, default=4.0, help="level seconds before the camera may count as settled")
    ap.add_argument("--looks", default=",".join(LOOKS[1:]), help="the choices to capture after Local, in the form's order")
    ap.add_argument("--size", default="1280x720", help="picture size; give xvfb-run a screen as large")
    ap.add_argument("--property", action="append", default=[], help="further launch overrides, Type.Field=value")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    size = tuple(int(v) for v in args.size.split("x"))
    chosen = sorted(LOOKS.index(v) for v in args.looks.split(","))
    iff = args.iff or ROOT / "wflevels" / f"{args.level}-standalone.iff"
    rows, bad = [], []
    for k, stamp in enumerate(args.at or ["2026-12-15T10:08:30+07:00", "2026-12-15T22:08:30+07:00"]):
        hhmm = stamp[11:16].replace(":", "")
        base = args.out / f"{args.level}-{hhmm}"
        engine = Engine(args.level, stamp, iff, 17830 + k, f"{base}.log", [f"--property={p}" for p in args.property], size)
        try:
            shots = [("local", Path(f"{base}-local.png"))]
            still = engine.settled(shots[0][1], args.settle)
            print(f"{args.level} {hhmm} camera settled after {still:.0f} level seconds")
            if not args.local_only:
                engine.keyboard = Keyboard()
                at = 0
                for i, choice in enumerate(chosen):
                    look = LOOKS[choice]
                    engine.choose([RIGHT] * (choice - at), args.form if i == 0 and k == 0 else None)
                    at = choice
                    shots.append((look, Path(f"{base}-{look}.png")))
                    engine.shot(shots[-1][1])
                engine.choose([LEFT] * at)
                restored = Path(f"{base}-restored.png")
                engine.shot(restored)
                back = difference(shots[0][1], restored)
                print(f"{args.level} {hhmm} Local restored: {back:.3f} from the first Local frame, {changed(shots[0][1], restored):.2%} of pixels")
                if back > SAME and changed(shots[0][1], restored) > MOVED:
                    bad.append(f"{hhmm}: Local did not come back ({back:.2f})")
                for i, (name, path) in enumerate(shots):
                    row = [difference(path, other) for _, other in shots]
                    print(f"{args.level} {hhmm} {name:6s} differs by " + " ".join(f"{n}={d:.2f}" for (n, _), d in zip(shots, row)))
                    for (other, _), d in zip(shots[i + 1:], row[i + 1:]):
                        if i and d < DISTINCT:
                            bad.append(f"{hhmm}: {name} and {other} look alike ({d:.2f})")
            if args.compare:
                before = args.compare / shots[0][1].name
                d = difference(shots[0][1], before)
                print(f"{args.level} {hhmm} Local: {d:.3f} from {args.compare}, "
                      f"{changed(shots[0][1], before):.2%} of pixels changed")
                if d > SAME:
                    bad.append(f"{hhmm}: Local changed ({d:.2f})")
            rows.append((stamp[11:16], shots))
        finally:
            engine.close()
    if args.sheet:
        sheet(rows, args.sheet)
    print(f"{args.level}: " + ("PASS" if not bad else "FAIL " + "; ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
