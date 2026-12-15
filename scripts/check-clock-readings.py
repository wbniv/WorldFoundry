#!/usr/bin/env python3
"""Is each clock's reading still readable in every Time of day look? Measures captures, not settings.

    python3 scripts/check-clock-readings.py DIR [LEVEL ...]

DIR holds <level>-1008-<look>.png from scripts/capture-clock-looks.py (any 16:9 size; judge at 1920x1080). For each
part of the reading, BOX gives a box that holds only the marks and their ground, with the camera still and the clock at
10:08:30. Otsu's threshold splits the box into the two, and the score is the WCAG contrast ratio of their mean
luminances. Hands and digits pass at 3:1 (WCAG's limit for large text and graphics). Marks around a bright hand, which
only show where it points (MARKS), pass at 2:1. Where Local is itself lower than that, a look passes at 90 % of Local. A ratio says nothing about size or shape, so look at the pictures too.

Exit status 1 when a reading falls below its limit. Plan: docs/plans/2026-12-15-clocks-time-of-day-all-levels.md
"""
import argparse
from pathlib import Path
import sys

import numpy as np
from PIL import Image

LOOKS = ("local", "dawn", "day", "dusk", "night")
LIMIT, MARK_LIMIT = 3.0, 2.0
MARKS = {"hour rock", "stone", "right tick", "left tick"}
BOX = {  # level: {part of the reading: box in a 1920x1080 picture}
    "tide_harbour": {"dial": (850, 395, 955, 490), "tide board": (1425, 40, 1830, 255)},
    "train_loops": {"station 00": (945, 290, 975, 315)},
    "bamboo_tipper_pond": {"stone": (1190, 610, 1300, 710), "koi": (980, 390, 1110, 470), "lantern": (640, 395, 710, 470)},
    "cuckoo_village": {"dial": (935, 425, 985, 470)},
    "moon_lantern": {"hour hand": (835, 570, 875, 600), "minute hand": (1005, 570, 1050, 600)},
    "lighthouse": {"hour rock": (700, 820, 800, 910), "beam": (900, 800, 1020, 850)},
    "anamorphic_shards": {"near digits": (660, 400, 1380, 680), "far digits": (1120, 200, 1500, 360)},
    "hour_tree": {"bead": (805, 285, 828, 310), "leaf": (720, 375, 770, 415)},
    "corolla_gauge": {"hour label": (855, 870, 975, 920), "minute scale": (970, 100, 1085, 160)},
    "dutch_cuckoo_village": {"dial": (962, 375, 1003, 412)},
    "mirror_haze": {"right tick": (1172, 485, 1202, 504), "left tick": (717, 485, 748, 504), "minute hand": (1085, 405, 1130, 445)},
    "globe_sun_ring": {"number 06": (900, 765, 1010, 830), "number 02": (520, 610, 600, 665), "number 12": (1310, 515, 1370, 545)},
    "lava_lamp": {"digits": (820, 860, 1110, 980)},
    "monastery_village": {"dial": (1255, 200, 1355, 300)},
    "lantern_bridge": {"dial": (915, 195, 1005, 285)},
}


def luminance(rgb):
    c = rgb / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ (.2126, .7152, .0722)


def contrast(picture, box):
    scale = picture.width / 1920
    part = picture.convert("RGB").crop(tuple(round(v * scale) for v in box))
    grey = np.asarray(part.convert("L")).ravel().astype(float)
    light = luminance(np.asarray(part).reshape(-1, 3).astype(float))

    def spread(t):
        above = grey > t
        return above.mean() * (1 - above.mean()) * (grey[above].mean() - grey[~above].mean()) ** 2
    levels = [t for t in np.unique(grey)[:-1]]
    if not levels:
        return 1.0
    marks = grey > max(levels, key=spread)
    return float((light[marks].mean() + .05) / (light[~marks].mean() + .05))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("level", nargs="*", help="default: every level with captures in DIR")
    args = ap.parse_args()
    bad = 0
    for level in args.level or BOX:
        shots = {k: args.dir / f"{level}-1008-{k}.png" for k in LOOKS}
        shots = {k: Image.open(p) for k, p in shots.items() if p.exists()}
        if "local" not in shots:
            if args.level:
                sys.exit(f"{level}: no Local capture in {args.dir}")
            continue
        for part, box in BOX[level].items():
            ratio = {k: contrast(im, box) for k, im in shots.items()}
            limit = min(MARK_LIMIT if part in MARKS else LIMIT, .9 * ratio["local"])
            low = [k for k, v in ratio.items() if v < limit]
            bad += bool(low)
            print(f"{level:21s} {part:13s}" + "".join(f" {k} {v:4.1f}" for k, v in ratio.items()) + (f"  LOW: {', '.join(low)} (limit {limit:.1f})" if low else "  ok"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
