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
    source.unlink()
    assert subprocess.run(tool + ['--check']).returncode != 0


def test_gallery_art_and_languages():
    if not shutil.which('node'):
        pytest.skip('Node is required to read the static JS catalog')
    code = '\n'.join((SITE / name).read_text() for name in ['features.js', 'demos.js', 'symbols.js'])
    data = json.loads(subprocess.check_output(['node', '-'], text=True, input=code + '''
        console.log(JSON.stringify({features, demos, examples, motifs, drawings}));
    '''))
    images = set(data['demos'])
    assert 'condo_639_640' in images
    assert images.isdisjoint({'condo_639_640_touch', 'condo_639_640_tour', 'balcony_window'})
    assert images.isdisjoint({'mm_practice', 'mm_practice_blender', 'mm_practice_blender_rt'})
    for menu in ('clocks-menu', 'aquarium-menu', 'advent-menu', 'main-cd', 'smb-menu'):
        for line in (ROOT / 'wflevels' / (menu + '.manifest')).read_text().splitlines():
            if line.startswith('level '):
                assert line.split()[1].removesuffix('-standalone.iff') in images
    assert data['motifs'].keys() <= data['drawings'].keys()
    illustrated = [title for titles in data['motifs'].values() for title in titles]
    languages = set()
    titles = set()
    for category, title, _, *photo in data['features']:
        assert title not in titles
        titles.add(title)
        assert len(photo) + illustrated.count(title) + int(title in data['examples']) == 1, title
        images.update(photo)
        if category == 'Languages':
            languages.add(title)
    assert languages == set(data['examples']) == {
        'Lua 5.4', 'Forth', 'Fennel', 'JavaScript', 'Wren', 'PILOT', 'WebAssembly'}
    assert 'neural-forth' in titles
    assert set(illustrated) <= titles
    assert images == set(json.loads((SITE / 'sources.json').read_text()))
