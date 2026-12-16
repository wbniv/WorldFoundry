"""Where the Advent night sky's moon, halo and stars are, and their shapes (plan docs/plans/2026-12-13-advent-night-sky.md).

Pure geometry, no Blender: the generator turns these polygons into actors and tests/test_advent_night_sky.py checks them against the
camera (layout.py). Three facts of the engine and the camera shape the placement:

* The engine draws 60 degrees vertically and the wide shot looks 23.3 degrees down, so the top of the picture is only 6.7 degrees above
  the horizon. A star field higher than that is never seen in the wide shot: most stars sit in SKY_LOW_Z, and a few above it for the
  low tour pass, whose view reaches 25 degrees up.
* The camera's haze starts at 110 m of depth. The first version's moon (at y = 120) and stars (y = 125) were behind almost a third of
  haze, which greyed them. Everything here is at most about 5 m of depth into it from the wide shot, and still behind the forest.
* The camera orbits 30 degrees either side of the look point and can be steered 40 more, so the stars stand on an arc round that point
  (SKY_ARC_DEG either side), not on one flat panel.
"""
from __future__ import annotations

import math
import random
from typing import List, Tuple

import layout as L
import moon_geometry

PITCH = math.atan2(L.WIDE_EYE[2] - L.WIDE_LOOK[2], L.WIDE_LOOK[1] - L.WIDE_EYE[1])      # the wide shot's downward tilt, radians
MOON_POS = (0.0, 86.0, 36.3)
MOON_R = 3.4
MOON_ROWS = 14                                   # rows at equal angles: the limb is a 28-sided outline, within 0.2 pixel of round at 1080p
MOON_COLOUR = '#fff6d5'
GLOW_COLOUR = '#ffe9bd'
GLOW_RADII = (1.08, 1.17, 1.28, 1.41, 1.56, 1.74, 1.95, 2.2, 2.5, 2.85, 3.25, 3.7)      # moon radii: stacked discs, so the halo fades outwards in twelve small steps
GLOW_SEGMENTS = 24
SKY_R = 74.0                                     # metres from the look point to the stars: beyond the forest (y = 80) as seen from the wide shot
SKY_ARC_DEG = 125.0
SKY_LOW_Z, SKY_HIGH_Z = (27.0, 44.5), (44.5, 64.0)
MOON_CLEAR = 2.6                                 # moon radii round the moon that stay free of stars (the brighter part of the halo)
STAR_COLOURS = ('#fff3cf', '#ffffff', '#cfe0ff')
BRIGHT_WAIST = .16                               # half the width of a bright star's arms, as a part of its radius
FIRST_SEED, MORE_SEED = 24122026, 16122026
STAR_ROOM = 1.3                                  # metres that stay free round a star beyond the first 80

Point = Tuple[float, float, float]
Polygon = List[Point]


def moon_point(x: float, z: float, behind: float = 0.0) -> Point:
    """(x, z) in moon radii on the moon's plane, in metres from MOON_POS (the actors' place). The plane is tilted to be parallel with the wide
    shot's picture, and the director turns it with the camera's heading (forth.sky_words): only then is the disc round wherever it stands in
    the picture. An upright, fixed one was 12% too tall in the middle and a slanting oval at the ends of the orbit."""
    return (MOON_R * x, MOON_R * z * math.sin(PITCH) + behind * math.cos(PITCH), MOON_R * z * math.cos(PITCH) - behind * math.sin(PITCH))


def moon(index: int) -> List[Polygon]:
    return [[moon_point(x, z) for x, z in polygon] for polygon in moon_geometry.moon_strips(index, MOON_ROWS, equal_angles=True)]


def glow() -> List[Polygon]:
    """Discs behind the moon. They cover its dark side too: rings round the disc left a dark hole beside a crescent."""
    return [[moon_point(r * math.cos(math.tau * k / GLOW_SEGMENTS), r * math.sin(math.tau * k / GLOW_SEGMENTS), 1.0 + .05 * i)
             for k in range(GLOW_SEGMENTS)] for i, r in enumerate(GLOW_RADII)]


