"""Inspect local standalone levels and cross-check the compiled baseline owners."""
import mmap
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / name) for name in ("tests", "scripts", "wflevels/baseline")]
import field_types  # noqa: E402
from plant_settings_actor import level_data  # noqa: E402
from test_editable_objects_export import Level, kinds  # noqa: E402


def baseline(data):
    start, end = level_data(data)
    raw = data[start:end]
    level = Level(raw)
    classes = kinds()
    table, = struct.unpack_from("<i", raw, 8)
    expected = {"fieldtypes", "runtimediagnostics"}
    for index, title in zip(level.editable(), level.labels(), strict=True):
        kind = classes[level.objects[index][0]]
        print(index, title, kind)
        if kind in expected:
            offset, = struct.unpack_from("<i", raw, table + index * 4)
            # _ObjectOnDisk starts with the type and alignment, then fixed-point xyz.
            xyz = tuple(v / 65536 for v in struct.unpack_from("<iii", raw, offset + 4))
            print("  position", xyz)
            assert xyz == field_types.POSITION
            expected.remove(kind)
    assert not expected, expected


def main():
    files = sorted((ROOT / "wflevels").glob("*-standalone.iff"))
    assert files and ROOT / "wflevels/baseline-standalone.iff" in files
    pointers, signatures, tags = [], [], []
    for path in files:
        with path.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data:
            tag, length = struct.unpack_from("<4sI", data, 2048)
            if tag != b"RAM\0" or not 12 <= length <= 2040 or 2056 + length > len(data):
                raise ValueError(f"Unexpected RAM header in {path}")
            end = 2056 + length
            # This is the exact trailing record written by the historical fixture cooker.
            if data[end - 12:end - 8] == b"RPRP":
                pointers.append(path.name)
            if data.find(b"RP01") >= 0:
                signatures.append(path.name)
            if data.find(b"RPRP") >= 0:
                tags.append(path.name)
            if path.name == "baseline-standalone.iff":
                baseline(data)
    print("Standalone levels:", len(files))
    print("Trailing RPRP pointers:", pointers)
    print("Raw RP01 matches:", signatures)
    print("Raw RPRP matches:", tags)


if __name__ == "__main__":
    main()
