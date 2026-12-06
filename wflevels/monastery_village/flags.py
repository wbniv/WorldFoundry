"""Cloudgate Gompa's prayer-flag strings, washing and bunting as plain geometry: where each flag hangs on its cord, its
size, lean and colour, and the UVs that the engine's fin deformer and the flag texture share. No bpy: generate.py turns
the strands into meshes, tests/test_monastery_village.py checks them.

    strands(variant) -> [Strand]     variant 'grid' (the old fixed pitch), 'jitter' (each flag shifted, sized and leaning
                                     on its own) or 'printed' (jitter, and the prayer flags carry the index texture)
    palette_tables() -> [(name, 768 bytes)]   the colour sets for flags.tga's five banks; write_palettes(path) -> DPLT
    python3 flags.py palettes OUT.bin

Plan: docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md.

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
import random

import layout as L
from materials import COLORS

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
    _, dye = SETS[set_index]
    bank = bytearray(384)
    for b, key in enumerate(FAMILIES):
        rgb = dye(COLORS[key])
        for k in range(LEVELS):
            g = level_grey(k) / CLOTH
            bank[(b * LEVELS + k) * 3:(b * LEVELS + k) * 3 + 3] = bytes(max(0, min(255, round(c * g))) for c in rgb)
    return bytes(bank)


def palette_tables():
    """[(name, 768 bytes)], one table per flag colour set, the yak bank (0..127) left black. When the yak coats land,
    their palettes.py assembles table = coat x flag sets + flag set from flag_bank()."""
    return [(name, bytes(384) + flag_bank(i)) for i, (name, _) in enumerate(SETS)]


def write_palettes(path):
    """The DPLT v1 payload scripts/attach_indexed_palette.py attaches to the standalone level."""
    import struct
    tables = palette_tables()
    data = b'DPLT' + struct.pack('<HH', 1, len(tables)) + b''.join(t for _, t in tables)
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
    length = math.dist((x0, y0, z0), (x1, y1, z1))
    horiz = math.hypot(x1 - x0, y1 - y0)
    return x0, y0, z0, x1, y1, z1, sag, length, horiz


def _grid(count, kind):
    """The old layout, written exactly as the old generate.py wrote it."""
    if kind == 'prayer':
        return [((f + .08 + 0 * .84) / count, (f + .08 + 1 * .84) / count) for f in range(count)]
    return [((f + .1) / count, (f + .9) / count) for f in range(count)]


def _between(lo, hi, raw, total):
    """Gaps g_i = lo_i + t_i (hi_i - lo_i), t_i = clamp(raw_i + d), with the one shift d that makes them sum to total."""
    def summed(d):
        return sum(l + min(1, max(0, r + d)) * (h - l) for l, h, r in zip(lo, hi, raw))
    a, b = -1.0, 1.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if summed(m) < total else (a, m)
    d = (a + b) / 2
    return [l + min(1, max(0, r + d)) * (h - l) for l, h, r in zip(lo, hi, raw)]


def jitter_count(kind, length):
    """How many flags a jittered cord carries: the flag width plus the mean gap, (GAP_MIN + GAP_MAX) / 2."""
    return max(3, round(length / (WIDTH[kind] * (1 + (GAP_MIN + GAP_MAX) / 2))))


def _jitter(count, kind, length, horiz, height, rng, gap_max=GAP_MAX):
    """Organic, not sloppy: each flag draws its width, height and lean; each gap is drawn between GAP_MIN and GAP_MAX
    of the narrower neighbour's width, at the cord and at the tip, and all the gaps are shifted together so the
    string fills its cord (the ends keep half a mean gap of bare cord). Neighbours' leans differ by at most
    LEAN_STEP of the gap range, so a pair never leans together into a gap or apart out of the cap."""
    draws = [(WIDTH[kind] / length * (1 + rng.uniform(-SIZE, SIZE)), height * (1 + rng.uniform(-SIZE, SIZE)),
              rng.uniform(-LEAN, LEAN), rng.random()) for _ in range(count)]
    w = [d[0] for d in draws]
    sigma = []
    for f, (wf, h, lean, _) in enumerate(draws):
        s = h * math.tan(math.radians(lean)) / horiz
        if sigma:
            step = LEAN_STEP * (gap_max - GAP_MIN) * min(wf, w[f - 1])
            s = max(sigma[-1] - step, min(sigma[-1] + step, s))
        sigma.append(s)
    lo, hi = [], []
    for f in range(count - 1):
        narrow = min(w[f], w[f + 1])
        a, b = GAP_MIN * narrow, gap_max * narrow
        # Keep the whole envelope separated, including pennant tips.
        delta = sigma[f + 1] - sigma[f]
        a, b = max(a, a - delta), min(b, b - delta)
        lo.append(a)
        hi.append(b)
    margin = (GAP_MIN + gap_max) / 4 * WIDTH[kind] / length
    total = 1 - sum(w) - 2 * margin
    gaps = _between(lo, hi, [d[3] for d in draws[:-1]], max(sum(lo), min(sum(hi), total)))
    left = margin + (total - sum(gaps)) / 2          # a cord too long or short for the gaps keeps its flags centred
    out = []
    for f in range(count):
        out.append((left, left + w[f], sigma[f] * horiz, draws[f][1]))
        if f < count - 1:
            left += w[f] + gaps[f]
    return out


def printed_u(f, index):
    """A printed flag's left and right u: design (f + index) % DESIGNS, whose bank (f + index) % 5 is its colour.
    Every other round of the fifteen designs is mirrored (left and right swapped), so a flag's print and torn edge
    repeat only every 30 flags along a string."""
    a, b = (f + index + T0) / DESIGNS, (f + index + T1) / DESIGNS
    return (b, a) if (f + index) // DESIGNS % 2 else (a, b)


def strand(name, spec, kind, index, variant, spacing=None):
    x0, y0, z0, x1, y1, z1, sag, length, horiz = _cord(spec)
    pitch = L.FLAG_PITCH if kind == 'prayer' else (.85 if kind == 'cloth' else .55)
    count = max(3, int(length / pitch)) if variant == 'grid' else jitter_count(kind, length)
    height = {'prayer': L.FLAG_H, 'cloth': .9, 'pennant': .45}[kind]
    rng = random.Random(f'{SEED}:{kind}:{index}')
    if variant == 'grid' or spacing == 0:
        places = [(a, b, 0.0, height) for a, b in _grid(count, kind)]
    else:
        places = _jitter(count, kind, length, horiz, height, rng, GAP_MAX if spacing is None else spacing)
    pieces = []
    for f, (a, b, shift, h) in enumerate(places):
        if kind == 'prayer':
            colour = (f + index) % 5
        elif kind == 'cloth':
            colour = 0 if (f + index) % 3 else 2
        else:
            colour = f % 5
        pieces.append(Piece(a, b, shift, h, colour))
    printed = variant == 'printed' and kind in ('prayer', 'pennant')
    s = Strand(name, kind, pieces, printed=printed)
    dx, dy = (x1 - x0) / horiz, (y1 - y0) / horiz      # the cord's horizontal direction, for the lean

    def at(u, drop, lean):
        p = [x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u - sag * 4 * u * (1 - u) - drop]
        if lean:
            p[0] += dx * lean
            p[1] += dy * lean
        return tuple(p)

    for f, pc in enumerate(pieces):
        base = len(s.vertices)
        uvs = printed_u(f, index) if printed else (pc.left, pc.right)
        if kind == 'pennant':
            um = (pc.left + pc.right) / 2
            s.vertices += [at(pc.left, 0, 0), at(pc.right, 0, 0), at(um, pc.height, pc.shift)]
            s.uvs += [(uvs[0], 0), (uvs[1], 0), ((uvs[0] + uvs[1]) / 2, 1)]
            s.faces.append((base, base + 1, base + 2))
            s.materials.append(pc.colour)
            continue
        for r in range(3):
            v = r / 2
            for ci, u in enumerate((pc.left, pc.right)):
                if kind == 'prayer':
                    # the old generate.py: the cord point, then pz - FLAG_H * v
                    px, py, pz = at(u, 0, 0)
                    p = (px, py, pz - pc.height * v)
                    if pc.shift:
                        p = (p[0] + dx * pc.shift * v, p[1] + dy * pc.shift * v, p[2])
                else:
                    p = at(u, pc.height * r / 2, pc.shift * v if pc.shift else 0)
                s.vertices.append(p)
                s.uvs.append((uvs[ci], v))
        for r in range(2):
            a = base + r * 2
            s.faces.append((a, a + 1, a + 3, a + 2))
            s.materials.append(pc.colour)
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
