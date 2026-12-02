"""Model Cloudgate Gompa as plain Python meshes (no Blender): the cliff, the village, the stair, the monastery with
its gate tower and dial, the cast, the yaks, the snow. Every model is (Mesh, origin, visibility cell); a moving actor is
modelled about its pivot, facing -y (the camera) at heading 0, as the director poses it. Original procedural assets.
"""
import math
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'clock_common'))
from clock_mesh import Mesh  # noqa: E402
import layout as L  # noqa: E402

TAU = math.tau


class Town:
    def __init__(self):
        self.models = {}

    def mesh(self, name, at=(0, 0, 0), visibility=1):
        m = Mesh(name)
        self.models[name] = (m, tuple(at), visibility)
        return m


def box(m, x0, y0, z0, x1, y1, z1, color):
    m.box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), color)


def ellipsoid(m, centre, size, color, segments=10, rings=6):
    first = len(m.vertices)
    m.sphere((0, 0, 0), 1, color, segments=segments, rings=rings)
    for i in range(first, len(m.vertices)):
        m.vertices[i] = tuple(centre[j] + v * size[j] for j, v in enumerate(m.vertices[i]))


def cone(m, cx, cy, z0, z1, r0, r1, color, sides=12):
    lo = [(cx + r0 * math.cos(TAU * i / sides), cy + r0 * math.sin(TAU * i / sides), z0) for i in range(sides)]
    hi = [(cx + r1 * math.cos(TAU * i / sides), cy + r1 * math.sin(TAU * i / sides), z1) for i in range(sides)]
    m.face(list(reversed(lo)), color)
    m.face(hi, color)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([lo[i], lo[j], hi[j], hi[i]], color)


def along_x(m, x0, x1, y, z, r0, r1, color, sides=10):
    """A tapering tube along x from radius r0 at x0 to r1 at x1."""
    lo = [(x0, y + r0 * math.cos(TAU * i / sides), z + r0 * math.sin(TAU * i / sides)) for i in range(sides)]
    hi = [(x1, y + r1 * math.cos(TAU * i / sides), z + r1 * math.sin(TAU * i / sides)) for i in range(sides)]
    m.face(hi, color)
    m.face(list(reversed(lo)), color)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([lo[j], lo[i], hi[i], hi[j]], color)


def quad_up(m, x0, y0, x1, y1, z, color):
    m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], color)


# ---- the mountain -----------------------------------------------------------------------------------------------
def rock(t):
    r = t.mesh('Rock')
    for x0, y0, x1, y1, z0, z1, color in L.ROCK:
        box(r, x0, y0, z0, x1, y1, z1, color)
        # a stepped lip and a few ledges, so the faces are not flat slabs
        box(r, x0 + .6, y0 - .5, z1 - 1.4, x1 - 1.0, y0 + .2, z1 - .1, color)
        box(r, x0 + 2.0, y0 - .8, z0 + (z1 - z0) * .35, x0 + 5.5, y0 + .2, z0 + (z1 - z0) * .5, 'rockdark')
    s = t.mesh('Snowcaps')
    for x0, y0, x1, y1, z0, z1 in L.SNOWCAPS:
        box(s, x0, y0, z0, x1, y1, z1, 'snow')
    for x0, y0, x1, y1, top in L.TERRACE_TOPS:
        quad_up(r, x0, y0, x1, y1, top + .01, 'earth')
    quad_up(r, *L.COURT[:2], *L.COURT[2:], L.COURT_Z + .01, 'court')
    # the dance floor ring
    c = L.DANCE_C
    ring = [(c[0] + 3.9 * math.cos(TAU * i / 24), c[1] + 3.9 * math.sin(TAU * i / 24), L.COURT_Z + .02) for i in range(24)]
    r.face(ring, 'stone')
    ring = [(c[0] + 3.5 * math.cos(TAU * i / 24), c[1] + 3.5 * math.sin(TAU * i / 24), L.COURT_Z + .03) for i in range(24)]
    r.face(ring, 'court')


