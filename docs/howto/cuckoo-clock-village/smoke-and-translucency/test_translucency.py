"""Tests for the smoke, cloud, snow and translucency resources (docs/howto/cuckoo-clock-village/smoke-and-translucency.md).

Run in the Linux container (never on the host):

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/smoke-and-translucency/test_translucency.py

Three groups: the checks and builders' own rules; the proof that they reproduce shipped villages exactly (Yule Lads'
Cove's chimney check and smoke, Cloudgate Gompa's smoke cards, smoke pose, cloud sea and snow, and the decal heights
of the Dutch village and Lantern Bridge); and the engine facts the sub-HOWTO states, read from the source.
"""
from __future__ import annotations

import random
import struct
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'wflevels' / 'clock_common'))
sys.path.insert(0, str(ROOT / 'tests'))
sys.path.insert(0, str(ROOT / 'scripts'))
from audit_face_hand import chunks, find_models  # noqa: E402
import translucency as TR  # noqa: E402
import zfight as Z  # noqa: E402
from clock_mesh import Mesh  # noqa: E402
import level_modules  # noqa: E402


def _same(a, b, tol=1e-12):
    assert len(a.faces) == len(b.faces) and a.colors == b.colors
    for fa, fb in zip(a.faces, b.faces):
        for i, j in zip(fa, fb):
            assert all(abs(x - y) <= tol for x, y in zip(a.vertices[i], b.vertices[j]))


# ---- the rules -----------------------------------------------------------------------------------------------------
def test_stacked_layers_add_up():
    assert TR.effective_opacity(.32, 2) == pytest.approx(.5376)          # the condo plan's "about 0.54"
    assert TR.effective_opacity(.42, 2) == pytest.approx(.6636)          # Gompa's two mist layers
    assert TR.effective_opacity(.55, 3) == pytest.approx(.908875)        # Gompa's three streak layers
    assert TR.effective_opacity(.5, 1) == .5


def test_coplanar_check_finds_a_cap_flush_with_its_stack_and_passes_the_fix():
    old = Mesh('old')
    old.box((-.18, -.18, 2.0), (.18, .18, 3.0), 'basalt')
    old.box((-.22, -.22, 2.92), (.22, .22, 3.0), 'dark')
    found = Z.coplanar_overlaps(old)
    assert len(found) == 1 and {found[0][2], found[0][3]} == {'basalt', 'dark'}
    new = Mesh('new')
    new.box((-.18, -.18, 2.0), (.18, .18, 2.96), 'basalt')               # the stack ends inside the cap
    new.box((-.22, -.22, 2.92), (.22, .22, 3.0), 'dark')
    assert Z.coplanar_overlaps(new) == []
    same = Mesh('same')                                                  # same colour: allowed
    same.box((-.18, -.18, 2.0), (.18, .18, 3.0), 'dark')
    same.box((-.22, -.22, 2.92), (.22, .22, 3.0), 'dark')
    assert Z.coplanar_overlaps(same) == []


def test_scene_check_uses_world_space_and_checks_matching_colours_and_undersides():
    panel, lintel = Mesh('panel'), Mesh('lintel')
    panel.face([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], 'gold')
    lintel.face([(0, 0, 0), (2, 0, 0), (2, 0, .07), (0, 0, .07)], 'ink')
    base = ('Tower', panel, (2, 0, 8))
    Z.check_scene([base, ('Bar', lintel, (2, 0, 9))])  # edge contact
    Z.check_scene([base, ('Bar', lintel, (2, .05, 8.91))])
    with pytest.raises(ValueError, match=r'Tower\[0\] gold and Bar\[0\] ink'):
        Z.check_scene([base, ('Bar', lintel, (2, 0, 8.91))])
    sill = Mesh('sill')
    sill.face([(0, 0, 0), (0, 1, 0), (1, 0, 0)], 'sand')
    with pytest.raises(ValueError, match='coplanar'):
        Z.check_scene([('A', sill, (0, 0, 0)), ('B', sill, (.1, .1, 0))])


def test_scene_check_clips_sloped_triangles_and_allows_opposite_normals():
    tile = Mesh('tile')
    points = [(0, 0, 0), (1, 0, 1), (0, 1, 0)]
    tile.face(points, 'ink')
    tile.face(points[::-1], 'ink')
    tile.face([(1, 1, 1), (0, 1, 0), (1, 0, 1)], 'ink')
    Z.check_scene([('Roof', tile, (0, 0, 0))])
    tile.face(points, 'ink')
    with pytest.raises(ValueError, match='coplanar'):
        Z.check_scene([('Roof', tile, (0, 0, 0))])


