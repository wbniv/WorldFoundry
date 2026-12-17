"""The fitted roofs' slates and eaves (Will, 2026-12-17: day 2's left slope was warped, day 1's overhang vanished from the side)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, fronts = level_modules.load('advent_24_buildings', 'layout', 'fronts')

DAYS = [n for n in fronts.KINDS]


def fitted(n):
    w, d, h, _ = L.BODY[n]
    return fronts.fit(n, w, d, h), w, d


def affine_in_plane(pts, uvs):
    """The largest error of the fourth corner's UV against the affine map the first three fix (0 for a face mapped without a kink)."""
    a, b, c = pts[0], pts[1], pts[2]
    e1, e2 = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    g11, g12, g22 = [sum(i * j for i, j in zip(x, y)) for x, y in ((e1, e1), (e1, e2), (e2, e2))]
    det = g11 * g22 - g12 * g12
    worst = 0.0
    for p, uv in zip(pts[3:], uvs[3:]):
        r = [q - s for s, q in zip(a, p)]
        r1, r2 = sum(i * j for i, j in zip(r, e1)), sum(i * j for i, j in zip(r, e2))
        s, t = (r1 * g22 - r2 * g12) / det, (r2 * g11 - r1 * g12) / det
        for k in (0, 1):
            worst = max(worst, abs(uvs[0][k] + s * (uvs[1][k] - uvs[0][k]) + t * (uvs[2][k] - uvs[0][k]) - uv[k]))
    return worst


@pytest.mark.parametrize('n', DAYS)
def test_slates_are_not_warped_on_any_face(n):
    fit, _, _ = fitted(n)
    for pts, _ in fit.roof:
        assert affine_in_plane(pts, fronts.slate_uv(pts, 2.0)) < 1e-6


def test_a_side_slope_has_its_rows_along_the_eaves():
    fit, _, _ = fitted(2)
    side = next(p for p, o in fit.roof if o[0] < 0)
    uvs = fronts.slate_uv(side, 2.0)
    low = min(p[2] for p in side)
    eave = [v for p, (_, v) in zip(side, uvs) if abs(p[2] - low) < 1e-6]
    assert len(eave) == 2 and eave[0] == pytest.approx(eave[1])      # both ends of the eave on one row of slates


def test_day_1_has_an_underside_to_each_slope():
    fit, w, d = fitted(1)
    under = fronts.soffits(fit.roof, fit.soft.w, d, fit.soft.sag)
    assert {o[0] > 0 for _, o in under} == {True, False} and all(o[2] < 0 for _, o in under)


def test_a_roof_inside_its_walls_needs_no_underside():
    assert fronts.soffits([([(-1, -1, 3), (1, -1, 3), (1, 0, 4), (-1, 0, 4)], (0, -.6, .8))], 2.0, 2.0, 0.0) == []


if __name__ == '__main__':
    for n in DAYS:
        fit, w, d = fitted(n)
        under = fronts.soffits(fit.roof, fit.soft.w, d, fit.soft.sag)
        if under:
            print(f'day {n}: {2 * len(under)} triangles')
