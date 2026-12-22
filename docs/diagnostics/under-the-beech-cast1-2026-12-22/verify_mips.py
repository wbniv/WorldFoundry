"""Verify both Beech diagnostic levels contain the same real mipmapped assets."""

from pathlib import Path
import struct
import sys


def verify(directory):
    level = directory / "gnome_cuckoo_village"
    on = (directory / "beech_mips-standalone.iff").read_bytes()
    off = (directory / "beech_linear-standalone.iff").read_bytes()
    assert len(on) == len(off)
    index = next(i for i, (a, b) in enumerate(zip(on, off)) if a != b)
    assert on[index] == 1 and off[index] == 0 and on[index + 1 :] == off[index + 1 :]
    verify_pages(level, on)
    print(
        "Verified six mapped materials, four packaged page sizes and one changed setting byte."
    )


def verify_pages(level, on):
    records = (level / "Perm.ruv").read_bytes()
    assert records[:4] == b"rmuv" and struct.unpack_from("<II", records, 4) == (292, 6)
    expected = {
        "beech-" + name + ".tga"
        for name in ("bark", "farbark", "door", "timber", "snow", "frost")
    }
    for offset in range(12, len(records), 48):
        name = records[offset : offset + 32].split(b"\0", 1)[0].decode()
        expected.remove(name)
        _, _, _, w, h, _, _, flags = struct.unpack_from("<8H", records, offset + 32)
        assert (w, h) == (
            256,
            256,
        ) and flags & 63 == 3  # Mipmapped on auxiliary page 1.
    assert not expected
    for n, size in enumerate((1024, 512, 256, 128)):
        suffix = ".mip" + str(n) if n else ""
        page = (level / ("Perm.miptex1" + suffix + ".tga")).read_bytes()
        assert struct.unpack_from("<HHB", page, 12) == (size, size, 16)
        assert len(page) == 18 + 2 * size * size and page in on


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