def test_stacked_check_flags_a_decal_a_centimetre_up_and_passes_three():
    water, decal = Mesh('water'), Mesh('decal')
    water.face([(0, 0, 0), (4, 0, 0), (4, 2, 0), (0, 2, 0)], 'water')
    decal.box((1, 1, .01), (1.4, 1.03, .015), 'ripple')
    assert Z.stacked_problems(Z.upward_faces(water), Z.upward_faces(decal))
    decal2 = Mesh('decal2')
    decal2.box((1, 1, .03), (1.4, 1.03, .035), 'ripple')
    assert Z.stacked_problems(Z.upward_faces(water), Z.upward_faces(decal2)) == []
    off = Mesh('off')                                                    # beside the water, not over it
    off.box((5, 1, .01), (5.4, 1.03, .015), 'ripple')
    assert Z.stacked_problems(Z.upward_faces(water), Z.upward_faces(off)) == []


def test_smoke_and_snow_motion_wrap_cleanly():
    for i in range(3):
        a = TR.smoke_pose(0.0, i, (0, 0, 0))
        b = TR.smoke_pose(3600.0, i, (0, 0, 0))
        assert a == pytest.approx(b, abs=1e-9)                           # 9 s divides the hour
    p = [TR.smoke_pose(s / 10, 0, (0, 0, 0))['opacity'] for s in range(90)]
    assert p[0] == 0 and max(p) == pytest.approx(.75, abs=.02) and p[-1] < .01
    for g in range(8):
        assert TR.snow_drop(0.0, g)[1] == pytest.approx(TR.snow_drop(13 * 31 * 36.0, g)[1], abs=1e-6)


# ---- the shipped villages, reproduced exactly ----------------------------------------------------------------------
def cove_smoke_alignment():
    """Measure the chimney end of the smoke in the shipped atlas and card UVs."""
    data = (ROOT / 'wflevels/iceland_cuckoo_village-standalone.iff').read_bytes()
    start = data.index(b'LVAS')
    end = start + 8 + struct.unpack_from('<I', data, start + 4)[0]
    perm, = [(a, b) for tag, _, a, b in chunks(data, start + 8, end) if tag == b'PERM']
    assets = {struct.unpack_from('<I', data, a)[0]: data[a + 4:b]
              for tag, _, a, b in chunks(data, *perm) if tag == b'ASS\0'}
    atlas, table = assets[0x01ffffff], assets[0x05ffffff]
    assert atlas[:3] == b'\0\0\2' and atlas[16] == 16 and table[:4] == b'rmuv'
    stride, = struct.unpack_from('<H', atlas, 12)
    texture = b'iceland-smoke.tga'
    count, = struct.unpack_from('<I', table, 8)
    entry, = [i for i in range(12, 12 + 48 * count, 48) if table.startswith(texture + b'\0', i)]
    x, y, width, height = struct.unpack_from('<4H', table, entry + 34)
    # Textile stores rows top first. Both bytes zero means transparent.
    for row in reversed(range(height)):
        offset = 18 + 2 * ((y + row) * stride + x)
        if any(atlas[offset:offset + 2 * width]):
            break
    else:
        pytest.fail('Smoke tile is entirely transparent')
    edge_v = (row + 1) / height

    cards = []
    for _, model in find_models(data, start, end):
        if texture not in model:
            continue
        vertices, = [model[a:b] for tag, _, a, b in chunks(model, 8, len(model)) if tag == b'VRTX']
        # Each vertex holds 16.16 UV, colour and XYZ. Check both crossed quads.
        endpoints = {(v / 65536, z / 65536) for v, z in struct.iter_unpack('<4xi12xi', vertices)}
        (top_v, top), (bottom_v, bottom) = sorted(endpoints)
        assert top_v < edge_v <= bottom_v and top > bottom
        scale = (top - bottom) / (bottom_v - top_v)
        assert abs(bottom + (bottom_v - edge_v) * scale) <= scale / height
        cards.append(bottom)
    return cards


