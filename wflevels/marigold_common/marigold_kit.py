"""Marigold kit: the parts both villages are built from, as plain data (no bpy). Grey-box blocks today; Phases 2 to 5
of docs/plans/2026-12-12-mexican-cuckoo-village.md dress them here, once for both.

Nothing here knows which village it is building. What both share comes from the layout module passed as D
(layout_data.py, or layout_data_island.py, which imports the same numbers); what differs comes as an argument: a house
site, a stair's points, a lookout, a dock, and the village's ground_z(x, y). Each function returns a Mesh in world
coordinates; Scene.add gives it its origin.
"""
from __future__ import annotations

import math

from marigold_mesh import Mesh, box, disc, gable_roof, prism, turn


def low_ground(ground_z, cx, cy, w, d, rot):
    """The lowest ground under a turned w x d footprint (its corners)."""
    P = turn(cx, cy, rot)
    pts = [P(sx * w / 2, sy * d / 2, 0) for sx in (-1, 1) for sy in (-1, 1)]
    return min(ground_z(x, y) for x, y, _ in pts)


def clock_house(D):
    """The civic clock house: a block with a gable roof, two lantern cupolas (no crosses), the portal's roof slab and
    six piers. The dial, the hatch, the bays and the figures are their own models."""
    C = D.CLOCK
    m = Mesh()
    cy = C['face_y'] + C['d'] / 2
    box(m, C['x'], cy, 0, C['w'], C['d'], C['h'], 0, 'clock')
    gable_roof(m, C['x'], cy, C['h'], C['w'], C['d'], 2.4, 0, 'roof', 'clock')
    for sx in (-5.4, 5.4):
        box(m, sx, C['face_y'] + 1.0, C['h'], 1.8, 1.8, 2.2, 0, 'plaster')
        prism(m, sx, C['face_y'] + 1.0, C['h'] + 2.2, 1.05, 0.8, 8, 'roof')
    pd = C['face_y'] - C['portal_y0']
    box(m, C['x'], C['portal_y0'] + pd / 2, C['portal_h'] - 0.4, C['w'] - 0.6, pd, 0.4, 0, 'roof')
    for px in (-6.2, -3.9, -1.3, 1.3, 3.9, 6.2):
        box(m, px, C['portal_y0'] + 0.3, 0, 0.5, 0.5, C['portal_h'] - 0.4, 0, 'stone')
    return m


def dial(D):
    """The gold rim, the blank face (radius 1.6 m at 7.6 m up) and the day-night aperture; hands are Phase 2."""
    C, A = D.CLOCK, D.DAYNIGHT
    m = Mesh()
    disc(m, C['x'], C['face_y'] - 0.06, C['dial_z'], C['dial_r'] + 0.12, 32, 'gold')
    disc(m, C['x'], C['face_y'] - 0.10, C['dial_z'], C['dial_r'], 32, 'dial')
    disc(m, A['x'], C['face_y'] - 0.13, A['z'], A['r'], 16, 'aperture')
    return m


def hatch(D):
    C, H = D.CLOCK, D.HATCH
    m = Mesh()
    box(m, H['x'], C['face_y'] - 0.05, H['z'] - H['h'] / 2, H['w'], 0.1, H['h'], 0, 'hatch')
    return m


def bays(D):
    """The four resting bays: a dark recess panel in each arch of the portal."""
    m = Mesh()
    for b in D.BAYS:
        box(m, b['x'], b['y'] + 0.55, 0, b['w'], 0.1, b['h'], 0, 'bay')
    return m


def performer(b):
    """A stand-in at 1.5x scale (about 2.6 m to the hat): body, skull, hat brim or the catrina's skirt."""
    m = Mesh()
    box(m, b['x'], b['y'] - 0.1, 0, 0.55, 0.4, 1.95, 0, 'figure')
    box(m, b['x'], b['y'] - 0.1, 1.95, 0.42, 0.42, 0.42, 0, 'bone')
    if b['who'] == 'catrina dancer':
        prism(m, b['x'], b['y'] - 0.1, 0, 0.8, 1.2, 10, 'figure')
    else:
        box(m, b['x'], b['y'] - 0.1, 2.37, 1.1, 1.1, 0.08, 0, 'figure')
    return m


