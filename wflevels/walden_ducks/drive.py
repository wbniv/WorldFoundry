#!/usr/bin/env python3
"""Run the cooked Walden Ducks level in the desktop engine at a chosen clock, read it back and take pictures.

    python3 wflevels/walden_ducks/drive.py captures [NAME ...]    writes review/*.png (all of SHOTS, or those named)
    python3 wflevels/walden_ducks/drive.py rate [WINDOWS]         the engine's own frame rate with 12 ducklings, Paddle on and off

Run it in the linux-test container under xvfb-run with WF_GAME naming an engine built there; `task test-walden-ducks-engine`
does. tests/test_walden_ducks_engine.py uses Engine from here. Nothing waits for a fixed time: the level counts its ticks
(stage.TICKS), the bridge reports values and captures, and the engine prints its own frame windows.
"""
from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEVEL = ROOT / "build/walden-ducks-level"
sys.path[:0] = [str(HERE), str(ROOT / "tests")]
import stage  # noqa: E402
import timeline as tl  # noqa: E402
from debug_bridge_client import BridgeClient  # noqa: E402

DEADLINE = 120                   # s before a missing signal is a failure; never the way anything succeeds
X_POS, Y_POS, Z_POS, ROTATION_C = 3009, 3010, 3011, 3014
SETTLED = 6                      # ticks: everything is a function of the clock, so the picture is right once the swap chain has turned

SUMMER = "2026-07-01"
# name -> (wall clock, settings as numbers)
SHOTS = {
    "local-0600": (f"{SUMMER}T06:00:00", {"Fast day": 0}),
    "local-1230": (f"{SUMMER}T12:30:00", {"Fast day": 0}),
    "local-1600": (f"{SUMMER}T16:00:00", {"Fast day": 0}),
    "local-160005": (f"{SUMMER}T16:00:05", {"Fast day": 0}),
    "wide-day": (f"{SUMMER}T10:00:50", {"Camera motion": 1}),
    "wide-dusk": (f"{SUMMER}T10:01:36", {"Camera motion": 1}),
    "wide-night": (f"{SUMMER}T10:02:11", {"Camera motion": 1}),
    "wide-dawn": (f"{SUMMER}T10:02:24", {"Camera motion": 1}),
    "brood-crossing": (f"{SUMMER}T10:00:30", {"Camera motion": 2}),
    "brood-twelve": (f"{SUMMER}T10:00:40", {"Camera motion": 2, "Ducklings": 12}),
    "brood-dabbling": (f"{SUMMER}T10:01:35", {"Camera motion": 2}),
    "hen-tipping-up": (f"{SUMMER}T10:01:58", {"Camera motion": 2}),
    "whistle-dash": (f"{SUMMER}T10:00:07", {"Camera motion": 2}),
    "wood-ducks": (f"{SUMMER}T10:00:50", {"Camera motion": 3}),
    "merganser-spring": (f"{SUMMER}T10:00:57", {"Camera motion": 4, "Season": 2}),
    "merganser-diving": (f"{SUMMER}T10:02:22", {"Camera motion": 4, "Season": 2}),
    "wide-spring": (f"{SUMMER}T10:00:50", {"Camera motion": 1, "Season": 2}),
    "autumn-raft": (f"{SUMMER}T10:00:50", {"Camera motion": 2, "Season": 3}),
    "wide-autumn": (f"{SUMMER}T10:00:50", {"Camera motion": 1, "Season": 3}),
    "winter": (f"{SUMMER}T10:00:50", {"Season": 4}),
}


