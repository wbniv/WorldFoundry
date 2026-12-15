#!/usr/bin/env python3
"""Run one Aquarium tank in the desktop engine, frame by frame, and record what it does.

Plan docs/plans/2026-12-11-aquarium-tank-settings.md, verification step 4. The engine runs paused at a fixed
20 Hz step (-rate20); each frame the script sets the joystick (the same input sequence for every run), steps
one frame, waits until the player's TIME mailbox has advanced (the engine's signal that the frame ran), and
records the player's position and the settings cells. Screenshots are taken at the frames named. The
settings holder's fields are set with --property, exactly as the Dream's launch overrides set them.

Two runs of the same level with the same properties give the same trace; the before/after check compares
HEAD's level with this change's at the defaults. Run in the linux-test container under Xvfb:

    xvfb-run -a -s "-screen 0 1280x720x24" python3 scripts/aquarium-settings-capture.py \\
        --engine /build/wf-game/src/engine/wf_game --level wflevels/aquarium_betta-standalone.iff \\
        --out /build/captures/betta-after [--property BettaSettings.Speed=2] [--shots 40,120]
"""
import argparse
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from debug_bridge_client import BridgeClient  # noqa: E402

TIME, JOY = 1906, 1909
POS = (3009, 3010, 3011)
SCALE = (3040, 3041, 3042)
SPEED_CELL, POPULATION_CELL = 1890, 1891
STEP = 3276 / 65536                       # one -rate20 frame, as the engine's fixed-point clock counts it
RIGHT, UP, A = 8192, 2048, 1


def inputs(frame: int) -> int:
    """Idle, right, right and up, a dart, idle; repeated every 80 frames."""
    f = frame % 80
    if 10 <= f < 34:
        return RIGHT
    if 34 <= f < 50:
        return RIGHT | UP
    if f == 54:
        return A
    return 0


