"""Summarize the four current-engine PC boundary captures per Clocks level."""
from __future__ import annotations

import json
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "clock-boundaries-pc"
MANIFEST = ROOT / "wflevels/clocks-menu.manifest"
TIMES = ("115959", "120000", "235959", "000000")


def compare(a: Image.Image, b: Image.Image) -> dict:
    difference = ImageChops.difference(a, b).convert("L")
    pixels = difference.width * difference.height
    changed = sum(difference.histogram()[9:])
    return {"mean_pixel_delta": round(ImageStat.Stat(difference).mean[0], 3),
            "fraction_delta_over_8": round(changed / pixels, 6)}


def main() -> None:
    levels = re.findall(r"(?m)^level\s+([a-z0-9_]+)-standalone\.iff\s*\|", MANIFEST.read_text())
    assert len(levels) == 19
    rows = []
    for level in levels:
        frames = []
        for time in TIMES:
            path = OUT / f"{level}-{time}.png"
            with Image.open(path) as opened:
                frame = opened.convert("RGB")
            assert frame.size == (1280, 720), (level, time, frame.size)
            frames.append(frame)
        mean_brightness = [round(ImageStat.Stat(frame.convert("L")).mean[0], 2) for frame in frames]
        row = {"level": level, "mean_brightness": mean_brightness,
               "noon_boundary": compare(frames[0], frames[1]),
               "midnight_boundary": compare(frames[2], frames[3]),
               "noon_vs_midnight": compare(frames[1], frames[3])}
        rows.append(row)
        print(f"{level:26} noon {row['noon_boundary']['fraction_delta_over_8']:.4f} "
              f"midnight {row['midnight_boundary']['fraction_delta_over_8']:.4f} "
              f"AM/PM {row['noon_vs_midnight']['fraction_delta_over_8']:.4f} "
              f"brightness {mean_brightness[1]}/{mean_brightness[3]}")
    (OUT / "frame-checks.json").write_text(json.dumps(rows, indent=2) + "\n")
    assert all(max(row["mean_brightness"]) > 1 for row in rows), "a level rendered blank frames"
    assert all(row["noon_vs_midnight"]["mean_pixel_delta"] > 0 for row in rows), "a level's noon/midnight frames are identical"
    print("PASS: all 76 frames have the expected size, are nonblank, and noon/midnight frames differ")


if __name__ == "__main__":
    main()
