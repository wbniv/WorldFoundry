"""World Foundry metres and visibility mailboxes for Pier Boogie."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HOWTO = ROOT / "docs/howto/cuckoo-clock-village"
sys.path[:0] = [str(ROOT / "wflevels/clock_common")] + [
    str(HOWTO / part)
    for part in ("day-night-and-sky", "numerals-and-dial", "seasonal-events", "smoke-and-translucency")
]
D = json.loads(
    (ROOT / "docs/plans/2026-12-19-mondriaan-cuckoo-village/layout.json").read_text()
)
LEVEL = "mondriaan_cuckoo_village"
ROOM = (-110, -110, -55, 110, 110, 85)
HITHER, YON, FOV_V = 0.12, 220, 60
JOURNEY = [tuple(a + b) for a, b in zip(D["eyes"][:-1], D["aims"][:-1])]
FRONT = JOURNEY[0]
REVIEW = dict(Full=(22, -30, 25, 0, 0, 1), West=JOURNEY[1], Roman=FRONT, Arabic=FRONT)
LAPS_PER_QUARTER, LAP_EASE = 4, 0.08
HOLD_HOUR, HOLD_QUARTER = 24, 8
VIEW_MAILBOX = 690
HOUSES, WINDOWS, BIRTHDAY = 400, 450, 500
ROMAN, EARLY, LATE = 510, 511, 512
GLINTS, PULSE, BIRD = 520, 521, 540
SKY = (570, 571, 572)
HEMISPHERE_FILL = 579
