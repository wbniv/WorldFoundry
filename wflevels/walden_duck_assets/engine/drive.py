#!/usr/bin/env python3
"""Run the cooked duck level in the desktop engine, set it up over the debug bridge and capture it.

  python3 wflevels/walden_duck_assets/engine/drive.py [--out DIR]

writes the review captures. Run it in the linux-test container under xvfb-run, with WF_GAME naming
the dev engine built there; `task walden-ducks-engine` does both. tests/test_walden_ducks.py uses
Engine from here for its measurements. Nothing here waits for a fixed time: the level acknowledges
each request (director.py), and the engine reports each capture.
"""

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEVEL = ROOT / "build/walden-ducks"
sys.path[:0] = [str(HERE), str(ROOT / "tests")]
import director as d  # noqa: E402
from debug_bridge_client import BridgeClient  # noqa: E402
from model import Camera, Duck  # noqa: E402

DEADLINE = 90  # seconds before a missing signal is a failure; never the way anything succeeds


class Engine:
    def __init__(self, width, height, log, level=LEVEL):
        self.width, self.height, self.log = width, height, Path(log)
        self.map = json.loads((level / "walden_ducks/actor-map.json").read_text())
        self.joints, self.boss = self.map["joints"], self.map["indices"]["Director"]
        self.state, self.request = {}, 0
        self.shots = Path(tempfile.mkdtemp(prefix="walden-ducks-"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        env = dict(os.environ, LD_LIBRARY_PATH=str(ROOT / "engine/libs"), WF_REST_PORT="0", ASAN_OPTIONS="detect_leaks=0")
        self.out = self.log.open("w")
        self.process = subprocess.Popen(
            [os.environ.get("WF_GAME", str(ROOT / "engine/wf_game")), f"-L{level / 'walden_ducks-standalone.iff'}", "--no-fps",
             f"-width={width}", f"-height={height}", "--debug-bind", "127.0.0.1", "--debug-port", str(port)],
            env=env, cwd=self.shots, stdout=self.out, stderr=subprocess.STDOUT,
        )
        try:
            self.bridge = BridgeClient(port=port, timeout=DEADLINE)
            for cell in (d.ACK, *(d.STATUS + i for i in range(len(d.DUCKS)))):
                self.bridge.watch(self.boss, cell)
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        if getattr(self, "bridge", None):
            self.bridge.close()
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.out.close()

    def expect(self, ready, what):
        reply = self.bridge.wait_for(ready, timeout=DEADLINE)
        if reply is None or reply.get("op") == "error":
            raise RuntimeError(f"{what}: {reply}; engine exit {self.process.poll()}; log {self.log}")
        return reply

    def set(self, cells):
        """Write the mailboxes that changed and wait until the level has drawn them."""
        for cell, value in cells.items():
            if self.state.get(cell) != value:
                self.bridge.set_mailbox(cell, value, idx=self.boss)
                self.state[cell] = value
        self.request += 1
        want = self.request
        self.bridge.set_mailbox(d.REQUEST, want, idx=self.boss)
        self.expect(lambda m: m.get("op") == "error" or (m.get("op") == "mailbox" and m.get("mailbox") == d.ACK and m["value"] == want),
                    f"request {want}")

    def status(self, i):
        """What the engine's deform-block last returned for a duck: 0 is accepted."""
        return self.bridge.mailbox_values.get((self.boss, d.STATUS + i))

    def capture(self):
        path = self.shots / f"{self.request}.png"
        self.bridge.send({"op": "screenshot", "filename": str(path)})
        self.expect(lambda m: m.get("op") in ("screenshot_done", "error"), "capture")
        image = np.asarray(Image.open(path).convert("RGB")).astype(float)
        path.unlink()
        assert image.shape == (self.height, self.width, 3), image.shape
        return image

    def pose(self, i, turns):
        """Every cell of a duck's block, with everything not named at zero."""
        return {d.pose_cell(i, j, a): turns.get((j, a), 0) for j in range(d.JOINTS[i]) for a in range(3)}


def view(eye, aim):
    return {d.EYE + k: eye[k] for k in range(3)} | {d.AIM + k: aim[k] for k in range(3)}


def ducks_at(places):
    """places: for each duck (x, y, z, heading), or None to hide it."""
    cells = {}
    for i, place in enumerate(places):
        cells[d.duck_cell(i, d.VISIBLE)] = int(place is not None)
        if place is not None:
            cells |= {d.duck_cell(i, f): v for f, v in zip((d.X, d.Y, d.Z, d.HEADING), place)}
    return cells


def assertions(log):
    """Lines of an engine log that report trouble."""
    return [line for line in Path(log).read_text(errors="replace").splitlines()
            if re.search(r"assert|AddressSanitizer|Fatal|does not fit|POSE.*(reject|discard|invalid)|couldn't find", line, re.I)
            and not line.startswith("DO_ASSERTIONS")]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, default=HERE.parent / "review/engine")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with Engine(1920, 1080, LEVEL / "review.log") as e:
        everyone = range(len(d.DUCKS))
        row = [(x, 0, 0, 0) for x in e.map["places"]]
        middle = sum(e.map["places"][:4]) / 4  # of the adults
        lit = {d.AMBIENT: 0.6, d.SUN: 0.55, d.WATER: 1, d.SCREEN: 0}
        shots = {
            # Low: 0.3 m above the water. The engine draws nothing nearer than 1 m, so water closer
            # than that is missing from the frame and the camera has to stand back from it.
            "row-side-low": (row, (middle, -2.1, 0.3), (middle, 0, 0.1)),
            # The Walden plan's level eye at 0.60 m, and its first bank height of 1.35 m.
            "row-quarter-low": (row, (middle + 1.5, -1.9, 0.6), (middle + 0.1, 0, 0.05)),
            "row-quarter-bank": (row, (middle + 0.9, -1.7, 1.35), (middle + 0.05, 0, 0.04)),
        }
        for i, name in enumerate(d.DUCKS):
            alone = [(0, 0, 0, 0) if j == i else None for j in everyone]
            shots[f"{name.lower()}-quarter-low"] = (alone, (0.75, -0.9, 0.6), (0.01, 0, 0.06))
        meshes = [Duck(LEVEL / f"walden_ducks/{name.lower()}.iff") for name in d.DUCKS]
        for name, (places, eye, aim) in shots.items():
            cells = lit | view(eye, aim) | ducks_at(places)
            for i in everyone:
                cells |= e.pose(i, {})
            e.set(cells)
            image = e.capture()
            # Keep the ducks and a margin. The pixels are the engine's, neither scaled nor retouched.
            camera = Camera(eye, aim, e.width, e.height)
            points = np.concatenate([camera.project(m.rest + p[:3]) for m, p in zip(meshes, places) if p])
            x0, y0 = np.maximum(points[:, :2].min(0) - 60, 0).astype(int)
            x1, y1 = np.minimum(points[:, :2].max(0) + 60, (e.width, e.height)).astype(int)
            Image.fromarray(image[y0:y1, x0:x1].astype(np.uint8)).save(args.out / f"{name}.png")
            print(f"{name}.png  {x1 - x0} x {y1 - y0} px, nearest point {points[:, 2].min():.2f} m from the camera")
        statuses = [e.status(i) for i in everyone]
        print("deform-block status:", statuses)
    trouble = assertions(e.log)
    print("engine log trouble:", trouble)
    return int(bool(trouble) or any(s != 0 for s in statuses))


if __name__ == "__main__":
    sys.exit(main())
