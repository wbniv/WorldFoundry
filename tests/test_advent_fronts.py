"""Fitted fronts (wflevels/advent_24_buildings/fronts.py): the geometry follows the painted outline and the plaque sits on the art."""
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'wflevels/advent_24_buildings'))
import fronts  # noqa: E402
import layout as L  # noqa: E402


def build(n):
    w, d, h, ph = L.BODY[n]
    return fronts.fit(n, w, d, h), (w, d, h, ph)


@pytest.mark.parametrize('n', sorted(fronts.KINDS))
def test_every_facade_face_has_uvs_in_the_art_and_points_in_the_box(n):
    fit, (w, d, h, _) = build(n)
    assert fit.facade
    for pts, uvs, normal in fit.facade:
        assert len(pts) == len(uvs) >= 3
        assert all(0 <= u <= 1 and 0 <= v <= 1 for u, v in uvs)
        assert all(abs(x) <= w / 2 + 1e-6 and -d / 2 - 1e-6 <= y <= d / 2 + 1e-6 and 0 <= z <= h + fit.rise + 0.02 for x, y, z in pts)


@pytest.mark.parametrize('n', sorted(fronts.KINDS))
def test_the_roof_rise_in_layout_matches_the_geometry(n):
    fit, (w, d, h, _) = build(n)
    assert math.isclose(fit.wall_h, h, abs_tol=0.02)
    assert math.isclose(L.ROOF_RISE[n], fit.rise, abs_tol=0.08)
    top = max(z for pts, *_ in fit.roof + fit.solid for _, _, z in pts)
    assert top <= h + fit.rise + 0.06


@pytest.mark.parametrize('n', sorted(fronts.KINDS))
def test_the_plaque_hangs_on_the_painted_medallion(n):
    fit, (w, d, h, ph) = build(n)
    assert math.isclose(ph, fronts.medallion_z(n, w, h), abs_tol=0.02)
    clear = fronts.MEDALLION[n][2] * w
    # the plaque covers the painted ring: its disc may be up to 1.6 times the clear radius, never more
    assert L.PLAQUE_R * 1.12 <= 1.6 * clear + 1e-6, 'the plaque disc is too big for the art\'s medallion'


def test_day_three_is_a_stepped_gable_in_front_of_a_gable_end_roof():
    fit, (w, d, h, _) = build(3)
    heights = sorted({round(z, 2) for pts, _, _ in fit.facade for _, _, z in pts})
    assert heights[-1] == pytest.approx(w, abs=0.01)                       # the finial reaches the top of the square art
    assert sum(1 for pts, _, _ in fit.facade if len(pts) == 4) >= 1 + len(fronts.STEPS_3)
    assert len(fit.roof) == 2 and all(o[0] != 0 for _, o in fit.roof)


def test_day_twenty_four_keeps_its_box_and_gets_a_real_gable_roof():
    fit, (w, d, h, _) = build(24)
    assert (w, h) == (9.0, 4.8)
    xs = [x for pts, _ in fit.roof for x, _, _ in pts]
    assert min(xs) < -w / 2 and max(xs) > w / 2                              # eaves overhang the walls
    assert max(z for pts, _ in fit.roof for _, _, z in pts) > h + 1.4        # the roof peaks over the wall


def test_day_seven_has_a_cross_gable_on_a_slate_roof():
    fit, (w, d, h, _) = build(7)
    assert any(len(pts) == 3 for pts, _, _ in fit.facade), 'the timber gable triangle'
    assert sum(1 for pts, _ in fit.roof if len(pts) == 3) == 2, 'the two cross-gable slopes'
    ridge = max(z for pts, _ in fit.roof for _, _, z in pts)
    assert ridge == pytest.approx(w, abs=0.01)


