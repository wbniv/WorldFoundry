"""Cloudgate Gompa: every fixed prop stands on the ground.

The bug (Will, 2026-12-03): "a yak floating in the air on the edge of the town". HerdYak3, a grazing yak, stood at
(-30, -25) over the void in front of terrace H; layout 2's checks covered the walkers and the houses but never the
props that stand still. These checks sweep every fixed prop in layout.py: its floor height is the ground's height
where it stands (top_z), and the ground is there, at no lower height, all round it within a margin. Rock rising
behind a prop is a separate case: a yak's body must clear it, a boulder may lean on it.
"""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

L = level_modules.load("monastery_village", "layout")

YAK_MARGIN = 2.5        # metres of ground all round a grazing yak at scale 1 (its body is about 2 m long), times scale
POLE_MARGIN = 0.5
YAK_HALF_LENGTH = L.KINDS["yak"][0] / 2      # 1.15 m at scale 1: no rock may rise within the body
COURT_MARGIN = 1.5      # the chorten, the stalls and the stable yak stand on the courtyard pillar, inside walls


def _drop_within(x, y, z, r, rings=None, spokes=72):
    """The first point within r of (x, y) where the ground is missing or lower than z, or None."""
    rings = rings or max(2, int(r / .1))
    for i in range(1, rings + 1):
        rr = r * i / rings
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            px, py = x + rr * math.cos(a), y + rr * math.sin(a)
            t = L.top_z(px, py)
            if t is None or t < z - 1e-6:
                return (round(px, 2), round(py, 2), t)
    return None


def _rise_within(x, y, z, r, spokes=72):
    for i in range(1, max(2, int(r / .1)) + 1):
        rr = r * i / max(2, int(r / .1))
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            t = L.top_z(x + rr * math.cos(a), y + rr * math.sin(a))
            if t is not None and t > z + 1e-6:
                return (round(x + rr * math.cos(a), 2), round(y + rr * math.sin(a), 2), t)
    return None


@pytest.mark.parametrize("i", range(len(L.HERD)), ids=[f"HerdYak{i}" for i in range(len(L.HERD))])
def test_grazing_yak_stands_on_its_terrace(i):
    x, y, z, heading, sc = L.HERD[i]
    assert L.top_z(x, y) == z, f"HerdYak{i} at ({x}, {y}) has z {z}, ground {L.top_z(x, y)}"
    gap = _drop_within(x, y, z, YAK_MARGIN * sc)
    assert gap is None, f"HerdYak{i} at ({x}, {y}, {z}): edge or void within {YAK_MARGIN * sc:.2f} m at {gap}"
    rock = _rise_within(x, y, z, YAK_HALF_LENGTH * sc + .1)
    assert rock is None, f"HerdYak{i} at ({x}, {y}, {z}): rock rises into its body at {rock}"


@pytest.mark.parametrize("i", range(len(L.FLAG_POLES)))
def test_flag_pole_stands_on_its_terrace(i):
    x, y, z, height = L.FLAG_POLES[i]
    assert L.top_z(x, y) == z, (x, y, z, L.top_z(x, y))
    gap = _drop_within(x, y, z, POLE_MARGIN)
    assert gap is None, f"flag pole at ({x}, {y}, {z}): edge or void within {POLE_MARGIN} m at {gap}"


@pytest.mark.parametrize("h", L.HOUSES + [L.BYRE], ids=[h[0] for h in L.HOUSES + [L.BYRE]])
def test_house_site_stands_wholly_on_its_terrace(h):
    name, shape, cx, cy, yaw, w, d, height, z = h
    assert L.top_z(cx, cy) == z, (name, z, L.top_z(cx, cy))
    hanging = []
    for i in range(9):
        for j in range(9):
            x, y = L.local_xy(cx, cy, yaw, (i / 8 - .5) * w, (j / 8 - .5) * d)
            t = L.top_z(x, y)
            if t is None or t < z - 1e-6:
                hanging.append((round(x, 2), round(y, 2), t))
    assert not hanging, f"{name}: footprint over an edge at {hanging[:4]}"


@pytest.mark.parametrize("what,xy,margin", [("the chorten", L.CHORTEN, COURT_MARGIN), ("the stable yak", L.YAK_STABLE, COURT_MARGIN),
                                            ("the herder's spot", L.HERDER_SPOT, 0.5)]
                         + [(f"stall {k}", s, 0.5) for k, s in enumerate(L.STALLS)])
def test_courtyard_props_stand_on_the_courtyard(what, xy, margin):
    assert L.top_z(*xy) == L.COURT_Z, (what, xy, L.top_z(*xy))
    assert _drop_within(xy[0], xy[1], L.COURT_Z, margin) is None, what


def test_boulders_and_shrubs_do_not_hang_over_an_edge():
    bad = []
    for kind, x, y, z, w, d, h, hd in L.DECOR:
        fp = L.rect_poly(x, y, w, d, hd if kind == "boulder" else 0)
        pts = fp + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(fp, fp[1:] + fp[:1])]
        if L.top_z(x, y) != z or any((lambda t: t is None or t < z - 1e-6)(L.top_z(px, py)) for px, py in pts):
            bad.append((kind, x, y, z))
    assert not bad, bad
    assert len(L.DECOR) >= 35, len(L.DECOR)          # the scatter still fills the village


def test_prayer_wheels_and_walls_stand_on_their_terrace():
    off = [k for k, w in enumerate(L.WHEELS) if w[5] != L.STAIR_RUN
           and (L.top_z(w[0], w[1]) != w[2] - (.75 if w[5].endswith(' upper') else 0)
           or any((lambda t: t is None or t < w[2] - (.75 if w[5].endswith(' upper') else 0) - 1e-6)
                  (L.top_z(w[0] + dx, w[1] + dy)) for dx, dy in ((.3, 0), (-.3, 0), (0, .3), (0, -.3))))]
    # the stair's wheels stand on its treads (test_monastery_layout.test_the_stair_has_a_row_of_wheels_on_the_right_going_up)
    assert not off, off[:10]
    assert all(L.top_z(cx, cy) == z for cx, cy, z, length, hd in L.WALLS)
