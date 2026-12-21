"""Observe a full sun sweep in one running desktop build, with the camera locked."""

import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
HERE = ROOT / "wflevels/midnight_painters"
sys.path[:0] = [str(ROOT / "tests"), str(HERE)]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402

port = 18938
indices = json.loads((HERE / "actor-map.json").read_text())["indices"]
sun = indices["Sun"], 3014
camera = indices["Camera"], 3009
cmd = [
    "bash",
    str(HERE / "run.sh"),
    "-rate20",
    "--property=MidnightPaintersSettings.Surface relief=70",
    "--property=MidnightPaintersSettings.Sun bearing=90",
    "--property=MidnightPaintersSettings.Sweep light=1",
    "--debug-bind",
    "127.0.0.1",
    "--debug-port",
    str(port),
]
env = dict(os.environ, WF_REST_PORT="0", WF_WALL_CLOCK="10:08:00@1")
with open("/tmp/midnight-impasto-sweep.log", "w") as log:
    proc = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
    try:
        client = BridgeClient(port=port, timeout=60)
        try:
            client.set_mailbox(L.VIEW_MAILBOX, 2 + list(L.REVIEW).index("Detail"))
            client.watch(*sun)
            client.watch(*camera)
            angles = []
            deadline = time.monotonic() + 32
            while time.monotonic() < deadline:
                time.sleep(0.1)
                if proc.poll() is not None:
                    raise RuntimeError("engine stopped during sweep")
                values = client.mailbox_values
                if sun in values and values.get(camera) == L.REVIEW["Detail"][0]:
                    angles.append(round(values[sun] * 360, 2))
            print(
                f"{len(set(angles))} distinct bearings, {min(angles)}° to {max(angles)}°"
            )
            assert len(set(angles)) > 20
            assert 24 <= min(angles) < 27 and 153 < max(angles) <= 156
        finally:
            client.close()
    finally:
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=15)
