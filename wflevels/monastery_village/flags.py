"""Cloudgate Gompa's prayer-flag strings, washing and bunting as plain geometry: where each flag hangs on its cord, its
size, lean and colour, and the UVs that the engine's fin deformer and the flag texture share. No bpy: generate.py turns
the strands into meshes, tests/test_monastery_village.py checks them.

    strands(variant) -> [Strand]     variant 'grid' (the old fixed pitch), 'jitter' (each flag shifted, sized and leaning
                                     on its own) or 'printed' (jitter, and the prayer flags carry the index texture)
    palette_tables() -> [(name, 768 bytes)]   the colour sets for flags.tga's five banks; write_palettes(path) -> DPLT
    python3 flags.py palettes OUT.bin

Plan: docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md.

The string builder and the palette helpers are the shared cloth module's (docs/howto/cuckoo-clock-village/cloth/:
cloth_strings.build_string, cloth_texture.ramp_bank, table, dplt); this file keeps the level's numbers, its colour
choices and the 'grid' variant's old layout. Its rebuild of monastery_village-standalone.iff is byte-identical to the
one from the level's own copy of that code (2026-12-12).

Jitter (Will: "organic, but not sloppy"): each flag draws its width (±SIZE), height and lean; each gap between
neighbours is drawn between GAP_MIN and GAP_MAX of the narrower flag's width, at the cord and at the tip, and the gaps
are shifted together so the string fills its cord. Neighbours' leans are kept close (LEAN_STEP), so tips keep inside
the same gap limits. Every draw comes from one Random per strand, seeded SEED:kind:index, so every build gives the same
strings. The jittered cords carry round(length / (width x (1 + mean gap))) flags.

Texture (Will: one texture, several palettes, as Discus): flagtex.py paints fifteen flags into one index image, design
j in colour bank j % 5. The engine keeps one UV per vertex and the fin deformer reads it (fin_deform.h: delay =
2.4 v + 3 pi u; v must be 0 at the cord and 1 at the tip), so a flag can reach its bank only through u. A printed flag's
u runs (f + string + t) / 15 for t from 0.06 to 0.94: the renderer drops each triangle's whole part of u before it
samples the atlas (Material::InitPrimitive), so the flag shows design (f + string) % 15, whose bank is its colour, and
the deformer sees a wave that advances 0.2 pi a flag along the string. Every other round of designs is mirrored.
The bottom edge of every design is torn (flagtex.tatters(): black texels, holes through ALPHA_CUTOUT). A palette table is a whole colour set; the
level has one active table (wfpalette::active()), table 0 unless a settings field selects another. The flags use
indices 128..247; 0..127 belong to the yak coat sheet.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import os
from pathlib import Path
import sys

import layout as L
from materials import COLORS

CLOTH_MODULE = Path(__file__).resolve().parents[2] / 'docs/howto/cuckoo-clock-village/cloth'
if str(CLOTH_MODULE) not in sys.path:
    sys.path.insert(0, str(CLOTH_MODULE))
import cloth_strings as S  # noqa: E402  the shared string builder (cloth_texture needs numpy: imported where used)

VARIANTS = ('grid', 'jitter', 'printed')
SEED = 20261203
SIZE = .06              # width and height vary by up to 6 %
LEAN = 3.0              # degrees off vertical, the tip moving along the cord
GAP_MIN = .04           # the narrowest gap between neighbours, of the narrower flag's width, at the cord and the tip
# Will, 2026-12-03: "try max of 20%": the widest gap, of the narrower flag's width (12 % was the first suggestion;
# GOMPA_FLAG_CAP=.12 builds that one for comparison)
GAP_MAX = float(os.environ.get('GOMPA_FLAG_CAP', '.20'))
LEAN_STEP = .35         # neighbours' tip shifts differ by at most this share of the gap range, so tips keep the gaps
WIDTH = {'prayer': L.FLAG_W, 'cloth': .68, 'pennant': .44}   # metres along the cord, before the size variation
DESIGNS, BANKS, LEVELS, FLOOR = 15, 5, 24, .18   # flagtex.py's layout: 15 designs, 5 banks of 24 levels from grey .18
# The level's one 256-colour table is shared with the yak coat sheet (plan docs/plans/2026-12-03-gompa-yak-coats.md):
# yak coats own indices 0..127, the flags 128..255. The flags use BASE .. BASE + BANKS * LEVELS - 1 (128..247).
BASE = 128
T0, T1 = .06, .94                               # the part of its design a flag samples, across
CLOTH = .93                                     # flagtex.py's mean cloth grey: a cloth texel shows the set's dye

FAMILIES = L.FLAG_COLOURS                       # blue, white, red, green, yellow: the strict order on every string
UNDYED = (232, 224, 204)


def _mix(rgb, to, k):
    return tuple(c * (1 - k) + t * k for c, t in zip(rgb, to))


def _deep(rgb):
    grey = sum(rgb) / 3
    return tuple(max(0, min(255, (grey + (c - grey) * 1.25) * .9)) for c in rgb)


# The colour sets: one palette table each, the dye of every family. Table 0 is what the level shows.
SETS = (
    ('Traditional', lambda rgb: rgb),
    ('Sun-faded', lambda rgb: _mix(rgb, UNDYED, .35)),
    ('Pastel', lambda rgb: _mix(rgb, (246, 242, 234), .55)),
    ('Weathered', lambda rgb: tuple(c * .86 for c in _mix(rgb, UNDYED, .45))),
    ('Deep dye', _deep),
)


def level_grey(level):
    return FLOOR + level / (LEVELS - 1) * (1 - FLOOR)


def flag_bank(set_index):
    """The flags' 128 entries (indices 128..255) for colour set `set_index`, as 384 bytes: bank b level k = the family's
    dye x (grey / CLOTH), so ink prints dark in the dye's own hue and cloth shows the dye. Unused entries are black."""
    import cloth_texture as T
    _, dye = SETS[set_index]
    banks = [T.ramp_bank(dye(COLORS[key]), LEVELS, FLOOR, CLOTH) for key in FAMILIES]
    return T.table(banks, base=BASE)[BASE * 3:]


