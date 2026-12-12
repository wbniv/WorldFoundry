"""Cloth on strings for a cuckoo clock village: prayer flags, papel picado, bunting (docs/howto/cuckoo-clock-village/cloth-and-flags.md).

One string is one actor with one coarse mesh, moved by the engine's fin deformer (`fin-deform`). This module builds a
string's geometry and UVs, poses it as the engine does (for renders and checks), checks its clearance, and writes the
wave into a village director. Pure Python: no bpy, no numpy. Import it with:

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/cloth'); import cloth_strings as S

    s = S.build_string('String0', (0, 0, 6), (12, 0, 5), sag=.8, shape='cloth', width=.52, height=.56,
                       seed='20261212:cloth:0', designs=8)
    s.vertices, s.faces, s.uvs           # mesh data for bpy: mesh.from_pydata(...), one UV layer from s.uvs
    s.pieces[f].design                   # which design (column of the strip) cloth f shows; None when flat
    S.gap_problems(s)                    # [] when every gap is inside its bounds at the cord and at the tip

Extracted from Cloudgate Gompa's wflevels/monastery_village/flags.py (strand, _jitter, _between, printed_u) with its
level constants made parameters; test_cloth.py proves it builds Gompa's shipped strings exactly. The engine facts are
from wfsource/source/renderassets/fin_deform.h and mesh_deformer.cc (FinDeformer) and engine/stubs/scripting_zforth.cc
(`fin-deform`); test_cloth.py checks that the source still says so.

Axes are WF's: X right, Y away from the front camera, Z up. Lengths in metres.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
import random

# ---- the standard numbers (cloth-and-flags.md, "The standard") ----------------------------------------------------
GAP_MIN = .04        # the narrowest gap between neighbours, as a share of the narrower piece's width, cord and tip
GAP_MAX = .30        # the widest: Gompa bakes .30 (Will's fixed 30 %); .20 was the cap first approved
SIZE = .06           # width and height each vary by up to 6 %
LEAN = 3.0           # degrees off vertical, the tip moving along the cord
LEAN_STEP = .35      # neighbours' tip shifts differ by at most this share of the gap range
T0, T1 = .06, .94    # the part of its design a printed piece samples, across (a margin inside the column)
FLUTTER = .25        # metres of flutter allowance below a hanging piece, for clearance checks

# The engine's fin deformer (fin_deform.h, mesh_deformer.cc): clamps and the wave's delays.
FIN_AMPLITUDE_MAX = .25
FIN_SWEEP_MAX = .15
FIN_SPREAD_RANGE = (.55, 1.1)
FIN_DELAY_V, FIN_DELAY_U = 2.4, 9.42477796       # delay = 2.4 v + 3 pi u (radians)
FIN_CURL_V, FIN_CURL_U = 1.3, 1.1
SWEEP, SPREAD = .03, 1.0                         # what every village so far passes (clockexpr.Program.fin)

# Gompa's wave, the worked numbers (wflevels/monastery_village/timeline.py)
WAVE_RATE = .9       # cycles a second of wind time, prayer strings (washing and bunting: 1.1)
WAVE_STEP = .19      # phase offset from one string to the next (lines: .3)
WAVE_REST = .16      # amplitude between shows (washing .22, pennants .14)
WAVE_LIFT = .10      # added amplitude, times the event envelope, while the hour show runs


@dataclass
class Piece:
    left: float          # the top corners' places along the cord, 0..1
    right: float
    shift: float         # metres the tip sits along the cord from straight below (the lean)
    height: float        # metres from cord to tip
    index: int           # f, the piece's place on the string
    design: int | None   # the strip column it shows (printed), or None (flat colours: the caller picks per index)


@dataclass
class ClothString:
    name: str
    shape: str                                      # 'cloth' (1 x 2 quads, 6 vertices) or 'pennant' (1 triangle)
    a: tuple
    b: tuple
    sag: float
    pieces: list
    vertices: list = field(default_factory=list)
    faces: list = field(default_factory=list)       # quads (cloth) or triangles (pennant), in piece order
    uvs: list = field(default_factory=list)         # per vertex: u along the string (or the design), v 0 cord .. 1 tip
    face_piece: list = field(default_factory=list)  # per face: index into pieces
    gap_min: float = GAP_MIN
    gap_max: float = GAP_MAX


def cord_length(a, b):
    return math.dist(a, b)


def cord_point(a, b, sag, u):
    """The cord at place u: a straight line from a to b, sagging by `sag` at the middle (a parabola)."""
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u - sag * 4 * u * (1 - u))


def piece_count(length, width, gap_min=GAP_MIN, gap_max=GAP_MAX):
    """How many pieces a cord carries: the piece width plus the mean gap. Gompa counts with its first cap (.20) even
    where it bakes .30, so pass gap_max=.20 to reproduce it."""
    return max(3, round(length / (width * (1 + (gap_min + gap_max) / 2))))


def _between(lo, hi, raw, total):
    """Gaps g_i = lo_i + t_i (hi_i - lo_i), t_i = clamp(raw_i + d), with the one shift d (bisection) that makes them sum
    to total. Every gap stays inside its bounds by construction."""
    def summed(d):
        return sum(l + min(1, max(0, r + d)) * (h - l) for l, h, r in zip(lo, hi, raw))
    x0, x1 = -1.0, 1.0
    for _ in range(60):
        m = (x0 + x1) / 2
        x0, x1 = (m, x1) if summed(m) < total else (x0, m)
    d = (x0 + x1) / 2
    return [l + min(1, max(0, r + d)) * (h - l) for l, h, r in zip(lo, hi, raw)]


def place_pieces(count, width, height, length, horiz, rng, gap_min=GAP_MIN, gap_max=GAP_MAX, size=SIZE, lean=LEAN,
                 lean_step=LEAN_STEP):
    """Organic, not sloppy: [(left, right, shift_m, height)]. Each piece draws its width and height (+-size) and its
    lean (+-lean degrees); each gap draws its place between gap_min and gap_max of the narrower neighbour's width,
    narrowed where the two lean towards or away from each other so the tip gap obeys the bounds too; one shared shift
    makes the gaps fill the cord, leaving half a mean gap of bare cord at each end. The draw order is Gompa's."""
    draws = [(width / length * (1 + rng.uniform(-size, size)), height * (1 + rng.uniform(-size, size)),
              rng.uniform(-lean, lean), rng.random()) for _ in range(count)]
    w = [d[0] for d in draws]
    sigma = []
    for f, (wf, h, lean_deg, _) in enumerate(draws):
        s = h * math.tan(math.radians(lean_deg)) / horiz
        if sigma:
            step = lean_step * (gap_max - gap_min) * min(wf, w[f - 1])
            s = max(sigma[-1] - step, min(sigma[-1] + step, s))
        sigma.append(s)
    lo, hi = [], []
    for f in range(count - 1):
        narrow = min(w[f], w[f + 1])
        a, b = gap_min * narrow, gap_max * narrow
        delta = sigma[f + 1] - sigma[f]
        lo.append(max(a, a - delta))
        hi.append(min(b, b - delta))
    margin = (gap_min + gap_max) / 4 * width / length
    total = 1 - sum(w) - 2 * margin
    gaps = _between(lo, hi, [d[3] for d in draws[:-1]], max(sum(lo), min(sum(hi), total)))
    left = margin + (total - sum(gaps)) / 2
    out = []
    for f in range(count):
        out.append((left, left + w[f], sigma[f] * horiz, draws[f][1]))
        if f < count - 1:
            left += w[f] + gaps[f]
    return out