def test_window_relief_stays_shallow_on_the_wall_and_inside_the_budget():
    import json
    table = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())
    total = 0
    for n in range(1, 25):
        if n in (5, 20, 23):
            continue
        w, d, h, _ = L.BODY[n]
        rects = fronts.window_rects(n, w, h, table[str(n)])
        for x0, x1, z0, z1 in rects:
            assert abs(x0) <= w / 2 and abs(x1) <= w / 2 and 0.15 <= z0 < z1 <= h - 0.1
        faces = fronts.relief(rects, -d / 2)
        assert all(-d / 2 - 0.13 <= y <= -d / 2 + 1e-9 for pts, _ in faces for _, y, _ in pts), 'relief must stay within 0.12 m of the wall'
        total += 2 * len(faces)
    assert 5000 <= total <= 11000, total          # the plan's budget for window relief is about 10 000 triangles


def test_phase_three_landmarks_are_small_shallow_and_on_their_walls():
    w, d, h, _ = L.BODY[10]
    tex, plain = fronts.awning(w, h, -d / 2)
    pts = [p for face, *_ in tex + plain for p in face]
    assert max(abs(x) for x, _, _ in pts) <= w / 2 + 1e-6
    assert min(y for _, y, _ in pts) >= -d / 2 - fronts.AWNING['proj'] - 1e-6        # projects 0.95 m at most
    assert all(0 < u < 1 and 0 < v < 1 for _, uvs, _ in tex for u, v in uvs)
    assert any(len(face) == 4 for face, *_ in tex) and len(tex) == 1 + 4 * fronts.AWNING['lobes']
    w, d, h, _ = L.BODY[14]
    skirts = fronts.pagoda_skirts(w, -d / 2)
    assert min(y for pts, _, _ in skirts for _, y, _ in pts) >= -d / 2 - 0.46            # 0.45 m deep
    assert 2 * len(skirts) <= 400
    w, d, h, _ = L.BODY[7]
    extras = fronts.tudor_extras(w, d, h, -d / 2)
    assert min(y for pts, _, _ in extras for _, y, _ in pts) >= -d / 2 - 0.6             # the hood stands 0.55 m out
    assert sum(len(pts) - 2 for pts, _, _ in extras) <= 120


def test_the_plinth_is_low_shallow_and_snowy_on_top():
    w, d, h, _ = L.BODY[3]
    faces = fronts.plinth(w, d, -d / 2)
    assert max(z for pts, _ in faces for _, _, z in pts) == pytest.approx(fronts.PLINTH_H)
    assert min(y for pts, _ in faces for _, y, _ in pts) == pytest.approx(-d / 2 - fronts.PLINTH_OUT)
    assert sum(1 for _, o in faces if o == (0, 0, 1)) == 3, 'the tops that take the snow'


def test_the_yaw_is_small_seeded_and_does_not_touch_the_cylinders():
    import random
    src = (ROOT / 'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
    assert 'YAW_MAX_DEG = 0.8' in src and 'random.Random(7919 * n)' in src and 'n in (5, 20, 23)' in src
    angles = [random.Random(7919 * n).uniform(-0.8, 0.8) for n in range(1, 25)]
    assert all(abs(a) <= 0.8 for a in angles) and len({round(a, 3) for a in angles}) == 24


def test_day_thirteen_is_a_gothic_front_with_a_gable_tip_pinnacles_and_a_hip_roof_behind():
    import json
    fit, (w, d, h, ph) = build(13)
    assert fronts.KINDS[13] == 'gothic' and h == pytest.approx((1 - fronts.GOTHIC_WALL_V) * w, abs=0.01)
    tris = [pts for pts, _, _ in fit.facade if len(pts) == 3]
    # the gable tip, the finial's point, a spire for each of the four buttress pinnacles and a point for each of the eight small ones
    assert len(tris) == 1 + 1 + len(fronts.GOTHIC_BIG) + len(fronts.GOTHIC_SMALL)
    assert max(z for pts, _, _ in fit.facade for _, _, z in pts) == pytest.approx(w, abs=0.01)      # the finial reaches the top of the art
    assert len(fit.roof) == 5, 'the four slopes and the flat top of the hip roof'
    table = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())
    assert len(fronts.window_rects(13, w, h, table['13'])) >= 20, 'the window relief stays on the shorter wall'
