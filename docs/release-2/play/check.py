"""Check the locally staged private gallery in Chrome. See ../README.md."""
import argparse
from playwright.sync_api import sync_playwright


def host_controls(page, frame, level):
    engine = page.locator('iframe').element_handle().content_frame()
    bar = frame.locator('.study-controls')
    if page.evaluate('id=>Object.hasOwn(featureStudies,id)', level):
        start = engine.evaluate('Module._wf_read_mailbox(710)')
        engine.wait_for_function('t=>Module._wf_read_mailbox(710)>t', arg=start, timeout=15000)
        expected = page.evaluate('id=>featureStudies[id].buttons', level)
        buttons = frame.locator('.actions [data-code]')
        assert buttons.evaluate_all('''items=>Object.fromEntries(
            items.map(b=>[b.dataset.code,b.getAttribute('aria-label')]))''') == expected
    if level == 'baseline':
        assert engine.evaluate("Module.arguments.includes('-L/baseline-standalone.iff')")
        assert not bar.count()
    if level == 'scalecard':
        engine.wait_for_function('[732,733,734].every(i=>Math.abs(Module._wf_read_mailbox(i)-.78)<.001)')
        assert bar.locator('b').text_content() == '0.78 resize'
        slider = bar.locator('input').bounding_box()
        page.mouse.click(slider['x']+.9*slider['width'], slider['y']+.5*slider['height'])
        engine.wait_for_function('[732,733,734].every(i=>Module._wf_read_mailbox(i)>1.3)')
        page.keyboard.down('ArrowLeft')
        engine.wait_for_function('Module._wf_read_mailbox(732)<.75')
        page.keyboard.up('ArrowLeft')
        page.keyboard.down('ArrowDown')
        engine.wait_for_function('Module._wf_read_mailbox(732)===1')
        page.keyboard.up('ArrowDown')
        engine.wait_for_function('Module._wf_read_mailbox(732)>1.02')
    if level == 'study_striker':
        box = frame.locator('#canvas').bounding_box()
        reset = frame.get_by_role('button', name='Reset', exact=True)
        for fire, x, hit, far in [(page.mouse.click,.32,4,7), (page.touchscreen.tap,.68,7,4)]:
            fire(box['x']+x*box['width'], box['y']+.465*box['height'])
            engine.wait_for_function('''i=>{
                const read=Module._wf_read_mailbox;
                return read(801+6*i)>1 && [803,804,805].some(b=>Math.abs(read(b+6*i))>.02);
            }''', arg=hit)
            assert abs(engine.evaluate('i=>Module._wf_read_mailbox(801+6*i)',arg=far))<.1
            reset.tap()
            engine.wait_for_function('''()=>{
                const read=Module._wf_read_mailbox;
                return !read(730) && !read(716) && Array.from({length:12},(_,i)=>Math.abs(read(801+6*i))<.01).every(Boolean);
            }''')
        page.keyboard.down('ArrowRight')
        engine.wait_for_function('Module._wf_read_mailbox(872)>.6')
        page.keyboard.up('ArrowRight')
        for shots in (1,2):
            frame.get_by_role('button', name='Fire', exact=True).click()
            engine.wait_for_function('n=>Module._wf_read_mailbox(730)===n && !Module._wf_read_mailbox(716)',arg=shots)
    if level == 'study_hatchery':
        bar.get_by_text('1 / 4 · Next shell blue').wait_for()
        frame.get_by_role('button', name='Shell', exact=True).tap()
        bar.get_by_text('1 / 4 · Next shell orange').wait_for()
        canvas = frame.locator('#canvas').bounding_box()
        for event, x, count in [(page.touchscreen.tap,.82,2), (page.mouse.click,.18,1)]:
            event(canvas['x']+canvas['width']*x, canvas['y']+canvas['height']*.6)
            engine.wait_for_function('n=>Module._wf_read_mailbox(730)===n', arg=count)
        assert engine.evaluate('Module._wf_read_mailbox(731)===0 && Module._wf_read_mailbox(734)>0')
        for count in (2,3,4,0,1):
            name = 'Clear' if count==0 else 'Hatch'
            frame.get_by_role('button', name=name, exact=True).click()
            engine.wait_for_function('n=>Module._wf_read_mailbox(730)===n && Module._wf_read_mailbox(716)===0', arg=count)
            ids = engine.evaluate('[731,732,733,734].map(i=>Module._wf_read_mailbox(i))')
            assert len(set(ids)-{0}) == count
    if level == 'study_impact':
        bar.get_by_text('Pause').click()
        before = int(bar.locator('span').inner_text().split()[1])
        for increment in (1, 2):
            bar.get_by_text('Step +1').click()
            bar.get_by_text(f'Frame {before+increment}', exact=True).wait_for()
            page.wait_for_timeout(250)
            assert int(bar.locator('span').inner_text().split()[1]) == before+increment
        bar.get_by_text('Resume').click()
        bar.get_by_text(f'Frame {before+2}', exact=True).wait_for(state='hidden')
    if level == 'study_cabinet':
        bar.get_by_text('About').click()
        assert bar.locator('strong').inner_text() == 'Cabinet of wonders · v2.0'
        assert bar.locator('canvas').evaluate('el=>el.width===256 && el.height===144')
        bar.get_by_text('Close').click()
    if level == 'study_circus':
        expected = engine.evaluate("performance.getEntriesByType('resource').find(e=>e.name.endsWith('.bin')).decodedBodySize.toLocaleString()")
        assert expected != '0' and bar.inner_text().startswith(expected+' bytes')
    if level == 'study_flipbook':
        bar.get_by_text('Watch desktop capture').click()
        engine.wait_for_function("document.querySelector('video').currentTime>0")
        assert bar.locator('video').evaluate('el=>el.videoWidth===960 && el.videoHeight===540')
        bar.get_by_text('Close capture').click()
        assert bar.locator('video').evaluate('el=>el.paused && el.hidden')
    if level == 'study_depth':
        gauge = bar.locator('input')
        box = gauge.bounding_box()
        y = box['y'] + box['height']/2
        page.mouse.move(box['x'] + .8*box['width'], y)
        page.mouse.down()
        engine.wait_for_function('Module._wf_read_mailbox(730)>6')
        page.mouse.move(box['x'] + box['width']/2, y, steps=5)
        bar.get_by_text('Depth 4.0 m').wait_for()
        page.mouse.up()
        assert float(gauge.input_value()) == 4
        page.keyboard.down('ArrowLeft')
        engine.wait_for_function('Module._wf_read_mailbox(730)<3.9')
        page.keyboard.up('ArrowLeft')
        assert float(gauge.input_value()) < 4
    if level in ('study_courier', 'study_tug'):
        pad = frame.locator('#joystick').bounding_box()
        page.mouse.move(pad['x']+.83*pad['width'], pad['y']+.5*pad['height'])
        page.mouse.down()
        engine.wait_for_function('Module._wf_read_mailbox(730)>0.05')
        page.mouse.up()
        engine.wait_for_function('Module._wf_read_mailbox(716)===0')
        x = engine.evaluate('Module._wf_read_mailbox(730)')
        page.wait_for_timeout(300)
        assert engine.evaluate('Module._wf_read_mailbox(730)') == x
        page.keyboard.down('Space')
        engine.wait_for_function('Module._wf_read_mailbox(730)===0')
        page.keyboard.up('Space')


