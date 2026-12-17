"""Pictures packed in a .blend are written out at export (wftools/wf_blender/packed_textures.py).

Regression guard for docs/plans/2026-12-17-packed-textures-in-the-blend.md: a level whose
pictures were all packed in its Blender file could not be built without the loose files too.
These are the file rules; real scenes are exported in Blender by
test_packed_pictures_are_exported in tests/test_blender_addon_export.py.
"""
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'wftools' / 'wf_blender'))
import packed_textures as pt  # noqa: E402

PNG = b'\x89PNG\r\n\x1a\n' + b'\0' * 32
JPEG = b'\xff\xd8\xff\xe0' + b'\0' * 32


def tga(shade, size=2, depth=24):
    return struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, size, size, depth, 0) + bytes([shade]) * (size * size * depth // 8)


def export(directory, *pictures):
    writes, errors = pt.plan_writes(pictures, str(directory))
    if not errors:
        pt.write_files(writes, str(directory))
    return writes, errors


def test_a_missing_file_is_written_byte_for_byte(tmp_path):
    writes, errors = export(tmp_path, ('grid', 'grid.tga', tga(1)))
    assert not errors and list(writes) == ['grid.tga']
    assert (tmp_path / 'grid.tga').read_bytes() == tga(1)


def test_an_identical_file_is_left_alone_and_not_claimed(tmp_path):
    (tmp_path / 'grid.tga').write_bytes(tga(1))
    assert export(tmp_path, ('grid', 'grid.tga', tga(1))) == ({}, [])
    assert not (tmp_path / pt.MANIFEST).exists()      # still the author's file, so never replaced


def test_our_own_older_copy_is_replaced(tmp_path):
    export(tmp_path, ('grid', 'grid.tga', tga(1)))
    writes, errors = export(tmp_path, ('grid', 'grid.tga', tga(2)))
    assert not errors and (tmp_path / 'grid.tga').read_bytes() == tga(2)


@pytest.mark.parametrize('exported_first', [False, True])
def test_a_file_somebody_edited_is_never_overwritten(tmp_path, exported_first):
    if exported_first:
        export(tmp_path, ('grid', 'grid.tga', tga(1)))
    (tmp_path / 'grid.tga').write_bytes(tga(9))
    writes, errors = export(tmp_path, ('wood', 'wood.tga', tga(3)), ('grid', 'grid.tga', tga(2)))
    assert len(errors) == 1 and 'grid.tga' in errors[0]
    assert (tmp_path / 'grid.tga').read_bytes() == tga(9)
    assert not (tmp_path / 'wood.tga').exists()       # a refused export writes nothing


def test_a_format_textile_cannot_read_is_refused(tmp_path):
    _, errors = export(tmp_path, ('photo', 'photo.jpg', JPEG))
    assert len(errors) == 1 and 'photo' in errors[0]


def test_two_different_pictures_cannot_share_a_file_name(tmp_path):
    _, errors = export(tmp_path, ('wood', 'wood.tga', tga(1)), ('wood.001', 'wood.tga', tga(2)))
    assert len(errors) == 1 and 'wood.001' in errors[0]
    assert export(tmp_path, ('wood', 'wood.tga', tga(1)), ('wood.001', 'wood.tga', tga(1)))[1] == []


@pytest.mark.parametrize('name', ['größe.tga', 'a' * 252 + '.tga', 'a\nb.tga'])
def test_a_name_the_mesh_cannot_hold_is_refused(tmp_path, name):
    assert len(export(tmp_path, ('x', name, tga(1)))[1]) == 1


@pytest.mark.parametrize('filepath, name, data, expected', [
    ('//textures/Grid.TGA', 'grid', tga(1), 'Grid.TGA'),
    ('//textures\\grid.tga', 'grid', tga(1), 'grid.tga'),          # packed on Windows
    ('', 'Paint', PNG, 'Paint.png'),                                # painted in Blender
    ('', 'Paint.001', PNG, 'Paint.001.png'),
    ('', '../../escape', PNG, 'escape.png'),                        # never outside the folder
])
def test_file_names(filepath, name, data, expected):
    assert pt.packed_file_name(filepath, name, data) == expected


def test_the_bytes_decide_the_format():
    assert pt.picture_suffix(PNG) == '.png'
    assert pt.picture_suffix(b'BM' + b'\0' * 60) == '.bmp'
    assert pt.picture_suffix(tga(1)) == pt.picture_suffix(tga(1, depth=16)) == '.tga'
    for other in (JPEG, b'II*\0' + b'\0' * 40, b'v/1\x01' + b'\0' * 40, b'RIFF' + b'\0' * 40, b''):
        assert pt.picture_suffix(other) is None


def test_every_tracked_level_tga_is_recognised():
    found = [p for p in (REPO / 'wflevels' / 'baseline').glob('*.tga') if p.stat().st_size > 18]
    assert found
    for path in found:
        assert pt.picture_suffix(path.read_bytes()) == '.tga', path


def test_the_installer_links_every_module_the_exporter_imports(tmp_path):
    """install.sh kept a list of files; actor_refs, dfrm_chunk and mrph_chunk were missing from it,
    so an installed add-on could not export. A stand-in wheel avoids building wf_core."""
    source = tmp_path / 'wftools' / 'wf_blender'
    shutil.copytree(REPO / 'wftools' / 'wf_blender', source, ignore=shutil.ignore_patterns('*.so', '__pycache__', 'docs'))
    wheels = tmp_path / 'wftools' / 'wf_py' / 'target' / 'wheels'
    wheels.mkdir(parents=True)
    with zipfile.ZipFile(wheels / 'wf_core-0-any.whl', 'w') as wheel:
        wheel.writestr('wf_core.so', b'stand-in')
    subprocess.run(['bash', str(source / 'install.sh'), str(tmp_path / 'addons')], check=True, capture_output=True)
    installed = tmp_path / 'addons' / 'wf_blender'
    wanted = set()
    for path in source.glob('*.py'):
        wanted |= set(re.findall(r'^\s*from \. import (\w+)', path.read_text(encoding='utf-8'), re.M))
    assert {'packed_textures', 'actor_refs', 'export_level'} <= wanted
    assert [m for m in sorted(wanted) if not (installed / f'{m}.py').is_file()] == []