def stair(t):
    m = t.mesh('Stair')
    for x0, x1, y0, y1, z0 in L.FLIGHTS:
        d = 1 if x1 > x0 else -1
        for i in range(8):
            xa = x0 + d * .45 * i
            xb = x0 + d * .45 * (i + 1)
            top = z0 + .3 * (i + 1)
            box(m, xa, y0, L.STAIR_BASE, xb, y1, top, 'stone')
    for x0, x1, y0, y1, z in L.LANDINGS:
        box(m, x0, y0, L.STAIR_BASE, x1, y1, z, 'stone')
    # parapet along the front of every flight and landing
    for x0, x1, y0, y1, z0 in L.FLIGHTS:
        d = 1 if x1 > x0 else -1
        for i in range(0, 8, 2):
            xa = x0 + d * .45 * i
            top = z0 + .3 * (i + 1)
            box(m, xa, y0 - .12, top, xa + d * .9, y0, top + .7, 'white')
    wheels = t.mesh('WheelHousings')
    for x, y, z in L.WHEELS:
        box(wheels, x - .3, y - .3, z, x + .3, y + .3, z + .12, 'darkwood')


def village(t):
    m = t.mesh('Houses')
    lit = [t.mesh(f'LitWindows{i}', visibility=L.LIT_CELL0 + i) for i in range(L.LIT_GROUPS)]
    for k, (cx, cy, w, d, h, top) in enumerate(L.HOUSES):
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
        box(m, x0, y0, top, x1, y1, top + h, 'white')
        box(m, x0 - .25, y0 - .25, top + h, x1 + .25, y1 + .25, top + h + .22, 'wood')
        box(m, x0 - .3, y0 - .3, top + h + .22, x1 + .3, y1 + .3, top + h + .5, 'roofred')
        box(m, x0 - .02, y0 - .02, top + h - .55, x1 + .02, y1 + .02, top + h - .08, 'darkred')       # the dark band
        box(m, cx - .45, y0 - .4, top + h * .5, cx + .45, y0, top + h * .5 + .1, 'darkwood')           # balcony
        if k in L.CHIMNEYS:
            box(m, cx + w * .25 - .18, cy + d * .2 - .18, top + h + .45, cx + w * .25 + .18, cy + d * .2 + .18, top + h + 1.15, 'stone')
        g = lit[k % L.LIT_GROUPS]
        for dx in (-.9, .9):
            box(g, cx + dx - .3, y0 - .05, top + h * .55, cx + dx + .3, y0 - .03, top + h * .55 + .6, 'glow')