class Engine:
    """One run of the level. when: YYYY-MM-DDTHH:MM:SS; rate 0 freezes the wall clock there."""

    def __init__(self, when, settings=None, log=None, size=(1280, 720), rate=0, extra=()):
        self.map = json.loads((LEVEL / "walden_ducks/actor-map.json").read_text())
        self.ix, self.boss = self.map["indices"], self.map["indices"]["Director"]
        self.log, self.size = Path(log or LEVEL / "drive.log"), size
        self.shots = Path(tempfile.mkdtemp(prefix="walden-ducks-"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        env = dict(os.environ, LD_LIBRARY_PATH=str(ROOT / "engine/libs"), WF_REST_PORT="0", ASAN_OPTIONS="detect_leaks=0",
                   WF_WALL_CLOCK=f"{when}+00:00@{rate}")
        self.out = self.log.open("w")
        self.process = subprocess.Popen(
            [os.environ["WF_GAME"], f"-L{LEVEL / 'walden_ducks-standalone.iff'}", "--property=WaldenDucksSettings.Show framerate=0", f"-width={size[0]}", f"-height={size[1]}",
             "--debug-bind", "127.0.0.1", "--debug-port", str(port),
             *(f"--property=WaldenDucksSettings.{k}={v}" for k, v in (settings or {}).items()), *extra],
            env=env, cwd=self.shots, stdout=self.out, stderr=subprocess.STDOUT)
        self.bridge = None
        try:
            self.bridge = BridgeClient(port=port, timeout=DEADLINE)
            self.bridge.watch(self.boss, stage.TICKS)
            self.until(lambda: self.value(stage.TICKS) >= SETTLED, "the director's ticks")
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        if self.bridge:
            self.bridge.close()
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.out.close()

    def value(self, cell, actor=None):
        return self.bridge.mailbox_values.get((self.boss if actor is None else actor, cell), float("nan"))

    def until(self, ready, what):
        end = time.monotonic() + DEADLINE
        while not ready():
            if self.process.poll() is not None or time.monotonic() > end:
                raise RuntimeError(f"no {what}; engine exit {self.process.poll()}; log {self.log}:\n{self.log.read_text(errors='replace')[-1500:]}")
            time.sleep(0.01)     # between looks at values the reader thread brings in

    def read(self, cells):
        """{(actor, cell): value}. In small batches: the bridge sends each new watch's value in one write."""
        got, cells = {}, list(cells)
        for i in range(0, len(cells), 40):
            batch = cells[i:i + 40]
            for actor, cell in batch:
                self.bridge.mailbox_values.pop((actor, cell), None) if (actor, cell) != (self.boss, stage.TICKS) else None
                self.bridge.watch(actor, cell)
            self.until(lambda: all((a, c) in self.bridge.mailbox_values for a, c in batch), "values")
            got |= {k: self.bridge.mailbox_values[k] for k in batch}
            for actor, cell in batch:
                if cell != stage.TICKS:
                    self.bridge.unwatch(actor, cell)
        return got

    def cells(self, numbers):
        return {c: v for (_, c), v in self.read((self.boss, c) for c in numbers).items()}

    def ducks(self):
        """timeline.ACTORS -> (x, y, z, heading, drawn) as the engine has them, level units."""
        want = {a: self.ix[self.map["ducks"][a]] for a in tl.ACTORS}
        places = self.read((i, c) for i in want.values() for c in (X_POS, Y_POS, Z_POS, ROTATION_C))
        shown = self.cells(range(stage.VISIBLE, stage.VISIBLE + len(tl.ACTORS)))
        return {a: (*(places[i, c] for c in (X_POS, Y_POS, Z_POS, ROTATION_C)), shown[stage.VISIBLE + n]) for n, (a, i) in enumerate(want.items())}

    def capture(self, path):
        self.bridge.send({"op": "screenshot", "filename": str(path)})
        reply = self.bridge.wait_for(lambda m: m.get("op") in ("screenshot_done", "error"), timeout=DEADLINE)
        if not reply or reply["op"] != "screenshot_done":
            raise RuntimeError(f"capture: {reply}; engine exit {self.process.poll()}; log {self.log}")


def trouble(log):
    """Lines of an engine log that report trouble."""
    return [line for line in Path(log).read_text(errors="replace").splitlines()
            if re.search(r"assert|AddressSanitizer|Fatal|does not fit|zforth.*error|POSE.*(reject|discard|invalid)|couldn't find|fell out", line, re.I)
            and not line.startswith("DO_ASSERTIONS")]


def captures(names):
    out = HERE / "review"
    out.mkdir(exist_ok=True)
    bad = 0
    for name in names or SHOTS:
        when, settings = SHOTS[name]
        with Engine(when, settings, size=(1280, 720), log=LEVEL / "captures.log") as e:
            e.capture(out / f"{name}.png")
            shown = sum(v[4] for v in e.ducks().values())
        found = trouble(e.log)
        bad += bool(found)
        print(f"{name}.png  {when} {settings}  {shown:.0f} ducks drawn  engine log trouble: {found}", flush=True)
    return int(bad > 0)


def windows(log):
    """(frames, seconds) of each five-second window the engine's own --frame-profile has printed."""
    text = Path(log).read_text(errors="replace")
    spans = [(int(b) - int(a)) / 1e9 for a, b in re.findall(r"frame-window: start-ns=(\d+) end-ns=(\d+)", text)]
    frames = [int(n) for n in re.findall(r"frame-count: \S+ frames=(\d+)", text)]
    names = len(set(re.findall(r"frame-count: (\S+) ", text))) or 1
    return list(zip(frames[::names], spans))


def rate(count):
    """Frames a second over `count` windows with 12 ducklings: Paddle on, off and on again. A record, not a test."""
    build = "Debug with ASan (wf-game-dev)" if "wf-game-dev" in os.environ["WF_GAME"] else "Release"
    for paddle in (1, 0, 1):
        # From 10:00:25 in the brood's shot: the crossing, all 16 posed but the merganser, everyone swimming.
        with Engine(f"{SUMMER}T10:00:25", {"Ducklings": 12, "Camera motion": 2, "Paddle": paddle}, log=LEVEL / "rate.log", size=(1280, 720), rate=1,
                    extra=("--frame-profile",)) as e:
            e.until(lambda: len(windows(e.log)) > count, "frame windows")
        got = windows(e.log)[1:count + 1]                # the first holds the loading
        print(f"{build}, 1280x720, llvmpipe, 12 ducklings, Paddle {'on ' if paddle else 'off'}: "
              f"{sum(f for f, _ in got) / sum(s for _, s in got):.1f} frames a second over {sum(s for _, s in got):.1f} s "
              f"({', '.join(f'{f / s:.1f}' for f, s in got)})", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if sys.argv[1] == "captures":
        sys.exit(captures(sys.argv[2:]))
    if sys.argv[1] == "rate":
        sys.exit(rate(int(sys.argv[2]) if len(sys.argv) > 2 else 3))
    sys.exit(f"unknown mode {sys.argv[1]}")