def exercise(page, ids):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text[:160]) if
            m.text.lower().startswith(('zforth error', 'zforth compile error')) else None)
    page.set_default_timeout(45000)
    page.goto('http://127.0.0.1:17828/v2/')
    assert page.locator('#features article').count() == 92
    assert not page.locator('#demos, script[src*="demos.js"], .playable, iframe, script[src*="launch.js"]').count()
    page.locator('#features .photo').first.click()
    page.locator('dialog[open] #close').click()
    pine = page.locator('#features #three-pines')
    pine.locator('input').press('End')
    pine.locator('canvas').wait_for()
    assert pine.locator('b').text_content() == '1.50 resize'
    pine.locator('a').click()
    page.wait_for_url('**/v2/play/?scale=1.5#three-pines')
    assert pine.locator('input').input_value() == '1.5'
    assert not page.locator('iframe').count()
    page.locator('nav .play-link').click()
    page.wait_for_url('**/v2/')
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
    studies = page.evaluate('Object.keys(featureStudies)') + ['baseline']
    if ids == 'studies':
        ids = studies
    assert set(page.locator('#features article').evaluate_all('cards=>cards.map(c=>c.dataset.level)')) == set(studies)
    assert not page.locator('iframe').count()
    routes = page.evaluate('Object.keys(launchTitles)')
    targets = page.locator('article.playable').evaluate_all('cards=>cards.map(c=>c.dataset.level)')
    assert targets.count('baseline') == 2
    assert len(targets) == len(set(targets)) + 1
    assert 'study_footprint' not in targets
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
        if level == 'scalecard':
            pine.locator('input').evaluate("""el=>{
                el.value=.78;
                el.dispatchEvent(new Event('input'));
            }""")
            assert pine.locator('b').text_content() == '0.78 resize'
            assert not page.locator('#level-view').count()
        y = click(page.locator(f'article[data-level="{level}"] .photo').last)
        frame = running()
        assert frame.locator('#game-title').text_content() == page.locator('#level-name').text_content()
        host_controls(page, frame, level)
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
    page.emulate_media(reduced_motion='reduce')
    search = page.locator('#features input[type=search]')
    search.fill('sky courier')
    target = page.locator('article[data-level=study_courier] .photo')
    y = click(target)
    frame = running()
    engine = page.locator('iframe').element_handle().content_frame()
    assert engine.evaluate("document.querySelector('#touch').scrollWidth<=innerWidth")
    view = frame.get_by_role('button', name='View', exact=True)
    view.tap()
    engine.wait_for_function('Module._wf_read_mailbox(713)===1')
    page.set_viewport_size({'width': 844, 'height': 390})
    frame.locator('#menu-toggle').tap()
    frame.locator('#focus').tap()
    assert engine.evaluate('Module._wf_read_mailbox(713)') == 1
    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('.return').tap()
    closed(y)
    assert target.evaluate('el=>el===document.activeElement')
    search.fill('')
    page.emulate_media(reduced_motion='no-preference')
    print('PASS touch, reduced motion, rotation, focus and study search', flush=True)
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


