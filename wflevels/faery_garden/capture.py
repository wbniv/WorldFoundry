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
    out = {key: dict(view=2 + k) for k, key in enumerate(L.REVIEW)}
    for name in (
        "Half",
        "Third",
        "Lit",
        "Unlit",
        "Sources",
        "Blur",
        "Spill",
        "NoBake",
        "Stream",
    ):
        out[name] = dict(view=1, clock=(22, 8, 0))
    for name in ("CastReference", "CastCull", "CastComposite", "CastBoth", "CastHalf"):
        out[name] = dict(view=0, clock=(22, 8, 33))
    for second in (7, 16, 26, 33, 45, 47, 57):
        for view, mode in enumerate(("Journey", "Still")):
            out[f"{mode}{second}"] = dict(view=view, clock=(17, 58, second))
    for second in (45, 46, 51, 56, 58):
        out[f"Bench{second}"] = dict(view=0, clock=(9, 6, second), walk=True)
    out["BenchAway"] = dict(view=0, clock=(9, 6, 10), walk=True)
    out["BenchJourney"] = dict(view=0, clock=(9, 6, 51))
    out["DayBake"] = dict(view=1, clock=(10, 8, 0))
    out["DayNoBake"] = dict(view=1, clock=(10, 8, 0))
    out["Quiet"] = dict(view=1, clock=(10, 8, 0))
    out["Empty"] = dict(view=1, clock=(10, 8, 0))
    out["NightArabic"] = dict(view=1, clock=(22, 8, 0))
    out["FullFront"] = dict(view=1, clock=(10, 0, 12))
    for name, clock in [
        ("flight", (9, 6, 35)),
        ("handoff", (9, 6, 46)),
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
        out[name] = dict(
            view=1 if name in ("day", "dusk", "flight", "handoff") else 0, clock=clock
        )
    for name, second in (("West", 80), ("Oak", 152), ("Falls", 185), ("East", 230)):
        out[name] = dict(view=0, clock=(22, *divmod(second, 60)), walk=True)
    return out


def run(engine, name, spec, out, port, indices):
    hour, minute, second = spec.get(
        "clock", (10, 5, 0.0)
    )  # 10:05:00: between shows, no hold
    view = spec["view"]
    want = (
        L.REVIEW[REVIEW[view - 2]]
        if view >= 2
        else tl.camera(
            minute,
            second,
            view,
            L.WALK if spec.get("walk") else L.JOURNEY,
            bench_active=True,
        )
    )
    path = out / f"{name}.png"
    stamp = f"{hour:02}:{minute:02}:{second:06.3f}"
    date = "2026-12-21"
    env = dict(os.environ, WF_WALL_CLOCK=f"{date}T{stamp}@0", WF_REST_PORT="0")
    cmd = [
        str(engine),
        "-L" + str(ROOT / f"wflevels/{L.LEVEL}-standalone.iff"),
        "-rate20",
        f"-width={WIDTH}",
        f"-height={HEIGHT}",
        "--no-fps",
        "--property=FaerySettings.Show framerate=0",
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
    if not spec.get("walk"):
        cmd.append("--property=FaerySettings.Camera motion=0")
    if name.startswith("Cast"):
        switches = {
            "Scene resolution": 2 if name == "CastHalf" else 3,
            "Compact composite": int(name not in ("CastReference", "CastCull")),
            "Cull distant lights": int(name not in ("CastReference", "CastComposite")),
        }
        cmd.extend(
            f"--property=FaerySettings.{key}={value}" for key, value in switches.items()
        )
    if name in ("Half", "Third"):
        cmd.append(
            f"--property=FaerySettings.Scene resolution={2 if name == 'Half' else 3}"
        )
    if name in ("NoBake", "DayNoBake"):
        cmd.append("--property=FaerySettings.Baked light=0")
    if name == "Stream":
        env["WF_STATIC_MESH"] = "0"
    if name == "Unlit":
        for key in ("Emission", "Bloom", "Lantern light", "Baked light", "Reflection"):
            cmd.append(f"--property=FaerySettings.{key}=0")
    if name in ("Sources", "Blur", "Spill"):
        cmd.append(
            f"--property=FaerySettings.Lighting view={('Sources', 'Blur', 'Spill').index(name) + 1}"
        )
    if name == "Quiet":
        cmd.append("--property=FaerySettings.Residents=0")
    if name == "Empty":
        cmd.append("--property=FaerySettings.Houses=0")
    if name in ("Full", "FullFront") or spec.get("walk"):
        cmd.append("--property=FaerySettings.Houses=16")
    if name == "Roman":
        cmd.append("--property=FaerySettings.Numerals=1")
    if name in ("Arabic", "NightArabic"):
        cmd.append("--property=FaerySettings.Numerals=2")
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
                sensor = (indices["Player"], L.BENCH_MAILBOX)
                if name.startswith("Bench"):
                    watches.append(sensor)
                for idx, mbx in watches:
                    client.watch(idx, mbx)

                def error():
                    v = client.mailbox_values
                    if not all(w in v for w in watches):
                        return math.inf
                    if sensor in watches and v[sensor] != int(name != "BenchAway"):
                        return math.inf
                    return max(
                        abs(v[cam, AXES[a]] - want["xyz".index(a)]) for a in "xyz"
                    )

                if not client.wait_for(
                    lambda _: (
                        client.mailbox_values.get((indices["Player"], TIME), 0) > 1.0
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
    return dict(view=view, date=date, clock=stamp, camera_error_mm=worst * 1000)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("out", type=Path)
    parser.add_argument("shots", nargs="*", help="shot names (default: all)")
    parser.add_argument(
        "--engine", type=Path, default=Path("/build/wf-game-dev/src/engine/wf_game")
    )
    parser.add_argument("--port", type=int, default=18070)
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
            args.engine, name, table[name], out, args.port + i, indices
        )
        summary_path.write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
