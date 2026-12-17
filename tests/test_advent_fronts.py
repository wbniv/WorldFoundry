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
    if n == 3:                                    # a row of three houses: the art is squeezed across each, and the plaque stays on the middle one
        assert math.isclose(ph, fronts.medallion_z(n, fronts.ART_3, h), abs_tol=0.02)
        assert 2 * L.PLAQUE_R * 1.12 <= w / fronts.HOUSES_3, 'the plaque disc is wider than the house it hangs on'
        return
    assert math.isclose(ph, fronts.medallion_z(n, w, h), abs_tol=0.02)
    clear = fronts.MEDALLION[n][2] * w
    # the plaque covers the painted ring: its disc may be up to 1.6 times the clear radius, never more
    assert L.PLAQUE_R * 1.12 <= 1.6 * clear + 1e-6, 'the plaque disc is too big for the art\'s medallion'


def test_day_three_is_a_stepped_gable_in_front_of_a_gable_end_roof():
    fit, (w, d, h, _) = build(3)
    heights = sorted({round(z, 2) for pts, _, _ in fit.facade for _, _, z in pts})
    assert heights[-1] == pytest.approx(fronts.ART_3, abs=0.01)            # the finial reaches the top of the square art
    assert sum(1 for pts, _, _ in fit.facade if len(pts) == 4) >= fronts.HOUSES_3 * (1 + len(fronts.STEPS_3))
    # a row of houses: each has two slopes and two caps on the wall tops
    assert len(fit.roof) == 4 * fronts.HOUSES_3 and sum(1 for _, o in fit.roof if o[0] != 0) == 2 * fronts.HOUSES_3


def test_day_twenty_four_keeps_its_box_and_gets_a_real_gable_roof():
    fit, (w, d, h, _) = build(24)
    assert (w, h) == (9.0, 4.8)
    xs = [x for pts, _ in fit.roof for x, _, _ in pts]
    assert min(xs) < -w / 2 and max(xs) > w / 2                              # eaves overhang the walls
    assert max(z for pts, _ in fit.roof for _, _, z in pts) > h + 1.4        # the roof peaks over the wall


def test_day_seven_has_a_cross_gable_on_a_slate_roof():
    fit, (w, d, h, _) = build(7)
    assert any(len(pts) == 3 for pts, _, _ in fit.facade), 'the timber gable triangle'
    assert sum(1 for pts, key, _ in fit.solid if len(pts) == 3 and key == 'slate') == 2, 'the two cross-gable slopes, plain slate (edge-on: the texture aliased)'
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


def test_day_thirteens_windows_have_pointed_frames_inside_the_boxed_ones():
    import json
    table = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())
    w, d, h, _ = L.BODY[13]
    shapes = fronts.window_shapes(13, w, h, table['13'])
    rects, lancets = [r for r, _ in shapes], [lc for _, lc in shapes]
    assert len(lancets) >= 20 and all(lancets), 'every window is pointed; the glass of the arched doorway gets no frame (fronts.NO_FRAME)'
    w12, _, h12, _ = L.BODY[12]
    other = fronts.window_shapes(12, w12, h12, table['12'])
    assert not any(lc is True for _, lc in other), 'only the gothic front has lancets'
    boxed = fronts.relief(rects, -d / 2)
    pointed = fronts.relief(rects, -d / 2, lancets)
    assert len(boxed) < len(pointed) <= len(boxed) + 4 * len(rects)
    assert all(-d / 2 - 0.13 <= y <= -d / 2 + 1e-9 for pts, _ in pointed for _, y, _ in pts)
    # the frame never rises above the boxed frame's top, so it stays on the wall and clear of the roof
    top = max(z1 for _, _, _, z1 in rects) + fronts.RELIEF_FRAME * 1.6
    assert max(z for pts, _ in pointed for _, _, z in pts) <= top
    for (x0, x1, z0, z1), lc in shapes:
        if lc:
            apex = [pts for pts, _ in fronts.relief([(x0, x1, z0, z1)], -d / 2, [True]) if any(abs(px - (x0 + x1) / 2) < 1e-9 and pz > z1 for px, _, pz in pts)]
            assert apex, 'every pointed window has a head that meets at its centre line'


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
    faces = fronts.plinth(fronts.soft(3, w, d, h))
    assert max(z for pts, _ in faces for _, _, z in pts) == pytest.approx(fronts.PLINTH_H)
    assert min(y for pts, _ in faces for _, y, _ in pts) == pytest.approx(-d / 2 - fronts.PLINTH_OUT)
    assert sum(1 for _, o in faces if o == (0, 0, 1)) == 5, 'the tops that take the snow: front, two bevels, two sides'


