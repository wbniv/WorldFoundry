"""Level constants. The interactive plan and engine share the same sites."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / p)
    for p in (
        "docs/plans/2026-12-19-midnight-painters",
        "wflevels/clock_common",
        "docs/howto/cuckoo-clock-village/day-night-and-sky",
    )
]
import layout_data as D

LEVEL = "midnight_painters"
ROOM = (-165, -165, -65, 165, 165, 170)
HITHER, YON, FOV_V = 0.12, 300, 60
FRONT = D.eye + D.aim
REVIEW = {k: a + b for k, (a, b) in D.views.items() if k != "Show"}
REVIEW["Detail"] = (-49, -27, 1.75, -49, -22, 1.6)
LAPS_PER_QUARTER, LAP_EASE = 4, 0.08
HOLD_HOUR, HOLD_QUARTER = 24, 8
VIEW_MAILBOX = 690
SKY = (570, 571, 572, 577)  # Night, Day, Stars, SKYI
TREES, HOUSES, WHEAT = 300, 500, 530
# Track successive farms around the plain and come back to the painters.
targets = [
    D.aim,
    (4, 4, 3),
    (6, 6, 3),
    (10, 6, 2),
    (31, -12, 3),
    (42, -16, 2),
    (42, -16, 2),
    (24, -7, 2),
    (6, 6, 3),
    (23, 37, 9),
    (45, 53, 10),
    (15, 85, 10),
    (-12, 55, 9),
    (-24, 69, 10),
    (-8, 30, 6),
    (1, 7, 2),
    (-5, 7, 3),
    (-17, 5, 2),
    (-42, -26, 3),
    (-42, -26, 2),
    (-25, -23, 2),
    (-10, 2, 2),
    (-5, 4, 3),
    (-2, 4, 3),
    D.aim,
]
assert len(targets) == len(D.route) - 1
JOURNEY = [a + b for a, b in zip(D.route, targets)]