def monastery(t):
    m = t.mesh('Monastery')
    x0, y0, x1, y1 = L.HALL
    z = L.COURT_Z
    box(m, x0, y0, z, x1, y1, z + 3.0, 'white')
    box(m, x0 - .05, y0 - .05, z + 3.0, x1 + .05, y1 + .05, z + 5.0, 'darkred')
    box(m, x0 - .8, y0 - .8, z + 5.0, x1 + .8, y1 + .8, z + 5.7, 'gold')
    box(m, x0 + .8, y0 + .2, z + 5.7, x1 - .8, y1 - .2, z + 6.9, 'darkred')
    box(m, x0 + .2, y0 + .2, z + 6.9, x1 - .2, y1 - .2, z + 7.6, 'gold')
    # the doors' recess and pillars along the front
    for i in range(6):
        box(m, x0 + .6 + i * 2.5, y0 - .4, z, x0 + .9 + i * 2.5, y0, z + 3.0, 'darkwood')
    dx = L.DOOR[0]
    box(m, dx - L.DOOR_W, y0 - .05, z, dx + L.DOOR_W, y0, z + L.DOOR_H, 'black')                  # the dark doorway
    for name, (hx, hy, way) in L.DOOR_LEAVES.items():
        leaf = t.mesh(name, (hx, hy, z))
        box(leaf, 0, -.08, 0, way * L.DOOR_W, 0, L.DOOR_H, 'darkwood')
        box(leaf, way * .08, -.1, .15, way * (L.DOOR_W - .08), -.08, L.DOOR_H - .15, 'wood')
        ellipsoid(leaf, (way * (L.DOOR_W - .25), -.13, L.DOOR_H * .45), (.07, .05, .07), 'gold', 6, 4)
    tx0, ty0, tx1, ty1 = L.TOWER
    base = z + 7.6
    box(m, tx0, ty0, base, tx1, ty1, base + 9.6, 'darkred')
    box(m, tx0 - .6, ty0 - .6, base + 9.6, tx1 + .6, ty1 + .6, base + 10.5, 'gold')
    box(m, tx0 + .4, ty0 + .4, base + 10.5, tx1 - .4, ty1 - .4, base + 11.6, 'gold')
    ellipsoid(m, ((tx0 + tx1) / 2, (ty0 + ty1) / 2, base + 12.2), (.7, .7, 1.1), 'gold', 8, 5)
    for sx in (x0 - .5, x1 + .5):
        for sy in (y0 - .4, y1 + .4):
            ellipsoid(m, (sx, sy, z + 6.2), (.3, .3, .5), 'gold', 8, 4)
    # the dial: a face on the tower, its numerals as discs
    d = L.DIAL
    dial = t.mesh('Dial')
    dial.disc_y(d['x'], d['z'], d['r'] + .2, d['y'] + .03, 'gold', 36)
    dial.disc_y(d['x'], d['z'], d['r'], d['y'] + .015, 'cream', 36)
    for i in range(12):
        a = TAU * i / 12
        r = d['r'] * .84
        s = .14 if i % 3 == 0 else .09
        dial.disc_y(d['x'] + r * math.sin(a), d['z'] + r * math.cos(a), s, d['y'], 'dark', 8)
    dial.disc_y(d['x'], d['z'], .11, d['y'] - .1, 'gold', 10)
    lit = t.mesh('DialLit', visibility=L.DIALLIT_CELL)                       # the face glows from dusk (self-lit)
    lit.disc_y(d['x'], d['z'], d['r'], d['y'] + .008, 'cream', 36)
    for name, length, width, dy in (('hour_hand', 1.1, .17, -.03), ('minute_hand', 1.6, .11, -.06)):
        h = t.mesh(name, (d['x'], d['y'], d['z']))
        h.box((-width / 2, dy - .03, -.2), (width / 2, dy, length), 'dark')
    # the yak stable
    sx0, sy0, sx1, sy1 = L.STABLE
    s = t.mesh('Stable')
    box(s, sx0, sy1 - .4, z, sx1, sy1, z + 3.0, 'wood')
    box(s, sx1 - .4, sy0, z, sx1, sy1, z + 3.0, 'wood')
    box(s, sx0, sy0, z, sx0 + .4, sy0 + .4, z + 3.0, 'darkwood')
    box(s, sx0, sy0, z + 3.0, sx1 + .3, sy1 + .3, z + 3.5, 'roofred')


def bridge(t):
    b = L.BRIDGE
    x0, x1, y, z = b['x0'], b['x1'], b['y'], b['z']
    cx, cz = (x0 + x1) / 2, z
    m = t.mesh('Bridge', (cx, y, cz))
    x0, x1, y, z = x0 - cx, x1 - cx, 0.0, 0.0
    n = 24
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        sag = -1.0 * 4 * ((i + .5) / n) * (1 - (i + .5) / n)
        box(m, a, y - 1.0, z + sag, b - .03, y + 1.0, z + sag + .1, 'wood')
    for side in (-1, 1):
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            sag = -1.0 * 4 * ((i + .5) / n) * (1 - (i + .5) / n)
            box(m, a, y + side * 1.0 - .03, z + sag + 1.0, b, y + side * 1.0 + .03, z + sag + 1.06, 'darkwood')
        for px in (x0, x1):
            box(m, px - .12, y + side * 1.0 - .12, z, px + .12, y + side * 1.0 + .12, z + 1.5, 'darkwood')


def clouds(t):
    sea = t.mesh('CloudSea')
    ring = [(75 * math.cos(TAU * (k + .5) / 20), 75 * math.sin(TAU * (k + .5) / 20), L.CLOUD_Z) for k in range(20)]
    sea.face(ring, 'cloud')
    rng = random.Random(7)
    for i, (cx, cy, z, r) in enumerate(L.CLOUDS):
        m = t.mesh(f'Cloud{i}', (cx, cy, z))
        for _ in range(7):
            ox, oy = rng.uniform(-r * .6, r * .6), rng.uniform(-r * .4, r * .4)
            rr = r * rng.uniform(.25, .45)
            m.face([(ox + rr * math.cos(TAU * k / 12), oy + rr * .7 * math.sin(TAU * k / 12), 0) for k in range(12)], 'cloud')


