"""Capture every Clocks level at adjacent local noon and midnight instants.

Run inside wf-linux-test:local under xvfb-run. Record the engine build time
alongside the frames; PC captures do not certify the Android engine binary.
"""
from __future__ import annotations

import json
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

ENGINE = ROOT / "build-docker/wf-game/src/engine/wf_game"
MANIFEST = ROOT / "wflevels/clocks-menu.manifest"
OUT = ROOT / "docs/diagnostics/clocks-checklist-2026-12-13/clock-boundaries-pc"
TIMES = ("11:59:59", "12:00:00", "23:59:59", "00:00:00")
PORT = 17777


def capture(level: str, stamp: str) -> dict:
    stem = f"{level}-{stamp.replace(':', '')}"
    frame = OUT / f"{stem}.png"
    log = OUT / f"{stem}.log"
    env = dict(os.environ, WF_WALL_CLOCK=f"2026-12-13T{stamp}+07:00@0", WF_REST_PORT="0")
    args = [str(ENGINE), f"-L{ROOT / 'wflevels' / (level + '-standalone.iff')}",
            "--debug-port", str(PORT), "--debug-bind", "127.0.0.1",
            "-width=1280", "-height=720", "-rate20", "--no-fps",
            "--vram-slot-width=2048", "--vram-slot-height=1024"]
    with log.open("w") as output:
        proc = subprocess.Popen(args, cwd=ROOT / "wfsource/source/game", env=env,
                                stdout=output, stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=PORT, timeout=90)
            client.ping()
            time.sleep(4)
            if proc.poll() is not None:
                raise RuntimeError(f"engine exited {proc.returncode}")
            client.send({"op": "screenshot", "filename": str(frame)})
            response = client.wait_for(lambda msg: msg.get("op") in ("screenshot_done", "error"), timeout=60)
            if not response or response.get("op") != "screenshot_done" or not frame.is_file():
                raise RuntimeError(f"screenshot failed: {response}")
            client.close()
            return {"level": level, "time": stamp, "frame": str(frame.relative_to(ROOT)),
                    "bytes": frame.stat().st_size, "result": "captured"}
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=30)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "run.json").write_text(json.dumps({
        "engine": str(ENGINE.relative_to(ROOT)),
        "engine_sha256": hashlib.sha256(ENGINE.read_bytes()).hexdigest(),
        "wall_clock_date": "2026-12-13",
        "wall_clock_utc_offset": "+07:00",
        "capture_seconds_after_launch": 4,
        "viewport": [1280, 720],
    }, indent=2) + "\n")
    levels = re.findall(r"(?m)^level\s+([a-z0-9_]+)-standalone\.iff\s*\|", MANIFEST.read_text())
    selected = set(sys.argv[1:])
    if selected:
        unknown = selected.difference(levels)
        if unknown:
            raise SystemExit(f"unknown level(s): {sorted(unknown)}")
        levels = [level for level in levels if level in selected]
    rows = []
    for level in levels:
        for stamp in TIMES:
            try:
                row = capture(level, stamp)
            except Exception as error:
                row = {"level": level, "time": stamp, "result": "failed", "error": str(error)}
            rows.append(row)
            print(f"{level} {stamp}: {row['result']}", flush=True)
            (OUT / "results.json").write_text(json.dumps(rows, indent=2) + "\n")
    return int(any(row["result"] != "captured" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
