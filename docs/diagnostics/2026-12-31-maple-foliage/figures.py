"""Check the off-line plots and render the report figures in Chrome."""
import argparse
from shutil import which

from playwright.sync_api import sync_playwright

from foliage import HERE, MODES, OUT

CAPTIONS = {
    'square': ('Square', 'All layers · 880 cards'),
    'trimmed': ('Trimmed', 'All layers · 880 cards'),
    'no-early': ('Early leaves off', 'Tips and sprays · 880 cards'),
    'no-tips': ('Tip leaves off', 'Early leaves and sprays · 440 cards'),
    'no-sprays': ('Leaf sprays off', 'Early leaves and tips · 440 cards'),
    'no-cards': ('Both card sets off', 'Early leaves only · 0 cards'),
}


def crowns(page):
    assert list(CAPTIONS) == list(MODES)
    cards = ''.join(
        f'<figure><img src="{(OUT/(key+".png")).as_uri()}" alt="{name}">'
        f'<figcaption><b>{name}</b>{hint}</figcaption></figure>'
        for key, (name, hint) in CAPTIONS.items())
    sheet = OUT/'crowns.html'
    sheet.write_text("""<!doctype html><meta charset="utf-8"><title>Pond canopies</title>
    <style>
    body{margin:0;font:17px/1.4 Lato,Arial,sans-serif;color:#163f37}
    main{display:grid;grid-template-columns:repeat(3,440px);gap:5px;background:#193a32}
    figure{margin:0;background:#f9f4e6} figcaption{padding:12px 19px 16px}
    b{display:block;font-size:22px}
    img{display:block;width:440px;height:324px;object-fit:none;object-position:-26px -96px}
    </style><main>""" + cards + '</main>')
    page.goto(sheet.as_uri())
    assert page.evaluate('Array.from(document.images).every(img=>img.naturalWidth===1280 && img.naturalHeight===720)')
    page.locator('main').screenshot(path=str(HERE/'crowns.png'))


def plots(page):
    page.goto((HERE/'index.html').as_uri())
    assert page.locator('#summary tbody tr').count() == 6
    page.locator('#summary').screenshot(path=str(HERE/'fps.png'))
    for key in MODES:
        page.select_option('#state', key)
        page.fill('#start', '37')
        assert '37–42 s' in page.inner_text('#readout')
        for n in ('0', '1', '-1'):
            page.select_option('#run', n)
            assert page.locator('#trace path').count() == 2
            for button in ('slow', 'low', 'tipper', 'return'):
                page.click('#'+button)
                assert 'FPS' in page.inner_text('#readout')
            assert '27–32 s' in page.inner_text('#readout')
            assert 'NaN' not in page.inner_text('body')
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth') == 390


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--crowns', action='store_true', help='Use desktop captures from foliage.py --check')
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=which('google-chrome'),
                                             args=['--disable-dev-shm-usage', '--disable-gpu'])
        page = browser.new_page(viewport={'width': 1330, 'height': 900})
        errors = []
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        if args.crowns:
            crowns(page)
        else:
            plots(page)
        assert not errors, errors
        browser.close()
