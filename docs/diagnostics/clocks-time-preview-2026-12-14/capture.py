#!/usr/bin/env python3
"""Capture fixed-camera, fixed-clock lighting states from the real PC engine."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

ENGINE = Path(os.environ.get("WF_GAME", ROOT / "engine/wf_game"))
OUT = Path(__file__).resolve().parent
PORT = 17799
LEVELS = (
    ("minute_machine", "MinuteMachineSettings"),
    ("triple_axis_tourbillon", "TourbillonSettings"),
)
STATES = {"dawn": 1, "day": 2, "dusk": 3, "night": 4}


def capture(level: str, settings: str, state: str, value: int) -> dict:
    frame = OUT / f"{level}-{state}.png"
    log = OUT / f"{level}-{state}.log"
    env = dict(os.environ, WF_WALL_CLOCK="2026-12-14T12:00:00+07:00@0", WF_REST_PORT="0")
    args = [str(ENGINE), f"-L{ROOT / 'wflevels' / (level + '-standalone.iff')}",
            "--debug-port", str(PORT), "--debug-bind", "127.0.0.1",
            "-width=1280", "-height=720", "-rate20", "--no-fps",
            "--vram-slot-width=2048", "--vram-slot-height=1024",
            f"--property={settings}.Camera drift=1",
            f"--property={settings}.Time of day={value}"]
    with log.open("w") as output:
        proc = subprocess.Popen(args, cwd=ROOT / "wfsource/source/game", env=env,
                                stdout=output, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=PORT, timeout=90)
            client.ping()
            time.sleep(2)
            if proc.poll() is not None:
                raise RuntimeError(f"{level} {state}: engine exited {proc.returncode}")
            client.send({"op": "screenshot", "filename": str(frame)})
            response = client.wait_for(lambda msg: msg.get("op") in ("screenshot_done", "error"), timeout=60)
            if not response or response.get("op") != "screenshot_done" or not frame.is_file():
                raise RuntimeError(f"{level} {state}: screenshot failed: {response}")
            client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=30)
    return {"level": level, "state": state, "value": value,
            "frame": str(frame.relative_to(ROOT)), "bytes": frame.stat().st_size}


def main() -> None:
    manifest = OUT / "run.json"
    previous = json.loads(manifest.read_text()).get("captures", []) if manifest.exists() else []
    records = {(row["level"], row["state"]): row for row in previous}
    selected = set(sys.argv[1:])
    for level, settings in LEVELS:
        if selected and level not in selected:
            continue
        for state, value in STATES.items():
            row = capture(level, settings, state, value)
            records[(level, state)] = row
            print(row)
    manifest.write_text(json.dumps({"engine": str(ENGINE),
                                              "clock": "2026-12-14T12:00:00+07:00@0",
                                              "captures": list(records.values())}, indent=2) + "\n")


if __name__ == "__main__":
    main()
