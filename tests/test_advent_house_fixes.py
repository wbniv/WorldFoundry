"""The corrections of 2026-12-17 (docs/plans/2026-12-03-advent-building-detail.md): doors on their painted rings, lit windows without patches, the
windmill's plaque, the round tower's battlements, day 7's dormers, brown side walls, arched frames and the copper roof."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / 'wflevels/advent_24_buildings'
sys.path.insert(0, str(ROOT / 'tests'))
import level_modules  # noqa: E402

L, fronts, sides, buildings, lit_glass, copper, candles = level_modules.load('advent_24_buildings', 'layout', 'fronts', 'sides', 'buildings', 'lit_glass', 'copper', 'candles')
GENERATOR = (LEVEL / 'blender_create_advent_24_buildings.py').read_text()
PAIRS = {int(n): (a, b) for n, a, b in re.findall(r"^    (\d+): \('([^']+\.png)', '([^']+\.png)'\)", GENERATOR, re.M)}
WINDOWS = json.loads((LEVEL / 'windows.json').read_text())


def art(name, size=256, blur=0):
    im = Image.open(LEVEL / 'textures/src' / name).convert('RGB').resize((size, size), Image.BILINEAR if size == 256 else Image.LANCZOS)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im, dtype=np.float32) / 255


# ---- the doors and the painted rings

# where to start looking (u, v), and how big a colour step is the ring and not the stone's own grain
RINGS = {2: (.5, .47, .1), 4: (.5, .43, .07), 6: (.5, .465, .1), 7: (.5, .415, .1), 10: (.5, .27, .07), 12: (.5, .43, .1), 13: (.5, .44, .1),
         15: (.5, .35, .1), 17: (.5, .37, .05), 19: (.5, .25, .07)}
LOWERED = {2: .07}          # Will had day 2 lowered "a little", by 0.25 m: that puts it on the fitted circle, 0.08 m above the middle of its oval blank


def ring(n, u, v, step):
    """The painted ring round (u, v): rays from the middle to the first colour step, and the circle most of them agree on. (u, v, radius), in parts of the art."""
    size, blank = 1024, art(PAIRS[n][0], 1024, 2)
    cx, cy = u * size, v * size
    for _ in range(4):
        hits = []
        for k in range(240):
            dx, dy = math.cos(math.tau * k / 240), math.sin(math.tau * k / 240)
            r = np.arange(20, 260)
            ray = blank[np.clip(cy + r * dy, 0, size - 1).astype(int), np.clip(cx + r * dx, 0, size - 1).astype(int)]
            for q in range(9, len(ray)):
                if np.abs(ray[q] - np.median(ray[max(0, q - 14):q - 3], 0)).max() > step:
                    hits.append((cx + r[q] * dx, cy + r[q] * dy))
                    break
        p = np.array(hits)
        keep = np.ones(len(p), bool)
        for _ in range(12):
            a, *_ = np.linalg.lstsq(np.c_[2 * p[keep], np.ones(keep.sum())], (p[keep] ** 2).sum(1), rcond=None)
            radius = math.sqrt(a[2] + a[0] ** 2 + a[1] ** 2)
            error = np.abs(np.hypot(p[:, 0] - a[0], p[:, 1] - a[1]) - radius)
            keep = error < max(4, np.quantile(error, .6))
        cx, cy = a[0], a[1]
    return cx / size, cy / size, radius / size


@pytest.mark.parametrize('n', sorted(RINGS))
def test_the_door_hangs_on_its_painted_ring(n):
    """Will, 2026-12-17: "day 6 door is mis-aligned", "same for day 12, a bit too high", "same for day 19". Measured in the art itself, not from
    fronts.MEDALLION, which is what was wrong."""
    w, d, h, ph = L.BODY[n]
    u, v, _ = ring(n, *RINGS[n])
    assert abs(u - .5) * w < .1
    assert abs(ph - fronts.z_of_v(n, w, fronts.fit(n, w, d, h).wall_h, v)) < .1, (n, 'metres off', ph - fronts.z_of_v(n, w, h, v))


@pytest.mark.parametrize('n, old', [(6, 4.56), (12, 4.64), (19, 7.2), (2, 3.48)])
def test_the_measurement_finds_the_doors_that_were_too_high(n, old):
    w, _, h, _ = L.BODY[n]
    assert old - fronts.z_of_v(n, w, h, ring(n, *RINGS[n])[1]) > .1


def test_the_station_clock_is_inside_its_ring():
    w, _, h, ph = L.BODY[12]
    u, v, radius = ring(12, .5, .155, .1)
    z, clock_r = fronts.z_of_v(12, w, h, fronts.CLOCK_12[0]), fronts.CLOCK_12[1]
    assert math.hypot((u - .5) * w, z - fronts.z_of_v(12, w, h, v)) + clock_r <= radius * w + .03
    assert z - clock_r > ph + L.PLAQUE_R * 1.18, 'and clear of the door'


# ---- the windmill's plaque

def test_the_windmills_plaque_is_clear_of_the_painted_door_the_windows_and_the_sails():
    w, d, h, ph = L.BODY[20]
    rim = L.PLAQUE_R * 1.18
    painting = art(PAIRS[20][0])
    door_top = (1 - .695) * h                                                 # the row where the stones over the painted door end (test below)
    assert ph - rim > door_top
    assert ph + rim < h + buildings.WINDMILL_HUB_DZ - 2.7, 'the sails hang 2.7 m from the hub'
    for u0, v0, u1, v1 in WINDOWS['20']:
        x0, x1 = (w / 2 * math.sin(math.pi * (u - .5)) for u in (u0, u1))      # the painting goes round half the tower
        dx, dz = max(x0, -x1, 0), max((1 - v1) * h - ph, ph - (1 - v0) * h, 0)
        assert math.hypot(dx, dz) > rim, (u0, v0)
    white = painting[int(.60 * 256):int(.66 * 256), 118:138].mean()
    stones = painting[int(.71 * 256):int(.74 * 256), 118:138].mean()
    assert white > stones + .12, 'the white wall ends and the stone arch starts between these rows'


# ---- lit windows

def glow(n):
    """The painted pair, and the pixels inside the traced windows that are clearly lit in the lit one."""
    unlit, lit = (art(name) for name in PAIRS[n])
    inside, near = np.zeros((256, 256), bool), np.zeros((256, 256), bool)
    for u0, v0, u1, v1 in WINDOWS[str(n)]:
        inside[int(v0 * 256):int(v1 * 256) + 1, int(u0 * 256):int(u1 * 256) + 1] = True
        near[max(0, int(v0 * 256) - 6):int(v1 * 256) + 6, max(0, int(u0 * 256) - 5):int(u1 * 256) + 5] = True
    return unlit, lit, inside & (lit[..., 0] - unlit[..., 0] > .25) & (lit[..., 0] > lit[..., 2] * 1.4), near


def widest(holes):
    """The side of the largest square that fits in the holes: a patch is wide both ways, a glazing bar or a curtain's fold is not."""
    side = 0
    while holes.any():
        side += 1
        holes = holes[1:, 1:] & holes[:-1, 1:] & holes[1:, :-1] & holes[:-1, :-1]
    return side


