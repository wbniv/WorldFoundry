"""Exercise the cooked clock in desktop GL with a fixed local time and lens."""

import argparse
import os
from pathlib import Path
import subprocess

from PIL import Image, ImageChops, ImageFilter

HERE = Path(__file__).resolve().parent


def capture(out, name, time="10:08", *, date="2026-06-21", frame_index=6, **overrides):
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
        f"--frame-step-smoke={frame_index + 2}",
        "--cycles=1",
        "-rate20",
        f"--capture-frame={frame_index}=" + str(target),
    ]
    args += [f"--property=WaldenSettings.{k}={v}" for k, v in properties.items()]
    if time.count(":") == 1:
        time += ":00"
    env = dict(os.environ, WF_REST_PORT="0", WF_WALL_CLOCK=f"{date}T{time}@0")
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
    report = log.read_text(errors="replace").lower()
    for problem in ("launch-override rejected", "zforth compile error", "zforth error"):
        assert problem not in report, (problem, log)
    with Image.open(target) as frame:
        return frame.convert("RGB")


def check_dial(frame, flash=False):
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
        if flash:
            color = (254, 251, 218)
        area = frame.crop((x - 6, y - 6, x + 7, y + 7))
        hits = sum(
            count
            for count, rgb in area.getcolors()
            if all(abs(a - b) < 6 for a, b in zip(rgb, color))
        )
        assert hits >= 10, (hour, hits)


def check_railway(out, quiet):
    # Same lens, same time, one switch per comparison. The dial never changes.
    time = "10:00:05"
    crossing = capture(out, "crossing", time)
    check_dial(crossing)
    for name, option in (
        ("no-train", "Train"),
        ("no-smoke", "Smoke"),
        ("no-steam", "Steam"),
        ("no-train-reflection", "Train reflection"),
        ("no-bank", "Shore reflection"),
    ):
        frame = capture(out, name, time, **{option: 0})
        check_dial(frame)
        box = ImageChops.difference(crossing, frame).getbbox()
        print(name, "changed bounds", box, flush=True)
        assert box, name
        if name == "no-smoke":
            # A black rectangle from a lost cutout darkens the sunset.
            # Warm white vapour may brighten it but should never black it out.
            darkening = ImageChops.subtract(frame, crossing).convert("L")
            # A single filtered edge texel can darken the sun by 24 levels.
            assert darkening.getextrema()[1] < 48, darkening.getextrema()
            assert darkening.filter(ImageFilter.MedianFilter(3)).getextrema()[1] < 24
        if name != "no-bank":
            assert box[0] > 530, (name, box)
        if name in ("no-bank", "no-train-reflection"):
            assert box[1] >= 188, (name, box)
        elif name in ("no-smoke", "no-steam"):
            assert box[3] < 190, (name, box)
    # The far right beyond the hands isolates the scene from the current time.
    region = (550, 0, 960, 184)

    def matches(a, b):
        return not ImageChops.difference(a, b).crop(region).getbbox()

    for name, time in [
        ("approach", "09:59:59"),
        ("coaches", "10:00:08"),
        ("clear", "10:00:16"),
    ]:
        frame = capture(out, name, time)
        check_dial(frame)
        assert matches(frame, quiet) == (name == "clear"), name
    assert matches(capture(out, "minute", "10:08:05", Crossing=1), crossing)
    assert matches(capture(out, "repeat", "10:08:25", Crossing=2), crossing)
    assert matches(capture(out, "between-hours", "10:08:05"), quiet)


def check_reeds(out):
    # Compare each bank with frozen hands. Exclude the separate glints
    # down the middle of the sun path from both measurement regions.
    for name, ripples, breeze in (
        ("still", 0, 0),
        ("current", 1, 0),
        ("wind", 0, 15),
        ("both", 1, 15),
    ):
        frames = [
            capture(
                out, f"reeds-{name}-{i}", frame_index=i, Ripples=ripples, Breeze=breeze
            )
            for i in (6, 24)
        ]
        for frame in frames:
            check_dial(frame)
        delta = ImageChops.difference(*frames)
        assert not delta.crop((180, 0, 550, 540)).getbbox(), name
        for bank in [(0, 210, 175, 540), (790, 210, 960, 540)]:
            changed = bool(delta.crop(bank).getbbox())
            assert changed == bool(ripples or breeze), (name, bank)
        print(name, "motion", delta.getbbox(), flush=True)


def check_show(out):
    for i, season in enumerate(("spring", "summer", "autumn", "winter"), start=1):
        frame = capture(out, season, "06:00:00", Season=i)
        check_dial(frame)
        day = ("03-01", "06-01", "09-01", "12-01")[i - 1]
        local = capture(out, "local-" + season, "06:00:00", date="2026-" + day)
        assert not ImageChops.difference(local, frame).getbbox(), season
    for label, time in [
        ("dive", "06:00:00.32"),
        ("wave", "06:00:01.74"),
        ("sixth", "06:00:09.10"),
        ("return", "06:00:18.50"),
        ("midnight", "00:00:17.45"),
    ]:
        check_dial(capture(out, label, time), flash=label in ("sixth", "midnight"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    base = capture(out, "phong")
    check_dial(base)
    check_show(out)
    check_railway(out, base)
    check_reeds(out)
    looks = [base]
    for index, label in enumerate(("dawn", "day", "dusk", "night"), start=1):
        look = capture(out, label, **{"Time of day": index})
        check_dial(look)
        assert all(ImageChops.difference(look, other).getbbox() for other in looks), (
            label
        )
        looks.append(look)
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
        frame = capture(out, time.replace(":", ""), time, Parade=0)
        check_dial(frame)
        hand_box = ImageChops.difference(base, frame).getbbox()
        assert hand_box and hand_box[0] >= 200 and hand_box[2] < 528, time


if __name__ == "__main__":
    main()
