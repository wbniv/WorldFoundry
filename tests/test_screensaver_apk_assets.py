import importlib.util
from pathlib import Path
import struct
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

import pytest
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("apk_assets", ROOT / "scripts/check-screensaver-apk-assets.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def write_aligned(archive, member, data, compress_type=ZIP_STORED):
    """writestr, with a stored entry's data padded onto a 4-byte boundary as zipalign does."""
    info = ZipInfo(member)
    if compress_type == ZIP_STORED:
        start = archive.fp.tell() + 30 + len(member.encode())
        info.extra = bytes(-start % 4)
    archive.writestr(info, data, compress_type=compress_type)


def fixture_payload(member, path):
    if member.endswith(".jpg"):
        Image.new("RGB", (12, 9), "navy").save(path)
        return check.screensaver_loading_art.encode(path)
    return path.read_bytes()


@pytest.mark.parametrize("flavor", check.ASSETS)
def test_detects_missing_or_stale_packaged_assets(tmp_path, flavor):
    apk = tmp_path / "test.apk"
    for source in check.ASSETS[flavor].values():
        path = tmp_path / source
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(source.encode())
    with ZipFile(apk, "w") as archive:
        for member, source in check.ASSETS[flavor].items():
            write_aligned(archive, member, fixture_payload(member, tmp_path / source))
    check.verify(apk, flavor, tmp_path, check_levels=False)
    source = next(iter(check.ASSETS[flavor].values()))
    (tmp_path / source).write_bytes(b"changed")
    with pytest.raises(ValueError, match="differs"):
        check.verify(apk, flavor, tmp_path, check_levels=False)
    with ZipFile(apk, "w"):
        pass
    with pytest.raises(ValueError, match="missing"):
        check.verify(apk, flavor, tmp_path, check_levels=False)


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
                write_aligned(archive, member, fixture_payload(member, path))

    package(timer)
    check.verify(tmp_path / 'test.apk', flavor, tmp_path, check_levels=False)
    package(b'level without timer')
    with pytest.raises(ValueError, match='rotation timer missing from second'):
        check.verify(tmp_path / 'test.apk', flavor, tmp_path, check_levels=False)


def _apk(path, compress, members=('assets/cd.iff',)):
    with ZipFile(path, "w") as archive:
        archive.writestr("classes.dex", b"dex" * 100, compress_type=ZIP_DEFLATED)
        for member in members:
            write_aligned(archive, member, b"GAME" + bytes(70000), compress)
    return path


@pytest.mark.parametrize("member", ["assets/cd.iff", "assets/menu-cd.iff"])
def test_deflated_level_bundle_is_rejected(tmp_path, member):
    """A deflated bundle re-inflates from byte 0 on every backward AAsset seek (the 11.5 s Clocks load)."""
    apk = _apk(tmp_path / "deflated.apk", ZIP_DEFLATED, (member,))
    with pytest.raises(ValueError, match="is compressed.*Load time on Android"):
        check.verify_bundle_storage(apk)
    assert check.audit([apk]) == 1
    check.verify_bundle_storage(_apk(tmp_path / "stored.apk", ZIP_STORED))


def test_misaligned_stored_bundle_is_rejected(tmp_path):
    apk = tmp_path / "misaligned.apk"
    with ZipFile(apk, "w") as archive:
        for name in ("a", "ab", "abc", "abcd"):    # one of these name lengths puts the data off a 4-byte boundary
            info = ZipInfo(f"assets/{name}.iff")
            archive.writestr(info, b"GAME" + bytes(16), compress_type=ZIP_STORED)
    with ZipFile(apk) as archive:
        offsets = [check.data_offset(apk, info) % 4 for info in archive.infolist()]
    assert any(offsets)
    with pytest.raises(ValueError, match="not 4-byte aligned"):
        check.verify_bundle_storage(apk)


def test_verify_requires_stored_bundles(tmp_path):
    for source in check.ASSETS["seahorse"].values():
        (tmp_path / source).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / source).write_bytes(b"GAME bundle")
    apk = tmp_path / "seahorse.apk"
    with ZipFile(apk, "w") as archive:
        archive.writestr("assets/cd.iff", b"GAME bundle", compress_type=ZIP_DEFLATED)
    with pytest.raises(ValueError, match="is compressed"):
        check.verify(apk, "seahorse", tmp_path, check_levels=False)


swap_spec = importlib.util.spec_from_file_location("swap_apk_assets", ROOT / "scripts/swap-apk-assets.py")
swap = importlib.util.module_from_spec(swap_spec)
swap_spec.loader.exec_module(swap)


def test_swap_writes_level_bundles_stored_and_keeps_other_compression(tmp_path):
    base = _apk(tmp_path / "base.apk", ZIP_DEFLATED, ("assets/cd.iff", "assets/menu-cd.iff"))
    out = tmp_path / "out.apk"
    with ZipFile(base) as src, ZipFile(out, "w") as dst:
        swap.copy_entries(src, dst, {"assets/cd.iff": b"GAME new", "assets/wf_args.txt": b"--x\n"})
    with ZipFile(out) as archive:
        kinds = {i.filename: i.compress_type for i in archive.infolist()}
        assert archive.read("assets/cd.iff") == b"GAME new"
    assert kinds == {"classes.dex": ZIP_DEFLATED, "assets/cd.iff": ZIP_STORED,
                     "assets/menu-cd.iff": ZIP_STORED, "assets/wf_args.txt": ZIP_STORED}