def house(site, ground_z):
    """One house site (cx, cy, w, d, h, rotation, kind): a block standing on a plinth down to the lowest ground under it, eaves at the
    site's ground plus its height, and a gable roof."""
    cx, cy, w, d, h, rot, kind = site
    m = Mesh()
    z0 = low_ground(ground_z, cx, cy, w, d, rot) - 0.3
    top = ground_z(cx, cy) + h
    tone = 'plaster2' if kind == 'tienda' else 'plaster'
    box(m, cx, cy, z0, w, d, top - z0, rot, tone, top=False)
    gable_roof(m, cx, cy, top, w, d, min(1.6, d * 0.45), rot, 'roof', tone)
    return m


def portals(D):
    m = Mesh()
    for q in D.PORTALS:
        y = q['y0'] + 0.4
        while y < q['y1']:
            box(m, q['x'], y, 0, 0.45, 0.45, 3.0, 0, 'stone')
            y += 2.0
        box(m, q['x'] + (-1.0 if q['side'] == 'west' else 1.0), (q['y0'] + q['y1']) / 2, 3.0, 2.4,
            q['y1'] - q['y0'], 0.3, 0, 'roof')
    return m


def fountain(D):
    F = D.FOUNTAIN
    m = Mesh()
    prism(m, F['x'], F['y'], 0, F['r'], 0.6, 12, 'stone')
    prism(m, F['x'], F['y'], 0, 0.25, 1.6, 6, 'stone')
    prism(m, F['x'], F['y'], 1.6, 0.8, 0.15, 10, 'stone')
    return m


STEP_RISE = 0.3


def stair(points, ground_z):
    """The candle stair as steps 1.8 m wide: each flight cut into steps of at most STEP_RISE, each step a block from
    below the ground to 5 cm over the ground at its upper edge (flat steps on the flat, where the stair starts)."""
    m = Mesh()
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        rise = ground_z(bx, by) - ground_z(ax, ay)
        n = max(3, math.ceil(rise / STEP_RISE))
        run = math.dist((ax, ay), (bx, by))
        rot = math.degrees(math.atan2(by - ay, bx - ax))
        for j in range(n):
            u0, u1 = j / n, (j + 1) / n
            x, y = ax + (bx - ax) * (u0 + u1) / 2, ay + (by - ay) * (u0 + u1) / 2
            lo = min(ground_z(ax + (bx - ax) * u0, ay + (by - ay) * u0), ground_z(x, y)) - 0.3
            hi = ground_z(ax + (bx - ax) * u1, ay + (by - ay) * u1) + 0.05
            box(m, x, y, lo, run / n + 0.02, 1.8, hi - lo, rot, 'stone')
    return m


def lookout(M, ground_z):
    """A lookout (mirador: x, y, r): an eight-sided platform down to the lowest ground under it,
    six posts and a roof with a small lantern (scene3d.js's)."""
    mz = ground_z(M['x'], M['y'])
    low = low_ground(ground_z, M['x'], M['y'], 2 * M['r'], 2 * M['r'], 0) - 0.3
    m = Mesh()
    prism(m, M['x'], M['y'], low, M['r'], mz + 0.5 - low, 8, 'stone')
    for k in range(6):
        a = k * math.pi / 3
        box(m, M['x'] + 1.3 * math.cos(a), M['y'] + 1.3 * math.sin(a), mz + 0.5, 0.2, 0.2, 2.6, 0, 'stone')
    prism(m, M['x'], M['y'], mz + 3.1, M['r'] + 0.2, 0.2, 8, 'roof')
    prism(m, M['x'], M['y'], mz + 3.3, 0.9, 0.7, 8, 'roof')
    return m


def dock(K):
    """A dock along y (x, y0, y1, w)."""
    m = Mesh()
    box(m, K['x'], (K['y0'] + K['y1']) / 2, 0.15, K['w'], K['y1'] - K['y0'], 0.15, 0, 'timber')
    return m
