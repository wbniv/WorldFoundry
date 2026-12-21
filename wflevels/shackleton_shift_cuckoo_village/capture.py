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
    for key in ("Profile", "Helmet", "Overhead"):
        out[key]["clock"] = (10, 0, 15.4)
    out["Stride"] = dict(view=out["Profile"]["view"], clock=(10, 0, 15.10))
    out["Dial"]["clock"] = (10, 8, 0)
    for h, m in [(0, 0), (6, 15), (12, 30), (18, 45), (23, 59)]:
        out[f"Disk{h}"] = dict(view=out["Dial"]["view"], clock=(h, m, 0))
    for day in (8, 15, 21):
        out[f"Sky{day}"] = dict(
            view=1, clock=(0, 0, 0), date=f"2026-12-{day:02}", utc=True
        )
        out[f"Survey{day}"] = dict(out[f"Sky{day}"], view=out["SkySurvey"]["view"])
    out["SkyArc"] = dict(view=0, clock=(0, 1, 20), date="2026-12-21", utc=True)
    out["SkyPass"] = dict(view=0, clock=(0, 0, 40), date="2026-12-21", utc=True)
    out["Empty"] = dict(view=1, clock=(10, 8, 0))
    out["NightArabic"] = dict(view=1, clock=(22, 8, 0))
    out["FullFront"] = dict(view=1, clock=(10, 0, 12))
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
    return out


def run(engine, name, spec, out, port, indices):
    hour, minute, second = spec.get(
        "clock", (10, 5, 0.0)
    )  # 10:05:00: between shows, no hold
    view = spec["view"]
    want = L.REVIEW[REVIEW[view - 2]] if view >= 2 else tl.camera(minute, second, view)
    path = out / f"{name}.png"
    stamp = f"{hour:02}:{minute:02}:{second:06.3f}"
    date = spec.get("date", "2026-12-20")
    zone = "Z" if spec.get("utc") else ""
    env = dict(os.environ, WF_WALL_CLOCK=f"{date}T{stamp}{zone}@0", WF_REST_PORT="0")
    cmd = [
        str(engine),
        "-L" + str(ROOT / f"wflevels/{L.LEVEL}-standalone.iff"),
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
    if name == "Empty":
        cmd.append("--property=ShackletonSettings.Houses=0")
    if name in ("Full", "FullFront"):
        cmd.append("--property=ShackletonSettings.Houses=12")
    if name in ("Roman", "Arabic", "NightArabic"):
        cmd.append("--property=ShackletonSettings.Clock design=1")
    if name == "Roman":
        cmd.append("--property=ShackletonSettings.Numerals=1")
    if name in ("Arabic", "NightArabic"):
        cmd.append("--property=ShackletonSettings.Numerals=2")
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
            client = BridgeClient(port=port, timeout=120)
            try:
                client.set_mailbox(L.VIEW_MAILBOX, view)
                watches = [(cam, AXES[a]) for a in "xyz"] + [(indices["Player"], TIME)]
                statuses = [(indices["Director"], mb) for mb in (800, 801, 802)]
                watches.extend(statuses)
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
                    timeout=120,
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
                        timeout=90,
                    ):
                        raise RuntimeError(f"{name}: capture timed out")
                worst = error()
                results = [client.mailbox_values[key] for key in statuses]
                if any(results):
                    raise RuntimeError(
                        f"{name}: suit and dial deformation failed {results}"
                    )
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
    return dict(
        view=view,
        date=date,
        clock=stamp,
        deformation=results,
        camera_error_mm=worst * 1000,
    )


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
