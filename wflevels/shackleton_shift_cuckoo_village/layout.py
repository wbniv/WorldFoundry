"""World Foundry metres and visibility mailboxes for Shackleton Shift."""

import json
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
D = json.loads(
    (
        ROOT / "docs/plans/2026-12-20-shackleton-shift-cuckoo-village/layout.json"
    ).read_text()
)
LEVEL = "shackleton_shift_cuckoo_village"
# The camera carries the solar proxy up to 380 m along any bearing.
ROOM = (-520, -520, -260, 520, 520, 260)
HITHER, YON, FOV_V = 0.5, 420, 60
AIMS = [
    (0, 0, 3.55),
    (1, 4, 3),
    (8, 12, 4),
    (12, 11, 5),
    (14, 22, 6),
    (10, 28, 6),
    (0, 19, 5),
    (-20, 20, 5),
    (-26, 10, 4),
    (-44, 3, 3),
    (-15, 6, 3),
    (0, 4, 3),
]
# Raise the two passes where the route crosses the moving equipment envelope.
EYES = D["journey"][:-1]
EYES[0] = [0, -20.5, 3.4]
EYES[1] = [19, -22, 7]
EYES[2] = [44, -10, 8]
EYES[9] = [-81, -12, 8]
EYES[10] = [-47, -31, 6]
JOURNEY = [tuple(p) + a for p, a in zip(EYES, AIMS, strict=True)]
FRONT = JOURNEY[0]
REVIEW = dict(
    Full=(0, -70, 50, 0, 12, 3),
    West=JOURNEY[9],
    Ridge=JOURNEY[4],
    Roman=FRONT,
    Arabic=FRONT,
    Dial=(0, -5.6, 6.5, 0, 0, 6.5),
    Profile=(-27, 0, 1.18, -27, 3, 1),
    Helmet=(-30, 3, 1.26, -27, 3, 1),
    Overhead=(-27, 2.92, 4.2, -27, 3, 1),
    SkySurvey=(0, 90, 34, 0, 190, 39),
)
LAPS_PER_QUARTER, LAP_EASE = 4, 0.08
HOLD_HOUR, HOLD_QUARTER = 24, 8
VIEW_MAILBOX = 690
HOUSES, WINDOWS = 400, 430
ROMAN, EARLY, LATE = 510, 511, 512
LAMPS, BIRD = 520, 540
SKY = (570, 571, 572)

AXLES = (-1.8, 0, 1.8)

# Face visibility, four seven-segment digits, twelve five-minute arcs and four tips.
ANALOG, DIGITAL = 450, 451
DIGITS, ARCS, TIPS = 452, 480, 492
