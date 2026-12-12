"""Tests for the cloth-on-strings resources (docs/howto/cuckoo-clock-village/cloth-and-flags.md).

Run in the Linux container (never on the host):

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/cloth/test_cloth.py

Three groups: the builder's rules (gaps, seeding, UVs, the deformer copy, clearance, the wave); the proof that the
shared builder rebuilds Cloudgate Gompa's shipped strings exactly; and the engine facts the sub-HOWTO states, read
from the source so a change to the engine fails here before it misleads a village.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
import cloth_strings as S  # noqa: E402

np = pytest.importorskip('numpy')
import cloth_texture as T  # noqa: E402


def _string(**k):
    args = dict(shape='cloth', width=.52, height=.56, seed='test:cloth:0', designs=8)
    args.update(k)
    return S.build_string('T', (0, 0, 5), (9, 3, 4), .7, **args)


# ---- the builder's rules -------------------------------------------------------------------------------------------
@pytest.mark.parametrize('cap', [.12, .20, .30])
@pytest.mark.parametrize('shape', ['cloth', 'pennant'])
def test_every_gap_is_inside_its_bounds_at_the_cord_and_the_tip(cap, shape):
    for i in range(12):
        s = _string(shape=shape, gap_max=cap, seed=f'test:{shape}:{i}')
        assert not S.gap_problems(s)
        gaps = [q.left - p.right for p, q in zip(s.pieces, s.pieces[1:])]
        assert len(set(round(g, 6) for g in gaps)) > 1            # not a grid


def test_a_string_is_seeded_and_reproducible_and_the_seed_matters():
    assert _string().vertices == _string().vertices
    assert _string().vertices != _string(seed='test:cloth:1').vertices


def test_cloth_is_one_by_two_quads_and_a_pennant_one_triangle():
    cloth, pennant = _string(), _string(shape='pennant')
    assert len(cloth.vertices) == 6 * len(cloth.pieces) and len(cloth.faces) == 2 * len(cloth.pieces)
    assert len(pennant.vertices) == 3 * len(pennant.pieces) and len(pennant.faces) == len(pennant.pieces)
    assert S.counts([cloth])[3] == 4 * len(cloth.pieces)


def test_v_is_zero_on_the_cord_and_one_at_the_tip_and_u_never_crosses_a_design():
    s = _string(designs=8)
    for f, p in enumerate(s.pieces):
        uvs = s.uvs[6 * f:6 * f + 6]
        assert [v for _, v in uvs] == [0, 0, .5, .5, 1, 1]
        us = [u for u, _ in uvs]
        assert math.floor(min(us) * 8) == math.floor(max(us) * 8) == f     # one design's column, whatever the round
        assert p.design == f % 8
    flat = _string(designs=None)
    assert all(p.design is None for p in flat.pieces)
    assert flat.uvs[0][0] == flat.pieces[0].left                  # flat: u is the place along the cord


def test_every_other_round_of_designs_is_mirrored():
    a = S.printed_u(3, 0, 8)
    b = S.printed_u(11, 0, 8)
    assert a[0] < a[1] and b[0] > b[1]
    assert S.printed_u(3, 0, 8, mirror=False) == a


def test_the_cord_rows_are_pinned_and_the_tips_move_along_mesh_y_only_within_the_amplitude():
    s = _string()
    posed = S.fin_pose(s.vertices, s.uvs, .3, .25)
    for (x, y, z), (px, py, pz), (_, v) in zip(s.vertices, posed, s.uvs):
        if v == 0:
            assert abs(px - x) < 1e-12 and abs(py - y) < 1e-12 and abs(pz - z) < 1e-12
        assert abs(py - y) <= .25 * v * v + 1e-12
    assert S.fin_pose(s.vertices, s.uvs, .3, 9)[-1] == S.fin_pose(s.vertices, s.uvs, .3, .25)[-1]   # clamped at .25


def test_clearance_finds_a_roof_in_the_flutter_and_passes_open_air():
    s = _string()
    roof = lambda p: 'a roof' if 3 < p[0] < 5 and p[2] < 3.9 else None          # noqa: E731
    assert S.clearance_problems(s, roof)
    assert not S.clearance_problems(s, lambda p: None)


def test_the_wave_and_the_hour_envelope():
    assert S.wave(10, 2) == (10 * .9 + 2 * .19, .16)
    assert S.hour_envelope(-1) == 0 and S.hour_envelope(10) == 1 and S.hour_envelope(30) == 0
    assert S.fin_deform_forth('p', 'a', 42) == 'p a 0.03 1 42 fin-deform'

    class P:
        calls = []

        def fin(self, actor, phase, amplitude):
            self.calls.append((actor, phase, amplitude))
    S.add_wave(P(), ['String0', 'String1'], 100.0, 1.0)
    assert P.calls == [('String0', 90.0, .26), ('String1', 90.0 + .19, .26)]


def test_the_wave_advances_three_pi_over_n_a_printed_piece():
    assert abs(S.wave_per_piece(15) - .2 * math.pi) < 1e-6         # Gompa: 0.2 pi a flag


# ---- the texture -------------------------------------------------------------------------------------------------
def test_index_encoding_round_trips_and_only_holes_are_black():
    idx = np.array([[0, 1, 127, 128, 255, -1]])
    rgb = T.encode(idx)
    assert (T.decode(rgb) == idx).all()
    assert (rgb[0, :5].sum(axis=-1) > 0).all() and rgb[0, 5].sum() == 0


def test_tatters_tear_only_the_bottom_edge_within_their_depth():
    w, h, n = 512, 128, 15
    holes = T.tatters(w, h, n)
    rows = np.where(holes.any(axis=1))[0]
    assert rows.min() >= h - round(T.TATTER_MAX * h)
    for x0, x1 in T.columns(w, n):
        col = holes[:, x0:x1]
        assert col.any()                                                # every design torn
    rgb = np.where(holes[..., None], 0, 200).astype(np.uint8)
    assert not T.strip_problems(rgb, n, hole_max=.12)
    rgb[0, 3] = 0
    assert T.strip_problems(rgb, n)                                     # a hole in the cord band


def test_dplt_payload_layout():
    t = T.table([T.ramp_bank((200, 40, 40), 24)], base=128)
    data = T.dplt([t, t])
    assert data[:4] == b'DPLT' and len(data) == 8 + 2 * 768
    with pytest.raises(ValueError):
        T.table([[(0, 0, 0)] * 200, [(0, 0, 0)] * 100])


# ---- the shared builder rebuilds Gompa's strings exactly -----------------------------------------------------------
def _gompa():
    sys.path.insert(0, str(ROOT / 'tests'))
    import level_modules
    return level_modules.load('monastery_village', 'layout', 'flags', 'materials')


def test_the_shared_builder_rebuilds_cloudgate_gompas_shipped_strings():
    """generate.py builds flags.strands('printed', spacing=.3): prayer strings and pennants at a .30 cap, the washing at
    .20, the flag count from the .20 mean gap, prayer and pennants printed on 15 designs with offset = string index.
    Since 2026-12-12 flags.py calls this builder (its standalone level rebuilt byte-identical), so this now guards
    the arguments Gompa's wrapper passes."""
    L, flags, _ = _gompa()
    gompa = flags.strands('printed', spacing=.3)
    specs = [(spec, 'prayer', i) for i, spec in enumerate(L.STRINGS)] + [(spec[:7], spec[7], i) for i, spec in enumerate(L.LINES)]
    assert len(gompa) == len(specs)
    for g, (spec, kind, i) in zip(gompa, specs):
        a, b, sag = spec[0:3], spec[3:6], spec[6]
        length = math.dist(a, b)
        cap = flags.GAP_MAX if kind == 'cloth' else .3
        ours = S.build_string(g.name, a, b, sag, shape='pennant' if kind == 'pennant' else 'cloth',
                              width=flags.WIDTH[kind], height={'prayer': L.FLAG_H, 'cloth': .9, 'pennant': .45}[kind],
                              seed=f'{flags.SEED}:{kind}:{i}', designs=flags.DESIGNS if g.printed else None,
                              design_offset=i, gap_max=cap, count=flags.jitter_count(kind, length))
        assert len(ours.vertices) == len(g.vertices) and ours.faces == [tuple(f) for f in g.faces], g.name
        for p, q in zip(ours.vertices, g.vertices):
            assert max(abs(x - y) for x, y in zip(p, q)) < 1e-9, g.name
        for p, q in zip(ours.uvs, g.uvs):
            assert max(abs(x - y) for x, y in zip(p, q)) < 1e-12, g.name