def test_the_yaw_is_small_seeded_and_does_not_touch_the_cylinders():
    import random
    src = (ROOT / 'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
    assert 'YAW_MAX_DEG = 0.8' in src and 'random.Random(7919 * n)' in src and 'n in (5, 20, 23)' in src
    angles = [random.Random(7919 * n).uniform(-0.8, 0.8) for n in range(1, 25)]
    assert all(abs(a) <= 0.8 for a in angles) and len({round(a, 3) for a in angles}) == 24


def test_day_thirteen_is_fitted_to_the_art_and_its_skyline_follows_the_painted_one():
    """Day 13 (gothic hall): the face is the art's own proportion, the modelled skyline (parapet, pinnacles, finials and the
    gable finial) follows the painted one traced by trace_outline.py, and the crenellated blocks are gone."""
    import json
    fit, (w, d, h, _) = build(13)
    assert fronts.KINDS[13] == 'gothic_gable'
    # the art is square (1254 x 1254), so the face must be uniform scale: every facade vertex maps back to its UV with the
    # same metres per unit in u and in v (no squash, no stretch), and the face is as tall as it is wide where the art reaches
    for pts, uvs, _ in fit.facade:
        for (x, y, z), (u, v) in zip(pts, uvs):
            assert x == pytest.approx((u - 0.5) * w, abs=1e-6) and z == pytest.approx((1 - v) * w, abs=1e-6)
    top_v = min(v for _, uvs, _ in fit.facade for _, v in uvs)
    assert max(z for pts, _, _ in fit.facade for _, _, z in pts) / w == pytest.approx(1 - top_v, abs=1e-6)
    assert top_v <= 0.01, 'the gable finial reaches the top of the art'
    # the modelled skyline against the painted one: mean and 90th-percentile error in art units (1.0 = the face width)
    trace = json.loads((ROOT / 'wflevels/advent_24_buildings/outlines.json').read_text())['13']
    cols = trace['columns']
    err = sorted(abs(fronts.gothic_envelope((k + .5) / cols) - t) for k, t in enumerate(trace['top_v']))
    mean, p90 = sum(err) / cols, err[int(0.9 * cols)]
    flat = sum(abs(fronts.GOTHIC_13['parapet_v'] - t) for t in trace['top_v']) / cols
    assert mean <= 0.01 and p90 <= 0.025, (mean, p90)
    assert mean < 0.5 * flat, 'the pinnacles and the gable must follow the art, not just the parapet line'
    # every piece is convex (counter-clockwise seen from the front) with a level base edge, so its extrusion is closed
    for poly, depth in fronts.gothic_pieces():
        assert poly[0][1] == poly[1][1] and max(v for _, v in poly) <= fronts.GOTHIC_13['parapet_v']
        p = [(u, -v) for u, v in poly]                                    # z up
        n = len(p)
        for i in range(n):
            (x0, y0), (x1, y1), (x2, y2) = p[i], p[(i + 1) % n], p[(i + 2) % n]
            assert (x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1) > 0, poly
        assert 0 < depth * w <= 0.35
    # the slate the art paints above the parapet is a real hip roof, rising behind the front plane
    assert len(fit.roof) == 5 and min(z for pts, _ in fit.roof for _, _, z in pts) == pytest.approx(fit.wall_h, abs=1e-6)
    assert max(z for pts, _ in fit.roof for _, _, z in pts) == pytest.approx(fit.wall_h + fronts.GOTHIC_13['roof_rise'])
    # the triangle budget: the old box and crenellations were about 60 triangles; the fitted front may spend a few hundred
    tris = sum(len(pts) - 2 for pts, *_ in fit.facade + fit.solid + fit.roof)
    assert tris <= 300, tris


# Days revised with day 13's method (plan, "Day 13" and "The remaining fronts"): uniform scale, and the painted skyline traced
# by trace_outline.py into outlines.json and followed by the modelled one.
REVISED = (3, 8, 12, 13, 17, 19)


@pytest.mark.parametrize('n', REVISED)
def test_a_revised_front_is_uniform_and_its_skyline_follows_the_traced_art(n):
    import json
    fit, (w, d, h, _) = build(n)
    for pts, uvs, normal in fit.facade:
        if tuple(normal) != (0, -1, 0):
            continue                                                       # a painted slope (7's slate) is not on the front plane
        for (x, y, z), (u, v) in zip(pts, uvs):
            if n == 3:         # three houses, each the art squeezed across to a third of the footprint (row_xscale), a house apart
                hw, off = w / fronts.HOUSES_3, x - (u - 0.5) * fronts.ART_3 * fronts.row_xscale(w)
                assert min(abs(off - k * hw) for k in (-1, 0, 1)) < 0.02 and z == pytest.approx((1 - v) * fronts.ART_3, abs=0.02), (n, x, z, u, v)
                continue
            edge = fronts.SKY_EDGE.get(n, 0)                                # out here the art paints the sky beside the house: the wall goes on instead
            beside = edge and abs(x) >= (0.5 - edge) * w - 1e-9 and min(u, 1 - u) == pytest.approx(edge)
            assert (beside or x == pytest.approx((u - 0.5) * w, abs=0.02)) and z == pytest.approx((1 - v) * w, abs=0.02), (n, x, z, u, v)
    trace = json.loads((ROOT / 'wflevels/advent_24_buildings/outlines.json').read_text())[str(n)]
    cols = trace['columns']
    trim = fit.soft.lean(h) / w                                             # the walls lean in: this much of the art is trimmed at each end of the top
    err = sorted(abs(fronts.painted_envelope(fit, (k + .5) / cols) - t) for k, t in enumerate(trace['top_v']) if trim <= (k + .5) / cols <= 1 - trim)
    mean, p90 = sum(err) / len(err), err[int(0.9 * len(err))]
    assert len(err) >= cols - 6 and mean <= 0.01 and p90 <= 0.025, (n, mean, p90)


def test_day_fourteen_keeps_its_curved_roofs_and_their_silhouette_follows_the_traced_art():
    """Day 14 (option B, Will 2026-12-04): the 3D curved roofs stay and take the art's two-level silhouette."""
    import json
    fit, (w, d, h, _) = build(14)
    low, high = [sum(1 for _, key, _ in fit.solid if key == k) for k in ('tile_low', 'tile_high')]                      # two curved roofs, not plates
    assert high == 2 * 16 * 6 and 2 * 20 * 10 - 60 <= low < 2 * 20 * 10, 'only cells under the raised roof are left out'
    trace = json.loads((ROOT / 'wflevels/advent_24_buildings/outlines.json').read_text())['14']
    cols = trace['columns']
    err = sorted(abs(fronts.silhouette_envelope(fit, (k + .5) / cols, w) - t) for k, t in enumerate(trace['top_v']))
    mean, p90 = sum(err) / cols, err[int(0.9 * cols)]
    assert mean <= 0.01 and p90 <= 0.025, (mean, p90)


def test_day_threes_roof_is_steep_wholly_behind_the_stepped_front_and_capped():
    """Will, 2026-12-04: the roof went to the ends of the building at too shallow a slope and showed above the lower steps; it must be
    steeper, entirely behind the stepped front, and the wall tops it leaves open need caps. Day 3 is now a row of touching houses, each
    with its own roof."""
    fit, (w, d, h, _) = build(3)
    n_h, hw, xs = fronts.HOUSES_3, w / fronts.HOUSES_3, fronts.row_xscale(w)
    art = fronts.ART_3
    slopes = [(pts, normal) for pts, normal in fit.roof if len({round(z, 6) for _, _, z in pts}) > 1]
    assert len(slopes) == 2 * n_h
    centres = [(k - (n_h - 1) / 2) * hw for k in range(n_h)]

    def silhouette(x, cx):                                      # the top of the stepped plate over x for the house centred at cx
        best = h
        for vt, vb, u0, u1 in fronts.STEPS_3:
            if cx + (u0 - .5) * art * xs <= x <= cx + (u1 - .5) * art * xs:
                best = max(best, (1 - vt) * art)
        return best

    for cx in centres:
        mine = [(pts, nm) for pts, nm in slopes if all(abs(px - cx) < hw / 2 + 1e-9 for px, _, _ in pts)]
        assert len(mine) == 2
        for pts, (nx, ny, nz) in mine:
            run = max(abs(px - cx) for px, _, _ in pts)
            rise = max(z for _, _, z in pts) - min(z for _, _, z in pts)
            assert math.degrees(math.atan2(rise, run)) >= 40, 'steeper than the old 21 degrees'
        ridge = max(z for pts, _ in mine for _, _, z in pts)
        e = max(abs(px - cx) for pts, _ in mine for px, _, _ in pts)
        for pts, _ in mine:
            for px, _, pz in pts:
                assert pz <= silhouette(px, cx) - 0.05 or abs(pz - h) < 1e-9, (px, pz)
        for k in range(-34, 35):
            x = cx + k * hw / 70
            if abs(x - cx) <= e:
                roof_z = h + (ridge - h) * (1 - abs(x - cx) / e)
                assert roof_z <= silhouette(x, cx) - 0.05 + 1e-9, (x, roof_z, silhouette(x, cx))
    assert all(py >= -d / 2 + 0.3 - 1e-9 for pts, _ in fit.roof for _, py, _ in pts), 'nothing of the roof is in front of the plate'
    assert max(abs(px) for pts, _ in fit.roof for px, _, _ in pts) <= w / 2 + 1e-9, 'no overhang past the walls'
    # the wall tops outside the eaves are capped, flat at the eave height, out to the walls (and between the houses) over the full depth
    caps = [pts for pts, normal in fit.roof if normal == (0, 0, 1)]
    assert len(caps) == 2 * n_h
    assert sorted(min(px for px, _, _ in pts) for pts in caps)[0] == -fit.soft.half(h) and max(px for pts in caps for px, _, _ in pts) == fit.soft.half(h)
    assert all(len({round(z, 6) for _, _, z in pts}) == 1 and abs(pts[0][2] - h) < 0.02 for pts in caps)
    # and every house's back gable is closed
    back = [pts for pts, key, normal in fit.solid if normal == (0, 1, 0) and len(pts) == 3]
    assert len(back) == n_h and all(abs(max(z for _, _, z in b) - max(z for pts, _ in slopes for _, _, z in pts)) < 1e-9 for b in back)


def test_day_three_is_three_houses_each_forty_percent_of_the_old_width_and_touching():
    """Will, 2026-12-04: "that house is waaaaay too wide, make it 40% the current width and place 3 of them in a row together like
    touching (cuz rowhouse)"."""
    fit, (w, d, h, _) = build(3)
    assert fronts.HOUSES_3 == 3
    old_width = fronts.ART_3
    assert w / fronts.HOUSES_3 == pytest.approx(0.4 * old_width)
    fronts_ = [pts for pts, uvs, normal in fit.facade if len(pts) == 4 and uvs[0][1] == 1 and uvs[1][1] == 1]
    fronts_.sort(key=lambda p: min(x for x, _, _ in p))
    assert len(fronts_) == 5, 'three fronts, and the folds round the two bevelled corners'
    fronts_ = [fronts_[0] + fronts_[1], fronts_[2], fronts_[3] + fronts_[4]]          # an end house is its flat front and its fold
    spans = sorted((min(x for x, _, _ in p), max(x for x, _, _ in p)) for p in fronts_)
    assert all(b[0] == pytest.approx(a[1]) for a, b in zip(spans, spans[1:])), 'the houses touch'
    assert spans[0][0] == pytest.approx(-w / 2) and spans[-1][1] == pytest.approx(w / 2)
    assert all(hi - lo == pytest.approx(0.4 * old_width) for lo, hi in spans)
    assert L.BODY[3][0] == pytest.approx(3 * 0.4 * old_width)


def test_day_sevens_dormers_stand_low_enough_to_cover_the_painted_dormers_and_sit_on_the_slope():
    """Will, 2026-12-04: "day 7 roof has topology issues". The dormer boxes stood 0.7 m back on the slope, higher than the painted dormers, whose window
    frames showed under them. Each box's front now starts at or below the bottom of the painted window and its sides end on the slope."""
    import json
    w, d, h, _ = L.BODY[7]
    fy = -d / 2
    painted, _ = fronts.dormers(w, d, h)
    rate = (w - h) / (-fy)
    table = json.loads((ROOT / 'wflevels/advent_24_buildings/windows.json').read_text())['7']
    slope = [r for r in table if r[3] < 0.285]                      # the painted windows in the slate band, art v above the wall
    painted_bottom = max(r[3] for r in slope)                       # the lowest edge of a painted dormer window (largest v)
    t = (0.285 - painted_bottom) / 0.285
    y_painted, z_painted = fy + t * (-fy), h + t * (w - h)           # on the slope, at the painted window's bottom edge
    fronts_ = [pts for pts, _, out in painted if tuple(out) == (0, -1, 0)]
    assert len(fronts_) == 2
    for pts in fronts_:
        yf, zb = pts[0][1], pts[0][2]
        assert abs(zb - (h + rate * (yf - fy))) < 1e-6, 'the box front stands on the slope'
        assert yf <= y_painted + 1e-6 and zb <= z_painted + 1e-6, 'the box starts at or below the painted dormer window'