# ---- the packaged bundle must hold the committed levels (2026-12-19: five of 19 Clocks levels were stale and nothing failed)

LEVEL_BUNDLE = {"clocks": ("assets/cd.iff", "wflevels/clocks-menu.manifest"),
                "aquarium": ("assets/menu-cd.iff", "wflevels/aquarium-menu.manifest")}


def roster_root(tmp_path, flavor, level_bytes):
    """A root whose manifest names two levels, whose bundle holds `level_bytes` of them, and an APK built from it."""
    member, manifest = LEVEL_BUNDLE[flavor]
    (tmp_path / "wflevels").mkdir(exist_ok=True)
    (tmp_path / manifest).write_bytes(b"level first-standalone.iff | First\nlevel second-standalone.iff | Second\n")
    first = b"FORM" + bytes(range(256)) * 4 + b"first level"
    second = b"FORM" + bytes(range(255, -1, -1)) * 4 + b"second level"
    (tmp_path / "wflevels/first-standalone.iff").write_bytes(first)
    (tmp_path / "wflevels/second-standalone.iff").write_bytes(second)
    bundle = b"HEAD" + level_bytes(first, second) + b"TAIL"
    timer = b": wf-rotation-tick timer ;\nwf-rotation-tick"
    values = {"assets/cd.iff": timer + bundle, "assets/menu-cd.iff": bundle + timer}
    apk = tmp_path / "test.apk"
    with ZipFile(apk, "w") as archive:
        for m, source in check.ASSETS[flavor].items():
            data = (tmp_path / source).read_bytes() if (tmp_path / source).exists() else values.get(m, m.encode())
            if m == member or m == "assets/cd.iff":
                data = values[m]
            path = tmp_path / source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            write_aligned(archive, m, fixture_payload(m, path))
    return apk


@pytest.mark.parametrize("flavor", ["clocks", "aquarium"])
def test_a_bundle_holding_every_committed_level_passes(tmp_path, monkeypatch, flavor):
    monkeypatch.setattr(check, "verify_rotation", lambda bundle, manifest: None)   # the rotation timer has its own tests
    apk = roster_root(tmp_path, flavor, lambda first, second: first + second)
    check.verify(apk, flavor, tmp_path)


@pytest.mark.parametrize("flavor", ["clocks", "aquarium"])
def test_a_bundle_older_than_a_level_is_refused_and_names_it(tmp_path, monkeypatch, flavor):
    monkeypatch.setattr(check, "verify_rotation", lambda bundle, manifest: None)
    apk = roster_root(tmp_path, flavor, lambda first, second: first + second)
    level = tmp_path / "wflevels/second-standalone.iff"
    level.write_bytes(level.read_bytes() + b"changed after the bundle was packed")
    with pytest.raises(ValueError, match=r"does not hold the committed levels second\b.*bundles-build"):
        check.verify(apk, flavor, tmp_path)
    check.verify(apk, flavor, tmp_path, check_levels=False)           # the opt-out the placeholder tests use


def test_a_level_that_is_not_built_is_named(tmp_path):
    manifest = tmp_path / "m.manifest"
    manifest.write_bytes(b"level gone-standalone.iff | Gone\n")
    assert check.stale_levels(b"anything", manifest) == ["gone (no gone-standalone.iff)"]


def test_a_level_whose_head_is_in_the_bundle_but_whose_tail_differs_is_stale(tmp_path):
    manifest = tmp_path / "m.manifest"
    manifest.write_bytes(b"level one-standalone.iff | One\n")
    level = b"HEAD" * 100 + b"the new end"
    (tmp_path / "one-standalone.iff").write_bytes(level)
    assert check.stale_levels(b"xx" + b"HEAD" * 100 + b"the OLD end", manifest) == ["one"]
    assert check.stale_levels(b"xx" + level + b"yy", manifest) == []
    assert check.stale_levels(b"xx" + b"HEAD" * 100 + b"the OLD end" + level, manifest) == []   # a later copy counts


@pytest.mark.parametrize("flavor,member", [
    ("clocks", "assets/gompa-loading.jpg"),
    ("aquarium", "assets/loading/crabs.jpg"),
])
def test_rejects_swapped_art_and_extra_png(tmp_path, monkeypatch, flavor, member):
    monkeypatch.setattr(check, "verify_rotation", lambda *_: None)
    apk = roster_root(tmp_path, flavor, lambda first, second: first + second)
    with ZipFile(apk, "a") as archive:
        archive.writestr("assets/loading/old.png", b"old")
    with pytest.raises(ValueError, match="unexpected or duplicate"):
        check.verify(apk, flavor, tmp_path)
    apk = roster_root(tmp_path, flavor, lambda first, second: first + second)
    source = check.ASSETS[flavor][member]
    Image.new("RGB", (12, 9), "red").save(tmp_path / source)
    with pytest.raises(ValueError, match="jpg differs"):
        check.verify(apk, flavor, tmp_path)