def mobile_studies(browser):
    """Exercise the animated handoff and real touch events at both ends and mid-grid."""
    tab = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    tab.set_default_timeout(45000)
    tab.goto('http://127.0.0.1:17828/v2/play/#features')
    cards = tab.locator('#features article.playable')
    cards.first.wait_for()
    size = cards.count()
    for index in [0, size // 2, size-1]:
        card = cards.nth(index)
        name = card.get_attribute('data-level')
        button = card.locator('.photo')
        button.evaluate('el=>el.scrollIntoView({block:"center",behavior:"instant"})')
        y = tab.evaluate('scrollY')
        button.tap()
        tab.wait_for_selector('#level-view.live')
        game = tab.locator('iframe').element_handle().content_frame()
        assert game.evaluate('document.querySelector("#touch").scrollWidth<=innerWidth')
        if name == 'study_flipbook':
            game.get_by_text('Watch desktop capture').tap()
            game.wait_for_function('document.querySelector("video").currentTime>0')
        elif game.locator('.actions [data-code=Space]').count():
            game.locator('.actions [data-code=Space]').tap()
            game.wait_for_function('Module._wf_read_mailbox(712)===1 && Module._wf_read_mailbox(716)===0')
        tab.locator('.return').tap()
        tab.wait_for_selector('#level-view', state='detached')
        assert abs(y-tab.evaluate('scrollY')) < 2 and button.evaluate('el=>el===document.activeElement')
        print('PASS mobile', index+1, name, flush=True)
    tab.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--all', action='store_true', help='Check every distinct launch target')
    modes.add_argument('--studies', action='store_true', help='Check every enabled study')
    modes.add_argument('--mobile', action='store_true', help='Check touch input and return at three grid positions')
    args = parser.parse_args()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
        if args.mobile:
            mobile_studies(browser)
            browser.close()
            raise SystemExit(0)
        tab = browser.new_page(viewport={'width': 940, 'height': 620}, has_touch=True)
        exercise(tab, [] if args.all else 'studies' if args.studies else [
            'study_impact', 'study_depth', 'study_hatchery', 'study_striker', 'study_circus', 'study_flipbook', 'study_cabinet',
            'baseline', 'study_tug', 'study_courier', 'snowgoons', 'moon_site01',
            'pose_ray', 'crab_tanks', 'study_scales', 'study_fan', 'study_saturn', 'scalecard'])
        browser.close()
