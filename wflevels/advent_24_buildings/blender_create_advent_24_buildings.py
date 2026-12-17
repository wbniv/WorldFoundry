"""Author the Advent 24 Buildings level in Blender (Phase 0: the grey box).

docs/plans/2026-12-01-advent-24-buildings.md. Run by build.sh in the Blender container:

    blender --background --python-exit-code 1 --python wflevels/advent_24_buildings/blender_create_advent_24_buildings.py -- [--mode=app|dream]

Three snowy terraces, 24 grey-box buildings (a body and a gable roof each, at the agreed footprints), a hinged plaque
actor per door with its number in dot-matrix squares, a lit niche behind it, a placeholder surprise, the focus
chevron, the padlock, the closed-season card, the finale tree, and the camera rig the director drives. Shading is
baked into vertex colours (a warm key light from the front left, a cool fill), because the renderer only Gouraud-
shades prelit materials. Phase 1 replaces the boxes with the modelled buildings at the same plaque points.

--mode=app writes wflevels/advent_24_buildings/; --mode=dream writes wflevels/advent_24_buildings_screensaver/.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector  # noqa: E402

SHINGLE_TILE_M = 1.6                       # metres one repeat covers on the shingled cap of day 20
ROOF_TILE_M = 3.5     # Will, 2026-12-04: "roof textures are scaled too big on roofs": one repeat of the slate texture covers this many metres on every roof

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / 'wftools'), str(HERE), str(ROOT / 'wflevels/clock_common')]
import wf_blender  # noqa: E402
import wf_core  # noqa: E402
from wf_blender.export_level import _seed_defaults  # noqa: E402
import forth  # noqa: E402
import copper  # noqa: E402
import rooftops  # noqa: E402
import fronts  # noqa: E402
import lit_glass  # noqa: E402
import sides  # noqa: E402
import candles  # noqa: E402
import night_sky  # noqa: E402
import smoke  # noqa: E402
import moon_forth  # noqa: E402
WINDOWS = json.loads((HERE / 'windows.json').read_text())   # trace_windows.py: every painted window, in art coordinates
import layout as L  # noqa: E402
import buildings  # noqa: E402
import surprises  # noqa: E402
sys.path.insert(0, str(ROOT / "wflevels/clock_common"))
import sky_dome  # noqa: E402
import numpy as np  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = next((a.split('=', 1)[1] for a in argv if a.startswith('--mode=')), 'app')
assert MODE in ('app', 'dream'), MODE
NAME = 'advent_24_buildings' if MODE == 'app' else 'advent_24_buildings_screensaver'
import os  # noqa: E402
if os.environ.get('ADVENT_SKY_REVIEW') == '1':
    NAME += '_night_sky_review'  # isolated artifacts for night-sky validation
if os.environ.get('ADVENT_SHOW_FPS') == '1':
    NAME += '_fps'  # isolated review build (its own name); the normal app now shows the framerate by default too (the Dream does not)
if os.environ.get('ADVENT_NO_HAZE') == '1':
    NAME += '_nohaze'  # isolated review build whose Depth haze checkbox starts unticked (the fog distances the director writes are then 900 and 1000 m)
if os.environ.get('ADVENT_MANY_CANDLES') == '0':
    NAME += '_nomany'  # isolated review build whose Candles on every forest tree checkbox starts unticked (for a cast1 comparison)
if os.environ.get('ADVENT_LOOKS'):
    NAME += '_looks'  # isolated review build whose texture checkboxes start as given: all=0, all=1 or key=0|1,... (layout.LOOKS)
if os.environ.get('ADVENT_TEXTURE_PROBE') == '1':
    NAME += '_texture_probe'  # isolated UV/material trial, never part of the normal build
if os.environ.get('ADVENT_ATLAS_PROBE') == '1':
    NAME += '_atlas_probe'  # multi-facade texture and curved-mapping trial
if os.environ.get('ADVENT_COMPOSITE_WINDOWS') == '1':
    NAME += '_composite'  # isolated aligned-light transition trial
if os.environ.get('ADVENT_PROBE_TEX'):           # the texture-budget probe builds into its own level (probe_build.sh)
    NAME = f"advent_24_buildings_probe{int(os.environ['ADVENT_PROBE_TEX'])}"
OUT = ROOT / 'wflevels' / NAME
OUT.mkdir(exist_ok=True)
OAS = ROOT / 'wfsource/source/oas'
TAG = f'[{NAME}]'

bpy.ops.wm.read_factory_settings(use_empty=True)
wf_blender.register()

# ---------------------------------------------------------------- shading
LIGHT = (-0.45, -0.6, 0.66)
_ll = math.sqrt(sum(v * v for v in LIGHT))
LIGHT = tuple(v / _ll for v in LIGHT)
SNOW = (0.95, 0.96, 0.98)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def shade(rgb, normal, snowy=True, emit=False):
    """A face's baked colour: emissive faces keep their colour; others get key + fill, and snow on top faces."""
    if emit:
        return rgb
    nz = normal[2]
    if snowy and nz > 0.55:
        rgb = tuple(c + (s - c) * 0.75 for c, s in zip(rgb, SNOW))
    k = max(0.0, sum(a * b for a, b in zip(normal, LIGHT)))
    lum = 0.50 + 0.62 * k
    tint = (1.03, 0.97, 1.0)
    return tuple(min(1.0, c * lum * t) for c, t in zip(rgb, tint))


def normal_of(p):
    ax, ay, az = (p[1][i] - p[0][i] for i in range(3))
    bx, by, bz = (p[2][i] - p[0][i] for i in range(3))
    n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
    ln = math.sqrt(sum(v * v for v in n)) or 1.0
    return tuple(v / ln for v in n)


# Each building is turned a little about its own centre (a seeded yaw of at most YAW_MAX_DEG), so the row is not ruled with a
# set square (Will, 2026-12-03: "they're PERFECTLY square"). The turn is baked into the geometry while a building's loop runs:
# YAW[0] is (cx, cy, angle) then, and every face, quad and facade vertex of the building goes through rot().
YAW_MAX_DEG = 0.8
YAW = [None]


def rot(pts):
    if YAW[0] is None:
        return [tuple(p) for p in pts]
    cx, cy, a = YAW[0]
    c, s_ = math.cos(a), math.sin(a)
    return [(cx + (px - cx) * c - (py - cy) * s_, cy + (px - cx) * s_ + (py - cy) * c, pz) for px, py, pz in pts]


def rot_dir(v):
    if YAW[0] is None:
        return v
    a = YAW[0][2]
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


