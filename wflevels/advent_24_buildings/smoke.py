"""The chimney smoke (plan docs/plans/2026-12-13-advent-night-sky.md, "Chimney smoke").

Pure numbers and geometry, no Blender: the generator makes one actor for each puff, all sharing one mesh of unit radius, and forth.smoke_words moves
them by puff() below. It used to be one rigid clump of three cones for each chimney, sliding up and jumping back: it read as a small fir hung in the
air (Will, 2026-12-16: "the smoke is stuck"). A puff now leaves the chimney small, grows, drifts with the wind and has faded out before it starts again.
"""
from __future__ import annotations

import math
from typing import List, Tuple

import layout as L

PUFFS = 5                                        # for each chimney
PERIOD = 10.0                                    # seconds from the chimney to nothing: whole periods in an hour, so the clock's wrap does not show
SWAY_PERIOD = 45.0                               # and so is the wind's
RISE, WIND, SWAY = 4.2, 1.1, 0.5                 # metres: up, sideways with the wind, and how much the wind's reach varies
SIZE0, GROWTH = 0.24, 0.85                       # a puff's radius at the chimney, and what it gains
ALPHA = 0.30                                     # the opacity of one disc of a puff at its densest
FADE_IN = 0.12                                   # the part of its life in which it appears
LAYERS = (0.45, 0.72, 1.0)                       # each puff is three stacked discs, so its edge is soft (as the moon's halo)
SEGMENTS = 10
COLOUR = '#d3d8e2'
PITCH = math.atan2(L.WIDE_EYE[2] - L.WIDE_LOOK[2], L.WIDE_LOOK[1] - L.WIDE_EYE[1])      # the wide shot's tilt: the discs face it, and turn with its heading


def names() -> List[str]:
    return [f'Smoke{door:02}{"abcde"[k]}' for door in L.SMOKE_DOORS for k in range(PUFFS)]


def chimney(door: int) -> Tuple[float, float, float]:
    x, y, z = L.building_origin(door)
    w, d, h, _ = L.BODY[door]
    return x + w * .28, y + d * .14, z + h + L.smoke_dz(door)


def offset(door: int, k: int) -> float:
    """Where in its life a puff is at second 0: evenly spaced in one plume, and no two chimneys in step."""
    return (k / PUFFS + L.SMOKE_DOORS.index(door) * 0.37) % 1


def mesh() -> List[List[Tuple[float, float, float]]]:
    """Discs of unit outer radius, the small ones in front."""
    s, c = math.sin(PITCH), math.cos(PITCH)
    return [[(r * math.cos(a), r * math.sin(a) * s + .05 * i * c, r * math.sin(a) * c - .05 * i * s)
             for a in (math.tau * k / SEGMENTS for k in range(SEGMENTS))] for i, r in enumerate(LAYERS)]


def puff(door: int, k: int, seconds: float) -> Tuple[Tuple[float, float, float], float, float]:
    """(position, radius, opacity) at a second of the hour: the reference for the director's words."""
    u = (seconds / PERIOD + offset(door, k)) % 1
    x, y, z = chimney(door)
    reach = WIND + SWAY * math.sin(math.tau * seconds / SWAY_PERIOD)
    return (x + u * u * reach, y, z + u * RISE), SIZE0 + GROWTH * u, ALPHA * min(u / FADE_IN, 1) * (1 - u) ** 1.5
