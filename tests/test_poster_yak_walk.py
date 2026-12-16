"""Regression guard for the yak-walk A3 poster (docs/plans/2026-12-15-yak-walk-poster.md).

The printed page is the landscape layout. Its numbers must be the level's walk, its Forth must be the shipped level's
code once the names go back to numbers, every source mark must have a source, and the PDF must be one A3 landscape
page with a margin at the bottom.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POSTER = ROOT / 'docs/reference/yak-walk-poster'
sys.path.insert(0, str(ROOT / 'docs/plans/2026-12-15-yak-walk-poster'))
import make_mockup as M  # noqa: E402

HTML = (POSTER / 'poster.html').read_text()
TEXT = html.unescape(re.sub(r'<[^>]+>', ' ', HTML[HTML.index('<div class="sheet">'):]))


def test_layout_is_one_a3_landscape_page_with_a_bottom_margin():
    review = json.loads((POSTER / 'layout-review.json').read_text())
    assert review['pages'] == 1
    assert abs(review['page_mm'][0] - 420) < 1.5 and abs(review['page_mm'][1] - 297) < 1.5, review
    assert review['bottom_margin_mm'] >= 6, review         # the sheet clips, so overflow hides in the padding
    assert review['links'] >= 1 + len(M.SRC), review        # the video and every source stay clickable in the PDF
    assert (POSTER / 'yak-walk-a3-landscape.pdf').read_bytes().startswith(b'%PDF')


def test_the_printed_numbers_are_the_walks():
    assert f'{M.STRIDE:.2f} m' in TEXT                       # one cycle's length
    assert '1.6 seconds' in TEXT and abs(M.STRIDE / 1.6 - M.L.SPEED['yak']) < 1e-9   # the level's yak pace
    assert f'{round(M.DEG)}° behind' in TEXT and f'{round(M.DEG)}° ahead' in TEXT
    down = {0.75: '¾', 0.7: '0.7'}[round(M.DUTY, 2)]
    assert f'Down for {down} of the cycle' in TEXT
    assert f'{M.DUTY / 2:g} +' in TEXT                        # the Forth puts a hoof's spot at mid-stance


def test_the_forth_is_the_shipped_level_once_names_go_back_to_numbers():
    script, actors = M.level_script()
    shipped = {line.strip() for line in script.split('\n')}
    number = {v: k for k, v in M.cell_names().items()}
    legs = {name: actors[f'CaravanYak0Legs{code}'] for code, name in M.LEGS.items()}
    pre = html.unescape(re.search(r'<pre>(.*?)</pre>', HTML, re.S).group(1))
    code = [line for line in pre.split('\n') if line.strip() and not line.startswith('\\')]
    assert len(code) == 4, code
    for line in code:
        back = re.sub(r'\b([a-z]+)(?= mg[@!])', lambda m: str(number.get(m.group(1), m.group(1))), line)
        back = re.sub(r'\b([a-z]+-[a-z]+-leg)(?= mg-wa)', lambda m: str(legs[m.group(1)]), back)
        assert back in shipped, f'not in the shipped level: {line!r} -> {back!r}'


def test_every_source_mark_has_a_source():
    footer = HTML[HTML.index('<footer>'):]
    body = HTML[HTML.index('<div class="sheet">'):HTML.index('<footer>')]
    cited = set(re.findall(r'<sup>(\d+)</sup>', body))
    listed = set(re.findall(r'<sup>(\d+)</sup> <a href="https://', footer))
    assert cited and cited <= listed, (cited, listed)
    assert listed == {str(i) for i in range(1, len(M.SRC) + 1)}