@pytest.mark.parametrize('n', range(1, 25))
def test_a_lit_window_has_no_unlit_patches(n):
    """Will's close-ups of 2026-12-17 showed blue patches in the lit glass."""
    unlit, lit, bright, _ = glow(n)
    holes = bright & ~lit_glass.glass(unlit, lit)
    assert holes.sum() <= .1 * bright.sum() and widest(holes) <= 4, (n, holes.sum() / bright.sum(), widest(holes))


def test_the_old_rule_had_patches():
    bad = []
    for n in range(1, 25):
        unlit, lit, bright, _ = glow(n)
        holes = bright & ~((unlit.max(-1) < .32) & (lit[..., 0] > lit[..., 2] * 1.15) & (lit[..., 0] > unlit[..., 0] + .035))
        if holes.sum() > .1 * bright.sum() or widest(holes) > 4:
            bad.append(n)
    assert {2, 4, 6, 9, 12, 15, 17} <= set(bad), bad


@pytest.mark.parametrize('n', range(1, 25))
def test_only_windows_light(n):
    """Blue doors, the painted evening sky, snow and blue stone are as cold as glass, but the lit painting does not warm them."""
    unlit, lit, _, near = glow(n)
    dark = unlit.max(-1) < lit_glass.DARK
    added = lit_glass.glass(unlit, lit) & ~dark & ~near
    shop = {10: 260, 11: 220}                                                 # the shop windows, which windows.json leaves out
    assert added.sum() <= shop.get(n, 20), (n, added.sum())


def test_the_side_walls_light_by_the_same_rule():
    assert GENERATOR.count('lit_glass.light(') == 1 and ".32" not in re.sub(r'^\s*#.*$', '', GENERATOR[GENERATOR.index('lit_glass.light('):][:400], flags=re.M)
    assert "'SideLit', 'Lit'" in GENERATOR, 'a side wall shows the same lit texture as its front'