def palette_tables():
    """[(name, 768 bytes)], one table per flag colour set, the yak bank (0..127) left black. When the yak coats land,
    their palettes.py assembles table = coat x flag sets + flag set from flag_bank()."""
    return [(name, bytes(384) + flag_bank(i)) for i, (name, _) in enumerate(SETS)]


def write_palettes(path):
    """The DPLT v1 payload scripts/attach_indexed_palette.py attaches to the standalone level."""
    import cloth_texture as T
    data = T.dplt([t for _, t in palette_tables()])
    with open(path, 'wb') as f:
        f.write(data)
    return data


@dataclass
class Piece:
    left: float           # the top corners' places along the cord, 0..1
    right: float
    shift: float          # metres the tip sits along the cord from straight below (the lean)
    height: float         # metres from cord to tip
    colour: int           # index into L.FLAG_COLOURS


@dataclass
class Strand:
    name: str
    kind: str             # 'prayer', 'cloth' or 'pennant'
    pieces: list
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)
    uvs: list = field(default_factory=list)       # per vertex: what the fin deformer (and, printed, the texture) reads
    materials: list = field(default_factory=list) # per face: index into L.FLAG_COLOURS (flat colours)
    printed: bool = False                          # the prayer flags of the printed variant: one indexed material


def _cord(spec):
    x0, y0, z0, x1, y1, z1, sag = spec[:7]
    return (x0, y0, z0), (x1, y1, z1), sag, math.dist((x0, y0, z0), (x1, y1, z1))


def _grid(count, kind):
    """The old layout, written exactly as the old generate.py wrote it."""
    if kind == 'prayer':
        return [((f + .08 + 0 * .84) / count, (f + .08 + 1 * .84) / count) for f in range(count)]
    return [((f + .1) / count, (f + .9) / count) for f in range(count)]


def jitter_count(kind, length):
    """How many flags a jittered cord carries: the flag width plus the mean gap, (GAP_MIN + GAP_MAX) / 2. It counts with
    GAP_MAX (.20) even where generate.py bakes a .30 spacing, so the shipped strings keep their flag counts."""
    return S.piece_count(length, WIDTH[kind], GAP_MIN, GAP_MAX)