# ---- the cast ---------------------------------------------------------------------------------------------------
def dancer(t, k):
    robes = ('red', 'yellow', 'blue', 'green', 'plum', 'orange')
    m = t.mesh(f'Dancer{k}', visibility=L.SOLO_CELL if k == 0 else L.DANCER_CELL)
    cone(m, 0, 0, 0, 1.1, .6, .2, robes[k % 6])
    cone(m, 0, 0, 0, .2, .62, .6, 'gold')
    cone(m, 0, 0, 1.1, 1.45, .22, .16, robes[(k + 1) % 6])
    box(m, -.95, -.05, 1.15, .95, .05, 1.28, robes[k % 6])           # sleeves, wide, so a spin reads
    box(m, -.95, -.05, 1.28, -.7, .05, 1.34, 'gold')
    box(m, .7, -.05, 1.28, .95, .05, 1.34, 'gold')
    ellipsoid(m, (0, 0, 1.62), (.2, .2, .22), 'skin', 8, 5)
    ellipsoid(m, (0, -.14, 1.62), (.17, .08, .2), ('orange', 'yakpale', 'horn', 'green', 'yellow', 'blue')[k % 6], 8, 5)   # a calm carved mask
    cone(m, 0, 0, 1.78, 2.05, .2, .06, 'gold', 8)


def drummer(t):
    m = t.mesh('Drummer', visibility=L.DRUM_CELL)
    cone(m, 0, 0, 0, 1.0, .5, .24, 'darkred')
    ellipsoid(m, (0, 0, 1.3), (.2, .2, .22), 'skin', 8, 5)
    box(m, -.14, -.16, 1.5, .14, .16, 1.7, 'gold')
    m.cylinder_y(0, .9, .42, -.75, -.5, 'brass', 14)         # a big drum on a frame, in front
    m.cylinder_y(0, .9, .42, -.5, -.3, 'wood', 14)
    box(m, -.5, -.9, 0, -.4, -.6, .5, 'darkwood')
    box(m, .4, -.9, 0, .5, -.6, .5, 'darkwood')


def horn(t, name):
    base_x, base_y, base_z, d = L.HORNS[name]
    m = t.mesh(name, (base_x, base_y, base_z))
    along_x(m, 0, d * L.HORN_LEN * .92, 0, 0, .13, .2, 'brass')
    along_x(m, d * L.HORN_LEN * .92, d * L.HORN_LEN, 0, 0, .2, .52, 'gold')


def yak(t, name, scale=1.0, visibility=1, legs=True):
    """A yak about its ground-contact centre, facing -y; the head is a second model pivoting at the neck."""
    m = t.mesh(name, visibility=visibility)
    s = scale
    ellipsoid(m, (0, 0, .95 * s), (.55 * s, .95 * s, .5 * s), 'yak', 10, 6)
    ellipsoid(m, (0, .1 * s, .5 * s), (.62 * s, .9 * s, .28 * s), 'yakpale', 10, 4)             # the shaggy skirt
    ellipsoid(m, (0, -.3 * s, 1.35 * s), (.38 * s, .45 * s, .3 * s), 'yak', 8, 5)                # the hump
    if legs:
        for sx in (-.3, .3):
            for sy in (-.55, .6):
                m.column_z(sx * s, sy * s, 0, .6 * s, .1 * s, 'yak', 6)
    box(m, -.03 * s, .88 * s, .75 * s, .03 * s, .98 * s, 1.15 * s, 'yak')                         # the tail
    h = t.mesh(name + 'Head', (0, -.85 * s, 1.15 * s), visibility)
    ellipsoid(h, (0, -.15 * s, -.1 * s), (.24 * s, .3 * s, .24 * s), 'yak', 8, 5)
    ellipsoid(h, (0, -.38 * s, -.18 * s), (.15 * s, .18 * s, .13 * s), 'yakpale', 6, 4)
    for sx in (-1, 1):
        box(h, sx * .22 * s, -.1 * s, .02 * s, sx * .4 * s, -.04 * s, .1 * s, 'horn')
        box(h, sx * .38 * s, -.1 * s, .05 * s, sx * .43 * s, -.04 * s, .3 * s, 'horn')
        box(h, sx * .2 * s, .0, -.08 * s, sx * .3 * s, .05 * s, -.02 * s, 'yakpale')
    if name == 'Yak0':
        ellipsoid(h, (0, -.05 * s, -.38 * s), (.07, .07, .09), 'bell', 6, 4)