def test_the_shared_tatters_and_banks_are_gompas():
    L, flags, materials = _gompa()
    import level_modules
    flagtex = level_modules.load('monastery_village', 'flagtex')
    assert (T.tatters(flagtex.W, flagtex.H, flags.DESIGNS) == flagtex.tatters()).all()
    for k, (_, dye) in enumerate(flags.SETS):
        banks = [T.ramp_bank(dye(materials.COLORS[c]), flags.LEVELS, flags.FLOOR, flags.CLOTH) for c in flags.FAMILIES]
        assert T.table(banks, base=flags.BASE)[384:] == flags.flag_bank(k)


# ---- the engine facts the sub-HOWTO states -------------------------------------------------------------------------
def test_the_engine_facts():
    fin = (ROOT / 'wfsource/source/renderassets/fin_deform.h').read_text()
    assert 'delay=tip*2.4f+across*9.42477796f' in fin and 'curl=tip*1.3f+across*1.1f' in fin
    assert 'tip*tip' in fin                                                  # the weight is v squared
    assert 'y+weight*amplitude*' in fin                                     # the ripple is along mesh Y
    deformer = (ROOT / 'wfsource/source/renderassets/mesh_deformer.cc').read_text()
    pose = deformer[deformer.index('class FinDeformer'):deformer.index('class SwimDeformer')]
    assert 'amplitude=std::max(0.f,std::min(.25f,amplitude));' in pose
    assert 'sweep=std::max(-.15f,std::min(.15f,sweep));' in pose
    assert 'spread=std::max(.55f,std::min(1.1f,spread));' in pose
    assert 'std::fmod(phase,1.f)' in pose and 'v.AsFloat()<=.00001f' in pose
    forth = (ROOT / 'engine/stubs/scripting_zforth.cc').read_text()
    assert 'fin-deform ( phase amplitude sweep spread actor -- )' in forth
    assert ': fin-deform 172 sys ;' in forth
    clockexpr = (ROOT / 'wflevels/clock_common/clockexpr.py').read_text()
    assert re.search(r"\.03 1 \{ix\[st\[1\]\]\} fin-deform", clockexpr)
    material = (ROOT / 'wfsource/source/gfx/material.cc').read_text()
    assert 'offsetU = Scalar(offsetU.WholePart(),0);' in material      # the renderer tiles u per triangle
    backend = (ROOT / 'wfsource/source/gfx/glpipeline/backend_modern.cc').read_text()
    assert 'index_texel.a)' in backend                                   # indexed holes keep the texel's alpha
    exporter = (ROOT / 'wftools/wf_blender/export_level.py').read_text()
    assert "mat.get('wf_alpha_cutout', False)" in exporter


def test_the_worked_example_holds_together(tmp_path):
    pytest.importorskip('PIL')
    import example_string as E
    s = E.example()
    assert len(s.pieces) == 8 and [p.design for p in s.pieces] == list(range(8))
    assert not S.gap_problems(s)
    E.draw(s, tmp_path / 'x.png')
    assert (tmp_path / 'x.png').stat().st_size > 1000
