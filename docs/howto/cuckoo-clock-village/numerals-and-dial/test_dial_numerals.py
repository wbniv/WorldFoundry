"""Tests for dial_numerals.py: the labels (Roman I-XII, runes and Arabic), strokes, fit, the day/night cue
(`require_cue`), hands and legibility estimate; the legacy 24-hour Roman shim, as legacy; and that the shared module
rebuilds what Yule Lads' Cove, the German village and Marigold Plaza ship.

    scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/numerals-and-dial/test_dial_numerals.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'tests'))

import dial_numerals as DN  # noqa: E402
import level_modules  # noqa: E402


# --- the labels -----------------------------------------------------------------------------------------------

def test_roman_is_i_to_xii_one_ring_all_day():
    assert DN.labels('roman') == list(DN.ROMAN_12) == DN.labels('roman', late=True)
    assert DN.rings('roman') == [list(DN.ROMAN_12)]
    assert [DN.hour_label('roman', h) for h in (0, 4, 12, 16, 23)] == ['XII', 'IV', 'XII', 'IV', 'XI']
    assert DN.ROMAN_12[0] == 'XII' and DN.ROMAN_12[4] == 'IV' and len(set(DN.ROMAN_12)) == 12
    every = {t for r in DN.rings('roman') for t in r}
    assert not every & {'XIII', 'XVIII', 'XXIII', 'XXIV'}                  # no 24-hour Roman
    with pytest.raises(ValueError):
        DN.hour_label(DN.LEGACY_ROMAN_24, 0)


def test_every_24_hour_style_labels_24_hours_once_in_two_rings():
    for style in ('runes', 'arabic'):
        labels = DN.labels(style, False) + DN.labels(style, True)
        assert len(labels) == 24 == len(set(labels)), style
        assert DN.rings(style) == [DN.labels(style, False), DN.labels(style, True)]
    assert DN.labels('arabic', False) == [f'{h:02d}' for h in range(12)]
    assert DN.hour_label('runes', 0) == 'ᛟ' and DN.hour_label('runes', 1) == 'ᚠ' and DN.hour_label('runes', 23) == 'ᛞ'


def test_every_label_has_strokes_inside_its_box():
    for style, s in DN.LABEL_SIZES.items():
        for texts in DN.rings(style):
            for text in texts:
                half_w = DN.width(text, s['t'], s['gap']) * s['h'] / 2
                for (x0, z0), (x1, z1) in DN.strokes(text, s['h'], s['t'], s['gap']):
                    assert max(abs(x0), abs(x1)) <= half_w + 1e-9
                    assert max(abs(z0), abs(z1)) <= s['h'] / 2 + 1e-9


def test_quad_is_a_rectangle_of_the_stroke_width():
    c = DN.quad((0, 0), (0, 1), 0.1)
    assert math.dist(c[0], c[3]) == pytest.approx(0.1) and math.dist(c[0], c[1]) == pytest.approx(1)


# --- fit -----------------------------------------------------------------------------------------------------

TICK_R, BOSS_R = 0.86 * 1.95 * DN.SCALE, 0.1      # Yule Lads' Cove's enlarged dial


def test_label_sizes_fit_and_a_bigger_label_does_not():
    for style, size in DN.LABEL_SIZES.items():
        assert DN.label_fit(style, size, TICK_R, BOSS_R) is None, style
        assert DN.label_fit(style, dict(size, h=size['h'] * 1.6), TICK_R, BOSS_R) is not None, style
        assert DN.tallest(style, size, TICK_R, BOSS_R) >= size['h']


def test_roman_12_size_is_near_the_tallest_in_the_middle_of_its_radius_range():
    s = DN.ROMAN_12_SIZE
    assert DN.tallest('roman', s, TICK_R, BOSS_R) == pytest.approx(0.615)
    assert DN.label_fit('roman', dict(s, h=0.66), TICK_R, BOSS_R) == 'roman VII touches VIII'
    for r in (1.70, 1.90):
        assert DN.label_fit('roman', dict(s, r=r), TICK_R, BOSS_R) is None, r
    assert DN.label_fit('roman', dict(s, r=1.40), TICK_R, BOSS_R) is not None


def test_roman_12_ring_cells_show_one_ring_all_day():
    cells = {'runes': (287, 288), 'roman': 289, 'arabic': (281, 282)}
    for hour in (0, 6, 11, 12, 18, 23):
        assert DN.ring_cells(hour, 1, cells) == {287: 0, 288: 0, 289: 1, 281: 0, 282: 0}
    assert DN.ring_cells(13, 0, cells) == {287: 0, 288: 1, 289: 0, 281: 0, 282: 0}


# --- the legacy shim: Yule Lads' Cove's 24-hour Roman, removed when it migrates -----------------------------------

def test_legacy_roman_24_is_yule_lads_coves_ring():
    assert DN.ring('roman', False) == 'XXIV I II III IV V VI VII VIII IX X XI'.split()
    assert DN.ring('roman', True) == 'XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII'.split()
    assert [DN.roman(n) for n in (4, 9, 14, 18, 19, 24)] == ['IV', 'IX', 'XIV', 'XVIII', 'XIX', 'XXIV']
    assert DN.STYLES == ('runes', 'roman', 'arabic') and DN.LEGACY_ROMAN_24 not in DN.STYLES
    for style in ('runes', 'arabic'):                    # the legacy names agree with the public ones elsewhere
        for late in (False, True):
            assert DN.ring(style, late) == DN.labels(style, late)
    for late in (False, True):
        assert DN.boxes('runes', late, DN.SIZES['runes']) == DN.label_boxes('runes', late, DN.SIZES['runes'])
    assert DN.SIZES['runes'] == DN.LABEL_SIZES['runes'] and DN.SIZES['roman'] != DN.LABEL_SIZES['roman']
    for style, size in DN.SIZES.items():
        assert DN.fit(style, size, TICK_R, BOSS_R) is None, style
        assert DN.fit(style, dict(size, h=size['h'] * 1.6), TICK_R, BOSS_R) is not None, style


def test_legacy_roman_24_fit_matches_the_head_shim_on_the_original_dial():
    """On the original 1.95 m dial the tallest 24-hour Roman was 0.32 m (XVII against XVIII), as the plan says."""
    size = dict(DN.SIZES['roman'], h=0.31, r=1.30)
    assert DN.fit('roman', size, 0.86 * 1.95, 0.1) is None
    assert DN.fit('roman', dict(size, h=0.33), 0.86 * 1.95, 0.1) == 'roman XVII touches XVIII'


# --- which half of the day ------------------------------------------------------------------------------------

def test_the_24_hour_rings_switch_at_noon_and_midnight():
    cells = {'runes': (287, 288), 'roman': (289, 290), 'arabic': (281, 282)}
    assert DN.ring_cells(11, 0, cells) == {287: 1, 288: 0, 289: 0, 290: 0, 281: 0, 282: 0}
    assert DN.ring_cells(12, 2, cells) == {287: 0, 288: 0, 289: 0, 290: 0, 281: 0, 282: 1}


def test_the_aperture_is_unambiguous_and_a_lit_face_alone_is_not():
    assert DN.unambiguous(lambda h, m: DN.aperture(h % 24))
    assert DN.unambiguous(lambda h, m: h % 24 >= 12)    # the 24-hour rings tell the halves apart, yet are not the cue
    # a face lit 17:30-06:30 reads the same at 06:00 and 18:00 (both lit): it needs the aperture or another cue
    assert not DN.unambiguous(lambda h, m: DN.face_lit(h % 24, m))
    assert DN.face_lit(6, 0) and DN.face_lit(18, 0)
    assert DN.aperture(5) == 'moon' and DN.aperture(6) == 'sun' and DN.aperture(17) == 'sun' and DN.aperture(18) == 'moon'


def test_require_cue_fails_for_labels_or_a_lit_face_alone_and_passes_with_the_aperture():
    for style in DN.STYLES:                              # runes, Roman I-XII and Arabic, each alone
        if style != 'arabic':                            # readable 24-hour Arabic counts as the cue (Will, 2026-12-13)
            with pytest.raises(ValueError, match='not the day/night cue'):
                DN.require_cue(style, None)
        with pytest.raises(ValueError, match='twelve hours later'):
            DN.require_cue(style, DN.face_lit)            # a lit face alone
        with pytest.raises(ValueError, match='does not switch at 06:00'):
            DN.require_cue(style, lambda h, m: h >= 12)   # the 24-hour ring's own switch is not the cue
        DN.require_cue(style, DN.aperture)                # any of them plus the aperture passes
        DN.require_cue(style, lambda h, m: (DN.aperture(h), DN.face_lit(h, m)))   # aperture plus lit face
    with pytest.raises(ValueError, match='no 24-hour Roman'):
        DN.require_cue(DN.LEGACY_ROMAN_24, DN.aperture)


@pytest.mark.parametrize('arabic_is_a_cue', [False, True])
def test_arabic_24_hour_ring_as_a_cue_is_one_switch(monkeypatch, arabic_is_a_cue):
    """Will, 2026-12-13: a readable 00-23 ring is the cue on its own. Only Arabic changes with the switch."""
    monkeypatch.setattr(DN, 'ARABIC_24H_IS_A_CUE', arabic_is_a_cue)
    if arabic_is_a_cue:
        DN.require_cue('arabic', None)
    else:
        with pytest.raises(ValueError):
            DN.require_cue('arabic', None)
    for style in ('runes', 'roman'):
        with pytest.raises(ValueError):
            DN.require_cue(style, None)
        DN.require_cue(style, DN.aperture)
    DN.require_cue('arabic', DN.aperture)


def test_the_cue_default_is_wills_decision():
    assert DN.ARABIC_24H_IS_A_CUE is True


def test_hands_move_continuously():
    hr, mn = DN.hand_revs(10, 8, 0)
    assert hr == pytest.approx(304 / 360) and mn == pytest.approx(48 / 360)
    assert DN.hand_revs(3, 0, 0)[0] == pytest.approx(0.25) and DN.hand_revs(15, 0, 0)[0] == pytest.approx(0.25)
    a = DN.hand_revs(9, 59, 59.9)
    b = DN.hand_revs(10, 0, 0)
    assert abs(a[0] - b[0]) < 1e-4 and abs((a[1] - b[1] + 0.5) % 1 - 0.5) < 1e-3   # the minute hand's wrap is no jump
    assert DN.hand_revs(10, 8, 0, sign=-1) == tuple(-x for x in DN.hand_revs(10, 8, 0))


# --- reproduces the shipped villages --------------------------------------------------------------------------

def test_matches_yule_lads_coves_numerals_module():
    N = level_modules.load('iceland_cuckoo_village', 'numerals')
    assert DN.RUNES == N.RUNES and DN.RUNE_NAMES == N.RUNE_NAMES and DN.GLYPHS == N.GLYPHS
    assert N.SIZES.keys() == DN.SIZES.keys()
    assert N.SIZES['runes'] == DN.SIZES['runes']
    # Yule's legacy Roman ring has a level-specific legibility adjustment.
    assert N.SIZES['roman']['h'] == pytest.approx(0.34 * N.SCALE)
    assert N.SIZES['roman']['gap'] == pytest.approx(0.05)
    assert N.SIZES['roman']['r'] == DN.SIZES['roman']['r']
    assert N.SIZES['roman']['t'] == DN.SIZES['roman']['t']
    for style in DN.STYLES:
        for late in (False, True):
            assert DN.ring(style, late) == N.ring(style, late)
    for style, size in N.SIZES.items():
        for late in (False, True):
            assert DN.boxes(style, late, size) == N.boxes(style, late, size)
            for text in DN.ring(style, late):
                assert DN.strokes(text, size['h'], size['t'], size['gap']) == N.strokes(text, size['h'], size['t'], size['gap'])
    assert DN.quad((0.1, 0.2), (0.4, -0.3), 0.07) == N.quad((0.1, 0.2), (0.4, -0.3), 0.07)


def test_matches_yule_lads_coves_ring_cells_and_hands():
    L, T = level_modules.load('iceland_cuckoo_village', 'layout', 'timeline')
    for numerals in range(3):
        for hour in (0, 5, 11, 12, 17, 23):
            writes, cells = T.frame(hour, 7, 30.0, numerals=numerals)
            want = DN.ring_cells(hour, numerals, L.DIAL_CELLS)
            assert {c: cells[c] for c in want} == want
            hr, mn = DN.hand_revs(hour, 7, 30.0)
            assert writes['hour_hand', 'b'] == pytest.approx(hr) and writes['minute_hand', 'b'] == pytest.approx(mn)


def test_matches_yule_lads_coves_seven_segment_digits():
    S = level_modules.load('iceland_cuckoo_village', 'scene')
    got = []
    orig = S.box
    S.box = lambda m, x0, y0, z0, x1, y1, z1, mat: got.append((x0, z0, x1, z1))
    try:
        for text in ('00', '18', '23'):
            got.clear()
            S.digits(None, text, 0.0, 0.0, 0.0, 0.40)
            want = DN.seven_segment_boxes(text, 0.40)
            assert len(got) == len(want)
            for g, w in zip(got, want):
                assert g == pytest.approx(w)
    finally:
        S.box = orig


def test_matches_the_german_villages_24_hour_labels_and_reversed_dial():
    B = level_modules.load('cuckoo_village', 'bavaria')
    T = level_modules.load('cuckoo_village', 'timeline')
    for late in (False, True):
        assert list(B.dial_24h_labels(late)) == DN.labels('arabic', late)
    assert list(B.NUMERALS) == list(DN.ROMAN_12)
    for i in range(12):
        for rev in (False, True):
            assert B.numeral_angle(i, rev) == DN.position_angle(i, rev)
    hr, mn = DN.hand_revs(22, 41, 13.5)
    assert T.hour_rev(22, 41, 13.5) == pytest.approx(hr) and T.minute_rev(41, 13.5) == pytest.approx(mn)


def test_label_pixels_match_the_yule_lads_cove_table():
    """The plan's front-view heights (about 11/16, 6/9, 8/12 px at 720p/1080p) from its front eye and dial."""
    L = level_modules.load('iceland_cuckoo_village', 'layout')
    eye, at = L.FRONT[:3], (L.DIAL['x'], L.CLOCK['face_y'], L.DIAL['z'])
    for h, want in ((0.54, (11, 16)), (0.31, (6, 9)), (0.40, (8, 12))):
        got = tuple(DN.label_pixels(h, eye, at, p) for p in (720, 1080))
        assert all(abs(g - w) < 0.75 for g, w in zip(got, want)), (h, got)


