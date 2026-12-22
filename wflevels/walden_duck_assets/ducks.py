"""What the four ducks share: real sizes, the outlines each part is lofted from, and the texture frame.

The outlines are the poster's own (docs/reference/duck-poster/art.py), so the drawing, the texture and
the mesh agree. Units here are the drawing's: x runs tail to bill, y runs down, and y = 0 is the waterline.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / "docs" / "reference" / "duck-poster"
sys.path.insert(0, str(ART))
import art  # noqa: E402

# kind: (object name, length in cm from the research file, body half-width in drawing units)
DUCKS = {
    "black": ("BlackDuck", 56, 33),
    "wood_m": ("WoodDuckDrake", 51, 31),
    "wood_f": ("WoodDuckHen", 48, 31),
    "merg": ("MerganserDrake", 66, 28),
}
DABBLER_BILL = art.BILL
WOOD_BILL = "M92 -100C100 -98 108 -95 116 -92C119 -91 119 -86 116 -85C108 -84 100 -84 92 -85Z"
MERG_BILL = "M92 -99C106 -97 120 -93 132 -91L134 -86L130 -87C118 -88 104 -88 92 -89Z"
CRESTS = {
    "wood_m": "M60 -110C44 -113 28 -100 20 -78C34 -86 46 -88 56 -84Z",
    "wood_f": "M60 -110C46 -112 34 -102 28 -84C38 -90 48 -90 56 -86Z",
    "merg": "M52 -92C46 -90 42 -86 40 -80C46 -82 50 -82 55 -82Z",
}
BILLS = {"black": DABBLER_BILL, "wood_m": WOOD_BILL, "wood_f": WOOD_BILL, "merg": MERG_BILL}

# The side view each texture cell holds, in drawing units: left, top, width, height.
FRAME = (-135, -118, 280, 140)
CELL = (512, 256)  # one duck in the packed atlas
MASTER = (1024, 512)  # one duck on its own
ATLAS = (1024, 512)
ORDER = ["black", "wood_m", "wood_f", "merg"]
# The legs and feet take one flat colour from a square in the bottom left corner of the bird's cell,
# where no part of the side view is ever sampled. Its size is in MASTER pixels.
SWATCH = 64
LEG_PAINT = (FRAME[0] + SWATCH / 2 * FRAME[2] / MASTER[0], FRAME[1] + FRAME[3] - SWATCH / 2 * FRAME[2] / MASTER[0])


def cell(kind):
    i = ORDER.index(kind)
    return (i % 2) * CELL[0], (i // 2) * CELL[1]


def check_outlines():
    """Every outline copied here still appears in the poster's drawing code."""
    source = (ART / "art.py").read_text()
    for d in [WOOD_BILL, MERG_BILL, *CRESTS.values()]:
        assert d in source, f"outline no longer in art.py: {d[:30]}"
