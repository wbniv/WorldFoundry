"""Cloudgate Gompa's one palette table (DPLT v1, engine/indexed_palette.h), assembled from its indexed banks.

The level has one active table of 256 RGB entries (wfpalette::active()), shared by every TEXTURE_INDEXED material in
it, so each indexed user owns a disjoint bank of indices (docs/plans/2026-12-03-gompa-yak-coats.md, "Bank layout"):

    bank Y   0 - 127   the yak coats (yak_coats.py), one bank per 'Yak coat' choice
    bank F   128 - 255 the prayer flags (flags.flag_bank), one bank per colour set in flags.SETS

Table number = coat * flag sets + flag set, so every combination has its own table, bank Y's entries depending only on
the coat and bank F's only on the flag set (at most 256 tables). MonasterySettings::update() selects it.

    python3 palettes.py OUT.bin      (generate.py writes monastery-palettes.bin; build.sh attaches it to the level)
"""
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import yak_coats  # noqa: E402
if (HERE / 'flags.py').exists():
    import flags  # noqa: E402  (the prayer flags' bank F; an import error must stop the build, not grey the flags)
else:
    flags = None

BANK_Y = (0, 128)
BANK_F = (128, 256)
GREY = bytes((96, 96, 96)) * (BANK_F[1] - BANK_F[0])


def flag_banks():
    """[(set name, 384 bytes)] for bank F: the prayer flags' colour sets if flags.py provides them, else one grey set."""
    if flags is None or not hasattr(flags, 'flag_bank'):
        return [('none', GREY)]
    return [(entry[0] if isinstance(entry, tuple) else str(entry), bytes(flags.flag_bank(i)))
            for i, entry in enumerate(flags.SETS)]


def tables():
    """[(name, 768 bytes)] in table order: coat-major, flag set minor."""
    out = []
    flag = flag_banks()
    for coat, y in yak_coats.banks():
        for name, f in flag:
            assert len(y) == 3 * (BANK_Y[1] - BANK_Y[0]) and len(f) == 3 * (BANK_F[1] - BANK_F[0])
            out.append((f'{coat}/{name}', y + f))
    if not 1 <= len(out) <= 256:
        raise ValueError(f'{len(out)} tables: the DPLT holds 1 to 256')
    return out


def dplt(entries=None):
    entries = tables() if entries is None else entries
    return b'DPLT' + struct.pack('<HH', 1, len(entries)) + b''.join(t for _, t in entries)


if __name__ == '__main__':
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'monastery-palettes.bin'
    out.write_bytes(dplt())
    print(out)
