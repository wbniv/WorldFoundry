"""Offline release-gallery checks. No Chrome or network required."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'docs/release-2'


def test_media_current():
    subprocess.run([sys.executable, SITE / 'media.py', '--check'], check=True)


def test_source_and_output_changes(tmp_path):
    site = tmp_path / 'docs/release-2'
    site.mkdir(parents=True)
    shutil.copy(SITE / 'media.py', site)
    source = tmp_path / 'capture.webp'
    source.write_bytes(b'first')
    (site / 'sources.json').write_text('{"scene":{"source":"capture.webp"}}')
    tool = [sys.executable, site / 'media.py']
    subprocess.run(tool, check=True)
    output = site / 'media/scene.webp'
    source.write_bytes(b'second')
    assert subprocess.run(tool + ['--check']).returncode != 0
    assert output.read_bytes() == b'first'
    subprocess.run(tool, check=True)
    assert output.read_bytes() == b'second'
    output.write_bytes(b'changed')
    assert subprocess.run(tool + ['--check']).returncode != 0
    subprocess.run(tool, check=True)
    subprocess.run(tool + ['--check'], check=True)
    for enabled in (False, True):
        recipe = {'scene': {'source': 'capture.webp', 'enabled': enabled}}
        (site / 'sources.json').write_text(json.dumps(recipe))
        assert subprocess.run(tool + ['--check']).returncode != 0
        subprocess.run(tool, check=True)
        assert ('"scene"' in (site / 'visibility.js').read_text()) == (not enabled)
        assert output.read_bytes() == b'second'
        subprocess.run(tool + ['--check'], check=True)
    source.unlink()
    assert subprocess.run(tool + ['--check']).returncode != 0


def test_gallery_art_and_languages():
    if not shutil.which('node'):
        pytest.skip('Node is required to read the static JS catalog')
    code = '\n'.join((SITE / name).read_text() for name in ['features.js', 'demos.js', 'visibility.js'])
    data = json.loads(subprocess.check_output(['node', '-'], text=True, input=code + '''
        console.log(JSON.stringify({features, demos, examples, diagrams, disabled: [...disabledCards], parked: [...parkedCards], hidden: [...hiddenCards]}));
    '''))
    images = set(data['demos'])
    images.add('pine-steps')
    sources = json.loads((SITE / 'sources.json').read_text())
    disabled = {k for k, v in sources.items() if not v.get('enabled', True)}
    assert disabled == set(data['disabled'])
    parked = {k for k, v in sources.items() if v.get('parked')}
    assert parked == set(data['parked']) == {'pilot', 'pilot_demo'}
    assert set(data['hidden']) == disabled | parked
    assert not parked & disabled and 'pilot_demo' in images
    assert 'marble-madness-3d-astra' in images - set(data['hidden'])
    assert 'GPT-6 Astra' in data['demos']['marble-madness-3d-astra'][2]
    assert {'marble-madness', 'marble-madness-2'} <= images & disabled
    assert {'condo_639_640', 'spawn_study'} <= images - disabled
    assert {'condo_639_640_touch', 'condo_639_640_tour', 'balcony_window',
            'mm_practice', 'mm_practice_blender', 'mm_practice_blender_rt',
            'style_flat_anime', 'style_flat_realistic'} <= images & disabled
    assert {'level-picker', 'desktop-builds', 'packed-audio', 'level-menu',
            'sound-banks', 'short-menu-presses', 'local-ci', 'blender-test-matrix', 'individual-game-apps',
            'frame-rate-mailbox', 'show-framerate', 'soundfont-subsets',
            'desktop-navigation', 'hold-to-repeat', 'smoke-detail',
            'device-performance-tiers', 'mailbox-writes', 'about-sheets'} <= disabled
    for menu in ('clocks-menu', 'aquarium-menu', 'advent-menu', 'main-cd', 'smb-menu'):
        for line in (ROOT / 'wflevels' / (menu + '.manifest')).read_text().splitlines():
            if line.startswith('level '):
                assert line.split()[1].removesuffix('-standalone.iff') in images
    registry = json.loads((ROOT / 'wflevels/build-levels.json').read_text())
    # TM.30 Betta is a menu-less background for the assistant unlock page.
    helpers = {'cuckoo_village_assets', 'cuckoo_village_layout', 'tm30_betta'}
    assert set(registry['levels']) - helpers <= images
    assert {'walden_ducks', 'crab_tanks', 'signal_cathedral', 'crab_choir'} <= images - disabled
    assert data['features'][0][1] == 'Real-time collaboration'
    platforms = {title for category, title, _, file, *_ in data['features']
                 if category == 'Platforms' and Path(file).stem not in disabled}
    assert {'Linux', 'macOS', 'iOS · iPhone and iPad', 'Android', 'Chromecast with Google TV', 'Browser player'} <= platforms
    languages = set()
    titles = set()
    artwork = set()
    studies = json.loads((SITE / 'play/studies.json').read_text())
    images.update(studies)
    for category, title, _, filename, kind, description, *study in data['features']:
        if study:
            assert all(key in studies for key in study) or (title == 'Baseline level' and study == ['baseline'])
        assert title not in titles
        titles.add(title)
        assert kind and description.strip(), title
        assert filename not in artwork, title
        artwork.add(filename)
        assert (SITE / 'media' / filename).is_file(), title
        images.add(Path(filename).stem)
        if Path(filename).stem in parked:
            titles.remove(title)
            continue
        if Path(filename).stem in disabled:
            titles.remove(title)
            continue
        if title in {'Blender add-ons', 'Linux', 'macOS', 'iOS · iPhone and iPad', 'Android', 'Chromecast with Google TV'}:
            assert kind == 'Icon' and filename.endswith('.svg')
        if category == 'Graphics':
            assert kind == 'Engine capture', title
        if category == 'Languages':
            languages.add(title)
    assert languages == set(data['examples']) - {'PILOT'} == {
        'Lua 5.4', 'Forth', 'Fennel', 'JavaScript', 'Wren', 'WebAssembly'}
    assert 'PILOT' in data['examples'] and 'PILOT' not in titles
    assert {'neural-forth', 'Skeletal rigging', 'Audio-reactive screensavers'} <= titles
    assert {'Phone controller', 'Blender scenes on demand'} <= titles
    assert data['diagrams']['phone-controller.webp'][0] == 'phone-choices.webp'
    assert {'Particle effects', 'Per-object settings', 'Scene debugging'} <= titles
    assert titles.isdisjoint({'Property catalog', 'Mailbox writes'})
    assert {'Frame rate', '4K support', 'Incremental builds', 'Level picker', 'Runtime object picker'} <= titles
    assert '4k-support.svg' in artwork
    assert titles.isdisjoint({'Frame rate mailbox', 'Show framerate', 'SoundFont subsets',
                              'Desktop navigation', 'Hold to repeat', 'Smoke detail presets'})
    assert {'asset-browser.webp', 'browser_player.webp', 'per-object-scale.webp'} <= artwork
    assert {'backface-culling.webp', 'deformed-surfaces.webp', 'static-mesh-culling.webp',
            'static-mesh-batching.webp', 'calculated-shadows.webp', 'key-lighting.webp',
            'ambient-light-from-blender.webp', 'frame-stepping.webp', 'chat.webp', 'live-object-changes.webp',
            'touch-controls.webp', 'video-capture.webp'} <= data['diagrams'].keys()
    for capture, (diagram, alt) in data['diagrams'].items():
        assert capture in artwork and alt and (SITE / 'media' / diagram).is_file()
        images.add(Path(diagram).stem)
    assert images == set(sources)


def test_shared_art_inputs(tmp_path):
    site = tmp_path / 'docs/release-2'
    site.mkdir(parents=True)
    shutil.copy(SITE / 'media.py', site)
    source = tmp_path / 'drawing.svg'
    source.write_text('<svg/>')
    generator = tmp_path / 'draw.mjs'
    generator.write_text('first')
    recipes = {name: {'source': 'drawing.svg', 'inputs': ['draw.mjs'] if name != 'other' else []}
               for name in ['face', 'rotation', 'other']}
    (site / 'sources.json').write_text(json.dumps(recipes))
    tool = [sys.executable, site / 'media.py']
    subprocess.run(tool, check=True)
    assert (site / 'media/face.svg').read_bytes() == source.read_bytes()
    generator.write_text('second')
    result = subprocess.run(tool + ['--check'], text=True, capture_output=True)
    assert result.returncode != 0
    assert {line.split(':')[0] for line in result.stderr.splitlines()} == {'face', 'rotation'}


def test_playable_cards():
    """All visible demos and runtime feature cards need explicit, valid destinations."""
    if not shutil.which('node'):
        pytest.skip('Node is required to read the static JS catalog')
    code = '\n'.join((SITE / name).read_text() for name in
                     ['features.js', 'demos.js', 'visibility.js', 'play/launch.js'])
    subprocess.run(['node', '-'], text=True, check=True, input=code + '''
        const assert = require('node:assert/strict');
        const fs = require('node:fs');
        const studies = JSON.parse(fs.readFileSync('docs/release-2/play/studies.json'));
        const recipes = JSON.parse(fs.readFileSync('wflevels/build-levels.json')).optional;
        const music = JSON.parse(fs.readFileSync('docs/release-2/play/music/pieces.json')).levels;
        for (const id of Object.keys(music)) assert(demos[id],'No demo card for '+id);
        const assigned = new Set();
        for (const [,title,,,,,id] of studyCards) {
            if (title==='Baseline level') {
                assert.equal(id,'baseline');
                assert(demos[id]);
                continue;
            }
            assert(studies[id],title);
            assert(!Object.hasOwn(demos,id) || music[id],title);
            assert(!assigned.has(id),title);
            assigned.add(id);
            assert(studies[id].hint && studies[id].description,title);
            assert(recipes[id].inputs.includes('wflevels/feature_studies/'+id+'.py'),id);
            assert(fs.existsSync('docs/release-2/media/'+id+'.webp'),id);
        }
        assert.equal(assigned.size,35);
        assert.deepEqual(studyCards.filter(row=>row[1]==='Embedded rendering').map(row=>row[6]),
            ['study_pair','study_depth']);
        assert.equal(studies.study_footprint.enabled,false);
        assert.equal(studies.study_footprint.replacedBy,'baseline');
        assert.deepEqual(assigned,new Set(Object.keys(studies).filter(id=>!studies[id].replacedBy)));
        const studyId = title => features.find(row=>row[1]===title)[6];
        assert.equal(studyId('Backface culling'),'study_fan');
        assert.equal(studyId('Browser player'),'study_courier');
        assert.equal(studyId('Spawn templates'),'study_hatchery');
    ''', cwd=ROOT)


def test_study_posters_and_recipes():
    """A poster depends on its own level source, and it matches the player canvas."""
    from PIL import Image

    music = json.loads((SITE / 'play/music/pieces.json').read_text())['levels']
    studies = json.loads((SITE / 'play/studies.json').read_text())
    images = json.loads((SITE / 'sources.json').read_text())
    recipes = json.loads((ROOT / 'wflevels/build-levels.json').read_text())['optional']
    for name, row in studies.items():
        if not row['enabled']:
            assert row.get('host') == 'Android TV' or row.get('replacedBy') == 'baseline'
        elif name in music:
            assert 'buttons' not in row   # The music controls replace them.
        else:
            assert row['buttons'] and set(row['buttons']) <= {'ArrowUp', 'ArrowDown', 'Space'}
        recipe = recipes[name]
        assert recipe['command'] == ['python3', 'wflevels/build-study.py', name]
        assert recipe['output_dir'] == 'build/feature-studies'
        assert set(recipe['inputs']) <= set(images[name]['inputs'])
        assert 'wflevels/feature_studies/capture.py' in images[name]['inputs']
        assert all((ROOT / item).is_file() for item in recipe['inputs'])
        with Image.open(SITE / 'media' / (name + '.webp')) as poster:
            assert poster.format == 'WEBP' and poster.size == (960, 540), name
    assert 'docs/release-2/play/study_flipbook.mp4' in images['study_flipbook']['inputs']


def test_pine_frames():
    """The slider covers both extremes and the authored size of the center tree."""
    from PIL import Image, ImageChops

    images = json.loads((SITE / 'sources.json').read_text())
    assert images['per-object-scale'] == images['scalecard']
    assert set(images['pine-steps']['inputs']) == set(images['scalecard']['inputs']) | {
        'wflevels/feature_studies/scale_frames.py'}
    with Image.open(SITE / 'media/pine-steps.webp') as sheet:
        assert sheet.size == (4096, 2016)
        centers = []
        for i in (0, 25, 50):
            x, y = (i % 8)*512, (i // 8)*288
            centers.append(sheet.crop((x+180, y+32, x+302, y+218)).convert('RGB'))
        for a, b in zip(centers, centers[1:]):
            assert ImageChops.difference(a, b).convert('L').getextrema()[1] > 60


def test_study_meter():
    if not shutil.which('node'):
        pytest.skip('Node is required to exercise the WebGL call counter')
    source = (SITE / 'play/meter.js').read_text()
    subprocess.run(['node', '--input-type=module', '-'], check=True, text=True, input=source + """
        import assert from 'node:assert/strict';
        const gl = {
            TRIANGLES:4, getUniformLocation(){return {}}, useProgram(){}, uniform1i(){},
            drawElements(){}, drawArrays(){}, drawArraysInstanced(){}, drawElementsInstanced(){}
        };
        const canvas = {getContext(){return gl}};
        const read = drawMeter(canvas);
        canvas.getContext('webgl2');
        const lit = {}, sky = {};
        gl.useProgram(lit);
        gl.uniform1i(gl.getUniformLocation(lit,'u_count'), 3);
        gl.drawElements(4,6,0,0);
        gl.useProgram(sky);
        gl.drawArrays(4,0,3);
        gl.useProgram(lit);
        gl.drawElementsInstanced(4,3,0,0,2);
        assert.deepEqual(read(),{calls:3,triangles:5,assignments:6});
        gl.drawArraysInstanced(4,0,6,4);
        assert.deepEqual(read(),{calls:1,triangles:8,assignments:3});
        assert.deepEqual(read(),{calls:0,triangles:0,assignments:0});
    """)


def test_study_tap_and_single_frame():
    """An action survives a tap between ticks. Blur still releases it immediately."""
    if not shutil.which('node'):
        pytest.skip('Node is required to exercise the player controls')
    source = (SITE / 'play/study-controls.js').read_text()
    subprocess.run(['node', '--input-type=module', '-'], check=True, text=True, input=source + """
        import assert from 'node:assert/strict';
        const listeners = {}, releases = [], buttons = [];
        const parent = {append(el){buttons.push(el)}};
        globalThis.document = {
          body:{classList:{add(){}}}, activeElement:{id:'canvas'},
          getElementById(){return {}}, querySelectorAll(){return []},
          createElement(){return {append:parent.append}}, querySelector(){return {append(){}}}
        };
        globalThis.KeyboardEvent = class {
          constructor(type, args){Object.assign(this,args,{type})}
          stopImmediatePropagation(){this.cancel = true}
        };
        let flags = 0, stopped = false;
        globalThis.window = {
          addEventListener(type,fn){listeners[type] = fn},
          dispatchEvent(e) {
            listeners[e.type](e);
            if (e.type==='keyup' && !e.cancel) releases.push(e.code);
          },
          Module:{
            _wf_read_mailbox(box){assert.equal(box,716);return flags},
            pauseMainLoop(){stopped = true},
            resumeMainLoop(){stopped = false}
          }
        };
        const actions = bindActions({buttons:{ArrowUp:'View'},hint:'Change view'});
        function tap(code) {
          for (const type of ['keydown','keyup'])
            window.dispatchEvent(new KeyboardEvent(type,{code,bgpSynthetic:true}));
        }
        tap('ArrowUp');
        actions.tick();
        assert.deepEqual(releases,[]);
        flags = 2048;
        actions.tick();
        actions.tick();
        assert.deepEqual(releases,['ArrowUp']);
        tap('ArrowLeft');
        tap('ArrowUp');
        actions.clear();
        assert.deepEqual(releases,['ArrowUp','ArrowLeft','ArrowUp']);
        const player = transport();
        const [counter,pause,step] = buttons;
        player.tick();
        pause.onclick();
        assert(stopped);
        player.pause(true);
        player.pause(false);
        assert(stopped);
        step.onclick();
        assert(!stopped);
        player.tick();
        assert(stopped);
        assert.equal(counter.textContent,'Frame 2');
        pause.onclick();
        assert(!stopped);
    """)


def test_music():
    """Each piece is small, credited and pinned, and a tone lands in Homeboard's band."""
    data = json.loads((SITE / 'play/music/pieces.json').read_text())
    files = [piece['file'] for piece in data['pieces']]
    opening = list(data['levels'].values())
    assert set(opening) <= set(files) and len(set(opening)) == len(opening)   # Each level has its own piece.
    for piece in data['pieces']:
        assert 500_000 < (SITE / 'play/music' / piece['file']).stat().st_size < 2_000_000
        assert piece['title'] and piece['credit'] and piece['page'].startswith('https://archive.org/')
        assert piece['licence'].startswith('https://creativecommons.org/publicdomain/')
        assert len(piece['sha256']) == 64
    if not shutil.which('node'):
        pytest.skip('Node is required to run the band formula')
    subprocess.run(['node', '--input-type=module', '-'], text=True, check=True, cwd=ROOT, input='''
        import assert from 'node:assert/strict';
        import {readFileSync} from 'node:fs';
        const code = readFileSync('docs/release-2/play/music.js','utf8');
        const {levels} = await import('data:text/javascript,'+encodeURIComponent(code));
        const silent = new Float32Array(2048).fill(-Infinity), tone = silent.slice();
        // 1 kHz on the right only, at -40 dB in one bin.
        tone[Math.round(1000*4096/48000)] = -40;
        const {bands,walls} = levels(silent,tone,48000);
        const db = 10*Math.log10(2*.0001/.3046);
        assert(Math.abs(bands[4]-(db+58+5)/50)<1e-6);
        assert(bands.every((x,i)=>i===4 || x===0));
        assert(Math.abs(walls[15]-(db+65)/60)<1e-6);
        assert(walls.every((x,i)=>i===15 || x===0));
    ''')