def wheels(t):
    for i, (x, y, z) in enumerate(L.WHEELS):
        m = t.mesh(f'Wheel{i}', (x, y, z + .12))
        m.column_z(0, 0, 0, .8, .24, 'red', 10)
        m.column_z(0, 0, .8, .88, .27, 'gold', 10)
        box(m, -.05, -.25, .2, .05, -.2, .6, 'gold')


def snow(t):
    rng = random.Random(41)
    for g in range(L.SNOW_GROUPS):
        m = t.mesh(f'SnowFlight{g:02}', visibility=L.SNOW_CELL0 + g)
        for _ in range(70):
            x, y, z = rng.uniform(-34, 50), rng.uniform(-14, 24), rng.uniform(0, 4.5)
            w = rng.uniform(.07, .12)
            m.face([(x - w, y, z), (x + w, y, z), (x, y, z + w * 1.6)], 'snowflake')
            m.face([(x, y - w, z), (x, y + w, z), (x, y, z + w * 1.6)], 'snowflake')



# ---- the second pass --------------------------------------------------------------------------------------------
def smoke(t):
    for i, k in enumerate(L.CHIMNEYS):
        cx, cy, w, d, h, top = L.HOUSES[k]
        m = t.mesh(f'Smoke{i}', (cx + w * .25, cy + d * .2, top + h + 1.15), L.SMOKE_CELL)
        for j in range(L.SMOKE_PUFFS):
            ellipsoid(m, (.12 * j, 0, .55 * j), (.3 + .1 * j, .3 + .1 * j, .26 + .08 * j), 'cloud', 8, 5)


def lamps(t):
    for g, points in enumerate(L.LAMPS):
        m = t.mesh(f'Lamps{g}', visibility=L.LAMP_CELL0 + g)
        for x, y, z in points:
            box(m, x - .09, y - .09, z, x + .09, y + .09, z + .26, 'glow')


def waterfall(t):
    f = L.FALL
    for g in range(L.FALL_GROUPS):
        m = t.mesh(f'Fall{g}', visibility=1)
        spacing, height = 2.4, 1.5
        for col in range(9):
            x = f['x'] - f['w'] / 2 + f['w'] * (col + .5) / 9 + (.05 if col % 2 else -.05)
            z = f['z0']
            k = col % 3
            while z - height > f['z1'] - 2.4:
                m.face([(x - .08, f['y'], z), (x + .08, f['y'], z), (x + .08, f['y'], z - height + k * .2),
                        (x - .08, f['y'], z - height + k * .2)], 'foam' if col % 2 else 'water')
                z -= spacing
    cx, cy, cz, r = L.WATERWHEEL
    wh = t.mesh('WaterWheel', (cx, cy, cz))
    sides = 12
    for i in range(sides):
        a, b = TAU * i / sides, TAU * (i + 1) / sides
        wh.face([(r * math.sin(a), 0, r * math.cos(a)), (r * math.sin(b), 0, r * math.cos(b)),
                 (r * math.sin(b), -.2, r * math.cos(b)), (r * math.sin(a), -.2, r * math.cos(a))], 'darkwood')
        wh.face([(r * math.sin(a), -.2, r * math.cos(a)), (r * math.sin(a), -.45, r * math.cos(a)),
                 ((r + .25) * math.sin(a), -.45, (r + .25) * math.cos(a)), ((r + .25) * math.sin(a), -.2, (r + .25) * math.cos(a))], 'wood')
    box(wh, -.12, -.05, -.12, .12, -.5, .12, 'gold')
    for i in range(4):
        a = TAU * i / 4 + .4
        wh.face([(.1 * math.sin(a), -.1, .1 * math.cos(a)), (r * math.sin(a), -.1, r * math.cos(a)),
                 (r * math.sin(a + .16), -.1, r * math.cos(a + .16)), (.1 * math.sin(a + .16), -.1, .1 * math.cos(a + .16))], 'wood')
    spray = t.mesh('Spray', (f['x'], f['y'] - .2, f['z1'] + .3), 1)
    for j in range(4):
        ellipsoid(spray, (.35 * math.cos(TAU * j / 4), 0, .15 * j), (.7, .5, .45), 'cloud', 8, 5)


