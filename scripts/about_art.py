#!/usr/bin/env python3
"""The About card of a level's settings: name, version, thumbnail and original artwork, stored in the level.

The picture is not a loose file: the card is an 'ABUT' chunk appended to the standalone level after its other
payloads (sector-aligned) and found through a 12-byte locator in the RAM sector's padding, exactly like the
indexed palettes ('IPLT', scripts/attach_indexed_palette.py) and the glyph catalog ('DLOG'). Engines that
do not know 'ABUT' skip the locator. docs/plans/2026-12-12-gompa-about-sheet.md.

Chunk: 'ABUT', u32 payload size, payload, zero padding to the next 2048-byte sector.
Payload (little endian): u16 version=1 or 2, u16 format=1 (RGB, 3 bytes a pixel), u16 width, u16 height,
u8 name length, u8 version length, name and version as UTF-8, zero padding to a multiple of 4, then the pixels.
Version 2 follows the thumbnail with u16 original width, u16 original height and original RGB pixels.
"""
import argparse
from pathlib import Path
import struct

SECTOR = 2048
TAG = b'ABUT'
THUMB = (256, 144)


def cut_thumbnail(source, size=THUMB):
    """Centre-crop `source` (a PNG path or PIL image) to the size's aspect, resize, return (w, h, RGB bytes)."""
    from PIL import Image
    im = Image.open(source) if isinstance(source, (str, Path)) else source
    im = im.convert('RGB')
    w, h = size
    box_h = min(im.height, im.width * h // w)
    box_w = box_h * w // h
    left, top = (im.width - box_w) // 2, (im.height - box_h) // 2
    im = im.crop((left, top, left + box_w, top + box_h)).resize(size, Image.LANCZOS)
    return w, h, im.tobytes()


def thumbnail_image(source, size=THUMB):
    from PIL import Image
    w, h, rgb = cut_thumbnail(source, size)
    return Image.frombytes('RGB', (w, h), rgb)


def pack(name, version, width, height, rgb, artwork=None):
    n, v = name.encode(), version.encode()
    if not (n and v and len(n) < 256 and len(v) < 256):
        raise ValueError('name and version must be 1 to 255 bytes of UTF-8')
    if len(rgb) != width * height * 3:
        raise ValueError('pixel data does not match width and height')
    head = struct.pack('<HHHHBB', 2 if artwork else 1, 1, width, height, len(n), len(v)) + n + v
    head += bytes((-len(head)) % 4)
    payload = head + rgb
    if artwork:
        from PIL import Image
        with Image.open(artwork) as image:
            image = image.convert('RGB')
            if not (0 < image.width <= 4096 and 0 < image.height <= 4096 and image.width * image.height <= 2048 * 2048):
                raise ValueError('artwork dimensions exceed the pixel budget')
            payload += struct.pack('<HH', image.width, image.height) + image.tobytes()
    chunk = TAG + struct.pack('<I', len(payload)) + payload
    return chunk + bytes((-len(chunk)) % SECTOR)


def unpack(chunk):
    if chunk[:4] != TAG:
        raise ValueError('not an ABUT chunk')
    size = struct.unpack_from('<I', chunk, 4)[0]
    if 8 + size > len(chunk) or len(chunk) % SECTOR:
        raise ValueError('truncated or unaligned ABUT chunk')
    payload = chunk[8:8 + size]
    version, fmt, w, h, nl, vl = struct.unpack_from('<HHHHBB', payload)
    if version not in (1, 2) or fmt != 1 or not w or not h:
        raise ValueError('unsupported ABUT version or format')
    name = payload[10:10 + nl].decode()
    ver = payload[10 + nl:10 + nl + vl].decode()
    start = 10 + nl + vl
    start += (-start) % 4
    rgb = payload[start:start + w * h * 3]
    if len(rgb) != w * h * 3:
        raise ValueError('ABUT pixel data does not match its size')
    rest = payload[start + w * h * 3:]
    if version == 1 and rest:
        raise ValueError('unexpected ABUT data')
    if version == 2:
        if len(rest) < 4:
            raise ValueError('missing full artwork')
        aw, ah = struct.unpack_from('<HH', rest)
        if not (0 < aw <= 4096 and 0 < ah <= 4096 and aw * ah <= 2048 * 2048) or len(rest) != 4 + aw * ah * 3:
            raise ValueError('invalid full artwork')
    return name, ver, w, h, rgb


def attach(level, chunk):
    """Append `chunk` to a standalone level and record its locator in the RAM padding (as attach_indexed_palette)."""
    data = bytearray(level)
    if len(data) < 2 * SECTOR or data[SECTOR:SECTOR + 4] != b'RAM\0':
        raise ValueError('expected a standalone level with RAM at sector one')
    unpack(chunk)
    old_size = struct.unpack_from('<I', data, SECTOR + 4)[0]
    end = SECTOR + 8 + old_size
    if end + 8 > 2 * SECTOR or data[end:end + 4] != b'ALGN':
        raise ValueError('RAM padding absent')
    pad = struct.unpack_from('<I', data, end + 4)[0]
    if end + 8 + pad != 2 * SECTOR:
        raise ValueError('invalid RAM alignment')
    if any(data[i:i + 4] == TAG for i in range(SECTOR + 44, end - 11, 4)):
        raise ValueError('About locator already present; rebuild from the unmodified level')
    if pad < 12 or len(data) % SECTOR:
        raise ValueError('insufficient RAM padding or unaligned level')
    offset = len(data) - SECTOR
    data.extend(chunk)
    struct.pack_into('<I', data, SECTOR + 4, old_size + 12)
    data[end:end + 20] = TAG + struct.pack('<II', offset, len(chunk)) + b'ALGN' + struct.pack('<I', pad - 12)
    struct.pack_into('<I', data, 4, len(data) - 8)
    return bytes(data)


def extract(level):
    """Return the unpacked About card of a standalone level, or None when it carries none."""
    size = struct.unpack_from('<I', level, SECTOR + 4)[0]
    end = SECTOR + 8 + size
    for off in range(SECTOR + 44, end - 11, 4):
        if level[off:off + 4] == TAG:
            at, length = struct.unpack_from('<II', level, off + 4)
            return unpack(bytes(level[SECTOR + at:SECTOR + at + length]))
    return None


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('level', type=Path)
    parser.add_argument('art', type=Path, help='concept art PNG')
    parser.add_argument('output', type=Path)
    parser.add_argument('--name', required=True)
    parser.add_argument('--version', required=True)
    args = parser.parse_args()
    w, h, rgb = cut_thumbnail(args.art)
    args.output.write_bytes(attach(args.level.read_bytes(), pack(args.name, args.version, w, h, rgb, args.art)))
