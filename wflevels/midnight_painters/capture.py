"""Capture the desktop level and check its camera against the reference spline."""

import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(HERE)]
from debug_bridge_client import BridgeClient  # noqa: E402
import layout as L  # noqa: E402
import timeline as tl  # noqa: E402

AXES = {"x": 3009, "y": 3010, "z": 3011}
TIME = 1906
REVIEW = list(L.REVIEW)
WIDTH, HEIGHT = 1280, 720


def shots():
    out = {key.replace("é", "e"): dict(view=2 + k) for k, key in enumerate(L.REVIEW)}
    for count in (64, 96, len(L.D.cypresses)):
        out[f"Trees{count}"] = dict(out["Ridge"], setting=f"Cypresses={count}")
    for name in ("Detail", "Cafe", "Cypresses"):
        out[name + "Flat"] = dict(out[name], setting="Surface relief=0")
    for name, clock in [
        ("walk", (22, 0, 1.8)),
        ("lift", (22, 0, 6.5)),
        ("hour", (22, 0, 10.2)),
        ("day", (10, 8, 0)),
        ("dusk", (18, 8, 0)),
        ("one", (1, 0, 1.5)),
        ("noon", (12, 0, 16.7)),
        ("solo1", (10, 15, 4)),
        ("solo2", (10, 30, 4)),
        ("solo3", (10, 45, 4)),
        ("journey", (10, 2, 0)),
    ]:
        out[name] = dict(view=1 if name in ("day", "dusk") else 0, clock=clock)
    for key, h, m in [
        ("midnight", 0, 0),
        ("first", 5, 0),
        ("sunrise", 5, 30),
        ("dawn", 6, 15),
        ("midday", 12, 0),
        ("evening", 17, 30),
        ("twilight", 18, 6),
        ("sunset", 18, 30),
        ("bluehour", 18, 45),
        ("night", 19, 0),
        ("late", 23, 0),
    ]:
        out[key] = dict(view=1, clock=(h, m, 0))
    for key, prop, value, h in [
        ("nostars", "Night stars", 0, 23),
        ("flat", "Sky relief", 0, 23),
        ("fallback", "Painted sky", 0, 23),
        ("daynostars", "Night stars", 0, 12),
        ("fallbackday", "Painted sky", 0, 12),
    ]:
        out[key] = dict(view=1, clock=(h, 0, 0), setting=f"{prop}={value}")
    return out


def run(engine, name, spec, out, port, indices, level):
    hour, minute, second = spec.get(
        "clock", (10, 5, 0.0)
    )  # 10:05:00: between shows, no hold
    view = spec["view"]
    want = L.REVIEW[REVIEW[view - 2]] if view >= 2 else tl.camera(minute, second, view)
    path = out / f"{name}.png"
    stamp = f"{hour:02}:{minute:02}:{second:06.3f}"
    env = dict(os.environ, WF_WALL_CLOCK=f"2026-12-12T{stamp}@0", WF_REST_PORT="0")
    cmd = [
        str(engine),
        "-L" + str(level.resolve()),
        "-rate20",
        f"-width={WIDTH}",
        f"-height={HEIGHT}",
        "--no-fps",
        "--vram-width=4096",
        "--vram-height=2048",
        "--vram-slot-width=2048",
        "--vram-slot-height=1024",
        "--vram-perm-width=2048",
        "--vram-perm-height=2048",
        "--debug-bind",
        "127.0.0.1",
        "--debug-port",
        str(port),
    ]
    if "setting" in spec:
        cmd.append("--property=MidnightPaintersSettings." + spec["setting"])
    cam = indices["Camera"]
    with path.with_suffix(".log").open("w") as log:
        proc = subprocess.Popen(
            cmd,
            cwd=ROOT / "wfsource/source/game",
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            client = BridgeClient(port=port, timeout=45)
            try:
                client.set_mailbox(L.VIEW_MAILBOX, view)
                watches = [(cam, AXES[a]) for a in "xyz"] + [(indices["Player"], TIME)]
                for idx, mbx in watches:
                    client.watch(idx, mbx)

                def error():
                    v = client.mailbox_values
                    if not all(w in v for w in watches):
                        return math.inf
                    return max(
                        abs(v[cam, AXES[a]] - want["xyz".index(a)]) for a in "xyz"
                    )

                if not client.wait_for(
                    lambda _: (
                        client.mailbox_values.get((indices["Player"], TIME), 0) > 0.5
                        and error() < 0.01
                    ),
                    timeout=40,
                ):
                    raise RuntimeError(
                        f"{name}: the engine camera never matched timeline.py (worst {error():.3f} m); "
                        f"see {path.with_suffix('.log')}"
                    )
                for target in (
                    out / "_settle.png",
                    path,
                ):  # one drawn frame at the pose, then the shot
                    client.send({"op": "screenshot", "filename": str(target)})
                    if not client.wait_for(
                        lambda m: m.get("op") in ("screenshot_done", "error"),
                        timeout=30,
                    ):
                        raise RuntimeError(f"{name}: capture timed out")
                worst = error()
            finally:
                client.close()
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
    (out / "_settle.png").unlink(missing_ok=True)
    extrema = Image.open(path).convert("RGB").getextrema()
    if max(high - low for low, high in extrema) < 30:
        raise RuntimeError(f"{name}: no visible scene: {extrema}")
    print(f"{path}  camera vs timeline.py: {worst * 1000:.1f} mm", flush=True)
    return dict(view=view, clock=stamp, camera_error_mm=worst * 1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("shots", nargs="*", help="shot names (default: all)")
    parser.add_argument(
        "--engine", type=Path, default=Path("/build/wf-game/src/engine/wf_game")
    )
    parser.add_argument(
        "--level", type=Path, default=ROOT / f"wflevels/{L.LEVEL}-standalone.iff"
    )
    parser.add_argument("--port", type=int, default=17960)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    indices = json.loads((HERE / "actor-map.json").read_text())["indices"]
    table = shots()
    names = args.shots or list(table)
    summary_path = out / "summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    for i, name in enumerate(names):
        summary.setdefault("shots", {})[name] = run(
            args.engine, name, table[name], out, args.port + i, indices, args.level
        )
        summary_path.write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
