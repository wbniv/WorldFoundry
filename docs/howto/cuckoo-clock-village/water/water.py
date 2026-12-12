"""Water for a cuckoo clock village: the surface, its glints and rain rings, and a falling sheet (waterfall or fountain).

The standard is docs/howto/cuckoo-clock-village/water.md. Plain Python on the clocks' shared mesh builder
(wflevels/clock_common/clock_mesh.py, or anything with the same `face` and `box`): no Blender, so a village's tests
can check its water before a build.

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/water')
    import water as W
    W.water_disc(t.mesh('Water'), 33.0, WATER_Z)                 # one face: no seams
    W.scatter_glints(t.mesh('WaterGlints'), random.Random(592), 64, (-11.45, 11.45), (-4.19, -1.88), WATER_Z + .03)

Each builder reproduces a shipped village's output exactly (test_water.py proves it): the disc is Lantern Bridge's,
the glints and rain rings the Dutch village's, the streak layers and their fall Cloudgate Gompa's waterfall. Those three
villages build their water by calling it (2026-12-12).
"""
from __future__ import annotations

import math
import random
from typing import Iterable, List, Sequence, Tuple

TAU = 2 * math.pi

# Heights over the water surface, metres. The rule: nothing lies within FLICKER_GAP of the surface it rests on.
FLICKER_GAP = .01          # observed: glints 1 cm over the water, and a lake 1 cm under the canal, flickered on cast1
GLINT_LIFT = .03           # what the fixed villages use (Dutch glints, Lantern Bridge glints); no flicker reported since
DECAL_LIFT = (.03, .045)   # the Dutch village's range: glints .03, wake .035, rain rings .04, lamp reflections .045


def sin_rev(x: float) -> float:
    """sin of x revolutions: the director's sin-rev (cv-sin, sinr)."""
    return math.sin(TAU * x)


def frac(x: float) -> float:
    return x - math.floor(x)


# ---- the surface ----------------------------------------------------------------------------------------------------
def water_disc(mesh, radius: float, z: float, sides: int = 48, color: str = 'water', centre=(0.0, 0.0)) -> None:
    """The whole water as ONE convex face (Lantern Bridge: 33 m, 48 sides). Land stands above it, so it shows only where
    the canal, basin or lake is open. A grid of abutting quads (two cell sizes, T-junctions) left hairline seams on the
    device; one face has no edges inside it."""
    cx, cy = centre
    mesh.face([(cx + radius * math.cos(TAU * k / sides), cy + radius * math.sin(TAU * k / sides), z)
               for k in range(sides)], color)


# ---- what floats on it ----------------------------------------------------------------------------------------------
def scatter_glints(mesh, rng: random.Random, n: int, x_range, y_range, z: float,
                   length=(.20, .56), depth: float = .028, height: float = .005, color: str = 'ripple') -> None:
    """n short glint boards scattered over a rectangle of water, their bottoms at z (the water plus GLINT_LIFT).
    The Dutch village: 64 boards, 20 to 56 cm long, 2.8 cm across, 5 mm thick, seed 592. The director sways the whole
    actor along x (`water_sway`)."""
    for _ in range(n):
        x = rng.uniform(*x_range)
        y = rng.uniform(*y_range)
        w = length[0] + rng.random() * (length[1] - length[0])
        mesh.box((x - w / 2, y - depth / 2, z), (x + w / 2, y + depth / 2, z + height), color)


def rain_rings(meshes: Sequence, rng: random.Random, regions: Iterable[Tuple[Tuple[float, float], Tuple[float, float], int]],
               z: float, extent=(.085, .16), ages: int = 5, width: float = .012, sides: int = 8,
               color: str = 'ripple') -> List[Tuple[float, float, int, float]]:
    """Rain rings as frames: each impact grows over `ages` frames about a fixed point, then rests until its next drop.
    `meshes` holds one mesh per frame (the director shows exactly one frame's actor at a time); `regions` is
    [((x0, x1), (y0, y1), count)], drawn in order. Returns the impacts (x, y, phase, extent). The Dutch village:
    8 frames, 88 impacts on the main canal and 32 on the side canal, rings 1.2 cm wide at the water plus 4 cm."""
    frames = len(meshes)
    impacts = []
    for (x0, x1), (y0, y1), count in regions:
        for _ in range(count):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            phase = rng.randrange(frames)
            ext = rng.uniform(*extent)
            impacts.append((x, y, phase, ext))
            for age in range(ages):
                radius = ext * (age + 1) / ages
                inner = radius - width
                mesh = meshes[(phase + age) % frames]
                for j in range(sides):
                    a, b = j * TAU / sides, (j + 1) * TAU / sides
                    mesh.face([(x + r * math.cos(angle), y + r * math.sin(angle), z)
                               for r, angle in ((inner, a), (radius, a), (radius, b), (inner, b))], color)
    return impacts


def water_sway(t: float, period: float = 12.0, amplitude: float = .13) -> float:
    """The glints actor's x offset: sin(t / 12 rev) x 0.13 m in both the Dutch village (t the second of the minute) and
    Lantern Bridge (t the second of the hour). The period divides 60, so neither clock wrap shows a jump."""
    return amplitude * sin_rev(t / period)


def bob(t: float, period: float, amplitude: float, phase: float = 0.0) -> float:
    """A moored boat's heave or roll: amplitude x sin((t / period + phase) rev). See the numbers table in water.md."""
    return amplitude * sin_rev(t / period + phase)


# ---- a falling sheet: waterfall or fountain ------------------------------------------------------------------------
def streak_layer(mesh, x0: float, x1: float, y: float, z_top: float, z_bottom: float, columns: int,
                 half_width: float, spacing: float, height: float = 1.5, shift: float = 0.0,
                 colors=('water', 'foam'), ragged: float = .2) -> None:
    """One moving layer of a falling sheet: `columns` columns of quads `height` tall, repeating every `spacing` from
    z_top down past z_bottom, alternate columns water and foam, each third column's quads `ragged` shorter. The
    director slides the whole layer down with `scroll_offset`, so one spacing of travel looks like no motion at all.
    Gompa: 3 layers; original 7 columns 0.28 m wide, simplified (the default) 3 columns 0.62 m wide; spacing 2.4 m."""
    w = x1 - x0
    for col in range(columns):
        x = x0 + w * (col + .5) / columns + shift
        z = z_top
        k = col % 3
        while z - height > z_bottom:
            mesh.face([(x - half_width, y, z), (x + half_width, y, z),
                       (x + half_width, y, z - height + k * ragged),
                       (x - half_width, y, z - height + k * ragged)], colors[col % 2])
            z -= spacing


def scroll_offset(t: float, period: float, spacing: float, phase: float = 0.0, frac=frac) -> float:
    """The layer's z offset at time t: one spacing down per period, at a steady speed, wrapping every spacing. Its
    opacity is never written: a fade per layer read as pulsing, not flowing (Gompa's review).
    A timeline that writes its director as expressions passes its own `frac` (clockexpr's, with t an expression):
    Gompa's timeline.py does, so the director it emits is the one it emitted before it called this."""
    return -frac(t / period + phase) * spacing


def wrap_is_hidden(brink_drop: float, spacings: Iterable[float], margin: float = .05) -> bool:
    """True when an opaque brink in front of every moving layer reaches farther below the lip than the longest spacing
    (plus a margin), so no layer's wrap shows as a gap at the top. Gompa: brink 2.5 m, spacings 2.4 and 2.0."""
    return brink_drop >= max(spacings) + margin
