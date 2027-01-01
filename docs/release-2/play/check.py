"""Check the locally staged private gallery in Chrome. See ../README.md."""
import argparse
from playwright.sync_api import sync_playwright


def exercise(page, ids):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(45000)
    page.goto('http://127.0.0.1:17828/v2/')
    assert page.locator('#features article').count() == 92
    assert not page.locator('#demos, script[src*="demos.js"], .playable, iframe, script[src*="launch.js"]').count()
    page.locator('#features .photo').first.click()
    page.locator('dialog[open] #close').click()
    page.locator('#features a[href*="demo=pilot_demo"]').click()
    page.wait_for_url('**/v2/play/?demo=pilot_demo')
    assert page.locator('#demos article:visible').count() == 1
    assert page.locator('#demos article:visible').get_attribute('data-level') == 'pilot_demo'
    page.locator('nav .play-link').click()
    page.wait_for_url('**/v2/')
    assert page.locator('#demo-link').get_attribute('href') == 'play/'
    page.locator('a.play').click()
    page.wait_for_url('**/v2/play/')
    page.locator('#demos .playable').first.wait_for()
    assert page.locator('#demos article').count() == 72
    assert page.locator('#features article:not(.playable)').count() == 0
    studies = page.evaluate('Object.keys(featureStudies)')
    assert set(page.locator('#features article').evaluate_all('cards=>cards.map(c=>c.dataset.level)')) == set(studies)
    assert not page.locator('iframe').count()
    routes = page.evaluate('Object.keys(launchTitles)')
    targets = page.locator('article.playable').evaluate_all('cards=>cards.map(c=>c.dataset.level)')
    assert len(targets) == len(set(targets))
    assert set(targets) == set(routes)
    assert page.locator('#demos article:not(.playable)').count() == 0
    print(f'{len(targets)} playable cards, {len(routes)} levels')

    def click(target):
        target.evaluate('el=>el.scrollIntoView({block:"center",behavior:"instant"})')
        y = page.evaluate('scrollY')
        target.click()
        return y

    def closed(y):
        page.wait_for_selector('#level-view', state='detached')
        assert not page.locator('iframe').count()
        assert abs(page.evaluate('scrollY') - y) < 2
        assert not errors, errors

    def running():
        page.wait_for_selector('#level-view.live, #level-view .retry:visible')
        assert page.locator('#level-view.live').count(), page.locator('.load').inner_text()
        frame = page.frame_locator('iframe')
        frame.locator('#canvas').wait_for()
        return frame

    for level in ids or routes:
        y = click(page.locator(f'article[data-level="{level}"] .photo').last)
        frame = running()
        assert frame.locator('#game-title').text_content() == page.locator('#level-name').text_content()
        if level == 'study_scales':
            counts = frame.locator('.draw-meter')
            before = counts.inner_text()
            page.keyboard.down('Space')
            try:
                frame.get_by_text(before,exact=True).wait_for(state='hidden',timeout=8000)
                page.wait_for_timeout(600)
            finally:
                page.keyboard.up('Space')
            after = counts.inner_text()
            assert int(before.split()[0]) < int(after.split()[0]), (before,after)
            assert before.split('·')[1] == after.split('·')[1], (before,after)
        if level == 'snowgoons':
            for event, pressed in [(page.keyboard.down, 'true'), (page.keyboard.up, 'false')]:
                event('ArrowRight')
                frame.locator(f'[data-code="ArrowRight"][aria-pressed={pressed}]').wait_for()
        page.keyboard.press('Escape')
        closed(y)
        print('PASS', level, flush=True)

    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('#demos input').fill('crab tanks')
    tank = page.locator('#demos article[data-level=crab_tanks]')
    y = click(tank.locator('h3'))
    running()
    page.go_back()
    closed(y)
    assert page.locator('#demos input').input_value() == 'crab tanks'
    page.route('**/*.bin', lambda route: route.abort())
    y = click(tank.locator('.photo'))
    page.locator('.retry').wait_for()
    page.unroute('**/*.bin')
    page.locator('.retry').click()
    running()
    page.locator('.return').click()
    closed(y)
    y = click(tank.locator('.photo'))
    page.keyboard.press('Escape')
    closed(y)
    page.locator('nav .play-link').click()
    page.wait_for_url('**/v2/')
    assert not page.locator('.playable').count()
    assert not errors, errors
    print('PASS Back, retry, cancellation and filter restoration')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all', action='store_true', help='Check every distinct launch target')
    args = parser.parse_args()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
        tab = browser.new_page(viewport={'width': 940, 'height': 620})
        exercise(tab, [] if args.all else ['snowgoons', 'moon_site01', 'pose_ray', 'crab_tanks', 'study_scales', 'study_fan', 'study_saturn', 'scalecard'])
        browser.close()