class Geo:
    """Flat-shaded geometry: every face has its own vertices, so a per-vertex colour is a per-face colour."""

    tex_enabled = True                # False in the texture-less probe builds: a face then takes its colour as usual
    tex_quads = {}                    # tex name -> the faces routed to a textured actor (textured_quads at the end), in world coordinates

    def __init__(self):
        self.v, self.f, self.c = [], [], []
        self.warp = None              # a function that moves every point of a face first (a softened body, fronts.Soft)

    def face(self, pts, rgb, snowy=True, emit=False, outward=None, tex=None):
        """tex: the name of a texture ('shingle'): the face then goes to that texture's actor instead of this mesh's vertex colours."""
        pts = rot(pts if self.warp is None else [self.warp(p) for p in pts])
        outward = None if outward is None else rot_dir(outward)
        n = normal_of(pts)
        if outward is not None and sum(a * b for a, b in zip(n, outward)) < 0:
            pts = pts[::-1]
            n = tuple(-x for x in n)
        if tex and Geo.tex_enabled:
            Geo.tex_quads.setdefault(tex, []).append(list(pts))
            return
        col = shade(rgb, n, snowy, emit)
        base = len(self.v)
        self.v += pts
        self.c += [col] * len(pts)
        self.f.append(tuple(range(base, base + len(pts))))

    def box(self, cx, cy, z0, w, d, h, rgb, omit=(), only=None, **kw):
        """A box; omit names faces to leave out, only (when given) the faces to emit: front, back, left, right, top."""
        x0, x1, y0, y1, z1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0 + h
        omit = tuple(omit) + (() if only is None else tuple(f for f in ('front', 'back', 'left', 'right', 'top') if f not in only))
        if 'front' not in omit:
            self.face([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], rgb, outward=(0, -1, 0), **kw)
        if 'back' not in omit:
            self.face([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], rgb, outward=(0, 1, 0), **kw)
        if 'left' not in omit:
            self.face([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], rgb, outward=(-1, 0, 0), **kw)
        if 'right' not in omit:
            self.face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], rgb, outward=(1, 0, 0), **kw)
        if 'top' not in omit:
            self.face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], rgb, outward=(0, 0, 1), **kw)

    def cylinder(self, cx, cy, z0, w, d, h, rgb, n=16, lean=0.0, closed=True, **kw):
        """Closed elliptical tower, with an edge centred on the front plane; its top is `lean` metres narrower all round."""
        # Half-segment rotation puts a vertex at the front and keeps the plaque
        # flush with the frontmost point, at cy - d/2.
        angles = [2 * math.pi * i / n - math.pi / 2 for i in range(n)]
        ring, top = [[(cx + (w / 2 - k) * math.cos(a), cy + (d / 2 - k) * math.sin(a)) for a in angles] for k in (0.0, lean)]
        for i in range(n):
            j, mid = (i + 1) % n, angles[i] + math.pi / n
            self.face([(*ring[i], z0), (*ring[j], z0), (*top[j], z0 + h), (*top[i], z0 + h)],
                      rgb, outward=(math.cos(mid), math.sin(mid), 0), **kw)
        if closed:
            self.face([(a, b, z0 + h) for a, b in top], rgb, outward=(0, 0, 1), **kw)

    def gable(self, cx, cy, z0, w, d, rh, rgb, omit_slopes=False, ends=True, sag=0.0):
        o = 0.4
        x0, x1, y0, y1, zr = cx - w / 2 - o, cx + w / 2 + o, cy - d / 2 - o, cy + d / 2 + o, z0 + rh
        if not omit_slopes:
            for ye, o_ in ((y0, -1), (y1, 1)):
                for pts, _ in fronts.sag_strips([(x0, ye, z0), (x1, ye, z0), (x1, cy, zr), (x0, cy, zr)], sag):
                    self.face(pts, rgb, outward=(0, o_, 1))
        if ends:
            self.face([(cx - w / 2, cy - d / 2, z0), (cx - w / 2, cy + d / 2, z0), (cx - w / 2, cy, zr)], rgb, outward=(-1, 0, 0))
            self.face([(cx + w / 2, cy - d / 2, z0), (cx + w / 2, cy + d / 2, z0), (cx + w / 2, cy, zr)], rgb, outward=(1, 0, 0))
            # under the eaves: without it a level eye looked through the hollow roof at the sky
            self.face([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], rgb, outward=(0, 0, -1))

    def cone(self, cx, cy, z0, r, h, rgb, n=8, omit=(), **kw):
        """omit: the sides to leave out, counted from +x by way of +y (the back)."""
        for i in range(n):
            if i in omit:
                continue
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), z0)
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), z0)
            mid = ((a0 + a1) / 2)
            self.face([p0, p1, (cx, cy, z0 + h)], rgb, outward=(math.cos(mid), math.sin(mid), 0.3), **kw)

    def disc(self, cx, y, cz, r, rgb, n=16, **kw):
        pts = [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.face(pts, rgb, outward=(0, -1, 0), snowy=False, **kw)


# ---------------------------------------------------------------- materials and actors
def material(name, double=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat['wf_prelit'] = True
    mat['wf_baked_vertex_color'] = True
    mat['wf_double_sided'] = double
    return mat


MATS = {'set': material('set'), 'thin': material('thin', double=True)}


def actor(name, cls, data=None, pos=(0, 0, 0), fields=None, bounds=None):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    schema = OAS / (cls + '.oad')
    obj['wf_schema_path'] = str(schema)
    _seed_defaults(obj, wf_core.load_schema(str(schema)))
    values = {'Mobility': 'Anchored', 'Mass': 0., 'Model Type': 'Mesh' if data else 'None',
              'Visibility Mailbox': 1 if data else 0, 'Script': '', 'Script Controls Input': 'False',
              'Moves Between Rooms': 'False', 'Number Of Local Mailboxes': 0}
    values.update(fields or {})
    for key, value in values.items():
        obj['wf_' + key] = value
    if bounds or not data:
        obj['wf_original_bbox'] = tuple(bounds or (-.05, -.05, -.05, .05, .05, .05))
        obj['wf_had_authored_bbox'] = True
    if data is not None:
        obj['wf_baked_vertex_color'] = 'shade'
        obj['wf_Mesh Name'] = data.name + '.iff'
        obj['wf_original_mesh_name'] = data.name + '.iff'
    return obj


def mesh(name, geo, mat='set'):
    data = bpy.data.meshes.new(name)
    data.from_pydata(geo.v, [], geo.f)
    data.materials.append(MATS[mat])
    data.update()
    layer = data.color_attributes.new('shade', 'BYTE_COLOR', 'CORNER')
    for loop in data.loops:
        layer.data[loop.index].color_srgb = (*geo.c[loop.vertex_index], 1.)
    return data


def platform(name, geo, pos=(0, 0, 0), mat='set', vis=1, bounds=None):
    return actor(name, 'platform', mesh(name, geo, mat), pos=pos, fields={'Visibility Mailbox': vis}, bounds=bounds)


# ---------------------------------------------------------------- the set
COLOURS = ['#7a4e2d', '#efe3c4', '#9b3b32', '#e7e4dc', '#9c958b', '#e6cf9a', '#f1ebdf', '#efe8d6',
           '#8f887e', '#f2b7c9', '#3f6b45', '#5d6470', '#ece9e3', '#b3302a', '#b9b2a6', '#8d8172',
           '#a9d4a6', '#f1ebdf', '#ded6c3', '#c9bba3', '#a3262b', '#5fb3c4', '#f2f2f2', '#6b4428']
ROOF = hexrgb('#4a3426')
STONE, WALLTOP = hexrgb('#b6bccb'), hexrgb('#dfe5f0')
LIT, DARK = hexrgb('#ffcf6e'), hexrgb('#46507a')
FONT = {
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}

# terraces: stone walls with snowy tops, back to front
terrain = Geo()
full_art = not os.environ.get('ADVENT_PROBE_TEX') and os.environ.get('ADVENT_TEXTURE_PROBE') != '1'
Geo.tex_enabled = full_art
# Every textured surface has a plain twin: the textured actor and the plain actor are both in the level and the
# director shows one of them from the matching Level Settings checkbox (layout.LOOKS, forth.look_words), so each
# texture can be tried on the TV without a rebuild. The probe builds (full_art off) have no textures and draw the
# plain geometry always. Hidden actors are skipped by the renderer.
plain = {key: Geo() for key in L.LOOKS}
BACK_EDGE_Y = L.ROWS[0][0] - 4.5 + 14.5
for r, (y, z) in enumerate(L.ROWS):
    # The back terrace ends 14.5 m behind its buildings, as deep as the middle one (it ran back to y = 80 until Will, 2026-12-04:
    # "shorten the top shelf"); the sky shows beyond it.
    yb = BACK_EDGE_Y if r == 0 else L.ROWS[r - 1][0] - 4.0
    args = (0, (y - 4.5 + yb) / 2, -2.0, 120, yb - (y - 4.5), z + 2.0, STONE)
    terrain.box(*args, omit=('front', 'top') if full_art else ())
    if full_art:
        plain['terrace_stone'].box(*args, only=('front',))
        plain['terrace_snow'].box(*args, only=('top',))
args = (0, -9.0, -2.6, 150, 9.0, 0.6, hexrgb('#3d5590'))
terrain.box(*args, snowy=False, omit=('top',) if full_art else ())  # frozen river
if full_art:
    plain['river_ice'].box(*args, snowy=False, only=('top',))
args = (0, -40.0, -2.4, 160, 52.0, 0.4, SNOW)
terrain.box(*args, omit=('top',) if full_art else ())                                  # near bank
if full_art:
    plain['bank_snow'].box(*args, only=('top',))
# Bridge across the frozen foreground river, offset from the finale tree.
terrain.box(19, -9, -1.7, 7.0, 11.0, .5, STONE)
for side in (-1, 1):
    terrain.box(19 + side * 3.3, -9, -1.2, .3, 11.0, .65, STONE)
    for py in (-13.5, -10.5, -7.5, -4.5):
        terrain.box(19 + side * 3.3, py, -1.2, .45, .45, 1.25, STONE)
        terrain.box(19 + side * 3.3, py, .05, .52, .52, .16, SNOW)
for py in (-13, -11, -9, -7, -5):
    terrain.box(19, py, -1.18, 6.2, .07, .035, hexrgb('#aeb9c6'), snowy=False)
# Small evergreens and lanterns stand at the ends of each terrace, outside
# the plaque sightlines. Keep them in the static terrain mesh.
for y_, z_ in L.ROWS:
    for x_ in candles.TERRACE_END_X:
        terrain.box(x_, y_ + 1.4, z_, .38, .38, .8, ROOF, snowy=False)
        for dz_, r_, h_ in candles.TERRACE_TIERS:
            terrain.cone(x_, y_ + 1.4, z_ + dz_, r_, h_, hexrgb('#315d45'), n=8, snowy=False)
        terrain.box(x_ + (2 if x_ < 0 else -2), y_ - 3.7, z_, .16, .16, 1.7, ROOF, snowy=False)
        terrain.box(x_ + (2 if x_ < 0 else -2), y_ - 3.7, z_ + 1.7, .5, .5, .6, LIT, emit=True, snowy=False)
# The near bank, which fills the foot of the wide shot (the frame's lower edge reaches only about 10 m of it): a
# trodden path from the bridge, lanterns along it, firs, drifts and a snowman. All of it stays below the plaque sightlines.
PATH_X, PACKED = 19.0, hexrgb('#c4cde0')
terrain.box(PATH_X, -26.0, -1.99, 5.4, 25.0, .05, PACKED, snowy=False)
for py_ in (-17.0, -23.0, -29.0):
    for side_ in (-1, 1):
        terrain.box(PATH_X + side_ * 3.4, py_, -2.0, .16, .16, 1.6, ROOF, snowy=False)
        terrain.box(PATH_X + side_ * 3.4, py_, -.4, .5, .5, .55, LIT, emit=True, snowy=False)
frng = random.Random(23)
for fx_, fy_ in candles.BANK_XY:
    terrain.box(fx_, fy_, candles.BANK_Z, .38, .38, .7, ROOF, snowy=False)
    for dz_, r_, h_ in candles.BANK_TIERS:
        terrain.cone(fx_, fy_, candles.BANK_Z + dz_, r_, h_, hexrgb('#315d45'), n=8, snowy=False)
for _ in range(9):                                                                         # low drifts, wide and shallow
    dx_, dy_ = frng.uniform(-34, 36), frng.uniform(-30, -15.5)
    if abs(dx_ - PATH_X) < 6.5:
        continue
    terrain.cone(dx_, dy_, -2.0, frng.uniform(3.2, 5.8), frng.uniform(.22, .5), hexrgb('#dfe6f3'), n=14, snowy=False)
SNOWMAN_X, SNOWMAN_Y = -8.0, -21.0                                                         # a snowman by the path
terrain.cylinder(SNOWMAN_X, SNOWMAN_Y, -2.0, 2.6, 2.6, 1.7, SNOW, n=12)
terrain.cylinder(SNOWMAN_X, SNOWMAN_Y, -.3, 1.9, 1.9, 1.3, SNOW, n=12)
terrain.cylinder(SNOWMAN_X, SNOWMAN_Y, 1.0, 1.35, 1.35, 1.1, SNOW, n=12)
terrain.cylinder(SNOWMAN_X, SNOWMAN_Y, 2.05, 1.5, 1.5, .12, hexrgb('#22252c'), snowy=False, n=12)   # hat brim
terrain.cylinder(SNOWMAN_X, SNOWMAN_Y, 2.15, .9, .9, .8, hexrgb('#22252c'), snowy=False, n=12)      # hat
terrain.cone(SNOWMAN_X, SNOWMAN_Y - .6, 1.55, .12, .9, hexrgb('#e07a2f'), n=6, snowy=False)         # carrot (points up; reads as a nose)
for bz_ in (-.1, .45, .95):
    terrain.box(SNOWMAN_X, SNOWMAN_Y - .96, bz_, .18, .06, .18, hexrgb('#22252c'), snowy=False)
platform('Terraces', terrain)
if full_art:
    for key, geo in plain.items():
        if geo.f:
            platform(f'Plain_{key}', geo, vis=L.VIS_LOOK_PLAIN0 + L.LOOKS.index(key))
roof_quads = []
wood_sides, plaster_sides, copper_faces = [], [], []
deck_faces, tile_faces = [], []                                # the painted tops of days 5, 9 and 23, and of day 14 (rooftops.py)

# These provisional pairs are used only by the isolated multi-facade test.
# Their fitted views and state transitions still need review before release.
FACADE_PAIRS = {
    1: ('chalet-facade-unlit-concept.png', 'chalet-facade-concept.png'),
    2: ('palace-facade-unlit-concept.png', 'palace-facade-lit-concept.png'),
    3: ('dutch-unlit-concept.png', 'dutch-lit-concept.png'),
    4: ('paris-unlit-concept.png', 'paris-lit-concept.png'),
    5: ('tower-unlit-concept.png', 'tower-lit-concept.png'),
    6: ('gold-palace-unlit-concept.png', 'gold-palace-lit-concept.png'),
    7: ('tudor-unlit-concept.png', 'tudor-lit-concept.png'),
    8: ('temple-unlit-concept.png', 'temple-lit-concept.png'),
    9: ('keep-unlit-concept.png', 'keep-lit-concept.png'),
    10: ('patisserie-unlit-concept.png', 'patisserie-lit-concept.png'),
    11: ('bookshop-unlit-concept.png', 'bookshop-lit-concept.png'),
    12: ('station-clockless-concept.png', 'station-lit-concept.png'),
    13: ('gothic-unlit-concept.png', 'gothic-lit-concept.png'),
    14: ('pagoda-unlit-concept.png', 'pagoda-lit-concept.png'),
    15: ('observatory-unlit-concept.png', 'observatory-lit-concept.png'),
    16: ('mill-unlit-concept.png', 'mill-lit-concept.png'),
    17: ('greenhouse-unlit-concept.png', 'greenhouse-lit-concept.png'),
    18: ('cottage-unlit-concept.png', 'cottage-lit-concept.png'),
    19: ('library-unlit-concept.png', 'library-lit-concept.png'),
    20: ('windmill-unlit-concept.png', 'windmill-lit-concept.png'),
    21: ('theatre-unlit-concept.png', 'theatre-lit-concept.png'),
    22: ('pavilion-unlit-concept.png', 'pavilion-lit-concept.png'),
    23: ('lighthouse-unlit-concept.png', 'lighthouse-lit-concept.png'),
    24: ('lodge-unlit-concept.png', 'lodge-lit-concept.png'),
}

def prelit(image, name):
    """A material that shows image as it is painted, saved beside the level."""
    image.filepath_raw = str(OUT / f'{name.lower()}.tga')
    image.file_format = 'TARGA'
    image.save()
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat['wf_prelit'] = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat


def art_mesh(name, faces, mat, vis):
    """An actor mapped with a painted front: faces are (points, uvs, outward) in the world, before the building's turn."""
    verts, polys, uvs_all = [], [], []
    for pts, uvs, outward in faces:
        quad = rot(pts)
        if sum(a * b for a, b in zip(normal_of(quad), rot_dir(outward))) < 0:
            quad, uvs = quad[::-1], uvs[::-1]
        polys.append(tuple(range(len(verts), len(verts) + len(quad))))
        verts += quad
        uvs_all.append(uvs)
    data = bpy.data.meshes.new(name.lower())
    data.from_pydata(verts, [], polys)
    data.materials.append(mat)
    data.update()
    uv = data.uv_layers.new(name='UVMap')
    for poly, uvs in zip(data.polygons, uvs_all):
        for li, coords in zip(poly.loop_indices, uvs):
            uv.data[li].uv = coords
    actor(name, 'platform', data, fields={'Visibility Mailbox': vis}).pop('wf_baked_vertex_color', None)


class Sagging(list):
    """A roof quad whose ridge hangs `sag` metres lower in the middle (textured_quads cuts it into strips, once it knows the texture's scale)."""
    sag = 0.0

    def __init__(self, pts, sag):
        super().__init__(pts)
        self.sag = sag


# Window frames and plinths whose art is neither cream stone nor dark timber (the rule in the loop below): the art's own stone, iron, wood and gold,
# sampled round its painted windows and a little lighter, as the painted frames are
FRAMES = {3: '#cdc4c2', 8: '#a9adc2', 9: '#7d8690', 11: '#33573f', 12: '#8f96ab', 13: '#a9aabe', 14: '#8a2230', 15: '#bfc2d0', 17: '#2f6b54', 19: '#b0b0c0',
          21: '#c0934a', 22: '#b9bdd0'}
PLINTHS = {17: '#2c5d49', 21: '#6d6064'}
smoke_mesh = None                                             # made at the first chimney, shared by every puff
for n in range(1, 25):
    facade_pair = (FACADE_PAIRS.get(n) if full_art
                   else FACADE_PAIRS.get(1) if n == 1 and os.environ.get('ADVENT_TEXTURE_PROBE') == '1'
                   else None)
    x, y, z = L.building_origin(n)
    w, d, h, ph = L.BODY[n]
    rgb = hexrgb(COLOURS[n - 1])
    YAW[0] = None if n in (5, 20, 23) else (x, y, math.radians(random.Random(7919 * n).uniform(-YAW_MAX_DEG, YAW_MAX_DEG)))
    g = Geo()
    fitted = full_art and n in fronts.KINDS
    fit = fronts.fit(n, w, d, h) if fitted else fronts.box(n, w, d, h) if full_art and n in (16, 18) else None
    # The body's softened outline (fronts.Soft): everything on the walls follows it. The probe builds keep square boxes.
    soft = fit.soft if fit is not None else fronts.soft(n, w, d, h) if full_art else fronts.Soft(w, d, h)
    at = lambda pts: [(x + a, y + b, z + c) for a, b, c in map(soft.point, pts)]
    if fit is not None:
        # A fitted front (fronts.py): the body, plate and roof take the shape the painted front draws.
        side_key = 'wood_sides' if n in (1, 18, 24) else 'plaster_sides' if n in (2, 4, 6, 8, 12, 13, 15, 19, 22) else None
        shift = lambda pts: [(x + px, y + py, z + pz) for px, py, pz in pts]
        for pts, key, outward in fit.solid:
            if outward[1] > 0 and outward[2] == 0:
                continue          # a wall that faces straight back: no camera of the level gets behind the houses (layout.py), so it is never drawn
            colour = {'wall': rgb, 'trim': hexrgb('#4a3426'), 'gold': hexrgb('#d5ab4a'), 'stone': hexrgb('#aaa9a2'),
                      'glass': hexrgb('#9cc2b4'), 'slate': hexrgb('#3d4a68'),
                      'deck': hexrgb('#aaa9a2'), 'tile_low': hexrgb('#3d4a68'), 'tile_high': hexrgb('#3d4a68'), 'eaves': hexrgb('#6b1f22')}[key]
            if side_key and key == 'wall' and abs(outward[0]) == 1 and outward[2] == 0 and abs(pts[0][2]) < 1e-6 and max(p[2] for p in pts) == fit.wall_h:
                plain[side_key].face(shift(pts), colour, outward=outward)       # the side walls take the wood or plaster texture
                side = rot(shift([soft.push(p, outward, .01) for p in pts]))
                if sum(a * b for a, b in zip(normal_of(side), rot_dir(outward))) < 0:
                    side.reverse()                           # wound outward: the left wall was culled from outside before the orbit showed it
                if n in sides.PLANKS:                        # its own front's boards (below), and plain brown behind the stone base
                    g.face(shift(pts), colour, outward=outward)
                else:
                    (wood_sides if side_key == 'wood_sides' else plaster_sides).append(side)
            else:
                if n == 17 and key == 'glass' and full_art:
                    copper_faces.append((shift(pts), fronts.copper_uv(len(copper_faces), pts), outward, shade(colour, normal_of(pts) if sum(a * b for a, b in zip(normal_of(pts), outward)) > 0 else tuple(-c for c in normal_of(pts)), False)))
                elif key == 'deck' and full_art:
                    deck_faces.append((rot(shift(pts)), rooftops.deck_uv(n, pts), outward))
                elif key in ('tile_low', 'tile_high') and full_art:
                    tile_faces.append((rot(shift(pts)), rooftops.tile_uv(pts, fronts.pagoda_roofs(w, d)[key == 'tile_high']), outward))
                else:
                    g.face(shift(pts), colour, snowy=key in ('wall', 'trim', 'stone', 'deck'), outward=outward)
        for pts, uvs, normal in fit.facade:     # the plain fronts show when the Painted facades checkbox is off
            g.face(shift(pts), ROOF if normal[2] > .3 else rgb, outward=normal)
        for pts, outward in fronts.soffits(fit.roof, soft.w, d, soft.sag):
            g.face(shift(pts), hexrgb('#4a3426'), outward=outward, snowy=False)       # closed eaves, seen from below
        for pts, outward in fit.roof:
            for strip, _ in fronts.sag_strips(shift(pts), soft.sag):
                plain['roofs'].face(strip, ROOF, outward=outward)
            quad = [(px, py, pz + .025) for px, py, pz in shift(pts)]      # straight up, so two slopes stay joined at their ridge
            if sum(a * b for a, b in zip(normal_of(quad), outward)) < 0:
                quad.reverse()                                   # wind it so the face points outward (back faces are culled)
            roof_quads.append(Sagging(rot(quad), soft.sag))
    elif n in (5, 20, 23) or (n == 9 and fit is None):
        g.cylinder(x, y, z, w, d, h, rgb, lean=soft.lean(h), closed=not (n in (5, 23) and full_art))
        crown_stone, crown_plain = fronts.crown(soft, h) if n == 5 and full_art else ((), ())
        if n in (5, 23) and full_art:
            r = soft.half(h)
            deck = crown_plain[0][0] if n == 5 else [(r * math.sin(math.tau * k / 16), -r * math.cos(math.tau * k / 16), h) for k in range(16)]
            deck_faces.append(([(x + a, y + b, z + c) for a, b, c in deck], rooftops.deck_uv(n, deck), (0, 0, 1)))
        for pts, outward in crown_plain[1:]:
            g.face([(x + a, y + b, z + c) for a, b, c in pts], hexrgb('#aaa9a2'), outward=outward)
    else:
        side_target = wood_sides if n in (1, 18, 24) else plaster_sides if n in (2, 4, 6, 8, 12, 13, 15, 19, 22) else None
        g.box(x, y, z, w, d, h, rgb, omit=('left', 'right') if full_art and side_target is not None else ())
        if full_art and side_target is not None:
            plain['wood_sides' if side_target is wood_sides else 'plaster_sides'].box(x, y, z, w, d, h, rgb, only=('left', 'right'))
            x0, x1, y0, y1 = x-w/2-.01, x+w/2+.01, y-d/2, y+d/2
            side_target.extend([rot([(x0, y1, z), (x0, y0, z), (x0, y0, z+h), (x0, y1, z+h)]),
                                rot([(x1, y0, z), (x1, y1, z), (x1, y1, z+h), (x1, y0, z+h)])])
    if not fitted and n not in (2, 3, 5, 6, 8, 9, 12, 13, 14, 15, 19, 20, 21, 22, 23):
        lean = 2 * soft.lean(h)                          # the gable ends stand on the walls, the eaves keep their place
        g.gable(x, y, z + h, w - lean, d - lean, min(3.5, w * 0.45), ROOF, omit_slopes=full_art)
        if full_art:
            plain['roofs'].gable(x, y, z + h, w, d, min(3.5, w * 0.45), ROOF, ends=False, sag=soft.sag)
            # A thin textured skin follows each modelled roof slope.
            x0, x1 = x - w / 2 - .4, x + w / 2 + .4
            y0, y1, top = y - d / 2 - .4, y + d / 2 + .4, z + h
            ridge = top + min(3.5, w * .45)
            roof_quads.extend([Sagging(rot(slope), soft.sag) for slope in (
                [(x0, y0, top+.025), (x1, y0, top+.025), (x1, y, ridge+.025), (x0, y, ridge+.025)],
                [(x1, y1, top+.025), (x0, y1, top+.025), (x0, y, ridge+.025), (x1, y, ridge+.025)])])
    if n in (16, 18):
        g.warp = lambda p: at([(p[0] - x, p[1] - y, p[2] - z)])[0]                    # their corner posts lean with the wall
    buildings.dress(g, n, x, y, z, w, d, h, rgb, hexrgb, fitted=(L.CHIMNEY_DZ.get(n, 2.0) if fitted else None), chimney=L.CHIMNEY_DZ.get(n, 2.0),
                    soft=soft)
    g.warp = None
    fy = y - d / 2
    cx, cy, cz = L.plaque_centre(n)
    s = L.PLAQUE_R * 1.18
    # A dark rim and smaller warm inset give the reveal a readable recess
    # around the surprise when its hinged plaque swings away.
    g.warp = lambda p: (p[0], p[1] + soft.lean(p[2] - z), p[2])                       # on the leaning wall, not buried in it
    g.disc(cx, fy - .020, cz, s, hexrgb('#513522'), n=24, emit=True)
    g.disc(cx, fy - .025, cz, s * .82, hexrgb('#d89948'), n=24, emit=True)
    g.warp = None
    if n == 20:                                      # the round tower falls back behind the flat rim: a collar closes the gap to its wall
        rim_y, ring = fy - .020 + soft.lean(cz - z), [(s * math.cos(math.tau * i / 24), s * math.sin(math.tau * i / 24)) for i in range(25)]
        def wall_y(dx, dz):
            half, deep = soft.half(cz + dz - z), soft.depth(cz + dz - z)
            return y - deep * math.sqrt(1 - (dx / half) ** 2) + .05                # .05: the tower has sixteen flat faces inside its circle
        for (ax, az), (bx, bz) in zip(ring, ring[1:]):
            g.face([(cx + ax, rim_y, cz + az), (cx + bx, rim_y, cz + bz), (cx + bx, wall_y(bx, bz), cz + bz), (cx + ax, wall_y(ax, az), cz + az)],
                   hexrgb('#513522'), emit=True, snowy=False, outward=(ax + bx, 0, az + bz))
    # Window rows share one list for unlit and illuminated geometry. Exclude
    # the entire plaque aperture in both dimensions so the reveal stays clear.
    cols = max(2, int(w // 2.2))
    windows = []
    for level in range(max(1, int((h - 0.5) // 2.0))):
        bottom = z + .7 + level * 2.0
        if bottom + .9 > z + h - .2:
            continue
        for i in range(cols):
            wx = x - w / 2 + (i + .5) * w / cols
            if abs(wx - cx) < s + .40 and bottom < cz + s + .15 and bottom + .9 > cz - s - .15:
                continue
            if n in (5, 20, 23) or (n == 9 and fit is None):
                # The end points follow the curved wall. A flat plane at the
                # tower's frontmost depth otherwise floats visibly at the sides.
                def curved_y(edge_x):
                    u = max(-1.0, min(1.0, (edge_x - x) / (w / 2)))
                    return y - d / 2 * math.sqrt(max(0.0, 1.0 - u * u))
                left_depth, right_depth = curved_y(wx - .32), curved_y(wx + .32)
            else:
                left_depth = right_depth = fy
            windows.append((wx, bottom, left_depth, right_depth))
    def window_face(geometry, wx, bottom, left_depth, right_depth, offset, colour, emit=False):
        lo, hi = soft.lean(bottom - z) - offset, soft.lean(bottom + .9 - z) - offset
        geometry.face([(wx - .32, left_depth + lo, bottom), (wx + .32, right_depth + lo, bottom),
                       (wx + .32, right_depth + hi, bottom + .9), (wx - .32, left_depth + hi, bottom + .9)],
                      colour, emit=emit, snowy=False, outward=(0, -1, 0))
    if facade_pair and not full_art:
        windows = []  # the probe's painted layer supplies its windows
    # With the painted facades (a Level Settings checkbox) the dark panes and the lit windows are separate actors that
    # show when the paintings do not, so the two sets of windows never fight over the same wall.
    for wx, bottom, left_depth, right_depth in windows:
        window_face(plain['facades'] if full_art else g, wx, bottom, left_depth, right_depth, .03, DARK)
    platform(f'Building{n:02}', g)
    if full_art and n not in (5, 20, 23) and str(n) in WINDOWS:
        # Building detail (one Level Settings checkbox): shallow frames, reveals and sills around the painted windows
        shapes = fronts.window_shapes(n, w, h, WINDOWS[str(n)])
        if n == 3:      # the plaque hangs over the middle house's front: no frames round windows it covers
            shapes = [(r, lc) for r, lc in shapes if not (r[0] < L.PLAQUE_R * 1.18 and r[1] > -L.PLAQUE_R * 1.18
                                                          and r[2] < ph + L.PLAQUE_R * 1.18 and r[3] > ph - L.PLAQUE_R * 1.18)]
        rects, heads = [r for r, _ in shapes], [head for _, head in shapes]
        frame = (hexrgb('#3a2a1c') if n in (1, 7, 16, 18, 24) else
                 tuple(c + (e - c) * .6 for c, e in zip(rgb, hexrgb('#e8e2d2'))))
        frame = hexrgb(FRAMES[n]) if n in FRAMES else frame
        dg = Geo()
        for pts, outward in fronts.relief(rects, -d / 2, heads, fronts.ROUND.get(n, (0, 1.0))[1]):
            dg.face(at(pts), frame, outward=outward)
        # Phase 3 landmarks, in the same actor so the one checkbox switches them with the relief
        extra = {'skirt': SNOW, 'eave': hexrgb('#7a2a2a'),      # day 14's ledges: snow on red wood, as in the art
                  'cream': hexrgb('#e8d9b8'), 'hood': hexrgb('#3d4a68'), 'slate': hexrgb('#3d4a68'),
                 'timber': hexrgb('#3a2a1c')}
        extras = (fronts.pagoda_skirts(w, -d / 2) if n == 14 else fronts.tudor_extras(w, d, h, -d / 2) if n == 7 else [])
        for pts, key, outward in extras:
            dg.face(at(pts), extra[key], snowy=key in ('hood', 'slate'), outward=outward)
        if n not in (5, 20, 23):                          # the base course (cylinders have none)
            for pts, outward in fronts.plinth(soft):
                dg.face([(x + a, y + b, z + c) for a, b, c in pts], hexrgb(PLINTHS[n]) if n in PLINTHS else tuple(c * .8 for c in frame) if n not in (1, 7, 16, 18, 24) else hexrgb('#5a4a3c'), outward=outward)
        if n == 10:
            awning_tex, awning_plain = fronts.awning(w, h, -d / 2)
            for pts, key, outward in awning_plain:
                dg.face(at(pts), extra[key], snowy=False, outward=outward)
        walls = [sides.side(n, soft, fit.wall_h, WINDOWS[str(n)], s_, full=s_ in sides.shown(n)) for s_ in (-1, 1)]
        here = lambda pts: [(x + a, y + b, z + c) for a, b, c in pts]
        for pts, key, outward in (f for wall in walls for f in wall.plain):
            dg.face(here(pts), SNOW if key == 'snow' else frame, outward=outward)
        if dg.f:
            platform(f'Detail{n:02}', dg, vis=L.VIS_DETAIL0 + n - 1)
    art_mats = {}
    if facade_pair:
        # Paired layers occupy the same surface; the lit one takes the same
        # visibility mailbox as the building's ordinary illuminated windows.
        for layer, filename, offset, vis in (
            ('Unlit', facade_pair[0], .010, L.VIS_LOOK0 + L.LOOKS.index('facades') if full_art else 1),
            ('Lit', facade_pair[1], .015, L.VIS_FACADE_LIT0 + n - 1 if full_art else L.VIS_WINDOWS0 + n - 1),
        ):
            image = bpy.data.images.load(str(HERE / 'textures/src' / filename), check_existing=True)
            image.scale(256, 256)
            if layer == 'Lit' and (full_art or os.environ.get('ADVENT_COMPOSITE_WINDOWS') == '1'):
                # Only the window glass comes from the lit painting (lit_glass.py).
                base = bpy.data.images.load(str(HERE / 'textures/src' / facade_pair[0]), check_existing=True)
                base.scale(256, 256)
                u = np.empty(256 * 256 * 4, dtype=np.float32)
                v = np.empty_like(u)
                base.pixels.foreach_get(u)
                image.pixels.foreach_get(v)
                u, v = u.reshape((-1, 4)), v.reshape((-1, 4))
                lit_glass.light(u, v)
                image = bpy.data.images.new(f'facade{n:02}_composite', width=256, height=256)
                image.pixels.foreach_set(u.ravel())
            image.filepath_raw = str(OUT / f'facade{n:02}_{layer.lower()}.tga')
            image.file_format = 'TARGA'
            image.save()
            facade_mat = bpy.data.materials.new(f'facade{n:02}_{layer.lower()}')
            art_mats[layer] = facade_mat
            facade_mat.use_nodes = True
            facade_mat['wf_prelit'] = True
            texture = facade_mat.node_tree.nodes.new('ShaderNodeTexImage')
            texture.image = image
            facade_mat.node_tree.links.new(texture.outputs['Color'], facade_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
            facade_mesh = bpy.data.meshes.new(f'facade{n:02}_{layer.lower()}')
            if fit is not None:
                verts, polys, uvs_all = [], [], []
                for pts, uvs, normal in fit.facade:
                    base = len(verts)
                    verts += rot(shift([soft.push(p, normal, offset) for p in pts]))
                    polys.append(tuple(range(base, base + len(pts))))
                    uvs_all.append(uvs)
                facade_mesh.from_pydata(verts, [], polys)
                facade_mesh.update()
                uv = facade_mesh.uv_layers.new(name='UVMap')
                for poly, uvs in zip(facade_mesh.polygons, uvs_all):
                    for li, (u_, v_) in zip(poly.loop_indices, uvs):
                        uv.data[li].uv = (u_, v_)
            elif n in (5, 20, 23) or (n == 9 and fit is None):
                # Front half of the cylinder, with UVs distributed by angle.
                # The plaque remains in front of the shell's nearest point.
                segments = 8
                vertices = []
                for i in range(segments + 1):
                    angle = -math.pi / 2 + math.pi * i / segments
                    vertices.extend((x + (soft.half(z_) + offset) * math.sin(angle), y - (soft.depth(z_) + offset) * math.cos(angle), z + z_)
                                    for z_ in (0, h))
                faces = [(2*i, 2*i + 2, 2*i + 3, 2*i + 1) for i in range(segments)]
                facade_mesh.from_pydata(vertices, [], faces)
                facade_mesh.update()
                uv = facade_mesh.uv_layers.new(name='UVMap')
                for loop in facade_mesh.loops:
                    vi = loop.vertex_index
                    uv.data[loop.index].uv = ((vi // 2) / segments, 1 if vi % 2 == 0 else 0)
            else:
                facade_mesh.from_pydata(rot([(x-w/2, fy-offset, z), (x+w/2, fy-offset, z),
                                             (x+w/2, fy-offset, z+h), (x-w/2, fy-offset, z+h)]), [], [(0, 1, 2, 3)])
                facade_mesh.update()
                uv = facade_mesh.uv_layers.new(name='UVMap')
                for li, coords in zip(facade_mesh.polygons[0].loop_indices, ((0, 1), (1, 1), (1, 0), (0, 0))):
                    uv.data[li].uv = coords
            facade_mesh.materials.append(facade_mat)
            facade = actor(f'Facade{n:02}{layer}', 'platform', facade_mesh, fields={'Visibility Mailbox': vis})
            facade.pop('wf_baked_vertex_color', None)
    if n == 10 and full_art and facade_pair:
        # the awning of day 10: a sloped, scalloped mesh mapped with the front's own striped band (Building detail)
        art_mesh('Awning10', [(at(pts), uvs, outward) for pts, uvs, outward in awning_tex], art_mats['Unlit'], L.VIS_DETAIL)
    if n in sides.PLANKS and full_art and facade_pair:
        art_mesh(f'Planks{n:02}', [([(x + a, y + b, z + c) for a, b, c in pts], uvs, outward) for s_ in (-1, 1) for pts, uvs, outward in sides.planks(n, soft, fit.wall_h, s_)],
                 art_mats['Unlit'], L.VIS_LOOK0 + L.LOOKS.index('wood_sides'))
    if copper_faces and n == 17:
        metal = copper.painting([c for *_, c in copper_faces], [pts for pts, key, _ in fit.solid if key == 'glass'])
        image = bpy.data.images.new('copper', width=fronts.COPPER_PX, height=fronts.COPPER_PX)
        image.pixels.foreach_set(np.dstack([metal, np.ones(metal.shape[:2])])[::-1].astype(np.float32).ravel())
        art_mesh('CopperRoof', [f[:3] for f in copper_faces], prelit(image, 'copper'), 1)
    if n == 5 and full_art and facade_pair:
        art_mesh('TowerCrown', [([(x + a, y + b, z + c) for a, b, c in pts], uvs, outward) for pts, uvs, outward in crown_stone], art_mats['Unlit'], 1)
    if n in (5, 20, 23) and full_art:
        walls, here = [sides.shell(soft, h)], lambda pts: [(x + a, y + b, z + c) for a, b, c in pts]
    if fit is not None or (n in (5, 20, 23) and full_art):
        painted_dormers, lit_dormers = fronts.dormers(w, d, h) if n == 7 else ([], [])
        dress = lambda faces: [([tuple(a - b for a, b in zip(p, (x, y, z))) for p in at(pts)], uvs, outward) for pts, uvs, outward in faces]
        # the side walls: the front's bays, panels and courses carried round the corner (Building detail), and their lit windows
        for name, layer, faces, vis in (('Side', 'Unlit', [f for wall in walls for f in wall.textured] + (dress(painted_dormers) if fit is not None else []), L.VIS_SIDE0),
                                        ('SideLit', 'Lit', [f for wall in walls for f in wall.lit] + (dress(lit_dormers) if fit is not None else []), L.VIS_SIDE_LIT0)):
            art_mesh(f'{name}{n:02}', [(here(pts), uvs, outward) for pts, uvs, outward in faces], art_mats[layer], vis + n - 1)
    lit = Geo()
    for wx, bottom, left_depth, right_depth in windows:
        window_face(lit, wx, bottom, left_depth, right_depth, .05, LIT, emit=True)
    if lit.f:
        platform(f'Windows{n:02}', lit, vis=(L.VIS_PLAIN_WIN0 if full_art else L.VIS_WINDOWS0) + n - 1)

    YAW[0] = None                                    # the plaque, the surprise and the props are not turned with the building
    # the plaque: origin on its hinge, the disc extending +X, the number in front (-Y)
    p = Geo()
    p.disc(L.PLAQUE_R, 0.0, 0.0, L.PLAQUE_R * 1.12, hexrgb('#c9a24a'), emit=True)
    p.disc(L.PLAQUE_R, -0.01, 0.0, L.PLAQUE_R, hexrgb('#f5efe0'), emit=True)
    text = str(n)
    cell = 0.105 if len(text) == 2 else 0.13
    width = (len(text) * 6 - 1) * cell
    for k, ch in enumerate(text):
        for row, bits in enumerate(FONT[ch]):
            for col, bit in enumerate(bits):
                if bit != '1':
                    continue
                qx = L.PLAQUE_R - width / 2 + (k * 6 + col) * cell
                qz = 3.5 * cell - row * cell
                p.face([(qx, -0.02, qz - cell), (qx + cell * 0.92, -0.02, qz - cell), (qx + cell * 0.92, -0.02, qz - cell * 0.08), (qx, -0.02, qz - cell * 0.08)],
                       hexrgb('#1c1712'), emit=True, snowy=False, outward=(0, -1, 0))
    platform(f'Plaque{n:02}', p, pos=L.plaque_hinge(n), mat='thin', bounds=(-.1, -2.0, -1.2, 2.0, 2.0, 1.2))

    # The dated surprise is a separate rotating actor inside the niche.
    q = Geo()
    surprises.make(q, n, hexrgb)
    platform(f'Surprise{n:02}', q, pos=L.surprise_pos(n), vis=L.VIS_SURPRISE0 + n - 1, bounds=(-.6, -.6, -.6, .6, .6, .6))

    if n == 12:
        # The station clock is real geometry; its hands follow local wall time.
        # The separate clock sits above the plaque so neither can obscure the other.
        # Its place is the small painted ring in the gable, and it fits inside the ring.
        ring_v, clock_r = fronts.CLOCK_12
        ring_z, k_ = fronts.z_of_v(12, w, h, ring_v), clock_r / .62
        clock_pos = (x, fy + soft.lean(ring_z) - .08, z + ring_z)
        face = Geo()
        face.disc(0, .03, 0, .62 * k_, hexrgb('#d2a949'), emit=True)
        face.disc(0, .01, 0, .53 * k_, hexrgb('#f4ecd9'), emit=True)
        for k in range(12):
            angle = math.tau * k / 12
            face.box(.43 * k_ * math.sin(angle), -.01, (.43 * math.cos(angle) - .035) * k_,
                     .06 * k_, .025, .07 * k_, hexrgb('#252b3b'), emit=True, snowy=False)
        platform('StationClockFace', face, pos=clock_pos, mat='thin', bounds=(-.7, -.15, -.7, .7, .15, .7))
        for hand_name, length, width, depth in (('StationHour', .29, .07, -.04), ('StationMinute', .43, .045, -.07)):
            hand = Geo()
            hand.box(0, depth, -.02 * k_, width * k_, .03, length * k_, hexrgb('#20273a'), emit=True, snowy=False)
            platform(hand_name, hand, pos=clock_pos, bounds=(-.5, -.15, -.5, .5, .15, .5))
    if n == 16:
        wheel = Geo()
        wheel.disc(0, .02, 0, .85, ROOF, n=12)
        for angle in range(0, 360, 45):
            a = math.radians(angle)
            wheel.box(.52*math.sin(a), -.02, .52*math.cos(a)-.08, .16, .08, .16,
                      hexrgb('#d5ab4a'), snowy=False)
        wheel.disc(0, -.07, 0, .14, hexrgb('#d5ab4a'), n=12)
        platform('WatermillWheel', wheel, pos=(x+w*.35, fy+soft.lean(2.1)-.1, z+2.1),
                 mat='thin', bounds=(-1, -.2, -1, 1, .2, 1))
    if n == 20:
        sails = Geo()
        sails.box(0, 0, -1.35, .24, .12, 2.7, ROOF, snowy=False)
        sails.box(0, 0, -.12, 2.8, .12, .24, ROOF, snowy=False)
        sails.disc(0, -.08, 0, .23, hexrgb('#d5ab4a'), n=12)
        platform('WindmillSails', sails, pos=(x, fy-.15, z+h+buildings.WINDMILL_HUB_DZ),
                 mat='thin', bounds=(-1.6, -.3, -1.6, 1.6, .3, 1.6))
    if n in L.SMOKE_DOORS:
        assert math.dist(smoke.chimney(n), (x+w*.28, y+d*.14, z+h+L.smoke_dz(n))) < .01, n
        if smoke_mesh is None:                                # one mesh for every puff: the director moves, grows and fades them (smoke.py)
            puff = Geo()
            for polygon in smoke.mesh():
                puff.face(polygon, hexrgb(smoke.COLOUR), snowy=False, emit=True, outward=(0, -1, 0))
            MATS['smoke'] = material('smoke', double=True)
            MATS['smoke']['wf_opacity'] = smoke.ALPHA
            smoke_mesh = mesh('smoke_puff', puff, 'smoke')
        for k in range(smoke.PUFFS):
            actor(f'Smoke{n:02}{"abcde"[k]}', 'platform', smoke_mesh, pos=smoke.chimney(n), fields={'Visibility Mailbox': 1}, bounds=(-.5, -.5, -.5, .5, .5, .5))
    if n == 12:
        train = Geo()
        train.box(0, 0, .18, .95, .36, .32, hexrgb('#9a2d28'), snowy=False)
        train.box(.22, 0, .50, .35, .34, .28, hexrgb('#583025'), snowy=False)
        train.box(-.30, 0, .50, .10, .12, .23, hexrgb('#25292f'), snowy=False)
        for dx in (-.32, .32):
            train.disc(dx, -.20, .16, .13, hexrgb('#22252c'), n=10)
        platform('StationTrain', train, pos=(x-4, fy-.4, z), mat='thin', vis=L.VIS_TRAIN,
                 bounds=(-1, -.4, -.1, 9, .4, 1.2))

# The textured twins of the plain surfaces above, one actor per Level Settings checkbox (layout.LOOKS).
if full_art:
    shared_mats = {}                  # one material, and so one texture in the level, per source image

    def textured_quads(key, name, filename, quads, world_tile=None, size=256, dye=None):
        """world_tile: the metres one repeat of the texture covers (the engine repeats UVs above 1), instead of stretching it over each face.
        dye: give the texture this mean colour, keeping its light and dark."""
        if (filename, dye) not in shared_mats:
            image = bpy.data.images.load(str(HERE / 'textures/src' / filename), check_existing=dye is None)
            image.scale(size, size)
            if dye is not None:
                a = np.empty(size * size * 4, dtype=np.float32)
                image.pixels.foreach_get(a)
                a = a.reshape((-1, 4))
                light = a[:, :3].mean(axis=1) / a[:, :3].mean()
                a[:, :3] = np.clip(light[:, None] * np.array(dye), 0, 1)
                image.pixels.foreach_set(a.ravel())
            shared_mats[filename, dye] = prelit(image, name)
        mat = shared_mats[filename, dye]
        data = bpy.data.meshes.new(name)
        faces = []                                          # (points, uvs): quads, triangles and the strips of a sagging roof
        for quad in quads:
            if world_tile:      # planar, along the eaves and down the slope: the slates keep one size and straight rows on every roof
                tile = fronts.slate_uv(quad, world_tile)
            else:
                tile = ((0, 1), (1, 1), (1, 0), (0, 0)) if len(quad) == 4 else ((0, 1), (1, 1), (.5, 0))
            faces += fronts.sag_strips(quad, getattr(quad, 'sag', 0.0), tile)
        verts, polys = [], []
        for pts, _ in faces:
            polys.append(tuple(range(len(verts), len(verts) + len(pts))))
            verts += pts
        data.from_pydata(verts, [], polys)
        data.materials.append(mat)
        data.update()
        uv = data.uv_layers.new(name='UVMap')
        for face, (_, tile) in zip(data.polygons, faces):
            for li, coords in zip(face.loop_indices, tile):
                uv.data[li].uv = coords
        obj = actor(name, 'platform', data, fields={} if key is None else {'Visibility Mailbox': L.VIS_LOOK0 + L.LOOKS.index(key)})
        obj.pop('wf_baked_vertex_color', None)

    (w9, d9), so5, so23 = L.BODY[9][:2], *(fronts.soft(k, *L.BODY[k][:3]) for k in (5, 23))
    for name, faces, a in (('RoofDecks', deck_faces, rooftops.decks((w9 / 2, d9 / 2, .20 * w9), so5.half(L.BODY[5][2]), so23.half(L.BODY[23][2]))),
                           ('RoofTiles', tile_faces, rooftops.tiles(fronts.pagoda_roofs(*L.BODY[14][:2]),
                                                                    lambda v: shade((1, 1, 1), tuple(c / math.hypot(*v) for c in v), False)[2]))):
        image = bpy.data.images.new(name.lower(), width=rooftops.PX, height=rooftops.PX)
        image.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2])])[::-1].astype(np.float32).ravel())
        art_mesh(name, faces, prelit(image, name.lower()), 1)
    textured_quads('roofs', 'SnowyRoofs', 'roof-concept.png', roof_quads, world_tile=ROOF_TILE_M, size=128)
    (dyed, rect), = sides.TINTS.items()                  # only day 18's walls are left in wood_sides (sides.PLANKS)
    beams = np.empty(256 * 256 * 4, dtype=np.float32)
    front = bpy.data.images.load(str(HERE / 'textures/src' / FACADE_PAIRS[dyed][0]), check_existing=False)
    front.scale(256, 256)
    front.pixels.foreach_get(beams)
    beams = beams.reshape((256, 256, 4))[::-1]
    u0, v0, u1, v1 = (round(c * 256) for c in rect)
    textured_quads('wood_sides', 'WoodSides', 'wood-concept.png', wood_sides, size=128, dye=tuple(float(c) for c in beams[v0:v1, u0:u1, :3].mean(axis=(0, 1))))
    textured_quads('plaster_sides', 'PlasterSides', 'plaster-concept.png', plaster_sides)
    # A part that always takes a texture (no checkbox): the day 20 windmill's shingled cap (Geo.face tex=)
    if Geo.tex_quads.get('shingle'):
        textured_quads(None, 'MillCap', 'wood-concept.png', Geo.tex_quads['shingle'], world_tile=SHINGLE_TILE_M)
    snow_quads, stone_quads = [], []
    for r, (row_y, row_z) in enumerate(L.ROWS):
        y0 = row_y - 4.5
        y1 = 80.0 if r == 0 else L.ROWS[r - 1][0] - 4.0
        bottom = -2 if r == 2 else L.ROWS[r + 1][1]
        for i in range(15):
            x0, x1 = -60 + i * 8, -52 + i * 8
            snow_quads.append([(x0, y0, row_z+.025), (x1, y0, row_z+.025), (x1, y1, row_z+.025), (x0, y1, row_z+.025)])
            stone_quads.append([(x0, y0-.025, bottom), (x1, y0-.025, bottom), (x1, y0-.025, row_z), (x0, y0-.025, row_z)])
    bank_quads = []
    for i in range(20):                                              # the near bank, in the same 8 m tiles
        for y0_, y1_ in ((-14.0, -25.0), (-25.0, -36.0)):
            bank_quads.append([(-80 + i * 8, y1_, -1.975), (-72 + i * 8, y1_, -1.975),
                               (-72 + i * 8, y0_, -1.975), (-80 + i * 8, y0_, -1.975)])
    ice_quads = [[(-75+i*15, -13.5, -1.975), (-60+i*15, -13.5, -1.975),
                  (-60+i*15, -4.5, -1.975), (-75+i*15, -4.5, -1.975)] for i in range(10)]
    textured_quads('terrace_snow', 'TerraceSnow', 'snow-concept.png', snow_quads)
    textured_quads('terrace_stone', 'TerraceStone', 'stone-concept.png', stone_quads)
    textured_quads('bank_snow', 'BankSnow', 'snow-concept.png', bank_quads)
    textured_quads('river_ice', 'RiverIce', 'ice-concept.png', ice_quads)
    for key in ('roofs', 'wood_sides', 'plaster_sides', 'facades'):
        if plain[key].f:
            platform(f'Plain_{key}', plain[key], vis=L.VIS_LOOK_PLAIN0 + L.LOOKS.index(key))

# focus chevron, padlock, closed card, finale tree
chev = Geo()
chev.face([(-0.45, 0, 0.5), (0.45, 0, 0.5), (0, 0, -0.1)], hexrgb('#fff3c4'), emit=True, snowy=False, outward=(0, -1, 0))
chev.face([(-0.45, 0.15, 0.5), (0.45, 0.15, 0.5), (0, 0.15, -0.1)], hexrgb('#fff3c4'), emit=True, snowy=False, outward=(0, 1, 0))
platform('Focus', chev, pos=L.plaque_centre(1), mat='thin', vis=L.VIS_FOCUS, bounds=(-.6, -.6, -.6, .6, .6, .6))
lock = Geo()
lock.box(0, 0, -0.25, 0.5, 0.15, 0.4, hexrgb('#f1d48a'), emit=True)
lock.box(0, 0, 0.15, 0.36, 0.1, 0.22, hexrgb('#151922'), emit=True)
platform('Lock', lock, pos=L.plaque_centre(1), vis=L.VIS_LOCK, bounds=(-.6, -.6, -.6, .6, .6, .6))
card = Geo()
ex, ey, ez = L.WIDE_EYE
lx, ly, lz = L.WIDE_LOOK
dirv = (lx - ex, ly - ey, lz - ez)
dl = math.sqrt(sum(v * v for v in dirv))
cxp, cyp, czp = (ex + dirv[0] / dl * 12, ey + dirv[1] / dl * 12, ez + dirv[2] / dl * 12)
card.face([(cxp - 3.2, cyp, czp - 1.8), (cxp + 3.2, cyp, czp - 1.8), (cxp + 3.2, cyp, czp + 1.8), (cxp - 3.2, cyp, czp + 1.8)],
          hexrgb('#141a2c'), emit=True, snowy=False, outward=(0, -1, 0))
card.face([(cxp - 0.7, cyp - 0.02, czp - 0.5), (cxp + 0.7, cyp - 0.02, czp - 0.5), (cxp + 0.7, cyp - 0.02, czp + 0.9), (cxp - 0.7, cyp - 0.02, czp + 0.9)],
          hexrgb('#f5efe0'), emit=True, snowy=False, outward=(0, -1, 0))
card.face([(cxp - 0.7, cyp - 0.03, czp + 0.6), (cxp + 0.7, cyp - 0.03, czp + 0.6), (cxp + 0.7, cyp - 0.03, czp + 0.9), (cxp - 0.7, cyp - 0.03, czp + 0.9)],
          hexrgb('#b3302a'), emit=True, snowy=False, outward=(0, -1, 0))
platform('Card', card, mat='thin', vis=L.VIS_CARD)
tree = Geo()
tree.box(0, -6, -2.0, 0.8, 0.8, 1.2, ROOF)
for k, (r_, h_, z_) in enumerate(((3.8, 4.5, -1.0), (2.9, 4.0, 2.2), (1.9, 3.4, 5.2))):
    tree.cone(0, -6, z_, r_, h_, hexrgb('#1f5a3a'), n=10, snowy=False)
    for j in range(10):
        a = math.tau * (j + .5 * (k % 2)) / 10
        bulb = hexrgb(('#ffe27a', '#e04b3e', '#ffd487')[j % 3])
        tree.box(.70*r_*math.cos(a), -6 + .70*r_*math.sin(a), z_ + h_*.28,
                 .20, .20, .20, bulb, emit=True, snowy=False)
star = []
for j in range(10):
    a = math.pi / 2 + math.pi * j / 5
    radius = .65 if j % 2 == 0 else .28
    star.append((radius * math.cos(a), -6.05, 9.1 + radius * math.sin(a)))
tree.face(star, hexrgb('#ffe27a'), emit=True, snowy=False, outward=(0, -1, 0))
platform('Tree', tree, vis=L.VIS_TREE)

# The forest on the back shelf and the candles on the trees (plan 2026-12-04-advent-candles-and-time-of-day.md): one static mesh
# for the forest behind the Forest checkbox, one for every candle stick behind Candles, the finale tree's sticks on their own
# (they show with the tree), and the flames in FLAME_CLASS_COUNT classes of two poses, one visibility cell each (layout.FLAME0).
forest_geo = Geo()
for tree_ in candles.forest():
    bx_, by_, bz_ = tree_['base']
    green_ = hexrgb(('#2d5a42', '#356349', '#2a5240')[tree_['index'] % 3])
    for dz_, r_, h_ in tree_['tiers']:
        forest_geo.cone(bx_, by_, bz_ + dz_, r_, h_, green_, n=6, omit=candles.FOREST_HIDDEN, snowy=False)
platform('Forest', forest_geo, vis=L.VIS_FOREST)
STICK, FLAME = hexrgb('#efe6cf'), hexrgb('#ffd36b')
FOREST_FLAME = hexrgb('#c98a34')     # Will, 2026-12-04: the forest's flames were "a bit too bright" (there are 560 of them): a deeper amber than a real candle's
sticks, fin_sticks = Geo(), Geo()
flames = {(c_, p_): Geo() for c_ in range(L.FLAME_CLASS_COUNT) for p_ in (1, 2)}
forest_sticks = Geo()
for candle_ in candles.candles():
    if candle_['tree'] != 'many':       # the forest's flame-only candles have no stick: it would be a pixel from the wide shot
        for pts_, out_ in candles.stick_faces(candle_['foot']):
            {'finale': fin_sticks, 'forest': forest_sticks}.get(candle_['tree'], sticks).face(list(pts_), STICK, snowy=False, outward=out_)
    for p_ in (1, 2):
        for pts_, out_ in (candles.glow_faces if candle_['tree'] == 'many' else candles.flame_faces)(candle_['foot'], p_):
            flames[(candle_['cls'], p_)].face(list(pts_), FOREST_FLAME if candle_['tree'] == 'many' else FLAME, emit=True, snowy=False, outward=out_)
platform('Candles', sticks, vis=L.VIS_CANDLES)
platform('FinaleCandles', fin_sticks, vis=L.VIS_FIN_CANDLES)
platform('ForestCandles', forest_sticks, vis=L.VIS_FOREST_CANDLES)
for (c_, p_), geo_ in flames.items():
    platform(f'Flames{c_}_{p_}', geo_, vis=candles.flame_cell(c_, p_))

# Cloudgate Gompa's snow effect: eight moving sheets of crossed, emissive
# triangular flakes, distributed across this level's wider village.
rng = random.Random(41)
for group in range(L.SNOW_GROUPS):
    flakes = Geo()
    for _ in range(70):
        x, y, z = rng.uniform(-53, 53), rng.uniform(-25, 32), rng.uniform(0, 4.5)
        w = rng.uniform(.07, .12)
        flakes.face([(x-w, y, z), (x+w, y, z), (x, y, z+w*1.6)], SNOW,
                    emit=True, snowy=False, outward=(0, -1, 0))
        flakes.face([(x, y-w, z), (x, y+w, z), (x, y, z+w*1.6)], SNOW,
                    emit=True, snowy=False, outward=(1, 0, 0))
    platform(f'SnowFlight{group:02}', flakes, mat='thin', vis=L.SNOW_CELL0 + group,
             bounds=(-65, -30, -5, 65, 40, 45))

# Texture-budget probe (not part of a normal build): ADVENT_PROBE_TEX=N adds a backdrop behind the set carrying the
# N x N test card probe_N.tga (probe_texture.py; the probe build also writes textile.flags with N-sized pages).
import os  # noqa: E402
PROBE = int(os.environ.get('ADVENT_PROBE_TEX', '0'))
if PROBE:
    img = bpy.data.images.load(str(OUT / f'probe_{PROBE}.tga'), check_existing=True)
    img.filepath = f'//probe_{PROBE}.tga'
    pm = bpy.data.materials.new('probe')
    pm.use_nodes = True
    tex = pm.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = img
    pm.node_tree.links.new(tex.outputs['Color'], next(n for n in pm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
    pm['wf_double_sided'] = True
    pdata = bpy.data.meshes.new('probe')
    S_, Y_ = 30.0, 34.0
    pdata.from_pydata([(-S_, Y_, 4.0), (S_, Y_, 4.0), (S_, Y_, 4.0 + 2 * S_ * 0.56), (-S_, Y_, 4.0 + 2 * S_ * 0.56)], [], [(0, 1, 2, 3)])
    pdata.materials.append(pm)
    pdata.update()
    uvl = pdata.uv_layers.new(name='UVMap')
    for li, (u_, v_) in zip(pdata.polygons[0].loop_indices, ((0, 1), (1, 1), (1, 0), (0, 0))):
        uvl.data[li].uv = (u_, v_)
    probe = actor('Probe', 'platform', pdata, fields={'Visibility Mailbox': 1})
    probe.pop('wf_baked_vertex_color', None)

# Fixed blue-hour sky; the source is shared by app and Dream, while generated
# TGA and mesh live in each output directory for the normal texture cooker.
sky_source = bpy.data.images.load(str(HERE / 'textures/src/winter-sky.png'), check_existing=True)
sky_source.scale(512, 128)
sky_pixels = np.empty(512 * 128 * 4, dtype=np.float32)
sky_source.pixels.foreach_get(sky_pixels)
sky_pixels = sky_dome._flat_nadir(sky_dome._seamless(sky_pixels.reshape((128, 512, 4))))
sky_image = sky_dome._save(OUT, 'winter_sky', sky_pixels, (512, 128))
sky_mat = bpy.data.materials.new('winter_sky')
sky_mat.use_nodes = True
sky_mat['wf_prelit'] = True
sky_tex = sky_mat.node_tree.nodes.new('ShaderNodeTexImage')
sky_tex.image = sky_image
sky_mat.node_tree.links.new(sky_tex.outputs['Color'], sky_mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
# Three layers share this mesh (blue hour, day, night): at the builder's 24 bands they were 8 832 of the level's 40 158 triangles. The bands the
# camera sees (its view ends 25 degrees above the horizon, in the tour pass) are kept as they were; ten of the 24 are left out.
SKY_LATITUDES = (-90, -52.5, -37.5, -30, -22.5, -15, -7.5, 0, 7.5, 15, 22.5, 30, 37.5, 52.5, 90)
sky_mesh = sky_dome._dome('winter_sky', 150, 8, 110, .78, rings=SKY_LATITUDES)
sky_mesh.materials.append(sky_mat)
sky_actor = actor('WinterSky', 'platform', sky_mesh)
sky_actor.pop('wf_baked_vertex_color', None)

# Time of day (plan 2026-12-04-advent-candles-and-time-of-day.md; measured on cast1 as the Phase 0 spike): a day and a night sky layer over the
# blue-hour sky, blended by the engine's per-actor opacity (the cuckoo village's technique), and two small shells round the camera that
# darken or lighten everything the camera sees (the engine has no screen fade and the buildings' light is baked, so a veil is the only way).
tint = {'Day': (np.array((.78, 1.0, 1.45), np.float32), np.array((.16, .26, .30), np.float32), .997),
        'Night': (np.array((.14, .19, .36), np.float32), np.array((0, 0, 0), np.float32), .994)}
for kind, (mul, add_, scale) in tint.items():
    px = sky_pixels.copy()
    px[..., :3] = np.clip(px[..., :3] * mul + add_, 0, 1)
    image = sky_dome._save(OUT, f'tod_sky_{kind.lower()}', px, (512, 128))
    mat = bpy.data.materials.new(f'tod_sky_{kind.lower()}')
    mat.use_nodes = True
    mat['wf_prelit'] = True
    mat['wf_opacity'] = 0.999
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image
    mat.node_tree.links.new(tex.outputs['Color'], mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    layer = sky_mesh.copy()
    layer.materials.clear()
    layer.materials.append(mat)
    layer_actor = actor(f'TodSky{kind}', 'platform', layer, fields={'Visibility Mailbox': {'Day': L.VIS_TOD_SKY_DAY, 'Night': L.VIS_TOD_SKY_NIGHT}[kind]})
    layer_actor.pop('wf_baked_vertex_color', None)
    layer_actor.scale = (scale, scale, scale)

# The stars, moon and halo are separate actors so each can be switched live.
# All geometry is inside the sky dome; the night opacity is driven by av-sky.
MATS['celestial'] = material('celestial', double=True)
MATS['celestial']['wf_opacity'] = 0.999
MATS['moon_glow'] = material('moon_glow', double=True)
MATS['moon_glow']['wf_opacity'] = 0.999
for phase_index in range(moon_forth.MOON_PHASE_COUNT):
    geometry = Geo()
    for polygon in night_sky.moon(phase_index):
        geometry.face(polygon, hexrgb(night_sky.MOON_COLOUR), snowy=False, emit=True, outward=(0, -1, 0))
    if not geometry.f:                                        # new moon: nothing is lit, but the actor needs a mesh
        geometry.face([(0, 0, 0), (.001, 0, 0), (0, 0, .001)], hexrgb('#151b32'), snowy=False, emit=True, outward=(0, -1, 0))
    platform(f'NightMoon{phase_index:02}', geometry, pos=night_sky.MOON_POS, mat='celestial',
             vis=moon_forth.MOON_VISIBILITY_BASE + phase_index)

star_meshes = {}                                              # two shapes in three colours, shared by all the stars
for number, star_ in enumerate(night_sky.stars()):
    look = (star_['bright'], star_['colour'])
    if look not in star_meshes:
        shape = Geo()
        for polygon in night_sky.star_mesh(star_['bright']):
            shape.face(polygon, hexrgb(star_['colour']), snowy=False, emit=True, outward=(0, -1, 0))
        star_meshes[look] = mesh(f"star_{'bright' if look[0] else 'faint'}_{look[1][1:]}", shape, 'celestial')
    star_actor = actor(f'Star{number:03}', 'platform', star_meshes[look], pos=night_sky.star_point(star_['azimuth'], star_['z']),
                       fields={'Visibility Mailbox': L.VIS_STAR_TENS0 + number // L.SKY_STARS_PER_CELL}, bounds=(-.5, -.1, -.5, .5, .1, .5))
    star_actor.rotation_euler.z = -star_['azimuth']

glow = Geo()
for polygon in night_sky.glow():
    glow.face(polygon, hexrgb(night_sky.GLOW_COLOUR), snowy=False, emit=True, outward=(0, -1, 0))
platform('NightMoonGlow', glow, pos=night_sky.MOON_POS, mat='moon_glow', vis=L.VIS_SKY_MOON_GLOW)

MATS['veil'] = material('veil', double=True)
MATS['veil']['wf_opacity'] = 0.999
for kind, colour in (('Day', '#dfeaff'), ('Night', '#05081f')):
    veil = Geo()
    # The director follows the actual camera, which can move between updates.
    # Give the shell enough margin to keep its edges outside the view while it moves.
    r_ = 4.0                                              # six faces round the camera, all facing in
    for axis, sign in ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1)):
        u_, v_ = [i for i in range(3) if i != axis]
        quad = []
        for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            pt = [0.0, 0.0, 0.0]
            pt[axis], pt[u_], pt[v_] = sign * r_, du * r_, dv * r_
            quad.append(tuple(pt))
        inward = [0.0, 0.0, 0.0]
        inward[axis] = -sign
        veil.face(quad, hexrgb(colour), snowy=False, emit=True, outward=tuple(inward))
    platform(f'TodVeil{kind}', veil, pos=L.WIDE_EYE, mat='veil', vis={'Day': L.VIS_TOD_VEIL_DAY, 'Night': L.VIS_TOD_VEIL_NIGHT}[kind])

# Triangle-cost probe (not part of a normal build): ADVENT_TRI_PROBE=N adds N small plain triangles on a panel behind the
# set, in the wide shot's view, so a cast1 profile shows what triangles cost on their own (plan 2026-12-03-advent-building-detail.md,
# Phase 0). The panel is split into actors of at most 4 000 triangles.
TRI_PROBE = int(os.environ.get('ADVENT_TRI_PROBE', '0'))
if TRI_PROBE:
    per = 4000
    side = int(math.ceil(math.sqrt(TRI_PROBE / 2)))
    cell_w, cell_h = 260.0 / side, 110.0 / side
    probe_rng = random.Random(7)
    tri_i = 0
    for chunk in range(0, TRI_PROBE, per):
        pg = Geo()
        for t in range(chunk, min(TRI_PROBE, chunk + per)):
            cell, half = divmod(t, 2)
            cx, cz = cell % side, cell // side
            x0, z0 = -130 + cx * cell_w, -10 + cz * cell_h
            c = (0.55 + .1 * probe_rng.random(), 0.45 + .1 * probe_rng.random(), 0.7 + .1 * probe_rng.random())
            pts = ([(x0, 105.0, z0), (x0 + cell_w, 105.0, z0), (x0, 105.0, z0 + cell_h)] if half == 0 else
                   [(x0 + cell_w, 105.0, z0), (x0 + cell_w, 105.0, z0 + cell_h), (x0, 105.0, z0 + cell_h)])
            pg.face(pts, c, snowy=False, emit=True, outward=(0, -1, 0))
        platform(f'TriProbe{tri_i:02}', pg)
        tri_i += 1

# ---------------------------------------------------------------- level, camera, director
# A faint depth haze (plan 2026-12-03-advent-camera.md): the far shelf fades towards the horizon colour. Fixed at
# start; the director moves it live through the FOG_NEAR and FOG_FAR system mailboxes (the Depth haze checkbox). ADVENT_NO_HAZE=1 builds with that box unticked.
FOG_START, FOG_FULL = L.HAZE_ON    # the haze the Camera object starts with; the Depth haze checkbox (forth.HAZE_FIELD) moves it live
actor('Level', 'levelobj')
look_start = dict(zip(L.LOOKS, forth.LOOK_DEFAULTS))       # the texture checkboxes' own defaults; ADVENT_LOOKS overrides them
look_start['detail'] = 1                                    # and Building detail, key 'detail'
for item in filter(None, os.environ.get('ADVENT_LOOKS', '').split(',')):
    key, _, value = item.partition('=')
    assert value in ('0', '1') and (key == 'all' or key in look_start), f'ADVENT_LOOKS: {item!r}'
    look_start.update({k: int(value) for k in (look_start if key == 'all' else [key])})
actor('AdventSettings', 'adventsettings', fields={'Show framerate': 1 if MODE == 'app' else 0,   # Will, 2026-12-04: "default FPS on" in the app (the Level Settings checkbox unticks it); the Dream stays clean
                                                 **({'Camera motion': 'Still', 'Show framerate': 1} if os.environ.get('ADVENT_SKY_REVIEW') == '1' else {}),
                                                 forth.MANY_CANDLES_FIELD: 0 if os.environ.get('ADVENT_MANY_CANDLES') == '0' else 1,
                                                 forth.HAZE_FIELD: 0 if os.environ.get('ADVENT_NO_HAZE') == '1' else 1,
                                                 'Snowfall': 0 if os.environ.get('ADVENT_SNOW_OFF') == '1' else 1,
                                                 **{name: look_start[key] for key, name in zip(L.LOOKS, forth.LOOK_FIELDS)},
                                                 forth.DETAIL_FIELD: look_start['detail'],
                                                 forth.TIME_FIELD: ('Dusk', 'Follow the clock', 'Day', 'Night')[int(os.environ.get('ADVENT_TIME_OF_DAY', '0'))]})   # review builds start the setting here
actor('Room', 'room', bounds=(-155, -155, -105, 155, 155, 120))
director = actor('Director', 'director')
actor('Player', 'player', pos=(0, 40, 14))
actor('Camera', 'camera', pos=L.WIDE_EYE,
      fields={'Mobility': 'Camera', 'Moves Between Rooms': 'True', 'FoggingColor': 0x8e88bc,
                  'FoggingStartDistance': FOG_START, 'FoggingCompleteDistance': FOG_FULL})
actor('LookAt', 'target', pos=L.WIDE_LOOK, bounds=(-.1, -.1, -.1, .1, .1, .1))
actor('cs_wide', 'camshot', pos=L.WIDE_EYE,
      fields={'Follow': 'LookAt', 'Target': 'LookAt', 'Track Object': 'LookAt', 'Rotation': 'Fixed', 'Position X': 'Absolute',
              'Position Y': 'Absolute', 'Position Z': 'Absolute', 'Hither': 0.5, 'Yon': 400., 'FOV': 60., 'Pan Time In Seconds': 0.})
actor('Ambient', 'light', fields={'lightType': 'Ambient', 'lightRed': .5, 'lightGreen': .5, 'lightBlue': .5})
actor('Background', 'matte', fields={'Matte Type': 'Color', 'Background Color': 0x5a4a8a})

bpy.context.view_layer.update()
objects = [o for o in bpy.context.scene.objects if o.get('wf_schema_path')]
idx = {o.name: i + 1 for i, o in enumerate(objects)}
catalog = json.loads(subprocess.check_output([str(ROOT / 'wftools/wf_attr_edit/target/release/catalog'),
                                              str(OAS / 'adventsettings.oad')], text=True))
fields = {f['key']: f['index'] for f in catalog['fields'] if f['width']}
director['wf_Script'] = forth.director_script(idx, MODE, fields)

tris = sum(len(p.vertices) - 2 for o in objects if o.type == 'MESH' for p in o.data.polygons)
meshes = sum(1 for o in objects if o.type == 'MESH')
print(f'{TAG} {len(objects)} actors, {meshes} meshes, {tris} triangles')
# The room's memory pool holds about 136 bytes a triangle: the Android heap (64 MB) ran a 41 200 triangle level and died
# at 43 700 with "Lmalloc ... out of memory ... Named Room #0" (plan 2026-12-03-advent-building-detail.md, Phase 0 probe).
# The cap keeps 3 200 triangles of margin below the largest level that ran.
assert TRI_PROBE or tris <= 38000, f'triangle budget: {tris} > 38000'
(OUT / 'actor-map.json').write_text(json.dumps({'indices': idx, 'mode': MODE, 'triangles': tris, 'meshes': meshes}, indent=1) + '\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f'{NAME}.blend'))
bpy.ops.wf.export_level(filepath=str(OUT / f'{NAME}.lev'))
print(f'{TAG} done')