@pytest.mark.skipif(not shutil.which('node'), reason='Node is required for the gallery packer')
def test_data_view_payloads():
    subprocess.run(['node', '--input-type=module'], text=True, check=True, cwd=ROOT, input="""
        import assert from 'node:assert/strict';
        import {readFileSync} from 'node:fs';
        import {withStudio} from './docs/release-2/play/studio.mjs';
        import {mountStudio} from './docs/release-2/play/mount-studio.mjs';
        let reference;
        for (const id of ['filesys','treemap','filelight','dome']) {
          const original = readFileSync('wflevels/'+id+'-standalone.iff');
          assert.equal(mountStudio(original),original);
          const packed = withStudio(original);
          assert.equal(packed.readUInt32LE(4)+8,packed.length);
          assert.equal(packed.length%2048,0);
          const files = new Map();
          let cwd;
          const raw = mountStudio(packed,{
            mkdirTree(){}, utime(){},
            symlink(src,dst){assert.equal(dst,'/Studio'+src)},
            chdir(path){cwd=path},
            writeFile(path,bytes){files.set(path,bytes.length)}
          });
          assert.deepEqual(raw,original);
          assert.equal(cwd,'/Studio');
          assert(files.size>150);
          assert(new Set(files.values()).size>15);
          if(reference) assert.deepEqual(files,reference);
          reference=files;
          const bad=withStudio(original);
          bad.write('../',bad.indexOf('readme.md'));
          assert.throws(()=>mountStudio(bad,{}),/Invalid studio file/);
        }
    """)