def printed_u(f, offset, designs, t0=T0, t1=T1, mirror=True):
    """A printed piece's left and right u: design (f + offset) % designs. The renderer drops each triangle's whole part
    of u before it samples the atlas (Material::InitPrimitive), so u = (f + offset + t) / designs shows that design's
    column and never crosses into the next. With `mirror`, every other round of designs is flipped, so a design (and
    its torn edge) repeats only every 2 x designs pieces."""
    a, b = (f + offset + t0) / designs, (f + offset + t1) / designs
    return (b, a) if mirror and (f + offset) // designs % 2 else (a, b)


def build_string(name, a, b, sag, *, shape='cloth', width, height, seed, designs=None, design_offset=0,
                 gap_min=GAP_MIN, gap_max=GAP_MAX, count=None, size=SIZE, lean=LEAN, lean_step=LEAN_STEP,
                 t0=T0, t1=T1, mirror=True):
    """One string: a cord from a to b sagging `sag` at its middle, carrying cloths (shape 'cloth': 1 x 2 quads, the
    rows at v = 0, .5, 1) or pennants (shape 'pennant': one triangle, the tip at v = 1). Seeded by `seed` (a string;
    use '<village seed>:<kind>:<string index>'), so every build gives the same string. With `designs`, each piece's u
    picks its design (printed_u); without, u is the piece's place along the cord and colour is the caller's (one
    material per colour, chosen by piece index)."""
    if shape not in ('cloth', 'pennant'):
        raise ValueError(f'shape {shape!r}: cloth or pennant')
    length = cord_length(a, b)
    horiz = math.hypot(b[0] - a[0], b[1] - a[1])
    if horiz < 1e-6:
        raise ValueError(f'{name}: a vertical cord has no direction to lean along')
    n = count if count is not None else piece_count(length, width, gap_min, gap_max)
    rng = random.Random(seed)
    places = place_pieces(n, width, height, length, horiz, rng, gap_min, gap_max, size, lean, lean_step)
    s = ClothString(name, shape, tuple(a), tuple(b), sag, [], gap_min=gap_min, gap_max=gap_max)
    dx, dy = (b[0] - a[0]) / horiz, (b[1] - a[1]) / horiz

    def at(u, drop, along):
        x, y, z = cord_point(a, b, sag, u)
        z -= drop
        if along:
            x += dx * along
            y += dy * along
        return (x, y, z)

    for f, (left, right, shift, h) in enumerate(places):
        design = (f + design_offset) % designs if designs else None
        s.pieces.append(Piece(left, right, shift, h, f, design))
        uv = printed_u(f, design_offset, designs, t0, t1, mirror) if designs else (left, right)
        base = len(s.vertices)
        if shape == 'pennant':
            s.vertices += [at(left, 0, 0), at(right, 0, 0), at((left + right) / 2, h, shift)]
            s.uvs += [(uv[0], 0), (uv[1], 0), ((uv[0] + uv[1]) / 2, 1)]
            s.faces.append((base, base + 1, base + 2))
            s.face_piece.append(f)
            continue
        for r in range(3):
            v = r / 2
            for ci, u in enumerate((left, right)):
                s.vertices.append(at(u, h * v, shift * v))
                s.uvs.append((uv[ci], v))
        for r in range(2):
            q = base + r * 2
            s.faces.append((q, q + 1, q + 3, q + 2))
            s.face_piece.append(f)
    return s


