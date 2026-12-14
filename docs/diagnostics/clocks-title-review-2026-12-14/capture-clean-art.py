"""Capture the two live Clocks title images without the engine FPS overlay.

Run under xvfb-run in the Linux test container with the current dev engine.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

ENGINE = ROOT / "build-docker/wf-game-dev/src/engine/wf_game"
OUT = Path(__file__).resolve().parent
CASES = (
    ("minute_machine", "MinuteMachineSettings", "2026-12-13T21:50:00+07:00@0", 17821, 1920, 1080),
    ("tide_harbour", "TideHarbourSettings", "2026-11-21T21:30:00+07:00@0", 17822, 1280, 720),
)


def capture(level: str, settings: str, when: str, port: int, width: int, height: int) -> None:
    frame = OUT / f"{level}.png"
    env = dict(os.environ, WF_WALL_CLOCK=when, WF_REST_PORT="0")
    args = [str(ENGINE), f"-L{ROOT / 'wflevels' / (level + '-standalone.iff')}",
            "--debug-port", str(port), "--debug-bind", "127.0.0.1",
            f"-width={width}", f"-height={height}", "-rate20", "--no-fps",
            f"--property={settings}.Show framerate=0",
            "--vram-slot-width=2048", "--vram-slot-height=1024"]
    with (OUT / f"{level}.log").open("w") as log:
        proc = subprocess.Popen(args, cwd=ROOT / "wfsource/source/game", env=env,
                                stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=port, timeout=90)
            client.ping()
            time.sleep(4)
            if proc.poll() is not None:
                raise RuntimeError(f"{level}: engine exited {proc.returncode}")
            client.send({"op": "screenshot", "filename": str(frame)})
            reply = client.wait_for(lambda msg: msg.get("op") in ("screenshot_done", "error"), timeout=60)
            if not reply or reply.get("op") != "screenshot_done" or not frame.is_file():
                raise RuntimeError(f"{level}: screenshot failed: {reply}")
            client.close()
            print(frame)
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=30)


if __name__ == "__main__":
    for case in CASES:
        capture(*case)