def test_yule_lads_cove_houses_and_smoke_pass_and_its_smoke_uses_crossed_cards():
    L, S, M = level_modules.load('iceland_cuckoo_village', 'layout', 'scene', 'materials')
    models = S.build().models
    for name, (mesh, _, _) in models.items():
        if name.startswith(('House', 'Smoke')):
            assert Z.coplanar_overlaps(mesh) == [], name
    bottoms = cove_smoke_alignment()
    assert len(bottoms) == len(L.SMOKES) * len(L.WISPS)
    assert len(set(bottoms)) == 1
    for i in L.SMOKES:
        mine = Mesh('s')
        TR.crossed_cards(mine, color='smoke')
        mine.vertices = [(x, y, z + bottoms[0]) for x, y, z in mine.vertices]
        for wisp, _ in L.WISPS:
            mesh, origin, _ = models[f'{wisp}{i + 1:02}']
            assert origin == L.chimney(i)
            _same(mesh, mine, tol=1 / 65536)  # packed fixed-point precision
    m = S.Mesh('chimney')
    S.chimney(m, 0.0, 0.0, 2.0, 3.0)
    assert Z.coplanar_overlaps(m) == []
    assert L.SMOKE_OPACITY == .45 and M.COLORS['smoke'] == (226, 228, 230)


def test_yule_lads_cove_smoke_rises_and_fades_from_the_chimney():
    L, tl = level_modules.load('iceland_cuckoo_village', 'layout', 'timeline')
    for minute, second, changing in ((8, 21.5, 1), (0, 0.0, 1), (33, 47.25, 1), (59, 59.0, 1), (8, 21.5, 0)):
        w = tl.frame(10, minute, second, wind=changing)[0]
        t = minute * 60 + second
        for i in L.SMOKES:
            # the cove's shared wind turns once in 300 s; with Changing wind off it holds its direction
            pose = TR.smoke_pose(t, i, L.chimney(i), peak=L.SMOKE_OPACITY, wind=changing * t / 300)
            for axis in ('x', 'y', 'z', 'a', 'b'):
                assert w[f'Smoke{i + 1:02}', axis] == pytest.approx(pose[axis], abs=1e-9), (minute, second, i, axis)
            assert w[f'Smoke{i + 1:02}', 3051] == pytest.approx(pose['opacity'], abs=1e-9)
            for axis in (3040, 3041, 3042):
                assert w[f'Smoke{i + 1:02}', axis] == pytest.approx(pose['scale'], abs=1e-9)


def test_a_wind_turns_the_drift_and_leans_the_puff_downwind():
    still = TR.smoke_pose(4.0, 0, (1, 2, 3))
    east, north = (TR.smoke_pose(4.0, 0, (1, 2, 3), wind=w) for w in (0.0, .25))
    assert set(still) == {'x', 'y', 'z', 'opacity', 'scale'} and {k: east[k] for k in still} == pytest.approx(still)
    assert (north['x'], north['y']) == pytest.approx((1, 2 + still['x'] - 1))
    assert (east['a'], east['b']) == pytest.approx((0, .04)) and (north['a'], north['b']) == pytest.approx((-.04, 0))


def test_gompa_smoke_cards_cloud_sea_and_snow():
    L, town = level_modules.load('monastery_village', 'layout', 'town')
    t = town.Town()
    town.smoke(t)
    town.clouds(t)
    town.snow(t)
    for i in range(len(L.CHIMNEYS)):
        mine = Mesh('c')
        TR.crossed_cards(mine)
        _same(t.models[f'Smoke{i}'][0], mine)
    made = {}
    names = TR.cloud_sea(L.CLOUD_LAYERS, L.CLOUD_FLOOR, lambda n: made.setdefault(n, Mesh(n)), L.CLOUD_RADIUS)
    assert names == ['CloudLayer0', 'CloudLayer1', 'CloudFloor'] and L.CLOUD_RADIUS == TR.CLOUD_RADIUS
    for n in names:
        _same(t.models[n][0], made[n])
    sea = Mesh('CloudSea')
    TR.cloud_disc(sea, L.CLOUD_Z, L.CLOUD_RADIUS)
    _same(t.models['CloudSea'][0], sea)
    assert all(0 < op < 1 for _, op in L.CLOUD_LAYERS) and L.CLOUD_FLOOR < min(z for z, _ in L.CLOUD_LAYERS)
    rng = random.Random(41)
    for g in range(L.SNOW_GROUPS):
        mine = Mesh('s')
        TR.snow_group(mine, rng)
        _same(t.models[f'SnowFlight{g:02}'][0], mine)