def plume(t):
    px, py, pz = L.PLUME
    for i in range(2):
        m = t.mesh(f'Plume{i}', (px, py, pz), 1)
        for j in range(2):
            ellipsoid(m, (1.1 * j, 0, .3 * j), (1.2, .8, .5), 'cloud', 8, 5)


def walker_yak(t, name, scale=1.0, load=False, visibility=1):
    """A yak that walks as one piece, head included (the head lowered a little, as it plods)."""
    m = t.mesh(name, visibility=visibility)
    s = scale
    ellipsoid(m, (0, 0, .95 * s), (.55 * s, .95 * s, .5 * s), 'yak', 10, 6)
    ellipsoid(m, (0, .1 * s, .5 * s), (.62 * s, .9 * s, .28 * s), 'yakpale', 10, 4)
    ellipsoid(m, (0, -.3 * s, 1.35 * s), (.38 * s, .45 * s, .3 * s), 'yak', 8, 5)
    box(m, -.03 * s, .88 * s, .75 * s, .03 * s, .98 * s, 1.15 * s, 'yak')
    hx, hy, hz = 0, -.85 * s, 1.0 * s
    ellipsoid(m, (hx, hy - .15 * s, hz - .1 * s), (.24 * s, .3 * s, .24 * s), 'yak', 8, 5)
    ellipsoid(m, (hx, hy - .38 * s, hz - .18 * s), (.15 * s, .18 * s, .13 * s), 'yakpale', 6, 4)
    for sx in (-1, 1):
        box(m, sx * .22 * s, hy - .1 * s, hz + .02 * s, sx * .4 * s, hy - .04 * s, hz + .1 * s, 'horn')
        box(m, sx * .38 * s, hy - .1 * s, hz + .05 * s, sx * .43 * s, hy - .04 * s, hz + .3 * s, 'horn')
    if load:
        box(m, -.5 * s, -.35 * s, 1.3 * s, .5 * s, .45 * s, 1.75 * s, 'red')
        box(m, -.5 * s, -.35 * s, 1.75 * s, .5 * s, .45 * s, 1.85 * s, 'gold')
        box(m, -.55 * s, -.3 * s, 1.0 * s, -.4 * s, .4 * s, 1.3 * s, 'blue')
        box(m, .4 * s, -.3 * s, 1.0 * s, .55 * s, .4 * s, 1.3 * s, 'blue')


def person(t, name, hat='roofred', basket=False, visibility=1):
    m = t.mesh(name, visibility=visibility)
    cone(m, 0, 0, L.PERSON_HEM, 1.0, .3, .18, 'plum' if hat == 'roofred' else 'blue')
    ellipsoid(m, (0, 0, 1.2), (.15, .15, .17), 'skin', 8, 5)
    cone(m, 0, 0, 1.3, 1.5, .24, .05, hat, 8)
    if basket:
        box(m, -.2, .12, .5, .2, .38, 1.05, 'wood')
        box(m, -.2, .12, 1.05, .2, .38, 1.1, 'gold')
    else:
        box(m, .16, -.08, 0, .2, -.04, 1.5, 'darkwood')              # a herder's staff


def vulture(t, i):
    m = t.mesh(f'Vulture{i}', visibility=L.VULTURE_CELL)
    ellipsoid(m, (0, 0, 0), (.14, .45, .12), 'vulture', 8, 5)
    ellipsoid(m, (0, -.5, .05), (.07, .1, .07), 'skin', 6, 4)
    for sx in (-1, 1):
        m.face([(sx * .1, -.2, 0), (sx * 1.35, -.3, .1), (sx * 1.3, .3, .06), (sx * .1, .35, 0)], 'vulture')
        m.face([(sx * .1, -.2, 0), (sx * .1, .35, 0), (sx * 1.3, .3, .06), (sx * 1.35, -.3, .1)], 'vulture')
    m.face([(-.12, .4, 0), (.12, .4, 0), (.05, .85, 0), (-.05, .85, 0)], 'vulture')