def gap_problems(s, tol=1e-9):
    """Every gap between neighbours, at the cord and at the tip, within gap_min..gap_max of the narrower piece's width;
    every piece on the cord. [] when the string is organic, not sloppy."""
    bad = []
    horiz = math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1])
    for p, q in zip(s.pieces, s.pieces[1:]):
        narrow = min(p.right - p.left, q.right - q.left)
        tip = (q.left + q.shift / horiz) - (p.right + p.shift / horiz)     # shift / horiz: the lean in u, as placed
        for where, gap in (('cord', q.left - p.right), ('tip', tip)):
            if not s.gap_min * narrow - tol <= gap <= s.gap_max * narrow + tol:
                bad.append(f'{s.name}: gap {p.index}-{q.index} at the {where} is {gap / narrow:.0%} of the narrower '
                           f'piece, want {s.gap_min:.0%} to {s.gap_max:.0%}')
    if s.pieces and (s.pieces[0].left < 0 or s.pieces[-1].right > 1):
        bad.append(f'{s.name}: pieces run off the cord')
    return bad


def counts(strings):
    """(actors, pieces, vertices, triangles before double-siding): the numbers a plan's budget table needs."""
    tris = sum(len(f) - 2 for s in strings for f in s.faces)
    return len(strings), sum(len(s.pieces) for s in strings), sum(len(s.vertices) for s in strings), tris


