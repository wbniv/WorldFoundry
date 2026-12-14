#!/usr/bin/env python3
"""Change Tourbillon Time of day in one running PC engine process."""
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

OUT = Path(__file__).resolve().parent
ENGINE = Path(os.environ.get("WF_GAME", ROOT / "engine/wf_game"))
PORT = 17800


def screenshot(client, name):
    path = OUT / f"tourbillon-live-{name}.png"
    client.send({"op": "screenshot", "filename": str(path)})
    result = client.wait_for(lambda m: m.get("op") in ("screenshot_done", "error"), timeout=60)
    if not result or result.get("op") != "screenshot_done":
        raise RuntimeError(f"{name}: {result}")
    print(path)


def main():
    env = dict(os.environ, WF_WALL_CLOCK="2026-12-14T12:00:00+07:00@0", WF_REST_PORT="0")
    args = [str(ENGINE), f"-L{ROOT / 'wflevels/triple_axis_tourbillon-standalone.iff'}",
            "--debug-port", str(PORT), "--debug-bind", "127.0.0.1",
            "-width=1280", "-height=720", "-rate20", "--no-fps",
            "--vram-slot-width=2048", "--vram-slot-height=1024",
            "--property=TourbillonSettings.Camera drift=1",
            "--property=TourbillonSettings.Time of day=2"]
    with (OUT / "tourbillon-live.log").open("w") as log:
        proc = subprocess.Popen(args, cwd=ROOT / "wfsource/source/game", env=env,
                                stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=PORT, timeout=90)
            client.ping()
            time.sleep(2)
            screenshot(client, "day")
            client.send({"op": "scene:set_prop", "idx": 11,
                         "key": "Time.Time of day", "value": 4})
            result = client.wait_for(lambda m: m.get("op") == "error" and "set_prop" in m.get("msg", ""), timeout=2)
            if result:
                raise RuntimeError(result)
            time.sleep(2)
            screenshot(client, "night")
            client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=30)


if __name__ == "__main__":
    main()