def yak_legs(t, name, scale, visibility):
    """A walking yak's legs as two pairs, each a model pivoting about the hip line (pitched by the director)."""
    s = scale
    for tag, sy in (('F', -.55), ('R', .6)):
        m = t.mesh(f'{name}Legs{tag}', (0, sy * s, L.YAK_HIP * s), visibility)
        for sx in (-.3, .3):
            m.column_z(sx * s, 0, -L.YAK_HIP * s, 0, .1 * s, 'yak', 6)


def person_legs(t, name, visibility):
    for tag, sx in (('L', -.09), ('R', .09)):
        m = t.mesh(f'{name}Leg{tag}', (sx, 0, L.PERSON_HEM + .03), visibility)
        m.column_z(0, 0, -L.PERSON_HEM - .03, 0, .06, 'darkwood', 6)
        box(m, -.07, -.14, -L.PERSON_HEM - .03, .07, .06, -L.PERSON_HEM + .04, 'darkwood')      # a boot


def cymbalist(t):
    m = t.mesh('Cymbalist', visibility=L.DRUM_CELL)
    cone(m, 0, 0, 0, 1.0, .5, .24, 'blue')
    ellipsoid(m, (0, 0, 1.3), (.2, .2, .22), 'skin', 8, 5)
    box(m, -.14, -.16, 1.5, .14, .16, 1.7, 'gold')
    for tag in 'LR':
        c = t.mesh(f'Cymbal{tag}', visibility=L.DRUM_CELL)
        along_x(c, -.02, .02, 0, 0, .3, .3, 'brass', 14)
        along_x(c, .02, .05, 0, 0, .06, .06, 'gold', 8)


def millwheel(t):
    """A prayer drum on the water wheel's own axle, so the wheel turns it."""
    cx, cy, cz, r = L.WATERWHEEL
    m = t.mesh('MillWheel', (cx, cy - 1.0, cz))
    m.cylinder_y(0, 0, .5, -.28, .28, 'red', 12)
    m.cylinder_y(0, 0, .53, -.32, -.28, 'gold', 12)
    m.cylinder_y(0, 0, .53, .28, .32, 'gold', 12)
    for i in range(6):
        a = TAU * i / 6
        box(m, .5 * math.sin(a) - .07, -.2, .5 * math.cos(a) - .07, .56 * math.sin(a) + .07, .2, .56 * math.cos(a) + .07, 'gold')
    box(m, -.1, 0, -.1, .1, .95, .1, 'gold')


def build():
    t = Town()
    rock(t)
    stair(t)
    village(t)
    monastery(t)
    bridge(t)
    clouds(t)
    wheels(t)
    for k in range(L.DANCERS):
        dancer(t, k)
    drummer(t)
    cymbalist(t)
    millwheel(t)
    for name in L.HORNS:
        horn(t, name)
    yak(t, 'Yak0', 1.3, legs=False)
    yak_legs(t, 'Yak0', 1.3, 1)
    for i, (_, _, _, _, s) in enumerate(L.HERD):
        yak(t, f'HerdYak{i}', s)
    snow(t)
    smoke(t)
    lamps(t)
    waterfall(t)
    plume(t)
    for i in range(L.CARAVAN_YAKS):
        walker_yak(t, f'CaravanYak{i}', 1.0 - .05 * i, load=True, visibility=L.CARAVAN_CELL)
        yak_legs(t, f'CaravanYak{i}', 1.0 - .05 * i, L.CARAVAN_CELL)
    person(t, 'Herder', 'blue', visibility=L.CARAVAN_CELL)
    person_legs(t, 'Herder', L.CARAVAN_CELL)
    walker_yak(t, 'PackYak', .9, load=True, visibility=L.PACK_CELL)
    yak_legs(t, 'PackYak', .9, L.PACK_CELL)
    for i in range(L.VILLAGERS):
        person(t, f'Villager{i}', ('roofred', 'blue')[i % 2], basket=True, visibility=L.VILLAGER_CELL0 + i)
        person_legs(t, f'Villager{i}', L.VILLAGER_CELL0 + i)
    for i in range(len(L.VULTURES)):
        vulture(t, i)
    return t


if __name__ == '__main__':
    t = build()
    tris = sum(sum(len(f) - 2 for f in m.faces) for m, _, _ in t.models.values())
    print(len(t.models), 'models', tris, 'triangles')
