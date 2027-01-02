"""Check the locally staged private gallery in Chrome. See ../README.md."""
import argparse
import io
import os
import wave
from playwright.sync_api import sync_playwright


# Point WF_GALLERY at the deployed site, with its password in WF_GALLERY_PASSWORD, to check that instead.
SITE = os.environ.get('WF_GALLERY', 'http://127.0.0.1:17828')
LOGIN = {'http_credentials': {'username': 'preview', 'password': os.environ['WF_GALLERY_PASSWORD']}} if os.environ.get('WF_GALLERY_PASSWORD') else {}

def host_controls(page, frame, level):
    engine = page.locator('iframe').element_handle().content_frame()
    bar = frame.locator('.study-controls')
    if page.evaluate('id=>Object.hasOwn(featureStudies,id)', level):
        start = engine.evaluate('Module._wf_read_mailbox(710)')
        engine.wait_for_function('t=>Module._wf_read_mailbox(710)>t', arg=start, timeout=15000)
        expected = page.evaluate('id=>featureStudies[id].buttons', level)
        buttons = frame.locator('.actions [data-code]')
        # Spectrum garden has no actions of its own.
        assert not expected or buttons.evaluate_all('''items=>Object.fromEntries(
            items.map(b=>[b.dataset.code,b.getAttribute('aria-label')]))''') == expected
    if level == 'aquarium_arowana':
        demo = bar.get_by_role('button', name='Demo')
        engine.wait_for_function('Module._wf_read_mailbox(787) && Module._wf_read_mailbox(747)>1')
        frame.locator('#canvas').click()
        page.keyboard.down('ArrowLeft')
        try:
            engine.wait_for_function('!Module._wf_read_mailbox(787)')
        finally:
            page.keyboard.up('ArrowLeft')
        engine.wait_for_function('Module._wf_read_mailbox(747)===0')
        assert demo.get_attribute('aria-pressed') == 'false'
        demo.click()
        engine.wait_for_function('Module._wf_read_mailbox(787) && Module._wf_read_mailbox(747)>1')
    if level in ('filesys','filelight','dome','treemap'):
        assert engine.evaluate("FS.cwd()==='/Studio' && FS.stat('Characters/Pepe/Pepe.png').size===38*1024")
    if level == 'impasto_study':
        divider = frame.locator('.paint-divider input')
        assert divider.input_value() == '50'
        engine.wait_for_function("""() => {
            const other = document.querySelector('.paired-view iframe').contentWindow.Module;
            return Module._wf_read_mailbox(578)===1 && other._wf_read_mailbox(578)===0 &&
                Module._wf_read_mailbox(721)>0 &&
                [721,730,731,732].every(i=>Module._wf_read_mailbox(i)===other._wf_read_mailbox(i));
        }""")
        box = divider.bounding_box()
        page.mouse.click(box['x']+.8*box['width'], box['y']+.5*box['height'])
        assert int(divider.input_value()) > 70
        engine.wait_for_function("document.activeElement.id==='canvas'")
        for i,label in enumerate(['Camera','Flow','Light'],722):
            frame.locator('.paint-options').get_by_role('button', name=label).tap()
            engine.wait_for_function("i=>document.querySelector('.paired-view iframe').contentWindow.Module._wf_read_mailbox(i)===1",arg=i)
        page.keyboard.down('ArrowDown')
        engine.wait_for_function('[722,723,724].every(i=>!Module._wf_read_mailbox(i))')
        page.keyboard.up('ArrowDown')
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
    if level == 'study_saturn':
        # A full sweep crosses both outer hoops before manual takeover.
        for direction in (1, -1):
            engine.wait_for_function('s=>s*Module._wf_read_mailbox(730)>1.25', arg=direction)
        for key, sign in [('ArrowRight',1), ('ArrowLeft',-1)]:
            page.keyboard.down(key)
            engine.wait_for_function('s=>Module._wf_read_mailbox(714) && s*Module._wf_read_mailbox(730)>1', arg=sign)
            page.keyboard.up(key)
            engine.wait_for_function('!Module._wf_read_mailbox(716)')
        for button, field in [('Shadow',712), ('View',713), ('Shadow',712)]:
            before = engine.evaluate('i=>Module._wf_read_mailbox(i)',field)
            frame.get_by_role('button', name=button, exact=True).tap()
            engine.wait_for_function('([i,b])=>Module._wf_read_mailbox(i)!==b && !Module._wf_read_mailbox(716)', arg=[field,before])
        frame.get_by_role('button', name='Auto', exact=True).tap()
        engine.wait_for_function('[712,713,714,716].every(i=>!Module._wf_read_mailbox(i))')
    if level == 'study_bloom':
        panel = bar.locator('fieldset')
        assert panel.locator('legend').inner_text() == 'Palette'
        assert panel.get_by_role('button').count() == 6
        start = engine.evaluate('Module._wf_read_mailbox(710)')
        for index, label in [(4, 'Violet'), (0, 'Scarlet')]:
            panel.get_by_role('button', name=label).tap()
            engine.wait_for_function('i=>Module._wf_read_mailbox(731)===i', arg=index)
            assert panel.get_by_role('button', pressed=True).inner_text() == label
        page.keyboard.down('Space')
        engine.wait_for_function('Module._wf_read_mailbox(731)===1')
        page.keyboard.up('Space')
        assert panel.get_by_role('button', pressed=True).inner_text() == 'Rose'
        assert engine.evaluate('Module._wf_read_mailbox(710)') > start
    if level == 'study_striker':
        box = frame.locator('#canvas').bounding_box()
        reset = frame.get_by_role('button', name='Reset', exact=True)
        for fire, y, hit in [(page.mouse.click,.645,0), (page.touchscreen.tap,.37,6)]:
            fire(box['x']+.6*box['width'], box['y']+y*box['height'])
            engine.wait_for_function('i=>Module._wf_read_mailbox(737) & 1<<i', arg=hit)
            reset.tap()
            engine.wait_for_function('[730,716,737].every(i=>!Module._wf_read_mailbox(i))')
        page.keyboard.down('ArrowRight')
        engine.wait_for_function('Module._wf_read_mailbox(740)>1')
        page.keyboard.up('ArrowRight')
        for shots in (1,2):
            frame.get_by_role('button', name='Fire', exact=True).click()
            engine.wait_for_function('n=>Module._wf_read_mailbox(730)===n && !Module._wf_read_mailbox(716)',arg=shots)
    if level == 'study_cargo':
        # One gentle trip up and back at the browser's own frame rate keeps the load.
        # It once shook loose whenever frames and physics steps did not line up.
        engine.wait_for_function('Module._wf_read_mailbox(710)>7.2', timeout=60000)
        assert engine.evaluate('Module._wf_read_mailbox(731)') == 0
        # At the end of the track a hard stop throws crates off.
        page.keyboard.down('ArrowRight')
        engine.wait_for_function('Module._wf_read_mailbox(731)>0')
        page.keyboard.up('ArrowRight')
        for crates in range(1, 9):    # six spawned, then the oldest again
            frame.get_by_role('button', name='Drop a crate', exact=True).click()
            engine.wait_for_function('n=>Module._wf_read_mailbox(730)===n && !Module._wf_read_mailbox(716)', arg=crates)
        frame.get_by_role('button', name='Reload', exact=True).click()
        engine.wait_for_function('[730,731,714,716,750,755].every(i=>!Module._wf_read_mailbox(i))')
    if level == 'study_ragdoll_pile':
        engine.wait_for_function('Module._wf_read_mailbox(730)===10')
        frame.get_by_role('button', name='Go limp', exact=True).click()
        engine.wait_for_function('Module._wf_read_mailbox(734)===0 && !Module._wf_read_mailbox(716)')
        gauge = bar.locator('input')
        gauge.evaluate("el=>{el.value=3; el.dispatchEvent(new Event('change'))}")
        engine.wait_for_function('Module._wf_read_mailbox(733)===3 && Module._wf_read_mailbox(730)===3')
        bar.get_by_text('3 figures').wait_for()
        frame.get_by_role('button', name='Drop again', exact=True).click()
        engine.wait_for_function('Module._wf_read_mailbox(730)===3 && !Module._wf_read_mailbox(716)')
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
    if level == 'study_pair':
        cameras = """sign=>{
            const other = document.querySelector('.reverse-view iframe').contentWindow.Module;
            return sign*Module._wf_read_mailbox(730)<0 && sign*other._wf_read_mailbox(730)>0 &&
                Module._wf_read_mailbox(731)===other._wf_read_mailbox(731);
        }"""
        engine.wait_for_function(cameras,arg=1)
        frame.get_by_role('button',name='Pause',exact=True).tap()
        engine.wait_for_function('Module._wf_read_mailbox(712)===1 && !Module._wf_read_mailbox(716)')
        held = engine.evaluate('Module._wf_read_mailbox(721)')
        frame.get_by_role('button',name='Swap',exact=True).tap()
        engine.wait_for_function(cameras,arg=-1)
        assert engine.evaluate('Module._wf_read_mailbox(721)') == held
        page.keyboard.down('ArrowRight')
        engine.wait_for_function("v=>Module._wf_read_mailbox(721)!==v",arg=held)
        page.keyboard.up('ArrowRight')
        engine.wait_for_function('!Module._wf_read_mailbox(716)')
        frame.get_by_role('button',name='Reset',exact=True).tap()
        engine.wait_for_function(cameras,arg=1)
        engine.wait_for_function('!Module._wf_read_mailbox(712) && Module._wf_read_mailbox(721)>0')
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
    page.goto(SITE+'/v2/')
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
    assert not page.locator('#features a[href*="demo=pilot_demo"]').count()
    page.goto(SITE+'/v2/play/?demo=pilot_demo')
    page.wait_for_url('**/v2/play/?demo=pilot_demo')
    assert page.locator('#demos article:visible').count() == 70
    for hidden in ('pilot_demo', 'marble-madness', 'marble-madness-2'):
        assert not page.locator(f'[data-level="{hidden}"]').count()
        assert page.evaluate('id=>!Object.hasOwn(launchTitles,id)', hidden)
    assert 'GPT-6 Astra' in page.locator('[data-level="marble-madness-3d-astra"]').inner_text()
    page.locator('nav .play-link').click()
    page.wait_for_url('**/v2/')
    assert page.locator('#demo-link').get_attribute('href') == 'play/'
    page.locator('a.play').click()
    page.wait_for_url('**/v2/play/')
    page.locator('#demos .playable').first.wait_for()
    assert page.locator('#demos article').count() == 70
    assert page.locator('#features article:not(.playable)').count() == 0
    studies = page.evaluate('Object.keys(featureStudies)') + ['baseline']
    assert 'study_cabinet' not in studies
    if ids == 'studies':
        ids = studies
    assert set(page.locator('#features article').evaluate_all('cards=>cards.map(c=>c.dataset.level)')) == set(studies)
    assert not page.locator('iframe').count()
    routes = page.evaluate('Object.keys(launchTitles)')
    targets = page.locator('article.playable').evaluate_all('cards=>cards.map(c=>c.dataset.level)')
    assert targets.count('baseline') == 2
    assert targets.count('study_reeds') == 2   # Its own card, and the audio-reactive feature.
    assert len(targets) == len(set(targets)) + 2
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
    tab = browser.new_page(**LOGIN, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    tab.set_default_timeout(45000)
    tab.goto(SITE+'/v2/play/#features')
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
        # Changing browser chrome adjusts viewport height without rotating.
        tab.set_viewport_size({'width': 390, 'height': 780})
        tab.wait_for_function("document.querySelector('.surround article') !== null")
        tab.evaluate('''()=>{
          window.returns=[];
          const modal=document.querySelector('#level-view');
          requestAnimationFrame(function sample(){
            if (!modal.open) return;
            if (modal.classList.contains('leaving')) {
              const rows=modal.querySelector('.surround');
              returns.push([scrollY,!!modal.querySelector('iframe'),!rows.hidden,Number(getComputedStyle(modal).opacity)]);
            }
            requestAnimationFrame(sample);
          });
        }''')
        if index==size // 2:
            tab.go_back()
        else:
            tab.locator('.return').tap()
        tab.wait_for_selector('#level-view', state='detached')
        samples=tab.evaluate('returns')
        assert samples and all(abs(top-y)<2 and frame and rows for top,frame,rows,_ in samples), samples
        assert not tab.locator('iframe').count()
        tab.set_viewport_size({'width': 390, 'height': 844})
        tab.wait_for_function('history.scrollRestoration==="auto"')
        assert abs(y-tab.evaluate('scrollY')) < 2 and button.evaluate('el=>el===document.activeElement')
        print('PASS mobile', index+1, name, flush=True)
    tab.close()


TONES = """async () => {
    const {levels} = await import('/v2/play/engine/adapters/music.js');
    const context = new AudioContext(), result = [];
    await context.resume();
    for (const hz of [47,102,222,484,1049,2280,4945,10800]) {
        const tone = context.createOscillator(), quiet = context.createGain(), analyser = context.createAnalyser();
        Object.assign(analyser,{fftSize:4096,smoothingTimeConstant:0});
        tone.frequency.value = hz;
        quiet.gain.value = .1;
        tone.connect(quiet).connect(analyser);
        tone.start();
        const end = context.currentTime+.2;
        while (context.currentTime<end) await new Promise(requestAnimationFrame);
        const data = new Float32Array(2048);
        analyser.getFloatFrequencyData(data);
        result.push(levels(data,data,context.sampleRate).bands);
        tone.stop();
    }
    return result;
}"""


def music_demos(browser, mobile=False):
    """Play, pause, end, fail and leave the music on every sound-reactive demo."""
    size = {'width': 390, 'height': 844} if mobile else {'width': 1280, 'height': 800}
    context = browser.new_context(**LOGIN, viewport=size, is_mobile=mobile, has_touch=mobile)
    page = context.new_page()
    page.set_default_timeout(45000)
    errors, fetched = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: fetched.append(r.url) if r.url.endswith('.mp3') else None)
    page.goto(SITE+'/v2/play/')
    for i, bands in enumerate(page.evaluate(TONES)):
        # A sine of amplitude 0.1 has a power of 0.005, 23 dB below full scale.
        wanted = (-23.01 + 58 + 1.25*i)/50
        assert abs(bands[i]-wanted) < .05, (i, bands[i], wanted)
        # A window spreads a tone over nearby bins, so a narrow bass band spills into its neighbor.
        assert all(x < (.35 if abs(i-j) == 1 else .05) for j, x in enumerate(bands) if j != i), (i, bands)
    print('PASS each test tone raises its own band')
    # Every band has sounded at some point since the piece began.
    loud = '''(window.peaks ||= Array(8).fill(0)) && [...Array(8).keys()].every(i=>
        (peaks[i]=Math.max(peaks[i],Module._wf_read_mailbox(600+i)))>.3)'''
    calm = '[...Array(8).keys(),...Array(20).keys()].every((n,i)=>Module._wf_read_mailbox((i<8?600:620)+n)===0)'
    titles = set()
    for level in page.evaluate('musicLevels'):
        card = page.locator(f'#demos article[data-level={level}]')
        assert 'with music' in card.locator('.photo').evaluate('el=>getComputedStyle(el,"::after").content')
        assert not fetched, 'Music came down before anyone asked'
        page.route('**/*.mp3', lambda route: route.abort())
        card.locator('.photo').click()
        page.wait_for_selector('#level-view.live')
        frame = page.locator('iframe').element_handle().content_frame()
        big = frame.locator('.music-start')
        toggle = frame.locator('.music-toggle')
        frame.get_by_text('The music did not load').wait_for()
        assert big.is_hidden() and frame.evaluate(calm)
        assert frame.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not frame.locator('#joystick, .actions').first.is_visible()
        assert frame.evaluate('document.getElementById("touch").getBoundingClientRect().bottom<=innerHeight+1')
        assert frame.evaluate('Module.arguments.includes("--property=LevelSettings.Show framerate=0")')
        page.unroute('**/*.mp3')
        toggle.click()
        frame.wait_for_function('Module._wf_read_mailbox(603)>.15')
        page.locator('.return').click()
        page.wait_for_selector('#level-view', state='detached')
        # One click on the card is enough, and the piece waits for the level to appear.
        fetched.clear()
        card.locator('.photo').click()
        page.wait_for_selector('#level-view.live')
        frame = page.locator('iframe').element_handle().content_frame()
        big = frame.locator('.music-start')
        toggle = frame.locator('.music-toggle')
        frame.wait_for_function('Module._wf_read_mailbox(603)>.05')
        assert page.evaluate('galleryAudio.currentTime') < 3
        if mobile:
            link = frame.locator('.music-about a').bounding_box()
            assert link['x']+link['width'] <= size['width']
        frame.wait_for_function(loud)
        assert big.is_hidden() and frame.evaluate('document.activeElement.id') == 'canvas'
        if os.environ.get('WF_MUSIC_SHOTS'):
            page.screenshot(path=f"{os.environ['WF_MUSIC_SHOTS']}/{level}{'-phone' if mobile else ''}.png")
        toggle.click()
        frame.wait_for_function(calm)
        assert toggle.inner_text() == '▶ Play'
        # A click on the level wakes the engine's audio, never music that is paused.
        frame.locator('#canvas').click()
        page.wait_for_function('galleryAudio.state==="suspended"')
        assert frame.evaluate(calm)
        toggle.click()
        frame.wait_for_function('Module._wf_read_mailbox(603)>.15')
        if not mobile:
            frame.locator('.music-volume').fill('0')
            frame.wait_for_function('Module._wf_read_mailbox(603)>.15')
            box = frame.locator('.music-volume').bounding_box()
            page.mouse.click(box['x']+box['width']*.5, box['y']+box['height']/2)
            assert abs(frame.locator('.music-volume').evaluate('el=>el.valueAsNumber')-.5) < .11
            assert frame.evaluate('document.activeElement.id') == 'canvas'
        title = frame.locator('.music-about strong').inner_text()
        assert title not in titles, 'Two levels open with '+title
        titles.add(title)
        opening = fetched[0]
        frame.locator('.music-next').click()
        frame.wait_for_function('Module._wf_read_mailbox(603)>.15')
        assert frame.locator('.music-about strong').inner_text() != title
        assert len([url for url in fetched if url == opening]) == 1, fetched
        frame.locator('#menu-toggle').click()
        frame.locator('#focus').click()
        frame.wait_for_function('Module._wf_read_mailbox(603)>.15')
        # Leaving the page stops the sound as well as the level.
        frame.evaluate('window.dispatchEvent(new Event("blur"))')
        page.wait_for_function('galleryAudio.state==="suspended"')
        frame.locator('#canvas').click()
        page.wait_for_function('galleryAudio.state==="running"')
        second = io.BytesIO()
        with wave.open(second, 'wb') as clip:
            clip.setnchannels(2)
            clip.setsampwidth(2)
            clip.setframerate(48000)
            clip.writeframes(bytes(4*48000))
        page.route('**/*.mp3', lambda route: route.fulfill(body=second.getvalue(), content_type='audio/wav'))
        frame.locator('.music-next').click()
        frame.get_by_text('▶ Play again').wait_for()
        frame.wait_for_function(calm)
        page.unroute('**/*.mp3')
        page.locator('.return').click()
        page.wait_for_selector('#level-view', state='detached')
        assert not page.evaluate('galleryAudio')
        assert not page.locator('iframe').count() and not errors, errors
        fetched.clear()
        print('PASS music', level, '-', title, flush=True)
    context.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--all', action='store_true', help='Check every distinct launch target')
    modes.add_argument('--studies', action='store_true', help='Check every enabled study')
    modes.add_argument('--mobile', action='store_true', help='Check touch input and return at three grid positions')
    modes.add_argument('--music', action='store_true', help='Check the music on the sound-reactive demos')
    parser.add_argument('--gpu', action='store_true', help='Draw with the graphics card instead of in software')
    args = parser.parse_args()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel='chrome', args=[
            '--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=gl-egl', '--disable-accelerated-video-decode'] if args.gpu else ['--enable-unsafe-swiftshader'])
        if args.music:
            music_demos(browser)
            music_demos(browser, mobile=True)
            browser.close()
            raise SystemExit(0)
        if args.mobile:
            mobile_studies(browser)
            browser.close()
            raise SystemExit(0)
        tab = browser.new_page(**LOGIN, viewport={'width': 940, 'height': 620}, has_touch=True)
        exercise(tab, [] if args.all else 'studies' if args.studies else [
            'study_impact', 'study_bloom', 'study_depth', 'study_pair', 'impasto_study', 'study_hatchery', 'study_striker', 'study_cargo', 'study_circus', 'study_flipbook',
            'baseline', 'study_tug', 'study_courier', 'snowgoons', 'moon_site01',
            'aquarium_arowana', 'filesys', 'filelight', 'dome', 'treemap',
            'pose_ray', 'crab_tanks', 'study_scales', 'study_fan', 'study_saturn', 'scalecard'])
        browser.close()
