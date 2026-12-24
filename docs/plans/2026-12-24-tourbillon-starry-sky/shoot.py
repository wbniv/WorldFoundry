"""Recapture before.png: today's tourbillon in the desktop engine. Run in the linux-test container with WF_GAME set."""
import os, subprocess, sys, tempfile, time, socket
from pathlib import Path
sys.path.insert(0, "/src/tests")
from debug_bridge_client import BridgeClient
root = Path("/src"); out = Path(__file__).resolve().parent
for second in (0,):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    env = dict(os.environ, LD_LIBRARY_PATH=str(root / "engine/libs"), WF_REST_PORT="0", ASAN_OPTIONS="detect_leaks=0",
               WF_WALL_CLOCK=f"2026-12-24T22:08:{second:02d}+00:00@0")
    log = tempfile.TemporaryFile("w")
    p = subprocess.Popen([os.environ["WF_GAME"], f"-L{root}/wflevels/triple_axis_tourbillon-standalone.iff", "--no-fps",
                          "-width=1280", "-height=720", "--debug-bind", "127.0.0.1", "--debug-port", str(port)],
                         env=env, cwd=tempfile.mkdtemp(), stdout=log, stderr=subprocess.STDOUT)
    try:
        c = BridgeClient(port=port, timeout=120)
        c.watch(1, 1922)
        seen = []
        c.wait_for(lambda m: False, timeout=8)  # let the director settle the frozen pose
        c.send({"op": "screenshot", "filename": str(out / f"before.png")})
        assert c.wait_for(lambda m: m.get("op") == "screenshot_done", timeout=120)
        c.close()
        print("shot", second)
    finally:
        p.terminate(); p.wait(timeout=30)