# ---- day 5: round battlements

def test_the_battlements_are_a_ring_on_the_towers_own_sides():
    w, d, h, _ = L.BODY[5]
    so = fronts.soft(5, w, d, h)
    painted, plain = fronts.crown(so, h)
    r = so.half(h)
    for pts, *_ in painted + plain:
        for x, y, z in pts:
            assert h - 1e-9 <= z <= h + fronts.CROWN_WALL + fronts.CROWN_MERLON + 1e-9, 'it sits on the top edge'
            assert math.hypot(x, y) <= r + .02, 'nothing hangs over'
    foot = [p for pts, _, _ in painted for p in pts if p[2] == h]
    assert foot and all(0 < math.hypot(x, y) - r <= .02 for x, y, _ in foot), 'flush with the painting on the tower: no gap'
    angles = [math.degrees(math.atan2(x, -y)) % 22.5 for x, y, _ in foot]
    assert all(min(a, 22.5 - a) < 1e-6 for a in angles), "the corners are the tower's"
    tops = [pts for pts, _ in plain if min(p[2] for p in pts) > h + fronts.CROWN_WALL + .1]
    middles = sorted(math.degrees(math.atan2(sum(p[0] for p in t), -sum(p[1] for p in t))) % 360 for t in tops)
    assert len(tops) == 8 and all(b - a == pytest.approx(45) for a, b in zip(middles, middles[1:])), 'evenly spaced merlons'


def test_the_battlements_stone_has_the_towers_scale():
    w, d, h, _ = L.BODY[5]
    so = fronts.soft(5, w, d, h)
    painted, _ = fronts.crown(so, h)
    for pts, uvs, out in painted:
        assert all(0 <= u <= 1 and 0 < v < 1 for u, v in uvs)
        (za, va), (zb, vb) = ((p[2], uv[1]) for p, uv in (max(zip(pts, uvs), key=lambda q: q[0][2]), min(zip(pts, uvs), key=lambda q: q[0][2])))
        assert (za - zb) / (vb - va) == pytest.approx(h), 'up the wall'
        if math.hypot(*pts[0][:2]) == pytest.approx(math.hypot(*pts[1][:2])) and math.hypot(*pts[0][:2]) > so.half(h):
            assert abs(uvs[1][0] - uvs[0][0]) == pytest.approx(1 / 8), 'round the tower: the painting covers eight of its sixteen sides'


def test_no_camera_sees_the_faces_the_battlements_leave_out():
    """The four left out face within 18 degrees of straight back; the camera never gets further round than STEER_AZ_MAX."""
    w, d, h, _ = L.BODY[5]
    painted, _ = fronts.crown(fronts.soft(5, w, d, h), h)
    assert len(painted) == 16 + 3 * 8 - 4
    x, y, z = L.building_origin(5)
    reach = 2 * math.pi * L.STEER_AZ_MAX
    for k in range(-20, 21):
        turn = reach * k / 20
        eye = (L.ORBIT_R * math.sin(turn), L.WIDE_LOOK[1] - L.ORBIT_R * math.cos(turn))
        for deg in (162, 168.75, 180, 191.25, 198):
            out = math.sin(math.radians(deg)), -math.cos(math.radians(deg))
            assert (eye[0] - x - out[0] * 2.5) * out[0] + (eye[1] - y - out[1] * 2.5) * out[1] < 0


def test_no_camera_sees_the_side_the_forest_trees_leave_out():
    """They paid for the round arches. Every eye: the steering's whole arc, and each door's close-up."""
    reach = 2 * math.pi * L.STEER_AZ_MAX
    eyes = [(L.ORBIT_R * math.sin(reach * k / 20), L.WIDE_LOOK[1] - L.ORBIT_R * math.cos(reach * k / 20), L.WIDE_EYE[2]) for k in range(-20, 21)]
    for n in range(1, 25):
        c = L.plaque_centre(n)
        for deg in (-L.CLOSE_ARC_DEG, 0, L.CLOSE_ARC_DEG):
            t, (ox, oy, oz) = math.radians(deg), L.CLOSE_OFFSET
            eyes.append((c[0] + ox * math.cos(t) - oy * math.sin(t), c[1] + ox * math.sin(t) + oy * math.cos(t), c[2] + oz))
    assert candles.FOREST_HIDDEN == (1,)
    for tree in candles.forest():
        x, y, z = tree['base']
        for dz, r, h in tree['tiers']:
            side = r * math.cos(math.pi / 6)                                   # the middle of side 1 is this far behind the trunk
            for ex, ey, ez in eyes:
                assert (ey - y - side) * h + (ez - z - dz) * side < 0


