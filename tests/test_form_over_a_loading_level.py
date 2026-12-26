"""A settings form that is open before a level's first frame must not stop that frame.

Baseline pauses behind its form. A level sets its camera as it runs, so pausing it at once left the screen blank,
and Android on its loading screen for good (cast1, 2026-12-26, job J-202d9eed1f7d).
"""
import os
import shutil
import signal
import socket
import subprocess
import time
from pathlib import Path

import pytest

from debug_bridge_client import BridgeClient
from engine_binary import unloadable_reason

ROOT = Path(__file__).resolve().parents[1]
ENGINE = Path(os.environ.get("WF_GAME", ROOT / "engine/wf_game"))
LEVEL = Path(os.environ.get("WF_BASELINE_LEVEL", ROOT / "wflevels/baseline-standalone.iff"))
LEVEL_TIME = 1906


def test_a_form_open_at_the_start_still_shows_the_level_and_then_pauses_it(tmp_path):
    if reason := unloadable_reason(ENGINE):
        pytest.skip(reason)
    if not LEVEL.exists() or not shutil.which("xvfb-run"):
        pytest.skip("needs Baseline's built level and xvfb-run")
    Image = pytest.importorskip("PIL.Image")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    with open(tmp_path / "log", "w") as log:
        game = subprocess.Popen(["xvfb-run", "-a", str(ENGINE), f"-L{LEVEL}", "-width=640", "-height=360", "--no-fps", "--open-form",
                                 "--debug-port", str(port), "--debug-bind", "127.0.0.1"],
                                env=dict(os.environ, WF_REST_PORT="0"), stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        bridge = BridgeClient(port=port, timeout=60)

        def answer(message, wanted):
            start = len(bridge._inbox)
            bridge.send(message)
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                for reply in bridge._inbox[start:]:
                    if wanted(reply):
                        return reply
                time.sleep(.01)
            raise AssertionError(f"no answer to {message}")

        def picture(name):
            answer({"op": "screenshot", "filename": str(tmp_path / name)}, lambda m: m.get("op") == "screenshot_done")
            return Image.open(tmp_path / name).convert("RGB")

        def times():        # sent each time the level's time changes, and not otherwise
            return [m["value"] for m in bridge._inbox if m.get("op") == "mailbox" and m.get("mailbox") == LEVEL_TIME]

        bridge.send({"op": "watch", "idx": 3, "mailbox": LEVEL_TIME})
        for n in range(20):
            shown = picture(f"{n}.png").getcolors(1 << 24)
            if len(shown) > 50:
                break
        assert len(shown) > 50, "the screen stayed blank behind the form"
        picture("settled.png")
        before = times()
        assert before, "no level time was reported"
        for n in range(5):
            picture(f"later-{n}.png")
        assert times() == before, "Baseline ran on behind its form"
    finally:
        os.killpg(game.pid, signal.SIGTERM)
        game.wait()
