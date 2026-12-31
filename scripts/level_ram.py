"""Check the standalone level's RAM extension records without scanning asset bytes."""
import struct


def check_no_property_catalog(level):
    base = 2048
    if len(level) < 4096 or level[base:base+4] != b'RAM\0':
        raise ValueError("Missing level RAM sector")
    size, = struct.unpack_from('<I', level, base + 4)
    if not 36 <= size <= 2040:
        raise ValueError("Invalid RAM size")
    cursor, end = base + 8 + 36, base + 8 + size
    while cursor < end:
        # SLOT stores one integer. Other extensions are tag, relative offset, length.
        tag = level[cursor:cursor+4]
        width = 8 if tag == b'SLOT' else 12
        if cursor + width > end:
            raise ValueError("Truncated RAM extension")
        if tag == b'RPRP':
            offset, length = struct.unpack_from('<II', level, cursor + 4)
            start = base + offset
            if offset < 2048 or length < 8 or start + length > len(level):
                raise ValueError("Invalid RPRP pointer")
            actual, payload = struct.unpack_from('<4sI', level, start)
            if actual != tag or payload > length - 8:
                raise ValueError("Invalid RPRP chunk")
            raise ValueError("Unexpected RPRP catalog")
        cursor += width