# ---- day 7's dormers

def test_day_sevens_dormers_wear_their_own_painting_and_light_up():
    w, d, h, _ = L.BODY[7]
    painted, lit = fronts.dormers(w, d, h)
    assert len(painted) == 2 * 5 and len(lit) == 2
    assert not [1 for pts, _, o in fronts.tudor_extras(w, d, h, -d / 2) if max(p[2] for p in pts) > h + .2], 'no plain dormers are left'
    for (pts, uvs, _), box in zip([f for f in painted if len(f[0]) == 5], fronts.DORMER_WINDOWS):
        across, along = pts[1][0] - pts[0][0], uvs[1][0] - uvs[0][0]
        assert across / along == pytest.approx(w) and (pts[3][2] - pts[0][2]) / (uvs[0][1] - uvs[3][1]) == pytest.approx(w), 'at the scale of the art'
        assert uvs[0][0] < box[0] and box[2] < uvs[1][0] and uvs[2][1] < box[1] and box[3] < uvs[0][1], 'the window is in the front'
        traced = [r for r in WINDOWS['7'] if box[0] - .01 < r[0] and r[2] < box[2] + .01 and r[3] < .285]
        assert len(traced) == 2, 'both casements light'
    for (pts, uvs, o), front in zip(lit, [f for f in painted if len(f[0]) == 5]):
        assert .004 <= front[0][0][1] - pts[0][1] <= .02
        for (x, _, z), (u, v) in zip(pts, uvs):
            assert x == pytest.approx((u - .5) * w) and z - pts[0][2] == pytest.approx((uvs[0][1] - v) * w)


def test_the_dormers_cheeks_and_roofs_end_on_the_slope():
    w, d, h, _ = L.BODY[7]
    slope = lambda y: h + (w - h) / (d / 2) * (y + d / 2)
    painted, _ = fronts.dormers(w, d, h)
    for pts, _, o in painted:
        back = max(pts, key=lambda p: p[1])
        if back[1] > pts[0][1]:
            assert back[2] - slope(back[1]) == pytest.approx(0, abs=.04)


# ---- brown side walls

def test_the_timber_houses_sides_are_brown_like_their_fronts():
    """Will, 2026-12-17: "brown side wall, not blue-grey" (days 1, 18 and 24)."""
    assert {*sides.PLANKS, *sides.TINTS} == {1, 18, 24}
    for n, ((u0, v0, u1, v1), rows) in sides.PLANKS.items():
        boards = art(PAIRS[n][0])[int(v0 * 256):int(v1 * 256), int(u0 * 256):int(u1 * 256)]
        red, _, blue = boards.mean((0, 1))
        assert red > 1.3 * blue, 'brown'
        for a, b, c, e in WINDOWS[str(n)]:
            assert min(c, u1) <= max(a, u0) or min(e, v1) <= max(b, v0), 'the boards hold no window'
        w, d, h, _ = L.BODY[n]
        fit = fronts.fit(n, w, d, h) if n in fronts.KINDS else fronts.box(n, w, d, h)
        so = fit.soft
        for s in (-1, 1):
            faces = sides.planks(n, so, fit.wall_h, s)
            assert len(faces) == rows * sides.COURSE_REPEATS
            assert max(p[2] for pts, *_ in faces for p in pts) == pytest.approx(fit.wall_h)
            panels = sides.side(n, so, fit.wall_h, WINDOWS[str(n)], s)
            off = lambda pts: min(s * x - so.half(z) for x, _, z in pts)
            assert max(off(pts) for pts, *_ in faces) + .0039 <= min(off(pts) for pts, _, o in panels.textured if o[0]), 'the windows stand in front'
            for pts, uvs, _ in faces:
                stretch = (math.dist(pts[0], pts[1]) / abs(uvs[1][0] - uvs[0][0])) / (math.dist(pts[0], pts[3]) / abs(uvs[3][1] - uvs[0][1]))
                assert .5 < stretch < 2, (n, stretch)
    u0, v0, u1, v1 = sides.TINTS[18]
    red, _, blue = art(PAIRS[18][0])[int(v0 * 256):int(v1 * 256) + 1, int(u0 * 256):int(u1 * 256)].mean((0, 1))
    assert red > 1.2 * blue, "day 18's dye is its beams' brown"


