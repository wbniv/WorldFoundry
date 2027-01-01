"""Marigold Plaza's reference model: every pose the director writes, as a pure function of the local wall clock.

The camera is the shared kit's (wflevels/marigold_common/marigold_camera.py) on this village's route: the plan's 14
keyframes, four eased laps a quarter, the front view held through the show (24 s on the hour, 14 s at the quarters).
The clock, its hatch and the hour calls (marigold_clock.py) and the troupe's show (marigold_troupe.py) are the kit's too. This module adds what is this village's
own, the backdrop trial. tests/verify_marigold_forth.py runs the director in the real VM against this model.

    poses(minute, second)           the performers' bones: actor -> channels
    frame(hour, minute, second, still=0, view=0, backdrop=0, numerals=0) -> (writes, cells)
        writes: (actor, axis) -> value;  cells: visibility mailbox -> 0 or 1
    python3 timeline.py          the self-test (every actor inside the room, no jumps, lap length, the hour calls)
"""
from __future__ import annotations

import layout as L
import marigold_clock as CK  # noqa: F401  capture.py reads the kit's clock through this module
from marigold_camera import Camera
from marigold_clock import Clock
from marigold_kit import performer_pivot
from marigold_troupe import Troupe

CAMERA = Camera(L)
CLOCK = Clock(L.D)
TROUPE = Troupe(L.D, performer_pivot)
keyframe_time = CAMERA.keyframe_time


def frame(hour, minute, second, still=0, view=0, backdrop=0, numerals=0):
    """The director's writes at a local time. view, backdrop and numerals are the desktop overrides
    (layout.VIEW_MAILBOX, BACKDROP_MAILBOX and NUMERALS_MAILBOX); zero on the device."""
    w = {**CAMERA.writes(CAMERA.view(view, minute, second, still)), **CLOCK.writes(hour, minute, second),
         **TROUPE.frame(minute, second)[0]}
    cells = {L.BACKDROP_CELLS[key]: 1 if backdrop == k else 0 for k, key in enumerate(L.BACKDROPS) if key in L.BACKDROP_CELLS}
    return w, {**cells, **CLOCK.cells(hour, numerals)}


def poses(minute, second):
    return TROUPE.frame(minute, second)[1]


def selftest():
    CLOCK.selftest()
    return CAMERA.selftest(frame)


if __name__ == '__main__':
    selftest()
