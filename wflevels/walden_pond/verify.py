"""Exercise the cooked clock in desktop GL with a fixed local time and lens."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageChops, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from screensaver_drift import framing  # noqa: E402


def capture(
    out, name, time="10:08", *, date="2026-06-21", frame_index=6, rate=20, **overrides
):
    properties = {
        "Show framerate": 0,
        "Screen drift": 0,  # pixel-registered comparisons use the authored lens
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
        f"-rate{rate}",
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


def check_dial(frame, flash=False, view=(0, 0, 1)):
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
        dx, dy, scale = view
        x = round(480 + (x - 480) * scale + dx * 960)
        y = round(270 + (y - 270) * scale + dy * 540)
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


def check_rim(frame):
    # At this lens the ice used to cut through both ends of the upper
    # sapling, leaving the marks intact. Sample the wood between them.
    for x, y in [
        (198, 225),
        (196, 240),
        (195, 255),
        (522, 230),
        (524, 240),
        (526, 255),
    ]:
        area = frame.crop((x - 3, y - 2, x + 4, y + 3))
        assert sum(count for count, (r, _, b) in area.getcolors() if r > b + 20) >= 6, (
            x,
            y,
        )


def check_drift(out):
    still = capture(out, "dusk-still", **{"Time of day": 3})
    bare = capture(out, "no-trees", **{"Time of day": 3, "Bank trees": 0})
    bounds = ImageChops.difference(still, bare).getbbox()
    assert bounds and bounds[2] < 510, bounds
    for mode in (1, 2, 3):
        opts = {"Screen drift": mode, "Drift speed": 200, "Time of day": 3}
        # The last frame advances a fifth of a second of drift for every
        # two simulation ticks. Displacement exceeds the marker tolerance.
        i = 100
        moving = capture(out, f"drift-{mode}", frame_index=i, **opts)
        check_dial(moving, view=framing(i / 20, mode, speed=200))
    for label, controls in [
        ("reflection", {"Reflection quality": 3}),
        ("freeze", {"Seasonal ice": 1, "Season": 4}),
    ]:
        scene = capture(out, label + "-moving", **controls, **{"Screen drift": 3})
        check_dial(scene, view=framing(6 / 20))
    reset = capture(
        out, "drift-zero", **{"Time of day": 3, "Screen drift": 3, "Drift amount": 0}
    )
    assert not ImageChops.difference(still, reset).getbbox()


def check_december(out):
    options = dict(date="2026-12-23", Ducks=0)
    base = capture(out, "december", "19:08", **options)
    manual = capture(
        out, "manual-open", "19:08", **options, **{"Manual ice": 1, "Ice coverage": 0}
    )
    assert not ImageChops.difference(base, manual).getbbox()
    for wash in (0, 100):
        frame = capture(
            out, f"winter-{wash}", "19:08", Wash=wash, **options, **{"Seasonal ice": 1}
        )
        check_dial(frame)
        check_rim(frame)
        assert ImageChops.difference(base, frame).getbbox()


def check_coverage(out):
    for transition in (1, 2):
        for amount in (0, 1, 25, 50, 75, 86, 92, 93, 94, 95, 99, 100):
            frame = capture(
                out,
                f"pond-{transition}-{amount}",
                "19:08",
                date="2026-12-23",
                Ducks=0,
                **{
                    "Ice transition": transition,
                    "Manual ice": 1,
                    "Ice coverage": amount,
                },
            )
            check_dial(frame)
            check_rim(frame)


def check_sheen(out):
    def dusk(label, **fields):
        return capture(out, label, **{"Ducks": 0, "Time of day": 3, **fields})

    for ripples in (0, 1):
        on = dusk(f"sheen-{ripples}", Ripples=ripples)
        off = dusk(f"no-sheen-{ripples}", Ripples=ripples, **{"Sky sheen": 0})
        box = ImageChops.difference(on, off).getbbox()
        assert box and box[0] >= 475 and box[1] > 180, box
    for label, controls in [("dark", {"Time of day": 4}), ("cloudy", {"Weather": 3})]:
        on = dusk(label, **controls)
        off = dusk(label + "-off", **controls, **{"Sky sheen": 0})
        assert not ImageChops.difference(on, off).getbbox(), label

    medium = dusk("medium", **{"Loon size": 1})
    for size in (0, 2):
        other = dusk(f"loon-{size}", **{"Loon size": size})
        box = ImageChops.difference(medium, other).getbbox()
        assert box and box[0] >= 320 and box[2] <= 390, box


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
    # Visibility alone must remove every plume pixel. The VM test also
    # compares per-puff transforms while the draw switch is disabled.
    hidden = capture(out, "hidden-plume", time, **{"Smoke detail": 3, "Draw smoke": 0})
    with Image.open(out / "no-smoke.png") as off:
        assert not ImageChops.difference(hidden, off.convert("RGB")).getbbox()
    looks = []
    for detail, name in enumerate(("light", "balanced", "soft", "full")):
        plume = capture(out, "plume-" + name, time, **{"Smoke detail": detail})
        box = ImageChops.difference(plume, hidden).getbbox()
        assert box and box[0] > 530 and box[3] < 190, (name, box)
        assert all(ImageChops.difference(plume, other).getbbox() for other in looks)
        looks.append(plume)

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
                out,
                f"reeds-{name}-{i}",
                frame_index=i,
                Ripples=ripples,
                Breeze=breeze,
                Ducks=0,
                Breathing=0,
                Blinking=0,
                **{"Head turns": 0},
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
        frame = capture(out, season, "06:00:00", Season=i, **{"Time of day": 3})
        check_dial(frame)
        day = ("04-01", "07-15", "10-15", "01-15")[i - 1]
        local = capture(
            out, "local-" + season, "06:00:00", date="2026-" + day, **{"Time of day": 3}
        )
        assert not ImageChops.difference(local, frame).getbbox(), season
    for label, time in [
        ("dive", "06:00:00.32"),
        ("wave", "06:00:01.74"),
        ("sixth", "06:00:09.10"),
        ("return", "06:00:18.50"),
        ("midnight", "00:00:17.45"),
    ]:
        check_dial(capture(out, label, time), flash=label in ("sixth", "midnight"))


def check_atmosphere(out):
    def shot(label, quality, coverage=0, weather=0, **options):
        settings = {
            "Reflection quality": quality,
            "Ice transition": 2,
            "Manual ice": 1,
            "Ice coverage": coverage,
            "Weather": weather,
            **options,
        }
        frame = capture(out, label, "12:00:05", **settings)
        check_dial(frame)
        log = (out / (label + ".log")).read_text()
        if quality >= 2 and coverage < 100:
            divisor = 1 << (4 - quality)
            assert (
                f"Planar reflection target {960 // divisor} x {540 // divisor}" in log
            )
        else:
            assert "Planar reflection target" not in log
        return frame

    proxy = shot("proxy", 1)
    for q in (2, 3, 4):
        live = shot("live" + str(q), q)
        # Reordering the first static bake can change a shaded bark
        # channel by one code value. Reject larger changes above water.
        diff = (
            ImageChops.difference(proxy, live).point(lambda x: max(0, x - 1)).getbbox()
        )
        assert diff and diff[1] >= 180, diff
    still = shot("no-live-train", 4, **{"Train reflection": 0})
    diff = ImageChops.difference(live, still).point(lambda x: max(0, x - 1)).getbbox()
    assert diff and diff[0] > 530 and diff[1] >= 180, diff
    for amount in (25, 50, 75, 100):
        ice = shot("ice" + str(amount), 3, amount)
        assert ImageChops.difference(ice, live).getbbox()
    for weather in (2, 3, 4, 5):
        scene = shot("weather" + str(weather), 4, weather=weather)
        assert ImageChops.difference(scene, live).getbbox()


def check_return(out):
    options = {"frame_index": 324, "rate": 10}
    near = capture(out, "return-near", **options)
    bare = capture(out, "return-bare", Ducks=0, **options)
    diff = ImageChops.difference(near, bare)
    assert diff.crop((522, 262, 529, 270)).getbbox()
    assert diff.crop((522, 273, 529, 277)).getbbox()


def check_flock(out):
    # Compare identical simulation frames so moving reeds do not mask regressions.
    def crossing(i):
        opts = {"Time of day": 2, "Screen drift": 0}
        frame = capture(out, f"flock-{i}", frame_index=i, **opts)
        clear = capture(out, f"clear-{i}", frame_index=i, Ducks=0, **opts)
        check_dial(frame)
        return ImageChops.difference(frame, clear)

    # At 2.55 s the hen covers the reflected bark. At 4.2 s the wood
    # drake straddles the solid arch in projection but stays behind it.
    assert crossing(6).crop((350, 310, 435, 345)).getbbox()
    passing = crossing(51)
    assert passing.crop((511, 326, 517, 334)).getbbox()
    distant = crossing(84)
    assert distant.crop((510, 240, 519, 251)).getbbox()
    assert distant.crop((530, 245, 540, 252)).getbbox()
    assert not distant.crop((521, 241, 528, 251)).getbbox()
    assert distant.crop((540, 308, 630, 345)).getbbox()
    assert distant.crop((310, 315, 465, 345)).getbbox()

    # On the return leg the same drake crosses in front of the solid
    # sapling. Compare the bark and marker against an empty shot.
    check_return(out)

    # Selecting the maximum brood cannot leave orphans or stray wakes.
    for name, opts in [
        ("no-hen", {"Black duck hen": 0}),
        ("no-adults", {"Adult ducks": 0}),
    ]:
        maximum = capture(out, name, Ducklings=12, **opts)
        none = capture(out, name + "-empty", Ducklings=0, **opts)
        assert not ImageChops.difference(maximum, none).getbbox()


def check_seasonal(out):
    # Check the cooked draws as well as the VM gates. A script error after
    # placing the leaves once hid the rim while leaving the markers visible.
    cases = [
        ("Blue jay", 4, 2, 6, (95, 310, 182, 400)),
        ("Fish rises", 2, 2, 12, (640, 235, 800, 357)),
        ("Fish rises", 2, 2, 42, (680, 325, 834, 375)),
        ("Migrating geese", 3, 2, 113, (530, 0, 920, 95)),
        ("Floating leaves", 3, 2, 113, (585, 233, 955, 420)),
        ("Fireflies", 2, 3, 33, (0, 290, 170, 480)),
        ("Fireflies", 2, 4, 55, (756, 275, 960, 490)),
    ]
    cache = {}
    for key, season, light, frame, box in cases:
        label = f"season-{season}-{light}-{frame}"
        opts = {
            "Season": season,
            "Time of day": light,
            "Seasonal ice": 1,
            "Ducklings": 12,
            "frame_index": frame,
        }
        time = "06:00:04" if season == 4 else "10:08:00"
        if label not in cache:
            cache[label] = capture(out, label, time, **opts)
            check_dial(cache[label])
            check_rim(cache[label])
        off = capture(
            out, label + "-no-" + key.replace(" ", "-"), time, **opts, **{key: 0}
        )
        assert ImageChops.difference(cache[label], off).crop(box).getbbox(), label


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seasonal-only", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    check_seasonal(out)
    if args.seasonal_only:
        return
    base = capture(out, "phong")
    check_dial(base)
    check_drift(out)
    check_december(out)
    check_sheen(out)
    check_coverage(out)
    check_atmosphere(out)
    check_show(out)
    check_railway(out, base)
    check_reeds(out)
    check_flock(out)
    looks = []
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
        frame = capture(
            out, time.replace(":", ""), time, Parade=0, **{"Time of day": 2}
        )
        check_dial(frame)
        hand_box = ImageChops.difference(base, frame).getbbox()
        assert hand_box and hand_box[0] >= 200 and hand_box[2] < 528, time


if __name__ == "__main__":
    main()
