"""Exercise the cooked clock in desktop GL with a fixed local time and lens."""

import argparse
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent


def capture(out, name, time="10:08", **overrides):
    properties = {
        "Show framerate": 0,
        "Granulation": 30,
        "Edge pigment": 20,
        "Paper tooth": 0,
        **overrides,
    }
    target = out / (name + ".png")
    args = [
        str(HERE / "run.sh"),
        "-width=960",
        "-height=540",
        "--frame-step-smoke=8",
        "--cycles=1",
        "-rate20",
        "--capture-frame=6=" + str(target),
    ]
    args += [f"--property=WaldenSettings.{k}={v}" for k, v in properties.items()]
    env = dict(os.environ, WF_REST_PORT="0", WF_WALL_CLOCK=f"2026-06-21T{time}:00@0")
    log = out / (name + ".log")
    print(name, time, properties, flush=True)
    with log.open("w") as file:
        subprocess.run(
            args,
            env=env,
            stdout=file,
            stderr=subprocess.STDOUT,
            check=True,
            timeout=300,
        )
    assert "launch-override rejected" not in log.read_text(errors="replace"), log
    with Image.open(target) as frame:
        return frame.convert("RGB")


def check_dial(frame):
    # Projected marker centres for this fixed 960 × 540 lens. Tolerate a
    # few pixels of rasterisation variation and rounding in the colour path.
    marks = [
        (350, 96),
        (442, 122),
        (504, 191),
        (527, 275),
        (504, 358),
        (445, 414),
        (365, 430),
        (283, 414),
        (222, 354),
        (188, 275),
        (204, 191),
        (257, 123),
    ]
    for hour, (x, y) in enumerate(marks):
        color = (235, 197, 140) if 4 <= hour <= 8 else (254, 226, 160)
        area = frame.crop((x - 6, y - 6, x + 7, y + 7))
        hits = sum(
            count
            for count, rgb in area.getcolors()
            if all(abs(a - b) < 6 for a, b in zip(rgb, color))
        )
        assert hits >= 10, (hour, hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    base = capture(out, "phong")
    check_dial(base)
    previous = base
    for name, fields in (
        ("flat", {"Smooth wood": 0}),
        ("wash25", {"Wash": 25}),
        ("wash100", {"Wash": 100}),
        ("no-shore", {"Shore reflection": 0}),
        ("calm", {"Ripples": 0}),
    ):
        other = capture(out, name, **fields)
        check_dial(other)
        diff = ImageChops.difference(base, other)
        assert diff.getbbox(), name
        if name in ("wash25", "wash100"):
            assert ImageChops.difference(previous, other).getbbox(), name
        previous = other
        print(name, "changed bounds", diff.getbbox(), flush=True)
    for time in ["10:10", "03:15", "06:00", "07:35", "11:55", "12:00"]:
        frame = capture(out, time.replace(":", ""), time)
        check_dial(frame)
        hand_box = ImageChops.difference(base, frame).getbbox()
        assert hand_box and hand_box[0] >= 200 and hand_box[2] < 528, time


if __name__ == "__main__":
    main()