# ---- the engine's fin deformer, in Python ------------------------------------------------------------------------
def fin_pose(vertices, uvs, phase, amplitude, sweep=SWEEP, spread=SPREAD):
    """The posed vertices, as FinDeformer::Pose (mesh_deformer.cc) and FinWaveWeight (fin_deform.h) compute them, in
    the mesh's own axes (before the actor's transform). The tip weight is v squared; v = 0 is pinned. The ripple is
    along mesh Y; X sweeps back by weight x sweep and spreads about each piece's root (the v = 0 vertex with the same
    u); Z curls a quarter of the amplitude."""
    roots = {}
    for (x, _, z), (u, v) in zip(vertices, uvs):
        if v <= .00001:
            roots[round(u * 65536)] = (x, z)
    angle = math.fmod(phase, 1.0) * math.tau
    sine, cosine = math.sin(angle), math.cos(angle)
    amplitude = max(0., min(FIN_AMPLITUDE_MAX, amplitude))
    sweep = max(-FIN_SWEEP_MAX, min(FIN_SWEEP_MAX, sweep))
    spread = max(FIN_SPREAD_RANGE[0], min(FIN_SPREAD_RANGE[1], spread))
    out = []
    for (x, y, z), (u, v) in zip(vertices, uvs):
        tip = max(0., min(1., v))
        delay = tip * FIN_DELAY_V + u * FIN_DELAY_U
        curl = tip * FIN_CURL_V + u * FIN_CURL_U
        weight = tip * tip
        rx, rz = roots.get(round(u * 65536), (x, z))
        out.append((rx + (x - rx) * spread - weight * sweep,
                    y + weight * amplitude * (sine * math.cos(delay) - cosine * math.sin(delay)),
                    rz + (z - rz) * spread + weight * amplitude * .25 * (sine * math.sin(curl) + cosine * math.cos(curl))))
    return out


def wave_per_piece(designs=None):
    """Radians the wave advances from one piece to the next: 3 pi x (u step). Printed, u steps 1 / designs a piece."""
    return FIN_DELAY_U / designs if designs else None


# ---- the wave in the director ------------------------------------------------------------------------------------
def smooth(x):
    u = min(1.0, max(0.0, x))
    return u * u * (3 - 2 * u)


def hour_envelope(event_time, rise=2.0, hold=20.0, fall=3.0):
    """Gompa's gust: 0 before the show, up over `rise` seconds, held, down over `fall` after `hold` seconds. A pure
    function of seconds into the show (clockexpr: sm(et / 2) * (1 - sm((et - 20) / 3)))."""
    return smooth(event_time / rise) * (1 - smooth((event_time - hold) / fall))


def wave(wind, i, envelope=0.0, rate=WAVE_RATE, step=WAVE_STEP, rest=WAVE_REST, lift=WAVE_LIFT):
    """(phase, amplitude) for string i: phase = wind x rate + step x i (the deformer takes it mod 1), amplitude = rest
    + lift x envelope. `wind` is seconds: the clock's seconds since the hour (HOWTO T2, a pure function of the clock)
    or an accumulated wind time (Gompa's speed slider)."""
    return wind * rate + step * i, rest + lift * envelope


def add_wave(P, actors, wind, envelope, rate=WAVE_RATE, step=WAVE_STEP, rest=WAVE_REST, lift=WAVE_LIFT):
    """Write the wave into a clock_common.clockexpr Program: one P.fin per string actor. `wind` and `envelope` are
    clockexpr expressions (or numbers). Wrap the call in `with P.when(<setting on>):` so the switch stops the cost."""
    for i, actor in enumerate(actors):
        P.fin(actor, wind * rate + step * i, rest + lift * envelope)


def fin_deform_forth(phase, amplitude, actor, sweep=SWEEP, spread=SPREAD):
    """One Forth call, as clockexpr emits it: `phase amplitude sweep spread actor fin-deform`."""
    return f'{phase} {amplitude} {sweep:g} {spread:g} {actor} fin-deform'


# ---- clearance ---------------------------------------------------------------------------------------------------
def clearance_problems(s, solid_at, flutter=FLUTTER, step=.2, ends=.04):
    """Hang each place along the cord its piece height plus `flutter`, and ask `solid_at((x, y, z))` (a name, or None)
    about the cord point and the lowest point. The anchors' own ends (u < ends or > 1 - ends) are skipped: a string is
    tied to something there. Returns problems, [] when the string and its flutter are clear."""
    drop = max(p.height for p in s.pieces) + flutter
    n = max(2, int(cord_length(s.a, s.b) / step))
    for k in range(n + 1):
        u = k / n
        if not ends < u < 1 - ends:
            continue
        p = cord_point(s.a, s.b, s.sag, u)
        for q in (p, (p[0], p[1], p[2] - drop)):
            hit = solid_at(q)
            if hit:
                return [f'{s.name} runs through {hit} near ({q[0]:.1f}, {q[1]:.1f}, {q[2]:.1f})']
    return []
