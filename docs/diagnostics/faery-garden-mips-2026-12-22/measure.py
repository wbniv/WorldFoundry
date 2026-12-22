"""Summarize cast1 coordinator evidence downloaded into run-{base,expanded,off,live}."""

import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
results = {}
hashes = set()
for label in ("base", "expanded", "off", "live"):
    directory = root / ("run-" + label)
    if not (directory / "summary.json").exists():
        continue

    def read(name):
        return json.loads((directory / name).read_text())

    install = read("apk-installations.json")[0]
    assert install["status"] == "verified"
    hashes.add(install["installed_sha256"])
    assert len(hashes) == 1
    run = read("summary.json")["runs"][0]
    assert not run["sampling_holes"]
    stamps = read("run-1/presents-ns.json")
    assert sorted(set(stamps)) == stamps
    n = 10**9
    start = stamps[0]
    duration = int(run["duration_seconds"])
    assert stamps[-1] >= start + duration * n

    def fps(a, b):
        return sum(start + a * n < t <= start + b * n for t in stamps) / (b - a)

    windows = [fps(i, i + 5) for i in range(0, duration, 5)]
    log = (directory / "wf.log").read_text(errors="replace")
    marker = "editable-object: actor=10 type=FaerySettings"
    assert marker in log
    log = log.rsplit(marker, 1)[1]
    resolution = re.findall(r"Scene lighting (\d+x\d+)", log)
    assert set(resolution) == {"640x360"}
    level = read("launch-intent.json")["intent"]["extras"][
        "org.worldfoundry.screensaver.LEVEL"
    ]
    assert (
        level
        == {
            "base": "fg_garden",
            "expanded": "fg_sky",
            "off": "fg_linear",
            "live": "fg_sky",
        }[label]
    )
    results[label] = dict(
        level=level,
        sha256=install["installed_sha256"],
        resolution=sorted(set(resolution)),
        thermal=re.findall(
            r"Thermal Status: (\d+)", (directory / "thermal.txt").read_text()
        ),
        five_second_fps=windows,
        presents_ns=stamps,
    )
    print(label, resolution[-1:], windows, fps(0, duration))
if results:
    (Path(__file__).parent / "presents.json").write_text(
        json.dumps(results, indent=1) + "\n"
    )

# Use the same display coordinates on each unmodified 1920 x 1080 capture.
if {"base", "expanded", "off"} <= results.keys():
    from PIL import Image
    import numpy as np
    import shutil

    images = {}
    for label in ("base", "expanded", "off"):
        source = root / ("run-" + label) / "screenshot.png"
        shutil.copyfile(source, Path(__file__).parent / (label + ".png"))
        with Image.open(source) as image:
            assert image.size == (1920, 1080)
            images[label] = np.asarray(image.convert("RGB"), dtype=float)
    for name, x, y, w, h in [
        ("sky", 1250, 10, 650, 330),
        ("water", 970, 940, 155, 135),
        ("moss", 195, 856, 270, 170),
        ("oak", 804, 334, 42, 220),
    ]:
        for label, rgb in images.items():
            region = rgb[y : y + h, x : x + w]
            difference = np.abs(np.diff(region.mean(axis=2), axis=0)).mean()
            print(name, label, round(difference, 2))

    if "live" in results:
        live = root / "run-live"
        captures = json.loads((live / "input-captures.json").read_text())["captures"]
        for capture, label, start_sec in [
            (captures[0], "expanded", 15),
            (captures[-1], "off", 70),
        ]:
            with Image.open(live / capture["file"]) as image:
                patch = np.asarray(image.convert("RGB"))[856:1026, 195:465]
                assert np.array_equal(patch, images[label][856:1026, 195:465])
            index = start_sec // 5
            values = results["live"]["five_second_fps"][index : index + 4]
            print("live", label, values, sum(values) / 4)
