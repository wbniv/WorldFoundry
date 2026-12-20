"""World Foundry metres and visibility mailboxes for Færy Garden."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HOWTO = ROOT / "docs/howto/cuckoo-clock-village"
sys.path[:0] = [str(ROOT / "wflevels/clock_common")] + [
    str(HOWTO / part)
    for part in (
        "day-night-and-sky",
        "numerals-and-dial",
        "seasonal-events",
        "smoke-and-translucency",
    )
]
LEVEL = "faery_garden"
ROOM = (-300, -300, -160, 300, 300, 180)
HITHER, YON, FOV_V = 0.32, 420, 60
DIAL = (-10, 5, 10)
JOURNEY = [
    (0, -27, 8.8, 0, 7, 6.1),
    (-2, -23, 6.8, -2, 6, 5.5),
    (-5, -20, 4.5, -4, 3, 4.3),
    (-2, -17, 3.3, -1, 2, 4.0),
    (3, -15, 3.7, 4, 2, 4.5),
    (7, -12, 4, 6, 10, 4),
    (6, -10, 6, -2, 6, 6),
    (4, -14, 8, -7, 6, 8),
    (1, -20, 10, -4, 6, 7),
]
FRONT = JOURNEY[0]
REVIEW = dict(
    Full=(0, -34, 13, 0, 8, 5),
    Bench=JOURNEY[3],
    Pond=JOURNEY[5],
    Roman=JOURNEY[7],
    Arabic=JOURNEY[7],
)
LAPS_PER_QUARTER, LAP_EASE = 3, 0.1
HOLD_HOUR, HOLD_QUARTER = 24, 8
VIEW_MAILBOX = 690
HOUSES, WINDOWS = 400, 430
ROMAN, EARLY, LATE = 510, 511, 512
RESIDENT, TOOL, FLOWER = 450, 460, 470
FIREFLIES, WATER, FOLIAGE, LINEN, PORCH = 520, 521, 522, 523, 524
SKY = (570, 571, 572)
SITES = [
    (-21, 6, 6, 0),
    (-1, 18, 6, 1),
    (18, 9, 7, 2),
    (6, 26, 6, 3),
    (-20, 24, 8, 0),
    (25, 22, 7, 1),
    (-29, 13, 6, 3),
    (27, 4, 6, 2),
]
DRESSES = ["blue", "leaf", "red", "plum", "peach", "gold"]
WINGS = ["sky", "lime", "blush", "lilac", "ivory", "sun"]
