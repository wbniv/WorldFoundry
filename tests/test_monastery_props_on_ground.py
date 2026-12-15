"""Cloudgate Gompa: every fixed prop stands on the ground.

The bug (Will, 2026-12-03): "a yak floating in the air on the edge of the town". HerdYak3, a grazing yak, stood at
(-30, -25) over the void in front of terrace H; layout 2's checks covered the walkers and the houses but never the
props that stand still. These checks sweep every fixed prop in layout.py: its floor height is the ground's height
where it stands (top_z), and the ground is there, at no lower height, all round it within a margin. Rock rising
behind a prop is a separate case: a yak's body must clear it, a boulder may lean on it.

Since layout 3 (2026-12-15) the village stands on a slope, so "level" has a tolerance: a yak's ledge falls or rises at most
YAK_SLOPE over its body, and a house, a wheel and a wall go down into ground that falls away under them.
"""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

L, town = level_modules.load("monastery_village", "layout", "town")

YAK_STANCE = .82        # metres from its middle to its farthest hoof at scale 1 (town.py yak legs)
YAK_SLOPE = .07         # metres the ground may differ under a hoof: the hooves are drawn at one height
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
def test_grazing_yak_stands_on_its_ledge(i):
    x, y, z, heading, sc = L.HERD[i]
    assert abs(L.top_z(x, y) - z) < 1e-3, f"HerdYak{i} at ({x}, {y}) has z {z}, ground {L.top_z(x, y)}"
    gap = _drop_within(x, y, z - YAK_SLOPE, YAK_STANCE * sc)
    assert gap is None, f"HerdYak{i} at ({x}, {y}, {z}): a hoof off the ground at {gap}"
    rock = _rise_within(x, y, z + YAK_SLOPE, YAK_STANCE * sc)
    assert rock is None, f"HerdYak{i} at ({x}, {y}, {z}): a hoof in the ground at {rock}"
    for h in L.HOUSES + [L.BYRE]:
        wall = L.rect_poly(h[2], h[3], h[5], h[6], h[4])
        near = 0 if L.pip(wall, x, y) else min(L.seg_dist((x, y), a, b) for a, b in zip(wall, wall[1:] + wall[:1]))
        assert near > YAK_HALF_LENGTH * sc + .5, f"HerdYak{i} stands {near:.2f} m from the wall of {h[0]}"
    body = _rise_within(x, y, z + .6 * sc, YAK_HALF_LENGTH * sc + .1)
    assert body is None, f"HerdYak{i} at ({x}, {y}, {z}): rock rises into its body at {body}"


@pytest.mark.parametrize("i", range(len(L.FLAG_POLES)))
def test_flag_pole_stands_in_the_ground(i):
    x, y, z, height = L.FLAG_POLES[i]
    assert abs(L.top_z(x, y) - z) < 1e-3, (x, y, z, L.top_z(x, y))
    gap = _drop_within(x, y, z - .28, .1)                       # the pole goes .3 m down
    assert gap is None, f"flag pole at ({x}, {y}, {z}): out of the ground at {gap}"


def _house_feet():
    """House name -> lowest vertex of its mesh, in the world."""
    out = {}
    for name, (mesh, at, _) in town.build().models.items():
        if name.startswith("House") and name[5:].isdigit():
            out[L.HOUSES[int(name[5:])][0]] = at[2] + min(v[2] for v in mesh.vertices)
        elif name == "Byre":
            out[L.BYRE[0]] = at[2] + min(v[2] for v in mesh.vertices)
    return out


FEET = _house_feet()


@pytest.mark.parametrize("h", L.HOUSES + [L.BYRE], ids=[h[0] for h in L.HOUSES + [L.BYRE]])
def test_house_goes_down_to_the_ground_all_round_and_is_not_buried(h):
    name, shape, cx, cy, yaw, w, d, height, z = h
    bad = []
    for i in range(9):
        for j in range(9):
            x, y = L.local_xy(cx, cy, yaw, (i / 8 - .5) * w, (j / 8 - .5) * d)
            t = L.top_z(x, y)
            if t is None or t < FEET[name] or t > z + .5 * height:
                bad.append((round(x, 2), round(y, 2), t))
    assert not bad, f"{name} (foot {FEET[name]:.2f}, floor {z}): {bad[:4]}"
    door = L.local_xy(cx, cy, yaw, 0, -d / 2 - .15)
    assert abs(L.top_z(*door) - z) < .12, (name, z, L.top_z(*door))


@pytest.mark.parametrize("what,xy,margin", [("the chorten", L.CHORTEN, COURT_MARGIN), ("the stable yak", L.YAK_STABLE, COURT_MARGIN),
                                            ("the herder's spot", L.HERDER_SPOT, 0.5)]
                         + [(f"stall {k}", s, 0.5) for k, s in enumerate(L.STALLS)])
def test_courtyard_props_stand_on_the_courtyard(what, xy, margin):
    assert L.top_z(*xy) == L.COURT_Z, (what, xy, L.top_z(*xy))
    assert _drop_within(xy[0], xy[1], L.COURT_Z, margin) is None, what


def test_boulders_and_shrubs_are_bedded_and_do_not_hang_over_an_edge():
    bad = []
    for kind, x, y, z, w, d, h, hd in L.DECOR:
        around = [L.top_z(*p) for p in L.rect_poly(x, y, w, d, hd)]
        if None in around or not z - 1e-3 <= L.top_z(x, y) < z + .5 * h:
            bad.append((kind, x, y, z, L.top_z(x, y), h))
    assert not bad, bad
    assert len(L.DECOR) >= 35, len(L.DECOR)          # the scatter still fills the village


def test_prayer_wheels_and_walls_stand_on_the_ground():
    off = [(k, w) for k, w in enumerate(L.WHEELS) if not -.1 < w[2] - (.75 if w[5].endswith(" upper") else 0) - L.top_z(w[0], w[1]) < .1]
    assert not off, (len(off), off[:6])
    for x0, y0, z0, x1, y1, z1 in L.WALLS:
        for u in (0, .5, 1):
            z = L.top_z(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
            assert abs(z - (z0 + (z1 - z0) * u)) < .28, (x0, y0)            # each piece goes .3 m down and stands .5 m up