def request(cli, message, predicate, timeout):
    """Send, then wait for the first reply matching predicate that arrived after the send (the client's
    own wait_for starts counting when it is called, so a fast reply would be missed)."""
    with cli._lock:
        seen = len(cli._inbox)
    if message is not None:
        cli.send(message)
    done = threading.Event()
    deadline = time.monotonic() + timeout
    while not done.is_set():
        with cli._lock:
            for msg in cli._inbox[seen:]:
                if predicate(msg):
                    return msg
            seen = len(cli._inbox)
        if time.monotonic() > deadline:
            return None
        done.wait(0.01)                   # the client queues replies on its reader thread; this only yields
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--engine", type=Path, required=True)
    ap.add_argument("--level", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--property", action="append", default=[], help="Type.Field=value, as the engine takes it")
    ap.add_argument("--frames", type=int, default=160)
    ap.add_argument("--shots", default="40,160", help="frames to screenshot, comma-separated")
    ap.add_argument("--watch", default="", help="extra actor indices whose position and scale are recorded")
    ap.add_argument("--port", type=int, default=18421)
    ap.add_argument("--size", default="1280x720", help="window size; the Xvfb screen must be as large")
    args = ap.parse_args()
    width, height = (int(n) for n in args.size.split("x"))
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    level = args.level.resolve()
    names_path = level.parent / level.name.replace("-standalone.iff", "") / (level.name.replace("-standalone.iff", "") + ".lev")
    import re
    names = [re.search(r"""\{ 'NAME' "([^"]+)" \}""", b).group(1)
             for b in names_path.read_text().split("{ 'OBJ'")[1:]]
    player, director = names.index("Player") + 1, names.index("Director") + 1
    extra = [int(x) for x in args.watch.split(",") if x]
    shots = {int(x) for x in args.shots.split(",") if x}
    cmd = [str(args.engine.resolve()), f"-L{level}", "-rate20", f"-width={width}", f"-height={height}", "--no-fps",
           # room for the tanks' largest textures (the Lionfish's 512x272 body), as the device's VRAM has
           "--vram-width=4096", "--vram-height=2048", "--vram-slot-width=1024", "--vram-slot-height=1024",
           "--vram-perm-width=1024", "--vram-perm-height=1024",
           "--debug-bind", "127.0.0.1", "--debug-port", str(args.port)] + [f"--property={p}" for p in args.property]
    env = dict(os.environ, WF_REST_PORT="0")
    trace = []
    with (out / "engine.log").open("w") as log:
        proc = subprocess.Popen(cmd, cwd=ROOT / "wfsource/source/game", env=env, stdout=log, stderr=subprocess.STDOUT,
                                preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CORE, (0, 0)))
        try:
            cli = BridgeClient(port=args.port, timeout=45)
            if not request(cli, {"op": "pause"}, lambda m: m.get("op") == "paused", 20):
                raise RuntimeError("the engine did not pause")
            watches = [(player, TIME)] + [(player, m) for m in POS] + [(director, SPEED_CELL), (director, POPULATION_CELL)]
            watches += [(a, m) for a in extra for m in POS + SCALE]
            for a, m in watches:
                cli.watch(idx=a, mailbox=m)

            def value(a, m):
                with cli._lock:
                    return cli.mailbox_values.get((a, m))

            # The engine runs a few frames before the pause lands, and how many varies from run to run. So the
            # input schedule, the trace and the shots are keyed by the simulated frame, round(TIME / STEP), not by
            # the loop count: two runs then compare frame for frame.
            if not request(cli, {"op": "ping"}, lambda m: m.get("op") == "pong", 30):
                raise RuntimeError("no pong after the pause")
            while True:
                done = round((value(player, TIME) or 0.0) / STEP)
                if done >= args.frames:
                    break
                cli.inject_input("joystick1_raw", inputs(done), duration_frames=-1)
                # The engine applies an injection when its game thread drains the queue, which can be after the
                # next step starts; then the input lands a frame late and two runs differ. A watch queued after the
                # injection is answered by the game thread after that drain, so its first report proves the input
                # is in place before the step is sent. A new mailbox each frame, so the report always comes.
                sentinel = 100 + done
                if not request(cli, {"op": "watch", "idx": player, "mailbox": sentinel},
                               lambda m: m.get("op") == "mailbox" and m.get("idx") == player
                               and m.get("mailbox") == sentinel, 30):
                    raise RuntimeError(f"frame {done}: the engine did not take the input")
                cli.unwatch(idx=player, mailbox=sentinel)
                start = value(player, TIME) or 0.0
                ok = request(cli, {"op": "step", "frames": 1},
                             lambda m: m.get("op") == "mailbox" and m.get("idx") == player and m.get("mailbox") == TIME
                             and float(m.get("value", 0)) >= start + STEP - 2e-4, 30)
                if not ok:
                    raise RuntimeError(f"frame {done}: the engine did not step (see engine.log)")
                # The frame's watched values arrive as one batch that the client may dispatch in pieces;
                # a ping sent now is answered after the whole batch (one TCP stream, in order).
                if not request(cli, {"op": "ping"}, lambda m: m.get("op") == "pong", 30):
                    raise RuntimeError(f"frame {done}: no pong from the engine")
                frame = round(value(player, TIME) / STEP)
                trace.append({"frame": frame, "input": inputs(done), "time": value(player, TIME),
                              "player": [value(player, m) for m in POS],
                              "speed_cell": value(director, SPEED_CELL), "population_cell": value(director, POPULATION_CELL),
                              "watched": {str(a): [value(a, m) for m in POS + SCALE] for a in extra}})
                if frame in shots:
                    path = out / f"frame-{frame:04d}.png"
                    msg = request(cli, {"op": "screenshot", "filename": str(path)},
                                  lambda m: m.get("op") in ("screenshot_done", "error"), 30)
                    if not msg or msg.get("op") != "screenshot_done":
                        raise RuntimeError(f"screenshot at frame {frame}: {msg}")
            cli.close()
        finally:
            proc.terminate()
            proc.wait(timeout=20)
    (out / "trace.json").write_text(json.dumps(dict(level=str(args.level), properties=args.property, trace=trace), indent=1) + "\n")
    print(f"{out}: {len(trace)} frames, shots {sorted(shots)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
