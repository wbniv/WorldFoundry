"""The side walls of the houses (Building detail): the front's own horizontals carried round the corner, and window bays.

docs/plans/2026-12-03-advent-building-detail.md, "Side walls". The painted fronts stop at the corner, and the moving camera shows the sides all the
time. Everything here is drawn from the front's own painting, at the height and the scale it has there, so a side belongs to its front and needs
no texture of its own. Two kinds of side:

  BAYS     the houses whose side was one plain colour: a strip of the front, window and all, repeated along the wall
  PANELS   the houses whose side has a wood or plaster texture (with a checkbox): that stays, and framed window bays stand on it

and on both the modelled relief: COURSES, bands that stand proud of the wall with a ledge of snow, and frames round the windows. Geometry only, in
the building's local frame on its softened body (fronts.Soft); side is -1 (left) or 1 (right).

    textured  [(points, uvs, outward)]   the front's painting
    lit       the same for the parts with windows: shown with the front's lit windows
    plain     [(points, key, outward)]   vertex-coloured; key 'frame' or 'snow'
"""
from __future__ import annotations

import math
from typing import NamedTuple

import fronts

# (u from, u to, how many side by side, rows of the art (v from, v to; None: the whole wall))
BAYS = {3: (.02, .32, 2, None), 7: (.015, .325, 2, None), 9: (.18, .40, 3, None), 10: (.02, .335, 2, ((0.0, .44), (.60, 1.0))),
        11: (0.0, .385, 2, None), 14: (.035, .255, 3, None), 16: (.02, .38, 2, None), 17: (.04, .285, 3, None), 21: (.02, .33, 2, None)}
FILL = {10: ((.44, .60), (.07, .12, .10, .34))}        # day 10's awning is on its front only: plain pink there (rows, the art to take it from)
# the art of one framed panel, (u0, v0, u1, v1); every panel stands twice on a side
PANELS = {1: ((.045, .205, .30, .42),), 2: ((.08, .115, .225, .82),), 4: ((.05, .25, .325, .925),), 6: ((.135, .28, .315, .86),),
          8: ((.075, .275, .295, .865),), 12: ((.05, .30, .315, .90),), 13: ((.05, .165, .29, .93),), 15: ((.05, .07, .265, .91),),
          18: ((.095, .04, .40, .25), (.045, .325, .30, .535), (.07, .625, .35, .84)), 19: ((.065, .11, .325, .88),),
          22: ((.06, .075, .345, .97),), 24: ((.065, .26, .305, .915),)}
# Timber houses whose side walls are brown like their fronts (the shared wood texture is blue-grey; Will, 2026-12-17). PLANKS: the plain boards or
# logs of the front's own painting, (u0, v0, u1, v1), and how many rows of them, each the mirror of the one below, reach from the stone base to the
# eaves. TINTS: day 18's front has posts and beams but no boards to take, so its sides keep the shared texture, dyed in the colour of its beams
# (the rectangle of the art the colour comes from).
PLANKS = {1: ((.30, .165, .70, .70), 1), 24: ((.325, .27, .675, .56), 2)}
TINTS = {18: (.10, .275, .90, .296)}
PANEL_AT = (.27, .73)                                  # where their middles stand, from the front corner to the back one
# the front's horizontals: (v from, v to, metres proud), the cornice first; COURSE_U is the stretch of the art they take
COURSES = {
    1: ((.70, .765, .12), (.765, 1.0, .05)), 2: ((0.0, .055, .12), (.595, .64, .08), (.86, .885, .08)),
    3: ((.305, .335, .12), (.595, .625, .07)), 4: ((.155, .215, .12), (.455, .48, .08), (.70, .725, .08)),
    6: ((.20, .285, .12), (.62, .655, .10), (.87, .90, .10)), 7: ((.32, .35, .07), (.50, .525, .07), (.605, .64, .10), (.85, .875, .07)),
    8: ((.165, .26, .12), (.86, .89, .08)), 9: ((.10, .14, .14), (.34, .365, .08), (.605, .63, .08), (.925, 1.0, .08)),
    10: ((0.0, .075, .14), (.42, .46, .08), (.815, .845, .08)), 11: ((.345, .41, .10), (.945, 1.0, .06)),
    12: ((.235, .30, .12), (.585, .65, .10), (.89, .92, .08)), 13: ((.084, .15, .12), (.315, .335, .07), (.515, .54, .07), (.715, .735, .07)),
    14: ((.31, .34, .22), (.505, .53, .22), (.695, .725, .22)), 15: ((0.0, .045, .12), (.265, .295, .07), (.64, .675, .09)),
    16: ((.18, .225, .08), (.505, .55, .08), (.855, .895, .08)),
    17: ((0.0, .07, .12), (.23, .25, .07), (.40, .42, .07), (.57, .59, .07), (.73, .75, .07), (.88, .90, .09)),
    18: ((.27, .30, .07), (.57, .595, .07), (.845, .87, .09), (.87, 1.0, .05)), 19: ((0.0, .10, .14), (.32, .35, .08), (.58, .62, .10), (.87, .89, .08)),
    21: ((0.0, .04, .12), (.09, .125, .08), (.605, .65, .12), (.89, .91, .08)), 22: ((0.0, .06, .12), (.265, .32, .07), (.51, .565, .07), (.745, .80, .07)),
    24: ((.92, 1.0, .06),)}
