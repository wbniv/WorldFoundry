"""engine/about_card.h reads what scripts/about_art.py writes (the ABUT chunk)."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art

ART = ROOT / 'docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png'


@pytest.fixture(scope='module')
def tool(tmp_path_factory):
    cxx = shutil.which('g++') or shutil.which('c++')
    if not cxx:
        pytest.skip('no C++ compiler')
    out = tmp_path_factory.mktemp('about') / 'about_card_test'
    subprocess.run([cxx, '-std=c++17', '-Wall', '-Werror', '-I', str(ROOT / 'engine'), str(ROOT / 'tests/about_card_test.cpp'), '-o', str(out)], check=True)
    return out


def run(tool, chunk, *args):
    return subprocess.run([str(tool), *args], input=chunk, capture_output=True, check=False)


def test_the_engine_reads_what_the_exporter_wrote(tool):
    w, h, rgb = about_art.cut_thumbnail(ART)
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', w, h, rgb)
    result = run(tool, chunk)
    assert result.returncode == 0, result.stderr
    name, version, ww, hh, total, runs, covered = result.stdout.decode().strip().split('|')
    assert (name, version, int(ww), int(hh)) == ('Cloudgate Gompa', '1.0.0', 256, 144)
    assert int(total) == sum(rgb)
    assert int(covered) == 32 * 18 and 0 < int(runs) <= 32 * 18


def test_a_damaged_card_is_refused(tool):
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', 4, 4, bytes(48))
    assert run(tool, chunk, 'damaged').returncode == 0


def test_original_artwork_survives_export_and_engine_load(tool):
    from PIL import Image
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', *about_art.cut_thumbnail(ART), artwork=ART)
    with Image.open(ART) as image:
        image = image.convert('RGB')
        expected = f'{image.width} {image.height} '.encode() + image.tobytes()
    result = run(tool, chunk, 'full')
    assert result.returncode == 0 and result.stdout == expected
    assert run(tool, chunk, 'damaged').returncode == 0


def test_non_ascii_name_and_odd_lengths_keep_the_pixels_aligned(tool):
    for name, version in (('Gompa', '1'), ('Cloudgate Gompa ཨ', '12.3.456')):
        chunk = about_art.pack(name, version, 2, 2, bytes(range(12)))
        out = run(tool, chunk).stdout.decode().strip().split('|')
        assert out[:4] == [name, version, '2', '2'] and int(out[4]) == sum(range(12))
