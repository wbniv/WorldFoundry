"""World Foundry metres and visibility mailboxes for Færy Garden."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HOWTO = ROOT / "docs/howto/cuckoo-clock-village"
sys.path[:0] = [str(ROOT / "wflevels/clock_common"), str(ROOT / "wflevels")] + [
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
WALK = [
    FRONT,
    (-15, -20, 10, -19, 5, 4),
    (-28, -11, 6, -28, 6, 3),
    (-43, -8, 7, -41, 7, 3),
    (-51, 6, 8, -40, 16, 3),
    (-50, 15, 9, -30, 21, 3),
    (-50, 0, 10, -27, 12, 3),
    (-34, -6, 10, -22, 10, 3),
    (-17, -5, 10, -12, 6, 8),
    (-3, -13, 8, -3, 10, 6),
    (5, -5, 8, 1, 15, 4),
    (8, 9, 11, 5, 24, 8),
    (11, 1, 10, 16, 16, 3),
    (21, -5, 9, 20, 13, 3),
    (32, -9, 6, 31, 6, 3),
    (46, -8, 7, 38, 12, 4),
    (50, 10, 9, 35, 22, 4),
    (47, 1, 10, 30, 13, 3),
    (32, -7, 10, 24, 15, 3),
    (19, -5, 11, 8, 10, 6),
    (11, -16, 9, -6, 5, 8),
]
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
BENCH_MAILBOX = 691
# A short cutaway around the cup tilt, with a slow push towards the seedling.
HANDOFF_START, HANDOFF_END = 46, 58
HANDOFF_WIDE = (-2.9, -8.85, 3.3, -2.2, -5, 2.91)
HANDOFF_TIGHT = (-2.05, -7.91, 2.84, -2.16, -5, 2.43)
HOUSES, WINDOWS = 400, 430
ROMAN, EARLY, LATE = 510, 511, 512
RESIDENT, TOOL, FLOWER = 450, 460, 470
FIREFLIES, WATER, FOLIAGE, LINEN, PORCH = 520, 521, 522, 523, 524
WHOLE_BANKS, SPLIT_BANKS = 525, 526
WHOLE_OAK, SPLIT_OAK = 527, 528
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
    (-33, 2, 6, 1),
    (35, 13, 6, 0),
    (-30, 24, 6, 2),
    (36, 2, 6, 3),
    (-42, 14, 7, 3),
    (41, 23, 6, 2),
    (-43, 3, 6, 0),
    (34, 24, 5, 1),
]
SHELF = 8.0


def porch_position(i):
    x, y, width, _ = SITES[i]
    return x, y - width * 0.43 - 1.15, 2.18 + (SHELF if i == 3 else 0)


# Dress, wings, hair and wing style. The keeper carries the mobile light.
RESIDENTS = (
    ("blue", "sky", "brown", 0),
    ("leaf", "lime", "umber", 1),
    ("red", "blush", "straw", 2),
    ("plum", "lilac", "umber", 3),
    ("gold", "sun", "rim", 5),
)
LANTERN_KEEPER = 4

STREAM = [
    (-54, -9, 18),
    (-18, -7, 16),
    (-11, -4, 14),
    (-5, -1, 13),
    (1, 2, 12),
    (9, 3, 11),
    (14, 4, 10),
    (32, 4, 10),
    (90, 4, 10),
]