COURSE_U = {1: (.32, .66), 16: (.22, .72)}
COURSE_U_DEFAULT = (.03, .31)
COURSE_REPEATS = 2
EXTRA_WINDOWS = {11: ((.10, .43, .30, .82),)}          # windows.json misses the shop window: its glass is as dark lit as unlit
FRAMED = (3, 7, 10, 11, 16)                            # the bays whose windows get modelled frames (the others have their courses)
SKIN, LIT = .012, .006                                 # metres: the painting off the wall (the side texture stands at .010), the lit layer off that
FRAME, REVEAL, SILL_OUT, SILL_H = .06, .07, .06, .07   # metres: width of a frame, how far it stands out, the sill beyond it, the sill's height


class Side(NamedTuple):
    textured: list
    lit: list
    plain: list


def shown(n: int):
    """The sides of door n the camera sees in its usual motion: 58 m away and up to 40 degrees round, it is 37 m to either side, so a house at
    the left end shows only its right side. The other side shows in a neighbour's close-up and in the tour along the front row: it has the same
    painting, but of the modelled relief only its cornice."""
    col = (n - 1) % 8
    return tuple(s for s in (-1, 1) if (col >= 2 if s < 0 else col <= 5))


def art_width(n: int, W: float) -> float:
    return fronts.ART_3 if n == 3 else W


def window_groups(n: int, table):
    """The painted windows in door n's bay, (u0, v0, u1, v1); casements side by side are one window."""
    u0, u1, _, _ = BAYS[n]
    top, out = {3: fronts.WALL_V_3, 7: .285}.get(n, 0.0), []             # the windows above the wall are in a painted roof or gable
    for r in sorted([*map(tuple, table), *EXTRA_WINDOWS.get(n, ())], key=lambda r: (round(r[1], 1), r[0])):
        if not (u0 <= r[0] and r[2] <= u1 and r[1] >= top):
            continue
        if out and r[0] - out[-1][2] < .03 and abs(r[1] - out[-1][1]) < .03:
            out[-1] = (out[-1][0], min(r[1], out[-1][1]), r[2], max(r[3], out[-1][3]))
        else:
            out.append(r)
    return out


def side(n: int, so: fronts.Soft, wall_h: float, table, s: int, full: bool = True) -> Side:
    """What stands on one side wall of door n. full: with all its relief (shown)."""
    out = Side([], [], [])
    art_w = art_width(n, so.w)
    height = lambda v: min(max(fronts.z_of_v(n, art_w, wall_h, v), 0.0), wall_h)
    length = 2 * (so.depth(0.0) - so.bevel)
    span = lambda z: so.depth(z) - so.bevel

    def at(t, z, proud):
        """t runs along the wall from the front corner (0) to the back one (1)."""
        return (s * (so.half(z) + proud), (2 * t - 1) * span(z), z)

    def paint(t0, t1, z0, z1, uv, proud, lit=False):
        u0, v0, u1, v1 = uv
        for target, off in ((out.textured, 0.0), (out.lit, LIT))[:2 if lit else 1]:
            p = proud + off
            target.append(([at(t0, z0, p), at(t1, z0, p), at(t1, z1, p), at(t0, z1, p)], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], (s, 0, 0)))

    def frame(t0, t1, z0, z1):
        """A window's frame where the camera sees it, always from the front and from above: the slope facing it, the head, the far
        reveal, and the sill with its snow."""
        f, r, o = FRAME / length, SKIN + REVEAL, SKIN + REVEAL + SILL_OUT
        out.plain.extend([
            ([at(t0 - f, z0, 0), at(t0 - f, z1 + FRAME, 0), at(t0, z1, r), at(t0, z0, r)], 'frame', (s, -1, 0)),
            ([at(t0 - f, z1 + FRAME, 0), at(t1 + f, z1 + FRAME, 0), at(t1, z1, r), at(t0, z1, r)], 'frame', (s, 0, 1)),
            ([at(t1, z0, 0), at(t1, z1, 0), at(t1, z1, r), at(t1, z0, r)], 'frame', (0, -1, 0)),
            ([at(t0 - f, z0, 0), at(t1 + f, z0, 0), at(t1 + f, z0, o), at(t0 - f, z0, o)], 'snow', (0, 0, 1)),
            ([at(t0 - f, z0 - SILL_H, o), at(t1 + f, z0 - SILL_H, o), at(t1 + f, z0, o), at(t0 - f, z0, o)], 'frame', (s, 0, 0))])

    if n in BAYS:
        u0, u1, count, rows = BAYS[n]
        for v0, v1 in rows or ((None, 1.0),):
            z0, z1 = height(v1), wall_h if v0 is None else height(v0)
            v0 = row_at(n, art_w, wall_h, wall_h) if v0 is None else v0
            for k in range(count):
                a, b = (u0, u1) if k % 2 == 0 else (u1, u0)            # mirrored in turn: a corner pilaster turns the corner
                paint(k / count, (k + 1) / count, z0, z1, (a, v0, b, v1), SKIN, lit=True)
        if n in FILL:
            (v0, v1), (a, va, b, vb) = FILL[n]
            paint(0.0, 1.0, height(v1), height(v0), (a, va, b, vb), SKIN)
        if full and n in FRAMED:
            for a, v0, b, v1 in window_groups(n, table):
                for k in range(count):
                    p, q = (a - u0) / (u1 - u0), (b - u0) / (u1 - u0)
                    if k % 2:
                        p, q = 1 - q, 1 - p
                    frame((k + p) / count, (k + q) / count, height(v1), height(v0))
    else:
        for a, v0, b, v1 in PANELS[n]:
            half = (b - a) * art_w / length / 2
            for k, c in enumerate(PANEL_AT):
                paint(c - half, c + half, height(v1), height(v0), (a, v0, b, v1) if k == 0 else (b, v0, a, v1), SKIN + .008, lit=True)
                if full:
                    frame(c - half, c + half, height(v1), height(v0))
    a, b = COURSE_U.get(n, COURSE_U_DEFAULT)
    for v0, v1, proud in COURSES[n] if full else COURSES[n][:1]:
        z0, z1 = height(v1), height(v0)
        for k in range(COURSE_REPEATS):
            paint(k / COURSE_REPEATS, (k + 1) / COURSE_REPEATS, z0, z1, (a, v0, b, v1) if k % 2 == 0 else (b, v0, a, v1), proud)
        end = [at(0, z0, 0), at(0, z0, proud), at(0, z1, proud), at(0, z1, 0)]
        out.textured.append((end, [(a, v1), (a + .01, v1), (a + .01, v0), (a, v0)], (0, -1, 0)))
        out.plain.append(([at(0, z1, 0), at(1, z1, 0), at(1, z1, proud), at(0, z1, proud)], 'snow', (0, 0, 1)))
    return out


