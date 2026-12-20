"""World Foundry metres and visibility mailboxes for Winter on the Ice."""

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
LEVEL = "bruegel_winter"
ROOM = (-300, -300, -160, 300, 300, 180)
HITHER, YON, FOV_V = 0.32, 420, 60
DIAL = (12, 22, 12)
JOURNEY = [
    (0, -36, 11.5, 0, 12, 6.2),
    (3, -31, 8.5, 1, 10, 5.5),
    (1, -24, 6.3, -1, 8, 5.6),
    (-4, -18, 4, -5, 6, 4),
    (-7, -11, 2.9, -4, 10, 4.5),
    (-6, -5, 3.6, 3, 19, 7.3),
    (-4, -1, 6, 9, 22, 10),
    (-1, -6, 9, 9, 23, 9),
    (-5, -17, 12, 2, 13, 6),
    (-7, -28, 13, -3, 12, 6.4),
]
FRONT = JOURNEY[0]
REVIEW = dict(
    Full=(0, -53, 24, 0, 12, 3),
    Bank=JOURNEY[2],
    Ice=JOURNEY[4],
    Roman=JOURNEY[6],
    Arabic=JOURNEY[6],
)
LAPS_PER_QUARTER, LAP_EASE = 4, 0.08
HOLD_HOUR, HOLD_QUARTER = 24, 8
VIEW_MAILBOX = 690
HOUSES, WINDOWS = 400, 430
ROMAN, EARLY, LATE = 510, 511, 512
DRAGON, BIRDS, SKATERS, BACKGROUND, PARADE, BIRD = 520, 521, 522, 523, 524, 525
SKY = (570, 571, 572)
# x, y, frontage, rotation in degrees
SITES = [
    (-23, 1, 8, -15),
    (21, 4, 8, 18),
    (-16, 34, 7, 5),
    (-6, 35, 7, 8),
    (27, 14, 9, 16),
    (-28, 14, 8, -22),
    (3, 38, 8, 0),
    (33, 2, 8, 14),
    (-30, -10, 8, -7),
    (27, 30, 7, 20),
    (-36, 24, 8, -6),
    (38, 23, 9, 8),
]
# Elliptical lanes. Pairs share a phase and travel on concentric tracks.
LANES = [
    (-7, -9, 6, 2, 24),
    (-4, -2, 6, 2.2, 30),
    (-5, 5, 8, 2.4, 36),
    (-7, 12, 7, 2, 30),
    (-9, 19, 5, 2, 24),
]
