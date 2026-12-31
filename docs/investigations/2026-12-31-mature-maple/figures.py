"""Exercise the offline viewer and render the two report figures with desktop Chrome."""
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent


def verify(page):
    assert page.locator('#parts tr').count() == 4
    assert page.locator('#all tr').count() == 6
    assert page.locator('#chart path').count() == 9
    page.locator('#six').screenshot(path=str(HERE/'summary.png'))
    page.locator('#projection').screenshot(path=str(HERE/'motion.png'))
    before = page.locator('canvas').screenshot()
    page.locator('#angle').fill('-40')
    page.locator('#exaggerate').check()
    page.locator('#isolate').check()
    page.locator('#wind').fill('-85')
    assert before != page.locator('canvas').screenshot()
    page.locator('#reset').click()
    assert before == page.locator('canvas').screenshot()
    page.locator('#second').fill('37')
    for btn in page.locator('[data-pair]').all():
        btn.click()
        assert btn.get_attribute('aria-pressed') == 'true'
        assert '37–42 s' in page.locator('#reading').inner_text()
    page.locator('#pass').select_option('0')
    assert page.locator('#passName').text_content() == 'Run 1'
    page.locator('#pass').select_option('1')
    assert page.locator('#passName').text_content() == 'Run 2'
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth') == 390


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=which('google-chrome'),
                                             args=['--disable-dev-shm-usage', '--disable-gpu'])
        page = browser.new_page(viewport={'width': 1300, 'height': 880}, device_scale_factor=1.25)
        errors = []
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        page.goto((HERE/'index.html').as_uri())
        verify(page)
        assert not errors, errors
        browser.close()
        print('Verified camera windows, both runs, the mesh controls and the mobile layout.')
