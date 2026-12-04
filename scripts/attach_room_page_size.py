#!/usr/bin/env python3
"""Write a standalone level's largest room page size beside SLOT in its RAM chunk.

The engine creates the level's room texture slots at this size when the level
loads ('VRPG' width height, appended to RAM like the IPLT/DLOG locators); 0x0
means the rooms are cooked into the perm page, so it creates none. See
docs/plans/2026-12-04-single-room-levels-use-perm-vram.md.

  attach_room_page_size.py LEVEL-standalone.iff RoomN.tga...
"""
import argparse
from pathlib import Path
import struct

SECTOR = 2048
TAG = b'VRPG'


def page_size(tga):
    width, height = struct.unpack_from('<HH', tga, 12)
    return width, height


def attach(level, width, height):
    data = bytearray(level)
    if len(data) < 2 * SECTOR or data[SECTOR:SECTOR + 4] != b'RAM\0':
        raise ValueError('expected a standalone level with RAM at sector one')
    size = struct.unpack_from('<I', data, SECTOR + 4)[0]
    end = SECTOR + 8 + size
    if end + 8 > 2 * SECTOR or data[end:end + 4] != b'ALGN':
        raise ValueError('RAM padding absent')
    pad = struct.unpack_from('<I', data, end + 4)[0]
    if end + 8 + pad != 2 * SECTOR or pad < 12:
        raise ValueError('invalid or insufficient RAM padding')
    if any(data[i:i + 4] == TAG for i in range(SECTOR + 44, end - 11, 4)):
        raise ValueError('room page size already present; rebuild from the unmodified level')
    struct.pack_into('<I', data, SECTOR + 4, size + 12)
    data[end:end + 20] = TAG + struct.pack('<II', width, height) + b'ALGN' + struct.pack('<I', pad - 12)
    return bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('level', type=Path)
    parser.add_argument('pages', type=Path, nargs='+')
    args = parser.parse_args()
    sizes = [page_size(p.read_bytes()) for p in args.pages]
    width, height = max(w for w, _ in sizes), max(h for _, h in sizes)
    args.level.write_bytes(attach(args.level.read_bytes(), width, height))
    print(f'room page {width}x{height} -> {args.level}')
