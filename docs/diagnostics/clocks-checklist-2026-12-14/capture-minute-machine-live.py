"""Capture one uninterrupted real-engine Minute Machine after midnight.

Run in the Linux test container under Xvfb with WF_GAME set to the built engine.
The clock begins at 23:59:50 and runs at real time. Each frame records the
watched wall-clock second before and after screenshot capture. Frozen-time
frames in the sibling directory cover the exact boundary and preceding time.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

OUT = ROOT / "docs/diagnostics/clocks-checklist-2026-12-14/minute-machine-live"
ENGINE = Path(os.environ["WF_GAME"])
PLAYER = json.loads((ROOT / "wflevels/minute_machine/actor-map.json").read_text())["indices"]["Player"]
PORT = 17944
WALL_SECOND = 1924


def level_time(client: BridgeClient) -> float | None:
    with client._lock:
        value = client.mailbox_values.get((PLAYER, WALL_SECOND))
    if value is None:
        return None
    return value


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, WF_WALL_CLOCK="2026-12-14T23:59:50+07:00@1", WF_REST_PORT="0")
    args = [str(ENGINE), f"-L{ROOT / 'wflevels/minute_machine-standalone.iff'}",
            "-width=1280", "-height=720", "-rate20", "--no-fps",
            "--debug-port", str(PORT), "--debug-bind", "127.0.0.1"]
    rows = []
    with (OUT / "engine.log").open("w") as log:
        proc = subprocess.Popen(args, cwd=ROOT / "wfsource/source/game", env=env,
                                stdout=log, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=PORT, timeout=30)
            client.watch(idx=PLAYER, mailbox=WALL_SECOND)
            targets = [0.1, 0.4, 0.9, 1.6, 2.0]
            deadline = time.monotonic() + 60
            for target in targets:
                while time.monotonic() < deadline:
                    now = level_time(client)
                    if now is not None and target <= now < 10:
                        break
                    if proc.poll() is not None:
                        raise RuntimeError(f"engine exited {proc.returncode}")
                    time.sleep(0.01)
                else:
                    raise TimeoutError(f"level time did not reach {target}")
                frame = OUT / f"{target:.1f}.png"
                before = level_time(client)
                client.send({"op": "screenshot", "filename": str(frame)})
                response = client.wait_for(lambda m: m.get("op") in ("screenshot_done", "error"), timeout=15)
                if not response or response.get("op") != "screenshot_done" or not frame.exists():
                    raise RuntimeError(f"capture failed: {response}")
                after = level_time(client)
                row = {"target_second_after_midnight": target, "before_second": before, "after_second": after,
                       "frame": frame.name}
                rows.append(row)
                print(row, flush=True)
            client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=10)
    (OUT / "capture.json").write_text(json.dumps({"engine": str(ENGINE),
        "wall_clock": env["WF_WALL_CLOCK"], "frames": rows}, indent=2) + "\n")


if __name__ == "__main__":
    main()
