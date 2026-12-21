"""Run the packed level on desktop GL, check pose results and capture every view."""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=17889)
    p.add_argument("--out", type=Path, default=ROOT / "build/crabs")
    p.add_argument("--tour", action="store_true", help="Check both outer habitats before taking manual control")
    p.add_argument("--placement", choices=("authored", "pooled", "runtime"), default="authored")
    args = p.parse_args()
    out = args.out.resolve()
    data = json.loads((out / "crabs/actor-map.json").read_text())
    d = data["indices"]["Director"]
    evidence = out / "captures"
    evidence.mkdir(exist_ok=True)
    env = dict(
        os.environ, SDL_VIDEODRIVER="offscreen", LD_LIBRARY_PATH=str(ROOT / "engine/libs"), WF_REST_PORT="0"
    )
    log = (evidence / "run.log").open("w")
    proc = subprocess.Popen(
        [
            ROOT / "engine/wf_game",
            "-L" + str(out / "crabs-standalone.iff"),
            "-rate10",
            "--property=CrabSettings.Placement=" + str(("authored", "pooled", "runtime").index(args.placement)),
            "-width=1024",
            "-height=576",
            "--debug-bind",
            "127.0.0.1",
            "--debug-port",
            str(args.port),
        ],
        env=env,
        cwd=ROOT / "wfsource/source/game",
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    cli = None
    try:
        cli = BridgeClient(port=args.port, timeout=15)
        statuses = list(range(800, 800 + len(data["cast"])))
        for mb in [1906, 380, 381, 287, 288, 289, 290, 291, 310, 312, 313, 317, *range(300, 308), *statuses]:
            cli.watch(d, mb)

        def value(mb):
            with cli._lock:
                return cli.mailbox_values.get((d, mb))

        def until(condition, timeout=20):
            deadline = time.monotonic() + timeout
            while not condition():
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(str(cli.mailbox_values))
                time.sleep(0.025)

        def capture(name):
            cli.send({"op": "screenshot", "filename": str(evidence / (name + ".png"))})
            m = cli.wait_for(lambda m: m.get("op") in ("screenshot_done", "error"), 15)
            assert m and m.get("op") == "screenshot_done", m

        def shot(name):
            # The offscreen backend may retain the previous readback.
            capture("settling")
            capture(name)
            print(name, value(1906), value(312), value(313), [value(k) for k in statuses], flush=True)
            assert all(value(k) == 0 for k in statuses)

        def press(bits):
            cli.inject_input("joystick1_raw", bits, -1)
            until(lambda: value(310) == bits)
            t = value(1906)
            until(lambda: value(1906) >= t + (0.12 if bits == 1 else 0.69))
            cli.inject_input("joystick1_raw", 0, -1)
            until(lambda: value(310) == 0)

        until(lambda: (value(1906) or 0) > 0.5 and value(307) == 8)
        if args.placement != "authored":
            until(lambda: value(288) == (2 if args.placement == "runtime" else 1), timeout=90)
            assert [value(k) for k in (289, 290, 291)] == [14, 2, 8]
        shot("wide" if args.placement == "authored" else args.placement)
        if args.tour:
            for t, subject, name in ((13, 9, "nursery"), (37, 10, "cove"), (55, 1, "wave")):
                until(lambda: value(1906) >= t, timeout=150)
                assert value(380) == subject and value(381) == 1
                shot(name)
        for i, name in enumerate(("fiddler", "ghost", "bubbler", "blue", "spider", "decorator", "red"), 1):
            press(8192)
            assert value(312) == i and value(313) == 1
            shot(name)
        press(16384)
        assert value(312) == 6
        press(1)
        assert value(313) == 0
        shot("return")
        cli.inject_input("joystick1_raw", 1, -1)
        until(lambda: value(310) == 1)
        time.sleep(2)
        cli.inject_input("joystick1_raw", 0, -1)
        shot("settings")
        assert value(313) == 0
    finally:
        if cli:
            cli.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        log.close()


if __name__ == "__main__":
    main()
