"""Marigold Plaza's reference model: everything the director writes, as a pure function of the local wall clock and the
settings.

The camera is the shared kit's (wflevels/marigold_common/marigold_camera.py) on this village's route: the plan's 14
keyframes, four eased laps a quarter, the front view held through the show (24 s on the hour, 14 s at the quarters).
The clock, its hatch and the hour calls (marigold_clock.py), the troupe's show (marigold_troupe.py) and the village's
life (marigold_life.py) are the kit's too. tests/verify_marigold_forth.py runs the director in the real VM against this.

    frame(hour, minute, second, view=0, day=0, still=0, **settings) -> (writes, cells)
        writes: (actor, axis or mailbox) -> value;  cells: visibility mailbox -> 0 or 1
        view: the desktop override (layout.VIEW_MAILBOX); day: WALL_DAY; settings: marigold_life.SETTINGS' short names
    poses(minute, second, parade=1)     the performers' bones: actor -> channels
    fins(hour, minute, second, ...)     the papel picado: string -> (phase, amplitude)
    python3 timeline.py                 the self-test (every actor inside the room, no jumps, lap length, the hour calls)
"""
from __future__ import annotations

import layout as L
import marigold_clock as CK  # noqa: F401  capture.py reads the kit's clock through this module
from marigold_camera import Camera
from marigold_clock import Clock
from marigold_kit import performer_pivot
from marigold_life import Life
from marigold_troupe import Troupe

CAMERA = Camera(L)
CLOCK = Clock(L.D)
TROUPE = Troupe(L.D, performer_pivot)
STRINGS = [(name, (a[0] + b[0]) / 2) for name, a, b, *_ in L.D.PAPEL_PICADO]
LIFE = Life(L.MAX_HOUSES, range(L.MAX_HOUSES), STRINGS, drift=L.DRIFT)
keyframe_time = CAMERA.keyframe_time


def frame(hour, minute, second, view=0, day=0, **settings):
    w = {**CAMERA.writes(CAMERA.view(view, minute, second, settings.get('still', 0))), **CLOCK.writes(hour, minute, second),
         **TROUPE.frame(minute, second, settings.get('parade', 1))[0]}
    life, cells, _ = LIFE.frame(hour, minute, second, day, settings)
    return {**w, **life}, {**cells, **CLOCK.cells(hour, settings.get('nu', 0))}


def fins(hour, minute, second, day=0, **settings):
    return LIFE.frame(hour, minute, second, day, settings)[2]


def poses(minute, second, parade=1):
    return TROUPE.frame(minute, second, parade)[1]


def selftest():
    CLOCK.selftest()
    return CAMERA.selftest(frame)


if __name__ == '__main__':
    selftest()
