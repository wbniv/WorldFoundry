"""The cook writes a level's largest room page beside SLOT ('VRPG' w h in RAM), which the engine reads at level load
to create the room texture slots (docs/plans/2026-12-04-single-room-levels-use-perm-vram.md)."""
import struct
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import attach_room_page_size as vrpg  # noqa: E402

SECTOR = 2048


def standalone(slot=True):
    payload = b'OBJD' + struct.pack('<I', 1) + b'PERM' + struct.pack('<I', 2) + b'ROOM' + struct.pack('<I', 3)
    payload += b'FLAG' + struct.pack('<II', 1, 1) + (b'SLOT' + struct.pack('<I', 1) if slot else b'')
    pad = SECTOR - 8 - len(payload) - 8
    ram = b'RAM\0' + struct.pack('<I', len(payload)) + payload + b'ALGN' + struct.pack('<I', pad) + bytes(pad)
    return b'L4\0\0' + bytes(SECTOR - 4) + ram + bytes(SECTOR)


def fields(level):
    """Scan RAM as level.cc does: 12-byte [tag, a, b] windows from offset 44 within the RAM chunk."""
    size = struct.unpack_from('<I', level, SECTOR + 4)[0]
    return {level[SECTOR + o:SECTOR + o + 4]: struct.unpack_from('<II', level, SECTOR + o + 4)
            for o in range(44, size + 8 - 11, 4)}


def test_page_size_lands_in_ram_beside_slot_and_keeps_the_sector():
    out = vrpg.attach(standalone(), 2048, 1024)
    assert len(out) == len(standalone()) and fields(out)[b'VRPG'] == (2048, 1024)
    assert out[SECTOR + 44:SECTOR + 48] == b'SLOT', 'SLOT stays where older engines read it'
    end = SECTOR + 8 + struct.unpack_from('<I', out, SECTOR + 4)[0]
    assert out[end:end + 4] == b'ALGN' and end + 8 + struct.unpack_from('<I', out, end + 4)[0] == 2 * SECTOR


def test_a_one_room_level_cooked_into_perm_declares_zero():
    assert fields(vrpg.attach(standalone(), 0, 0))[b'VRPG'] == (0, 0)


def test_twice_is_refused():
    with pytest.raises(ValueError, match='already present'):
        vrpg.attach(vrpg.attach(standalone(), 4, 4), 4, 4)


def test_largest_page_wins_per_axis(tmp_path):
    def tga(name, w, h):
        path = tmp_path / name
        path.write_bytes(bytes(12) + struct.pack('<HH', w, h) + bytes([16, 0]))
        return path
    pages = [vrpg.page_size(tga('Room0.tga', 512, 128).read_bytes()), vrpg.page_size(tga('Room1.tga', 256, 1024).read_bytes())]
    assert (max(w for w, _ in pages), max(h for _, h in pages)) == (512, 1024)