# ---- arched frames (19, 21)

def test_only_days_19_and_21_have_round_frames_and_they_follow_the_glass():
    assert set(fronts.ROUND) == {19, 21}
    for n in range(1, 25):
        if n in (5, 20, 23):
            continue
        w, d, h, _ = L.BODY[n]
        shapes = fronts.window_shapes(n, w, h, WINDOWS[str(n)])
        assert ({head for _, head in shapes} == {'round'}) == (n in fronts.ROUND), n
    for n, (_, bulge) in fronts.ROUND.items():
        w, d, h, _ = L.BODY[n]
        for (x0, x1, z0, z1), head in fronts.window_shapes(n, w, h, WINDOWS[str(n)]):
            faces = fronts.relief([(x0, x1, z0, z1)], -d / 2, [head], bulge)
            pts = [p for f, _ in faces for p in f]
            assert max(p[2] for p in pts) <= z1 + fronts.RELIEF_FRAME * 1.6 + 1e-6
            corner = [p for p in pts if p[2] > z1 - .02 and abs(p[0] - (x0 + x1) / 2) > .42 * (x1 - x0)]
            assert not corner, 'no square corners'


# ---- day 17's copper roof

def roof17():
    w, d, h, _ = L.BODY[17]
    faces = [pts for pts, key, _ in fronts.fit(17, w, d, h).solid if key == 'glass']
    return faces


def test_the_copper_seams_run_down_every_slope_and_meet_on_the_hips():
    faces = roof17()
    assert len(faces) == 5
    for k, pts in enumerate(faces):
        uvs = fronts.copper_uv(k, pts)
        along = 1 if k in (2, 3) else 0
        for (p, (u, v)) in zip(pts, uvs):
            assert u == pytest.approx(.5 + p[along] / fronts.COPPER_M), 'a line of one u runs straight down the slope'
            assert 0 < u < 1 and 0 < v < 1
        lo, hi, pitch = fronts.copper_seams(k, pts)
        assert (hi - lo) / pitch == pytest.approx(round((hi - lo) / pitch)) and abs(pitch - fronts.COPPER_SEAM) < .03, 'a seam at both corners'
    # the first seam from the corner reaches the hip at about the same place on both slopes (the softened house's two insets differ by 5 cm)
    hip = math.dist(max(faces[0], key=lambda p: (p[0], -p[2])), max((p for p in faces[0] if p[2] > faces[0][0][2]), key=lambda p: p[0]))
    places = []
    for k, axis in ((0, 0), (3, 1)):
        values = sorted({round(p[axis], 6) for p in faces[k]})
        places.append(fronts.copper_seams(k, faces[k])[2] / (values[1] - values[0]) * hip)
    assert abs(places[0] - places[1]) < .1, places


def test_the_copper_stays_the_green_it_was():
    faces = roof17()
    greens = [(.66, .77, .74), (.5, .6, .56), (.36, .42, .4), (.36, .42, .4), (.6, .7, .66)]
    a = copper.painting(greens, faces)
    dark = [int(np.argmin(a[r0:r1, :, :].mean((0, 2)))) for r0, r1 in fronts.COPPER_ROWS[:1]]
    lo, hi, pitch = fronts.copper_seams(0, faces[0])
    at = ((dark[0] + .5) / fronts.COPPER_PX - .5) * fronts.COPPER_M
    assert abs((at - lo) / pitch - round((at - lo) / pitch)) * pitch < .04, 'the darkest column is a seam'
    for green, (r0, r1) in zip(greens, fronts.COPPER_ROWS):
        band = a[r0:r1]
        assert np.abs(band.mean((0, 1)) - green).max() < .05, 'the same green from afar'
        assert .004 < band.std(0).mean() < .06, 'seams and streaks are faint'
    front = a[fronts.COPPER_ROWS[0][0]:fronts.COPPER_ROWS[0][1]]
    brown = (front[..., 0] > front[..., 1] - .02).mean()
    assert 0 < brown < .12, 'a few brown patches'
    assert (a == copper.painting(greens, faces)).all(), 'every build paints the same'


def test_the_shared_textures_that_are_seen_small_have_mipmaps():
    for level in ('advent_24_buildings', 'advent_24_buildings_screensaver'):
        flags = (ROOT / 'wflevels' / level / 'textile.flags').read_text()
        for name in ('copper', 'woodsides', 'millcap', 'terracestone', 'snowyroofs', 'roofdecks', 'rooftiles'):
            assert name + '.tga' in flags, (level, name)