MARIGOLD = ROOT / 'wflevels/mexican_cuckoo_village/textures/src'
LIBERATION = Path('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')


@pytest.mark.skipif(not LIBERATION.exists() or not (MARIGOLD / 'dial-face.png').exists(),
                    reason='Liberation Serif is not in this image, or the Marigold Plaza dial is not checked out')
def test_composite_reproduces_marigold_plazas_dial():
    from PIL import Image
    im, (cx, cy, r) = DN.compose_numerals(Image.open(MARIGOLD / 'dial-face.png'), DN.ROMAN_12, str(LIBERATION))
    q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).convert('RGB')
    assert q.tobytes() == Image.open(MARIGOLD / 'dial-face-numerals.png').convert('RGB').tobytes()


def test_composite_draws_ink_on_the_ring_only():
    from PIL import Image, ImageDraw
    font = next((p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', str(LIBERATION)) if Path(p).exists()), None)
    if font is None:
        pytest.skip('no TrueType font in this image')
    base = Image.new('RGB', (400, 400))
    ImageDraw.Draw(base).ellipse((50, 50, 350, 350), fill=(230, 220, 200))
    im, (cx, cy, r) = DN.compose_numerals(base, DN.ROMAN_12, font)
    assert (cx, cy) == (200.5, 200.5) and r == pytest.approx(150.5)
    px = im.load()
    inked = [(x, y) for x in range(400) for y in range(400) if px[x, y] == DN.INK]
    assert inked and all(0.4 * r < math.hypot(x - cx, y - cy) < 0.8 * r for x, y in inked)
    assert DN.INK != (0, 0, 0)
