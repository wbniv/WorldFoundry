"""Tests for dial_numerals.py: the labels, strokes, fit, half-of-day cues, hands and legibility estimate, and that the
shared module rebuilds what Yule Lads' Cove, the German village and Marigold Plaza ship.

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

def test_every_style_labels_24_hours_once_in_two_rings():
    for style in DN.STYLES:
        labels = DN.ring(style, False) + DN.ring(style, True)
        assert len(labels) == 24 == len(set(labels)), style
    assert DN.ring('arabic', False) == [f'{h:02d}' for h in range(12)]
    assert DN.ring('roman', False)[0] == 'XXIV' and DN.ring('roman', True)[0] == 'XII'
    assert DN.label('runes', 0) == 'ᛟ' and DN.label('runes', 1) == 'ᚠ' and DN.label('runes', 23) == 'ᛞ'


def test_roman_is_subtractive():
    assert [DN.roman(n) for n in (4, 9, 14, 18, 19, 24)] == ['IV', 'IX', 'XIV', 'XVIII', 'XIX', 'XXIV']
    assert DN.ROMAN_12[0] == 'XII' and DN.ROMAN_12[4] == 'IV' and len(set(DN.ROMAN_12)) == 12


def test_every_label_has_strokes_inside_its_box():
    for style in ('runes', 'roman'):
        s = DN.SIZES[style]
        for late in (False, True):
            for text in DN.ring(style, late):
                half_w = DN.width(text, s['t'], s['gap']) * s['h'] / 2
                for (x0, z0), (x1, z1) in DN.strokes(text, s['h'], s['t'], s['gap']):
                    assert max(abs(x0), abs(x1)) <= half_w + 1e-9
                    assert max(abs(z0), abs(z1)) <= s['h'] / 2 + 1e-9


def test_quad_is_a_rectangle_of_the_stroke_width():
    c = DN.quad((0, 0), (0, 1), 0.1)
    assert math.dist(c[0], c[3]) == pytest.approx(0.1) and math.dist(c[0], c[1]) == pytest.approx(1)


# --- fit -----------------------------------------------------------------------------------------------------

def test_yule_lads_cove_sizes_fit_and_a_bigger_label_does_not():
    tick_r, boss_r = 0.86 * 1.95, 0.1    # Yule Lads' Cove's timeline self-test: ticks at 0.86 of its 1.95 m dial
    for style, size in DN.SIZES.items():
        assert DN.fit(style, size, tick_r, boss_r) is None, style
        assert DN.fit(style, dict(size, h=size['h'] * 1.6), tick_r, boss_r) is not None, style
        assert DN.tallest(style, size, tick_r, boss_r) >= size['h']
    # the plan's "the rune row could be 0.58 m tall and Roman 0.32 m"
    assert DN.tallest('runes', DN.SIZES['runes'], tick_r, boss_r) == pytest.approx(0.58, abs=0.006)
    assert DN.tallest('roman', DN.SIZES['roman'], tick_r, boss_r) == pytest.approx(0.32, abs=0.006)


# --- which half of the day ------------------------------------------------------------------------------------

def test_the_24_hour_rings_switch_at_noon_and_midnight():
    cells = {'runes': (287, 288), 'roman': (289, 290), 'arabic': (281, 282)}
    assert DN.ring_cells(11, 0, cells) == {287: 1, 288: 0, 289: 0, 290: 0, 281: 0, 282: 0}
    assert DN.ring_cells(12, 2, cells) == {287: 0, 288: 0, 289: 0, 290: 0, 281: 0, 282: 1}


def test_the_aperture_is_unambiguous_and_a_lit_face_alone_is_not():
    assert DN.unambiguous(lambda h, m: DN.aperture(h % 24))
    assert DN.unambiguous(lambda h, m: h % 24 >= 12)                       # the 24-hour rings
    # a face lit 17:30-06:30 reads the same at 06:00 and 18:00 (both lit): it needs the aperture or another cue
    assert not DN.unambiguous(lambda h, m: DN.face_lit(h % 24, m))
    assert DN.face_lit(6, 0) and DN.face_lit(18, 0)
    assert DN.aperture(5) == 'moon' and DN.aperture(6) == 'sun' and DN.aperture(17) == 'sun' and DN.aperture(18) == 'moon'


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
    assert DN.RUNES == N.RUNES and DN.RUNE_NAMES == N.RUNE_NAMES and DN.GLYPHS == N.GLYPHS and DN.SIZES == N.SIZES
    for style in DN.STYLES:
        for late in (False, True):
            assert DN.ring(style, late) == N.ring(style, late)
    for style, size in DN.SIZES.items():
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
        assert list(B.dial_24h_labels(late)) == DN.ring('arabic', late)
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
