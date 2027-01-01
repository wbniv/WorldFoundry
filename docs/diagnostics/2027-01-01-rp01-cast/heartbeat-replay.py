"""Reproduce the controller heartbeat cadence on the existing loopback test host."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
from phonepad_harness import Host, WS


def run(executable):
    host = Host(executable)
    try:
        ws = WS(host.port)
        assert ws.status == 101
        # As during the validator's synchronous capture, leave the echoes unread.
        for _ in range(112):
            ws.send_text("t:0")
            time.sleep(0.25)
        assert host.state()["phone"]
        print("Still connected after 112 heartbeats without reading echoes")
        # Deliberately stop sending for longer than the timeout and close drain.
        time.sleep(2.5)
        assert ws.recv_close() == 4002
        assert not host.state()["phone"]
        print("Server closed with 4002 after silence")
        for _ in range(5):
            try:
                ws.send_text("t:0")
            except OSError as exc:
                print("Later write:", type(exc).__name__)
                break
            time.sleep(0.25)
        ws.close()
    finally:
        host.close()


if __name__ == "__main__":
    run(Path(sys.argv[1]))