def star_point(azimuth: float, z: float, across: float = 0.0, up: float = 0.0) -> Point:
    """A point of a star on the arc: azimuth in radians from straight ahead (+y), then metres across and up in the plane facing the look point."""
    s, c = math.sin(azimuth), math.cos(azimuth)
    return (L.WIDE_LOOK[0] + SKY_R * s + across * c, L.WIDE_LOOK[1] + SKY_R * c - across * s, z + up)


def _spread(rng, total: int, taken: List[dict], room: float, step: int) -> List[dict]:
    """total stars, one in each slot of the arc, returned in an order in which the first few are spread out too (step: coprime with total)."""
    moon_az = math.atan2(MOON_POS[0] - L.WIDE_LOOK[0], MOON_POS[1] - L.WIDE_LOOK[1])
    out: List[dict] = []
    for k in range(total):
        spread = 1.0
        while True:
            azimuth = math.radians(-SKY_ARC_DEG + 2 * SKY_ARC_DEG * (k + .5 + spread * (rng.random() - .5)) / total)
            z = rng.uniform(*(SKY_HIGH_Z if k % 5 == 4 else SKY_LOW_Z))
            if math.hypot((azimuth - moon_az) * SKY_R, z - MOON_POS[2]) > MOON_CLEAR * MOON_R and (
                    not room or all(math.hypot((azimuth - s['azimuth']) * SKY_R, z - s['z']) > room for s in taken + out)):
                break
            spread += .25                           # its slot is behind the moon or taken: look further to the sides
        if not room:
            rng.random()                            # the first 80 drew a radius here: without it they would all move
        out.append({'azimuth': azimuth, 'z': z, 'colour': rng.choice(STAR_COLOURS)})
    return [out[k * step % total] for k in range(total)]


def stars() -> List[dict]:
    """Every star in the order the Star count setting adds them: {'azimuth', 'z', 'r', 'bright', 'colour'}. The first 80 stand where the first
    version put them. Which ones have four points and how large each one is follows from its number (layout.star_bright, star_radius)."""
    rng, more = random.Random(FIRST_SEED), random.Random(MORE_SEED)
    total = {(first, bright): sum(L.star_bright(i) == bright for i in (range(L.SKY_STARS_DEFAULT) if first else range(L.SKY_STARS_DEFAULT, L.SKY_STARS_MAX)))
             for first in (True, False) for bright in (True, False)}
    queues = {(True, True): _spread(rng, total[True, True], [], 0, 13)}
    queues[True, False] = _spread(rng, total[True, False], [], 0, 19)
    taken = queues[True, True] + queues[True, False]
    queues[False, True] = _spread(more, total[False, True], taken, 2 * STAR_ROOM, 13)
    queues[False, False] = _spread(more, total[False, False], taken + queues[False, True], STAR_ROOM, 51)
    taking = {key: iter(queue) for key, queue in queues.items()}
    return [{**next(taking[i < L.SKY_STARS_DEFAULT, L.star_bright(i)]), 'bright': L.star_bright(i), 'r': L.star_radius(i)} for i in range(L.SKY_STARS_MAX)]


def star_elevation(star: dict) -> float:
    """Degrees above the horizon, from the middle of the village (the look point, where the arc is centred). The wide shot's camera is 30 m up and
    far back: from there every star is under 21 degrees, and they would all twinkle like stars at the horizon."""
    return math.degrees(math.atan2(star['z'] - L.WIDE_LOOK[2], SKY_R))


def star_mesh(bright: bool) -> List[Polygon]:
    """A star of unit radius facing -y; its actor turns it by minus its azimuth and scales it. A faint star is a diamond; a bright one is two thin
    crossed diamonds, the four-pointed shape no snowflake has."""
    arms = ((1, BRIGHT_WAIST), (BRIGHT_WAIST, 1)) if bright else ((1, 1),)
    return [[(-a, 0, 0), (0, 0, u), (a, 0, 0), (0, 0, -u)] for a, u in arms]
