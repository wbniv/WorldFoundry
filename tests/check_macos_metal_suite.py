"""Compare fixed-frame pairs on one renderer. Run with --gl-fixture only for local rehearsal."""

import argparse
import json
import os
from pathlib import Path
import subprocess

from check_ios_metal_suite import ERRORS
from compare_renderer_frames import read_png

ROOT = Path(__file__).resolve().parents[1]
WALDEN = {
    "Weather": 0,
    "Season": 2,
    "Time of day": 3,
    "Screen drift": 0,
    "Ducklings": 12,
    "Wash": 0,
}


def cases():
    for name, fields in (
        ("pond", {}),
        ("wash", {"Wash": 100}),
        ("empty", {"Ducks": 0, "Ducklings": 0}),
        ("rain", {"Weather": 3}),
        ("drift", {"Screen drift": 3}),
    ):
        yield name, "walden_pond", "WaldenSettings", {**WALDEN, **fields}
    for row in ("Flat", "Phong", "Cel"):
        yield (
            row,
            "baseline",
            "BaselineSettings",
            {f"{kind} row": int(kind == row) for kind in ("Flat", "Phong", "Cel")},
        )
    for state in (0, 1):
        yield (
            f"garden{state}",
            "faery_garden",
            "FaerySettings",
            {"Time of day": 4, "Bloom": state},
        )
        yield (
            f"reef{state}",
            "aquarium_sea_stars",
            "SeaStarsSettings",
            {"Absorption": state * 100},
        )
    yield "impasto", "midnight_painters", "", {}


def capture(args, name, level, owner, settings):
    output = args.out / f"{name}.png"
    output.unlink(missing_ok=True)
    command = [
        str(args.binary),
        "-L" + str(ROOT / f"wflevels/{level}-standalone.iff"),
        "--vram-width=4096",
        "--vram-height=2048",
        "--vram-slot-width=2048",
        "--vram-slot-height=" + ("2048" if level == "walden_pond" else "1024"),
        "--vram-perm-width=2048",
        "--vram-perm-height=2048",
        "-width=960",
        "-height=540",
        "--frame-step-smoke=24",
        "--cycles=1",
        "-rate20",
        "--no-fps",
        f"--capture-frame=20={output}",
        *(f"--property={owner}.{key}={value}" for key, value in settings.items()),
    ]
    log = output.with_suffix(".log")
    print(name, settings, flush=True)
    with log.open("w") as stream:
        subprocess.run(
            command,
            cwd=ROOT / "wfsource/source/game",
            check=True,
            timeout=90,
            env=dict(
                os.environ, WF_REST_PORT="0", WF_WALL_CLOCK="2026-06-21T10:08:00@0"
            ),
            stdout=stream,
            stderr=subprocess.STDOUT,
        )
    text = log.read_text(errors="replace")
    if error := ERRORS.search(text):
        raise RuntimeError(f"{log} reported {error.group()}")
    if not args.gl_fixture:
        required = ["MetalBackend ready"]
        if name == "impasto":
            required += [
                f"Metal material {code} bound for draw" for code in ("IMPA", "SKYI")
            ]
        for marker in required:
            if marker not in text:
                raise RuntimeError(f"{log} missing {marker}")
    width, height, rgb = read_png(output)
    if len({bytes(rgb[i : i + 3]) for i in range(0, len(rgb), 30)}) <= 50:
        raise RuntimeError(f"{name} lacks scene detail")
    return width, height, rgb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--gl-fixture", action="store_true")
    args = parser.parse_args()
    args.binary = args.binary.resolve()
    args.out = args.out.resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    frames = {case[0]: capture(args, *case) for case in cases()}
    counts = {}
    for a, b in [("pond", x) for x in ("wash", "empty", "rain", "drift")] + [
        ("Flat", "Phong"),
        ("Phong", "Cel"),
        ("Flat", "Cel"),
        ("garden0", "garden1"),
        ("reef0", "reef1"),
    ]:
        w, h, left = frames[a]
        right = frames[b][2]
        if (w, h) != frames[b][:2]:
            raise RuntimeError(f"Unequal frame sizes for {a} and {b}")
        counts[f"{a}/{b}"] = sum(
            left[i : i + 3] != right[i : i + 3] for i in range(0, len(left), 3)
        )
    print(counts)
    (args.out / "changed-pixels.json").write_text(json.dumps(counts, indent=2) + "\n")
    if min(counts.values()) < 50:
        raise RuntimeError("An effect changed fewer than 50 pixels")


if __name__ == "__main__":
    main()
