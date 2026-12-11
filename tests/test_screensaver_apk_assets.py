import importlib.util
from pathlib import Path
import struct
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("apk_assets", ROOT / "scripts/check-screensaver-apk-assets.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


@pytest.mark.parametrize("flavor", check.ASSETS)
def test_detects_missing_or_stale_packaged_assets(tmp_path, flavor):
    apk = tmp_path / "test.apk"
    for source in check.ASSETS[flavor].values():
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(source.encode())
    with ZipFile(apk, "w") as archive:
        for member, source in check.ASSETS[flavor].items():
            archive.writestr(member, (tmp_path / source).read_bytes())
    check.verify(apk, flavor, tmp_path)
    source = next(iter(check.ASSETS[flavor].values()))
    (tmp_path / source).write_bytes(b"changed")
    with pytest.raises(ValueError, match="differs"):
        check.verify(apk, flavor, tmp_path)
    with ZipFile(apk, "w"):
        pass
    with pytest.raises(ValueError, match="missing"):
        check.verify(apk, flavor, tmp_path)


@pytest.mark.parametrize('flavor', ['clocks', 'aquarium'])
def test_rotation_timer_is_required_in_each_packaged_level(tmp_path, flavor):
    manifest = (b'level first-standalone.iff | First\n'
                b'level second-standalone.iff | Second\n')
    timer = b': wf-rotation-tick timer ;\nwf-rotation-tick'

    def package(second):
        parts = [b'shell', timer, second]
        toc_size = len(parts) * 12
        offset = 16 + toc_size
        toc = bytearray()
        for tag, part in zip((b'SHEL', b'L4\0\0', b'L4\0\0'), parts):
            toc += tag + struct.pack('<II', offset, len(part))
            offset += len(part)
        bundle = b'GAME' + struct.pack('<I', offset - 8) + b'TOC\0' + struct.pack('<I', toc_size) + toc + b''.join(parts)
        values = {'assets/cd.iff': bundle, 'assets/levels.manifest': manifest,
                  'assets/menu-cd.iff': b'menu'}
        with ZipFile(tmp_path / 'test.apk', 'w') as archive:
            for member, source in check.ASSETS[flavor].items():
                path = tmp_path / source
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(values.get(member, member.encode()))
                archive.writestr(member, values.get(member, member.encode()))

    package(timer)
    check.verify(tmp_path / 'test.apk', flavor, tmp_path)
    package(b'level without timer')
    with pytest.raises(ValueError, match='rotation timer missing from second'):
        check.verify(tmp_path / 'test.apk', flavor, tmp_path)
