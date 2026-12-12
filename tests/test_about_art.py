"""The About card: an ABUT chunk in the level's own sectors (scripts/about_art.py).
docs/plans/2026-12-12-gompa-about-sheet.md"""
import importlib.util
from pathlib import Path
import struct
import sys

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import about_art
import attach_indexed_palette

ART = ROOT / 'docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png'


def level(payload_sectors=3):
    """A minimal standalone level: header sector, RAM sector (with its alignment padding), then payload sectors."""
    ram = b'OBJD' + struct.pack('<I', 7) + b'PERM' + struct.pack('<I', 9) + b'ROOM' + struct.pack('<I', 5) + b'FLAG' + struct.pack('<II', 0, 0)
    size = len(ram)
    sector = b'RAM\0' + struct.pack('<I', size) + ram
    sector += b'ALGN' + struct.pack('<I', 2048 - len(sector) - 8)
    sector += bytes(2048 - len(sector))
    header = b'FORM' + struct.pack('<I', 0) + bytes(2040)
    body = bytes(range(256)) * (8 * payload_sectors)
    data = header + sector + body
    return data[:4] + struct.pack('<I', len(data) - 8) + data[8:]


def palette():
    return b'DPLT' + struct.pack('<HH', 1, 1) + bytes(768)


def test_thumbnail_is_256_by_144_rgb_and_deterministic():
    w, h, rgb = about_art.cut_thumbnail(ART)
    assert (w, h, len(rgb)) == (256, 144, 256 * 144 * 3)
    assert rgb == about_art.cut_thumbnail(ART)[2]
    assert about_art.thumbnail_image(ART).tobytes() == rgb


def test_other_aspects_are_centre_cropped_not_squashed():
    im = Image.new('RGB', (400, 400), (0, 0, 0))
    im.paste((255, 0, 0), (0, 150, 400, 250))         # the middle 16:9-ish band is red
    w, h, rgb = about_art.cut_thumbnail(im)
    assert (w, h) == (256, 144)
    assert rgb[(72 * 256 + 128) * 3:(72 * 256 + 128) * 3 + 3] == bytes((255, 0, 0))


def test_chunk_round_trips_byte_exact_and_is_sector_aligned():
    w, h, rgb = about_art.cut_thumbnail(ART)
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', w, h, rgb)
    assert len(chunk) % 2048 == 0 and chunk[:4] == b'ABUT'
    assert about_art.unpack(chunk) == ('Cloudgate Gompa', '1.0.0', 256, 144, rgb)


def test_pack_rejects_bad_input():
    with pytest.raises(ValueError):
        about_art.pack('', '1.0.0', 1, 1, bytes(3))
    with pytest.raises(ValueError):
        about_art.pack('x', '1', 2, 2, bytes(3))
    with pytest.raises(ValueError):
        about_art.unpack(b'XXXX' + bytes(2044))


def test_attach_keeps_every_existing_byte_offset_and_catalog():
    base = level()
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', *about_art.cut_thumbnail(ART))
    out = about_art.attach(base, chunk)
    assert out[8:2048] == base[8:2048]                                         # header sector unchanged but the length
    assert out[2 * 2048:len(base)] == base[2 * 2048:]                          # every payload sector is where it was
    assert len(out) == len(base) + len(chunk) and len(out) % 2048 == 0
    assert struct.unpack_from('<I', out, 4)[0] == len(out) - 8
    assert out[2048:2056] == base[2048:2056][:4] + struct.pack('<I', struct.unpack_from('<I', base, 2052)[0] + 12)
    assert about_art.extract(out) == about_art.unpack(chunk)
    # the next sector after RAM still starts where it did: the RAM sector is still exactly one sector
    assert out[2048 + 8 + struct.unpack_from('<I', out, 2052)[0]:][:4] == b'ALGN'


def test_level_without_the_chunk_has_no_card():
    assert about_art.extract(level()) is None


def test_double_attach_is_refused():
    chunk = about_art.pack('A', '1', 1, 1, bytes(3))
    once = about_art.attach(level(), chunk)
    with pytest.raises(ValueError):
        about_art.attach(once, chunk)


def test_coexists_with_indexed_palettes_in_either_order():
    chunk = about_art.pack('Cloudgate Gompa', '1.0.0', *about_art.cut_thumbnail(ART))
    a = attach_indexed_palette.attach(about_art.attach(level(), chunk), palette())
    b = about_art.attach(attach_indexed_palette.attach(level(), palette()), chunk)
    for out in (a, b):
        assert out.count(b'IPLT', 2048, 4096) == 1 and out.count(b'ABUT', 2048, 4096) == 1
        assert about_art.extract(out)[:2] == ('Cloudgate Gompa', '1.0.0')
        assert len(out) % 2048 == 0 and struct.unpack_from('<I', out, 4)[0] == len(out) - 8
        off = out.index(b'IPLT', 2048, 4096)
        at, length = struct.unpack_from('<II', out, off + 4)
        assert out[2048 + at:2048 + at + 4] == b'IPLT' and length % 2048 == 0


def test_phone_asset_lists_the_card_as_a_readonly_about_row():
    spec = importlib.util.spec_from_file_location('gsc', ROOT / 'scripts/gen-settings-capabilities.py')
    gsc = importlib.util.module_from_spec(spec); spec.loader.exec_module(gsc)
    row = gsc._field((140, 0, 14, True, 0, 0, 0, 1, 4, 256, 'About', 'About', 'Name, version and artwork', 'About', '', '0'))
    assert row['type'] == 'about' and row['readonly'] is True and 'value' not in row
    assert row['id'] == '140' and row['key'] == 'About'