def test_gompa_smoke_pose_and_snow_drop_are_the_timelines():
    L, tl = level_modules.load('monastery_village', 'layout', 'timeline')
    for hour, minute, second in ((7, 3, 12.5), (17, 41, 0.0), (21, 59, 59.0)):
        w = tl.frame(hour, minute, second, snow=1)[0]
        s = minute * 60 + second
        assert TR.smoky(hour * 3600 + s)
        for i, k in enumerate(L.CHIMNEYS):
            p = TR.smoke_pose(s, i, L.chimney(k))
            assert w[f'Smoke{i}', 'x'] == pytest.approx(p['x'], abs=1e-9)
            assert w[f'Smoke{i}', 'z'] == pytest.approx(p['z'], abs=1e-9)
            assert w[f'Smoke{i}', 3051] == pytest.approx(p['opacity'], abs=1e-9)
            assert w[f'Smoke{i}', 3040] == pytest.approx(p['scale'], abs=1e-9)
        for g in range(L.SNOW_GROUPS):
            x, z = TR.snow_drop(s, g, L.SNOW_GROUPS, L.SNOW_TOP, L.SNOW_FALL)
            assert w[f'SnowFlight{g:02}', 'x'] == pytest.approx(x, abs=1e-9)
            assert w[f'SnowFlight{g:02}', 'z'] == pytest.approx(z, abs=1e-9)
    assert not TR.smoky(12 * 3600) and not TR.smoky(3 * 3600)


def test_the_dutch_villages_decals_stand_clear_of_its_water():
    town = level_modules.load('dutch_cuckoo_village', 'town')
    models = town.build().models
    banks, at, _ = models['Banks']
    water = Z.upward_faces(banks, at, colors={'water'}, name='Banks')
    assert len(water) == 1                                               # one water board
    decals = []
    for name in ['WaterGlints', 'Wake'] + [f'RainRings{f}' for f in range(town.RING_FRAMES)] + [f'Lamplight{i}' for i in range(8)]:
        mesh, at, _ = models[name]
        decals += Z.upward_faces(mesh, at, name=name)
    assert decals and Z.stacked_problems(water, decals) == []
    assert Z.stacked_problems(water, decals, gap=.036)                  # the glints' tops sit at 3.5 cm


def test_lantern_bridges_water_and_glints_stand_clear():
    L, town = level_modules.load('lantern_bridge', 'layout', 'town')
    t = town.Town()
    town.ground(t)
    water = Z.upward_faces(t.models['Water'][0], name='Water')
    glints = Z.upward_faces(t.models['WaterGlints'][0], name='WaterGlints')
    assert len(water) == 1 and len(glints) == 46
    assert Z.stacked_problems(water, glints) == []


# ---- the engine facts the sub-HOWTO states -------------------------------------------------------------------------
def _src(path):
    return (ROOT / path).read_text(errors='replace')


def test_engine_opacity_mailbox_reaches_slot_zero_and_is_quantised():
    assert re.search(r'MAILBOXENTRY\( MATERIAL_OPACITY, 3051 \)', _src('wfsource/source/mailbox/mailbox.inc'))
    assert 'SetMaterialOpacity(0, value.AsFloat())' in _src('wfsource/source/game/actor.cc')
    r = _src('wfsource/source/gfx/rendobj3.cc')
    body = r[r.index('void RenderObject3D::SetMaterialOpacity'):][:900]
    assert '255.0f' in body and 'ApplyMaterials(_materialList)' in body


def test_engine_sorts_translucent_triangles_back_to_front_without_depth_writes():
    f = _src('wfsource/source/gfx/glpipeline/backend_factory.cc')
    assert 'MAX_TRIANGLES = 8192, MAX_STATES = 64' in f
    assert 'if (_opacity == 0) return;' in f
    assert 't.depth=(t.vertices[0].z+t.vertices[1].z+t.vertices[2].z)/3;' in f
    assert 'std::qsort(triangles, count, sizeof(Triangle), Compare);' in f
    m = _src('wfsource/source/gfx/glpipeline/backend_modern.cc')
    assert re.search(r'if \(drawOpacity < 1\.0f\) \{\s*glEnable\(GL_BLEND\);[^}]*glDepthMask\(GL_FALSE\);', m)
    assert 'translucent runs are never baked' in _src('wfsource/source/gfx/glpipeline/static_mesh.cc')


def test_exporter_material_flags_and_opacity_chunk():
    e = _src('wftools/wf_blender/export_level.py')
    assert "if mat.get('wf_double_sided', False): flags |= 8" in e
    assert "if mat.get('wf_prelit', False): flags |= 4" in e
    assert "if mat.get('wf_alpha_cutout', False): flags |= 16" in e
    assert 'if any(a < 65536 for a in opacities):' in e                  # OPAC only when some slot is translucent
