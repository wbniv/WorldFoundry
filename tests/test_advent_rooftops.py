"""The painted tops of days 5, 9, 14 and 23, and the two faults found with them (2026-12-17): day 9's dark left tower top, and day 14's roof,
which vanished from the low side views."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, fronts, rooftops = level_modules.load('advent_24_buildings', 'layout', 'fronts', 'rooftops')


def solid(n, *keys):
    return [f for f in fronts.fit(n, *L.BODY[n][:3]).solid if f[1] in keys]


def normal(pts):
    a, b = [q - p for p, q in zip(pts[0], pts[1])], [q - p for p, q in zip(pts[0], pts[2])]
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def test_day_9_has_three_decks_that_all_face_up():
    decks = solid(9, 'deck')
    assert len(decks) == 3
    for pts, _, _ in decks:
        assert len(set(pts)) == len(pts), 'no corner twice'
        n = normal(pts)
        assert abs(n[2]) > .01 and abs(n[2]) / math.hypot(*n) > .999, 'its first three corners give a normal: without one it was shaded dark'
    w, d = L.BODY[9][:2]
    assert sum(area(pts) for pts, *_ in decks) == pytest.approx(w * d, rel=.06), 'the decks cover the house'


@pytest.mark.parametrize('n', (5, 9, 23))
def test_a_deck_keeps_to_its_own_part_of_the_picture(n):
    w, d, h, _ = L.BODY[n]
    if n == 9:
        points = [p for pts, *_ in solid(9, 'deck') for p in pts]
    else:
        r = fronts.soft(n, w, d, h).half(h) + fronts.CROWN_PROUD
        points = [(r * math.cos(math.tau * k / 16), r * math.sin(math.tau * k / 16), h) for k in range(16)]
    box = {5: (0, 0, .5, .5), 23: (.5, 0, 1, .5), 9: (0, .5, 1, 1)}[n]
    for u, v in rooftops.deck_uv(n, points):
        assert box[0] + .01 < u < box[2] - .01 and box[1] + .01 < v < box[3] - .01


def test_the_tiles_stay_in_the_rows_of_their_slope_and_meet_at_one_height_on_a_hip():
    roofs = fronts.pagoda_roofs(*L.BODY[14][:2])
    low = set()
    for pts, key, _ in solid(14, 'tile_low', 'tile_high'):
        roof = roofs[key == 'tile_high']
        uvs = rooftops.tile_uv(pts, roof)
        rows = [v * rooftops.PX for _, v in uvs]
        assert any(r0 - 1e-6 <= min(rows) and max(rows) <= r1 + 1e-6 for r0, r1 in rooftops.ROWS.values())
        assert all(0 < u < 1 for u, _ in uvs)
        low |= {round(roof.down(*p[:2]), 6) for p in pts}
    assert min(low) == 0 and max(low) == 1


def test_day_14_has_boards_under_its_eaves_all_round_but_the_back():
    w, d, h, _ = L.BODY[14]
    roof = fronts.pagoda_roofs(w, d)[0]
    boards = solid(14, 'eaves')
    assert all(way[2] < 0 for *_, way in boards)
    for x, y in [(x, -roof.b) for x in np.linspace(-roof.a, roof.a, 41)] + [(s * roof.a, y) for s in (-1, 1) for y in np.linspace(-roof.b, roof.b, 21)]:
        gap = min(abs(a[2] + (b[2] - a[2]) * t - roof.z_at(x, y)) for pts, *_ in boards for a, b in [pts[:2]]
                  for k in [0 if abs(a[0] - b[0]) > 1e-6 else 1] if min(a[k], b[k]) - 1e-6 <= (x, y)[k] <= max(a[k], b[k]) + 1e-6
                  and abs(a[1 - k] - (x, y)[1 - k]) < 1e-6 for t in [((x, y)[k] - a[k]) / (b[k] - a[k])])
        assert gap < .05, (x, y, gap)
    inner = [p for pts, *_ in boards for p in pts[2:]]
    assert all(abs(p[2] - h) < .02 and abs(p[0]) <= w / 2 + 1e-6 and abs(p[1]) <= d / 2 + 1e-6 for p in inner), 'they end on the wall'


def test_the_left_out_tiles_are_hidden_from_above():
    low, high = fronts.pagoda_roofs(*L.BODY[14][:2])
    kept = {tuple(p) for f in low.faces('k', under=high) for p in f[0]}
    for pts, *_ in low.faces('k'):
        if not all(tuple(p) in kept for p in pts):
            for p in pts:
                assert high.covers(*p) or tuple(p) in kept


def test_the_pictures_are_the_same_on_every_build_and_show_both_snow_and_roof():
    w, d = L.BODY[9][:2]
    decks = rooftops.decks((w / 2, d / 2, .2 * w), 2.4, 1.8)
    assert (decks == rooftops.decks((w / 2, d / 2, .2 * w), 2.4, 1.8)).all()
    tiles = rooftops.tiles(fronts.pagoda_roofs(*L.BODY[14][:2]), lambda v: .5 + .4 * v[2] / math.hypot(*v))
    half = rooftops.PX // 2
    for part in (decks[:half, :half], decks[:half, half:], decks[half:], tiles[slice(*rooftops.ROWS['front'])], tiles[slice(*rooftops.ROWS['high'])]):
        white = (part.min(-1) > .68).mean()
        assert .05 < white < .9, white
        assert part.std((0, 1)).max() > .08, 'not one plain colour'


def test_day_14s_walls_stay_under_its_tiles():
    w, d, h, _ = L.BODY[14]
    low = fronts.pagoda_roofs(w, d)[0]
    for f in np.linspace(-.5, .5, 41):
        assert low.z_at(f * w, -d / 2) > h + .01 and low.z_at(w / 2, f * d) > h + .01