def planks(n: int, so: fronts.Soft, wall_h: float, s: int, off: float = .010) -> list:
    """The brown boards of one side wall (PLANKS), [(points, uvs, outward)], where the shared wood texture would be."""
    (u0, v0, u1, v1), rows = PLANKS[n]
    foot = fronts.z_of_v(n, so.w, wall_h, COURSES[n][-1][0])
    def at(t, z):
        return (s * (so.half(z) + off), (2 * t - 1) * (so.depth(z) - so.bevel), z)
    out = []
    for r in range(rows):
        z0, z1 = (foot + (wall_h - foot) * k / rows for k in (r, r + 1))
        lo, hi = (v1, v0) if r % 2 == 0 else (v0, v1)
        for k in range(COURSE_REPEATS):
            a, b = (u0, u1) if k % 2 == 0 else (u1, u0)
            t0, t1 = k / COURSE_REPEATS, (k + 1) / COURSE_REPEATS
            out.append(([at(t0, z0), at(t1, z0), at(t1, z1), at(t0, z1)], [(a, lo), (b, lo), (b, hi), (a, hi)], (s, 0, 0)))
    return out


SHELL = (90.0, 157.5, 3)         # degrees round from the front, in steps of the tower's own sixteen faces: past the 151 the steered camera sees


def shell(so: fronts.Soft, h: float) -> Side:
    """The round towers (5, 20, 23): their painting covers the front half, mirrored here past both edges as far round as the camera sees."""
    out = Side([], [], [])
    a0, a1, n = SHELL
    for s in (-1, 1):
        for i in range(n):
            turns = [math.radians(a0 + (a1 - a0) * k / n) for k in (i, i + 1)]
            us = [(t - math.pi / 2) / math.pi for t in turns]                        # the front spreads the art over 180 degrees
            us = us if s < 0 else [1 - u for u in us]
            for target, off in ((out.textured, SKIN), (out.lit, SKIN + LIT)):
                at = lambda t, z: (s * (so.half(z) + off) * math.sin(t), -(so.depth(z) + off) * math.cos(t), z)
                mid = sum(turns) / 2
                target.append(([at(turns[0], 0.0), at(turns[1], 0.0), at(turns[1], h), at(turns[0], h)],
                               [(us[0], 1), (us[1], 1), (us[1], 0), (us[0], 0)], (s * math.sin(mid), -math.cos(mid), 0)))
    return out


def row_at(n: int, W: float, wall_h: float, z: float) -> float:
    """The art row at height z of door n's front (the inverse of fronts.z_of_v, which is a straight line)."""
    z0, z1 = (fronts.z_of_v(n, W, wall_h, v) for v in (1.0, 0.0))
    return 1 - (z - z0) / (z1 - z0)
