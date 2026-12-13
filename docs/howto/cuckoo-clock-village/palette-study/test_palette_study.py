"""Tests for palette_study.py: deterministic, honest about coverage, names, contrast and the page check."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import palette_study as P  # noqa: E402

BLOCKS = [('#a44834', 40), ('#f1c397', 25), ('#635a94', 20), ('#453943', 10), ('#f29a1d', 5)]


@pytest.fixture()
def art(tmp_path):
    """A 100 x 100 image of five flat colours in known proportions (rows of 100 pixels)."""
    im = np.zeros((100, 100, 3), np.uint8)
    y = 0
    for h, n in BLOCKS:
        im[y:y + n] = P.hex_rgb(h)
        y += n
    f = tmp_path / 'art.png'
    Image.fromarray(im).save(f)
    return f


def run(art, out, *extra):
    return P.main(['--art', str(art), '--out', str(out), '--title', 'Test village'] + list(extra))


def test_the_study_is_deterministic(art, tmp_path):
    run(art, tmp_path / 'a')
    run(art, tmp_path / 'b')
    for name in ('palette.json', 'palette.gpl', 'palette-study.html'):
        assert (tmp_path / 'a' / name).read_bytes() == (tmp_path / 'b' / name).read_bytes()


def test_coverage_sums_to_one_and_finds_the_blocks(art, tmp_path):
    run(art, tmp_path)
    d = json.loads((tmp_path / 'palette.json').read_text())
    assert abs(sum(e['cover'] for e in d['palette']) - 1.0) < 1e-6
    # five flat colours, k = 12: every block is its own cluster with its own coverage
    covers = sorted(round(e['cover'], 2) for e in d['palette'] if e['cover'] > 0.01)
    assert covers == [0.05, 0.1, 0.2, 0.25, 0.4]
    assert {e['hex'] for e in d['palette'] if e['cover'] > 0.01} == {h for h, _ in BLOCKS}


def test_swatches_take_the_plans_names_when_close(art, tmp_path):
    run(art, tmp_path, '--named', 'terracotta=#a44834', '--named', 'cream=#f1c397')
    d = json.loads((tmp_path / 'palette.json').read_text())
    names = {e['hex']: e['name'] for e in d['palette'] if e['cover'] > 0.01}
    assert names['#a44834'] == 'terracotta' and names['#f1c397'] == 'cream'
    assert names['#635a94'] not in ('terracotta', 'cream')       # the others get hue and value words


def test_contrast_ratio_matches_wcag():
    assert P.contrast((0, 0, 0), (255, 255, 255)) == pytest.approx(21.0)
    assert P.contrast((255, 255, 255), (255, 255, 255)) == pytest.approx(1.0)


def test_pairs_can_be_given_or_derived(art, tmp_path):
    run(art, tmp_path / 'derived')
    run(art, tmp_path / 'given', '--pair', 'ink on cream|#453943|#f1c397|numerals')
    derived = json.loads((tmp_path / 'derived' / 'palette.json').read_text())['contrast']
    given = json.loads((tmp_path / 'given' / 'palette.json').read_text())['contrast']
    assert len(derived) == 6 and len(given) == 1 and given[0]['ratio'] > 4.5


def test_check_page_measures_distance_to_the_palette(art, tmp_path):
    run(art, tmp_path)
    exact = P.check_page(art, tmp_path / 'palette.json')
    assert exact['max'] < 0.01
    off = tmp_path / 'off.png'
    Image.fromarray(np.full((8, 8, 3), (0, 255, 0), np.uint8)).save(off)
    assert P.check_page(off, tmp_path / 'palette.json')['mean'] > 0.2


def test_the_cli_needs_art_and_out(capsys):
    with pytest.raises(SystemExit):
        P.main([])


def test_no_swatch_is_pure_black(art, tmp_path):
    """Pure black is the engine's transparent key: a study of a painting with black must not hand it on as a colour."""
    im = np.asarray(Image.open(art)).copy()
    im[:5] = 0
    f = tmp_path / 'black.png'
    Image.fromarray(im).save(f)
    run(f, tmp_path / 'o')
    d = json.loads((tmp_path / 'o' / 'palette.json').read_text())
    assert all(e['hex'] != '#000000' for e in d['palette'])
