"""Marigold Plaza's reference model: every pose the director writes, as a pure function of the local wall clock.

The camera is the shared kit's (wflevels/marigold_common/marigold_camera.py) on this village's route: the plan's 14
keyframes, four eased laps a quarter, the front view held through the show (24 s on the hour, 8 s at the quarters).
This module adds what is this village's own, the backdrop trial. Phase 2 adds the clock and the show to the kit, and
the real-VM test against this model.

    frame(hour, minute, second, still=0, view=0, backdrop=0) -> (writes, cells)
        writes: (actor, axis) -> value;  cells: visibility mailbox -> 0 or 1
    python3 timeline.py          the self-test (every actor inside the room, no jumps, lap length)
"""
from __future__ import annotations

import layout as L
from marigold_camera import Camera

CAMERA = Camera(L)
keyframe_time = CAMERA.keyframe_time


def frame(hour, minute, second, still=0, view=0, backdrop=0):
    """The director's writes at a local time. view and backdrop are the desktop overrides (layout.VIEW_MAILBOX,
    layout.BACKDROP_MAILBOX); zero on the device."""
    w = CAMERA.writes(CAMERA.view(view, minute, second, still))
    cells = {L.BACKDROP_CELLS[key]: 1 if backdrop == k else 0 for k, key in enumerate(L.BACKDROPS) if key in L.BACKDROP_CELLS}
    return w, cells


def selftest():
    return CAMERA.selftest(frame)


if __name__ == '__main__':
    selftest()
