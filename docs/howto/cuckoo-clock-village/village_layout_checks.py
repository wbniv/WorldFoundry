"""Layout checks every cuckoo clock village plan runs on its own layout numbers (docs/howto/cuckoo-clock-village.md).

A village's `layout_data.py` holds its numbers (metres, WF axes: X right, Y away from the front camera, Z up) and calls
these. House sites are tuples (cx, cy, w, d, h, rotation_deg, kind), in placement order. Import it with:

    import sys; sys.path.insert(0, '../../howto/cuckoo-clock-village'); import village_layout_checks as C
"""
import math
from itertools import combinations

VERT_FOV_DEG = 60          # the engine draws every view at 60 degrees vertical (91.5 across at 16:9)


def dial_fraction(eye, dial_xyz, dial_r):
    """The dial's share of the picture height from the front eye. The HOWTO's standard D1 wants >= 0.10."""
    d = math.dist(eye, dial_xyz)
    return 2 * dial_r / (2 * d * math.tan(math.radians(VERT_FOV_DEG / 2)))


def house_problems(houses, footprint, keep_out, rows_max=2, band=0.6, overlap_k=0.82, min_sites=None):
    """Problems with a list of house sites. `keep_out` is a list of (x0, y0, x1, y1) rectangles no house may touch (the
    clock building, the bank, the procession lane, the water). Standard: no fixed number of sites, neither a cap nor a minimum (Will, 2026-12-12; pass `min_sites=N` to require
    one), none overlapping or inside a
    keep-out, and by default scattered organically (no more than `rows_max` sites in one row). Some places are properly
    laid out in rows (an arcaded street, terraced houses along a canal): such a plan passes `rows_max=None` to switch
    the row check off, and says in the plan why the place calls for rows (Will, 2026-12-12)."""
    bad = []
    fx0, fy0, fx1, fy1 = footprint
    if min_sites is not None and len(houses) < min_sites:
        bad.append(f'{len(houses)} house sites, want at least {min_sites}')
    for i, (cx, cy, w, d, h, rot, kind) in enumerate(houses, 1):
        r = math.hypot(w, d) / 2
        if not (fx0 + r * 0.6 < cx < fx1 - r * 0.6 and fy0 < cy < fy1):
            bad.append(f'house {i} outside the footprint')
        for (x0, y0, x1, y1) in keep_out:
            if x0 - r * 0.7 < cx < x1 + r * 0.7 and y0 - r * 0.7 < cy < y1 + r * 0.7:
                bad.append(f'house {i} inside a keep-out rectangle {x0, y0, x1, y1}')
    for (i, a), (j, b) in combinations(enumerate(houses, 1), 2):
        ra, rb = math.hypot(a[2], a[3]) / 2, math.hypot(b[2], b[3]) / 2
        if math.dist(a[:2], b[:2]) < (ra + rb) * overlap_k:
            bad.append(f'houses {i} and {j} overlap')
    for k, h in enumerate(houses, 1):          # "in rows": more than rows_max sites within a narrow band of one y
        if rows_max is None:                   # rows allowed for this village (the plan says why)
            break
        near = [j for j, o in enumerate(houses, 1) if abs(o[1] - h[1]) < band / 2]
        if len(near) > rows_max:
            bad.append(f'houses {near} sit in one row (y = {h[1]})')
    return bad


def sight_problems(houses, cone_x, y_lo, y_hi):
    """No house in the strip |x| < cone_x between y_lo and y_hi: that strip is the front view of the dial."""
    return [f'house {i} stands in front of the dial' for i, h in enumerate(houses, 1)
            if abs(h[0]) < cone_x and y_lo < h[1] < y_hi]


def mark_problems(marks, min_gap=2.4):
    return ['two procession marks closer than %.1f m' % min_gap for a, b in zip(marks, marks[1:]) if math.dist(a, b) < min_gap]