def _grid_mesh(s, a, b, sag, printed, index):
    """The 'grid' variant's mesh: every flag straight below its cord points, no lean (the old generate.py)."""
    for f, pc in enumerate(s.pieces):
        base = len(s.vertices)
        uvs = S.printed_u(f, index, DESIGNS, T0, T1) if printed else (pc.left, pc.right)
        if s.kind == 'pennant':
            tip = S.cord_point(a, b, sag, (pc.left + pc.right) / 2)
            s.vertices += [S.cord_point(a, b, sag, pc.left), S.cord_point(a, b, sag, pc.right),
                           (tip[0], tip[1], tip[2] - pc.height)]
            s.uvs += [(uvs[0], 0), (uvs[1], 0), ((uvs[0] + uvs[1]) / 2, 1)]
            s.faces.append((base, base + 1, base + 2))
            continue
        for r in range(3):
            v = r / 2
            for ci, u in enumerate((pc.left, pc.right)):
                x, y, z = S.cord_point(a, b, sag, u)
                s.vertices.append((x, y, z - pc.height * v))
                s.uvs.append((uvs[ci], v))
        for r in range(2):
            q = base + r * 2
            s.faces.append((q, q + 1, q + 3, q + 2))


def _colour(kind, f, index):
    if kind == 'prayer':
        return (f + index) % 5
    if kind == 'cloth':
        return 0 if (f + index) % 3 else 2
    return f % 5


def strand(name, spec, kind, index, variant, spacing=None):
    """One string. 'jitter' and 'printed' are the shared builder (cloth_strings.build_string) with this level's numbers;
    'grid' (and spacing 0) keeps the old fixed-pitch layout."""
    a, b, sag, length = _cord(spec)
    height = {'prayer': L.FLAG_H, 'cloth': .9, 'pennant': .45}[kind]
    printed = variant == 'printed' and kind in ('prayer', 'pennant')
    if variant == 'grid' or spacing == 0:
        pitch = L.FLAG_PITCH if kind == 'prayer' else (.85 if kind == 'cloth' else .55)
        count = max(3, int(length / pitch)) if variant == 'grid' else jitter_count(kind, length)
        pieces = [Piece(l, r, 0.0, height, _colour(kind, f, index)) for f, (l, r) in enumerate(_grid(count, kind))]
        s = Strand(name, kind, pieces, printed=printed)
        _grid_mesh(s, a, b, sag, printed, index)
    else:
        built = S.build_string(name, a, b, sag, shape='pennant' if kind == 'pennant' else 'cloth', width=WIDTH[kind],
                               height=height, seed=f'{SEED}:{kind}:{index}', designs=DESIGNS if printed else None,
                               design_offset=index, gap_min=GAP_MIN, gap_max=GAP_MAX if spacing is None else spacing,
                               count=jitter_count(kind, length), size=SIZE, lean=LEAN, lean_step=LEAN_STEP, t0=T0, t1=T1)
        pieces = [Piece(p.left, p.right, p.shift, p.height, _colour(kind, f, index)) for f, p in enumerate(built.pieces)]
        s = Strand(name, kind, pieces, built.vertices, built.faces, built.uvs, printed=printed)
    s.materials = [s.pieces[f].colour for f in range(len(s.pieces)) for _ in range(1 if kind == 'pennant' else 2)]
    return s


def strands(variant='printed', spacing=None):
    if variant not in VARIANTS:
        raise ValueError(f'flag variant {variant!r}: one of {VARIANTS}')
    out = [strand(f'String{i}', spec, 'prayer', i, variant, spacing) for i, spec in enumerate(L.STRINGS)]
    out += [strand(f'Line{i}', spec[:7], spec[7], i, variant, spacing if spec[7] == 'pennant' else None) for i, spec in enumerate(L.LINES)]
    return out


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 3 or sys.argv[1] != 'palettes':
        sys.exit('usage: python3 flags.py palettes OUT.bin')
    print(f'{sys.argv[2]}: {len(write_palettes(sys.argv[2]))} bytes, sets ' + ', '.join(n for n, _ in SETS))
