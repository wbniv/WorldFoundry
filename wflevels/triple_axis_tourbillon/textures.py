"""The tourbillon's painted textures, as plain numpy: brushed brass, steel, a gilt balance, a dial and a base.

Plan docs/plans/2026-12-24-tourbillon-textures.md. The colours are sampled from the concept picture
(docs/plans/2026-11-24-triple-axis-tourbillon/concept-mockup.png) and lifted to daylight, because the engine's
lights darken them again. Each texture is (rows, columns, 4) uint8, top row first. Alpha 0 is a hole: the cut-out
materials draw nothing there, so slots and the gaps between spokes are open. No opaque texel is black.

The engine has no highlights of its own, so the bevels, lips and shadows are painted in.
"""
from __future__ import annotations

import numpy as np

SEED = 24122027
TAU = 2 * np.pi

BRASS = {'lo': (118, 78, 36), 'mid': (198, 150, 82), 'hi': (240, 206, 138)}
GILT = {'lo': (150, 106, 52), 'mid': (226, 186, 112), 'hi': (250, 228, 168)}
STEEL = {'lo': (78, 80, 86), 'mid': (150, 152, 152), 'hi': (220, 220, 214)}
SLATE = {'lo': (26, 23, 22), 'mid': (50, 45, 42), 'hi': (84, 76, 70)}
DEEP = (38, 22, 10)
RUBY, RUBY_HI = (150, 16, 44), (246, 120, 140)
CREAM, INK = (240, 224, 188), (96, 62, 30)
BLUED = {'lo': (56, 70, 110), 'mid': (92, 110, 156), 'hi': (150, 168, 206)}

# How many band widths one tile of a ring's band is long: an eighth of the circle over the band's width.
BAND_WIDTH = .33
SIZES = {}          # name -> (columns, rows), filled by build()
CUTOUT = ('bandout', 'bandmid', 'bandin', 'geara', 'gearb', 'gearc', 'geard', 'balwheel')


def grid(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (x + .5) / w, (y + .5) / h


def box(a, k, axis):
    """The mean over 2k+1 neighbours along an axis, wrapping round."""
    return sum(np.roll(a, s, axis) for s in range(-k, k + 1)) / (2 * k + 1)


def streaks(rng, h, w, along, length=6):
    """Brushing: unit-ish noise drawn out along an axis (1 is across the image, 0 down it)."""
    fine = box(rng.normal(size=(h, w)), length, along)
    whole = rng.normal(size=(h, 1) if along == 1 else (1, w))
    return .8 * fine / fine.std() + .2 * whole


def rings(rng, r, count):
    """Brushing in circles: noise that depends only on the distance from the centre."""
    noise = rng.normal(size=count + 1)
    return noise[np.clip((r * count).astype(int), 0, count)]


def tone(pal, t):
    """-1 is the palette's shade, 0 its middle, 1 its highlight."""
    t = np.clip(np.asarray(t, float), -1, 1)[..., None]
    lo, mid, hi = (np.array(pal[k], float) for k in ('lo', 'mid', 'hi'))
    return np.where(t < 0, mid + (mid - lo) * t, mid + (hi - mid) * t)


def put(rgb, amount, colour):
    m = np.clip(np.asarray(amount, float), 0, 1)[..., None]
    return rgb * (1 - m) + np.asarray(colour, float) * m


def aa(d, edge, px):
    """1 where d is under edge, softened over a texel."""
    return np.clip((edge - d) / px + .5, 0, 1)


def polar(size):
    u, v = grid(size, size)
    x, y = (u - .5) * 2, (.5 - v) * 2
    return x, y, np.hypot(x, y), np.arctan2(y, x), 2 / size


def screw(rgb, d, r, px, across):
    rgb = put(rgb, aa(d, r * 1.3, px) * .7, DEEP)
    rgb = put(rgb, aa(d, r, px), GILT['hi'])
    return put(rgb, aa(d, r * .9, px) * aa(np.abs(across), r * .2, px), DEEP)


def worn(rgb, solid):
    """Darken toward the cut edges, as a chamfer in shade would."""
    soft = box(box(solid.astype(float), 2, 0), 2, 1)
    return rgb * (.55 + .45 * np.clip((soft - .5) * 2.2, 0, 1))[..., None]


def finish(rng, rgb, hole=None):
    rgb = rgb + rng.uniform(-2.5, 2.5, rgb.shape[:2])[..., None]     # grain: the atlas keeps five bits a channel
    out = np.empty(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.clip(np.rint(rgb), 9, 255)
    out[..., 3] = 255
    if hole is not None:
        out[hole] = 0
    return out


def band(pal, radius, style, seed, h=64):
    """One eighth of a ring's flat band. u runs round the ring and v from its inner edge to its outer one.
    A jewel in a gold setting sits on the tile's ends, so the rings' pins meet one every quarter turn."""
    rng = np.random.default_rng(SEED + seed)
    w = 4 * h
    aspect = TAU * radius / 8 / BAND_WIDTH
    u, v = grid(h, w)
    X, Xw, Y, px = (u - .5) * aspect, ((u + .5) % 1 - .5) * aspect, v - .5, 1 / h
    rgb = tone(pal, .22 * streaks(rng, h, w, 1))
    rim = np.minimum(v, 1 - v)
    rgb = put(rgb, aa(rim, .10, px), pal['hi'])                       # polished bevels
    rgb = put(rgb, aa(v, .10, px) * .4, pal['lo'])                    # the inner one in shade
    rgb = put(rgb, aa(np.abs(rim - .115), .014, px), pal['lo'])
    hole = np.zeros((h, w), bool)

    def opening(d, r):
        nonlocal rgb, hole
        rgb = put(rgb, aa(d, r + .075, px), pal['hi'])
        rgb = put(rgb, aa(d, r + .035, px), pal['lo'])
        hole |= d < r

    reach = aspect / 2 - .78                                          # clear of the jewel and its screws
    if style == 'slot':
        opening(np.hypot(np.maximum(np.abs(X) - (reach - .17), 0), Y), .17)
    else:
        pitch = 2 * reach / 5
        opening(np.min([np.hypot(X - (k - 2) * pitch, Y) for k in range(5)], axis=0), .15)
        for k in range(11):                                           # drill marks along both edges
            for side in (-.3, .3):
                rgb = put(rgb, aa(np.hypot(X - (k - 5) * pitch / 2, Y - side), .035, px), DEEP)
    for side in (-1, 1):
        rgb = screw(rgb, np.hypot(Xw - side * .58, Y), .07, px, Xw - side * .58 + Y)
    d = np.hypot(Xw, Y)
    rgb = put(rgb, aa(d, .40, px) * .5, pal['lo'])
    rgb = put(rgb, aa(d, .34, px), tone(GILT, .2 - (Xw + Y) / .34))   # the setting, lit from one side
    rgb = put(rgb, aa(d, .24, px), DEEP)
    rgb = put(rgb, aa(d, .19, px), RUBY)
    rgb = put(rgb, aa(np.hypot(Xw + .06, Y + .06), .055, px), RUBY_HI)
    return finish(rng, rgb, hole)


def gear(pal, teeth, spokes, size, seed):
    rng = np.random.default_rng(SEED + seed)
    x, y, r, th, px = polar(size)
    phase = (th * teeth / TAU) % 1
    tooth = (r >= .83) & (r < .98) & (np.abs(phase - .5) < np.interp(r, [.84, .98], [.30, .15]))
    spoke = np.zeros(r.shape, bool)
    for k in range(spokes):
        a = th - TAU * k / spokes
        spoke |= (np.cos(a) > 0) & (np.abs(r * np.sin(a)) < .05 + .035 * (1 - r)) & (r < .67)
    solid = tooth | ((r < .84) & (r >= .66)) | (r < .25) | spoke
    rgb = tone(pal, .3 * rings(rng, r, size // 2))
    rgb = put(rgb, aa(np.abs(r - .68), .012, px), pal['lo'])
    rgb = put(rgb, aa(np.abs(r - .80), .010, px), pal['hi'])
    rgb = put(rgb, aa(np.abs(r - .21), .012, px), pal['lo'])
    rgb = put(rgb, aa(r, .11, px), pal['hi'])                         # the collar on the arbor
    rgb = put(rgb, aa(r, .06, px), STEEL['lo'])
    return finish(rng, worn(rgb, solid), ~solid)


def balance(seed):
    rng = np.random.default_rng(SEED + seed)
    size = 256
    x, y, r, th, px = polar(size)
    rim = (r >= .84) & (r < .955)
    local = ((th * 16 / TAU) % 1 - .5) * TAU / 16                     # sixteen timing screws round the rim
    stud = np.hypot(r * np.cos(local) - .955, r * np.sin(local)) < .042
    spoke = np.zeros(r.shape, bool)
    for k in range(3):
        a = th - TAU * (k / 3 + .25)
        spoke |= (np.cos(a) > 0) & (np.abs(r * np.sin(a)) < .04 + .03 * (1 - r)) & (r < .85)
    hub = r < .15
    pitch = (.60 - .17) / 7                                           # the hairspring: seven turns
    turn = ((r - .17) / pitch - th / TAU) % 1
    spring = (r >= .17) & (r <= .60) & (np.abs(turn - .5) < .17) & ~spoke
    solid = rim | stud | spoke | hub | spring
    rgb = tone(GILT, .4 * rings(rng, r, size // 2))
    rgb = put(rgb, aa(np.abs(r - .855), .010, px), GILT['lo'])
    rgb = put(rgb, aa(np.abs(r - .94), .008, px), GILT['hi'])
    rgb = put(rgb, stud, GILT['hi'])
    rgb = worn(rgb, rim | stud | spoke | hub)
    rgb = put(rgb, spring, tone(BLUED, .9 - 3.4 * np.abs(turn - .5) / .17 * .5 + .3 * np.sin(th)))
    rgb = put(rgb, aa(r, .15, px), tone(GILT, .5 - r / .15))
    rgb = put(rgb, aa(r, .085, px), DEEP)
    rgb = put(rgb, aa(r, .07, px), RUBY)
    rgb = put(rgb, aa(np.hypot(x + .02, y - .02), .022, px), RUBY_HI)
    return finish(rng, rgb, ~solid)


def dial(seed):
    rng = np.random.default_rng(SEED + seed)
    size = 256
    x, y, r, th, px = polar(size)
    rays = box(rng.normal(size=1440), 3, 0)
    ray = (rays / rays.std())[((th % TAU) / TAU * 1440).astype(int) % 1440]
    rgb = np.array(CREAM, float) * ((1 + .045 * ray) * (1 - .10 * r * r))[..., None]    # a sunburst that dims outward
    rgb = put(rgb, aa(np.abs(r - .80), .006, px) * .8, INK)
    minute = np.abs(((th * 60 / TAU) + .5) % 1 - .5) * TAU / 60 * r
    rgb = put(rgb, aa(minute, .006, px) * ((r >= .745) & (r < .80)) * .8, INK)
    hour = np.abs(((th * 12 / TAU) + .5) % 1 - .5) * TAU / 12 * r
    rgb = put(rgb, aa(hour, .038, px) * ((r >= .49) & (r <= .73)), INK)
    rgb = put(rgb, aa(hour, .028, px) * ((r >= .50) & (r <= .72)), tone(GILT, .8 - 1.5 * hour / .028))
    lit = (y - x) / np.maximum(r, .01)                                # light from the upper left
    bezel = tone(GILT, np.cos(np.clip((r - .94) / .06, -1, 1) * np.pi / 2) * 1.1 - .35 + .3 * lit)
    rgb = put(rgb, aa(-r, -.88, px), bezel)
    rgb = put(rgb, aa(np.abs(r - .885), .008, px), INK)
    return finish(rng, rgb)


def plate(seed, half_x, half_y):
    """The top of the base, seen from above: +x to the right, +y up the image."""
    rng = np.random.default_rng(SEED + seed)
    size = 256
    u, v = grid(size, size)
    X, Y, px = (u - .5) * 2 * half_x, (.5 - v) * 2 * half_y, 2 * half_x / size
    rgb = tone(SLATE, .4 * streaks(rng, size, size, 1, 12))
    edge = np.minimum(half_x - np.abs(X), half_y - np.abs(Y))
    brass = tone(BRASS, .22 * streaks(rng, size, size, 1))
    pad = (np.abs(X) > 3.0) & (np.abs(Y) < .55)                       # where the arms stand
    rgb = put(rgb, np.maximum(aa(edge, .32, px), pad), brass)
    rgb = put(rgb, aa(np.abs(edge - .35), .022, px) * ~pad, DEEP)
    rgb = put(rgb, aa(np.abs(edge - .41), .015, px) * ~pad, BRASS['hi'])
    rr = np.hypot(X, Y)
    well = tone(SLATE, -.45 + .4 * rings(rng, rr / 1.6, 60)) * np.clip(.55 + .45 * rr / 1.42, 0, 1)[..., None]
    rgb = put(rgb, aa(rr, 1.5, px), well)                             # a sunk well under the three wheels
    ring = tone(GILT, np.cos(np.clip((rr - 1.5) / .09, -1, 1) * np.pi / 2) * 1.1 - .3 + .3 * (Y - X) / np.maximum(rr, .01))
    rgb = put(rgb, aa(np.abs(rr - 1.5), .09, px), ring)
    for sx in (-2.4, 2.4):
        for sy in (-1.9, 1.9):
            rgb = screw(rgb, np.hypot(X - sx, Y - sy), .12, px, X - sx + Y - sy)
    for sx in (-3.2, 3.2):
        for sy in (-.36, .36):
            rgb = screw(rgb, np.hypot(X - sx, Y - sy), .07, px, X - sx - Y + sy)
    return finish(rng, rgb)


def leather(seed):
    rng = np.random.default_rng(SEED + seed)
    h, w = 64, 128
    _, v = grid(h, w)
    fine = box(box(rng.normal(size=(h, w)), 1, 0), 1, 1)
    coarse = box(box(rng.normal(size=(h, w)), 3, 0), 3, 1)
    grain = .6 * fine / fine.std() + .7 * coarse / coarse.std()
    rgb = np.array((34, 28, 26), float) + 10 * grain[..., None]
    rgb = put(rgb, aa(np.abs(grain), .14, .12) * .65, (13, 11, 10))   # creases between the pebbles
    return finish(rng, rgb * (1.2 - .35 * v)[..., None])


def arm(seed, length):
    """An arm's face: u across it, v from the bearing down to the base."""
    rng = np.random.default_rng(SEED + seed)
    h, w = 256, 64
    u, v = grid(h, w)
    X, Y, px = u - .5, (v - .5) * length / .25, 1 / w
    rgb = tone(BRASS, .22 * streaks(rng, h, w, 0))
    rim = np.minimum(u, 1 - u)
    rgb = put(rgb, aa(rim, .10, px), BRASS['hi'])
    rgb = put(rgb, aa(u, .10, px) * .4, BRASS['lo'])
    rgb = put(rgb, aa(np.abs(rim - .115), .016, px), BRASS['lo'])
    for centre, half in ((-2.75, 2.15), (3.0, 2.3)):                  # two long sunk panels
        d = np.hypot(X, np.maximum(np.abs(Y - centre) - (half - .2), 0))
        rgb = put(rgb, aa(d, .275, px), BRASS['hi'])
        rgb = put(rgb, aa(d, .23, px), DEEP)
        rgb = put(rgb, aa(d, .20, px), tone(BRASS, -.75 - 1.2 * X) * .55)
    rgb = screw(rgb, np.hypot(X, Y - 6.4), .16, px, X + Y - 6.4)
    return finish(rng, rgb)


def cap(seed):
    """The round cover over an arm's bearing."""
    rng = np.random.default_rng(SEED + seed)
    size = 128
    x, y, r, th, px = polar(size)
    lit = (y - x) / np.maximum(r, .01)
    rgb = tone(BRASS, .4 * rings(rng, r, size // 2))
    rgb = put(rgb, aa(-r, -.74, px), tone(GILT, np.cos(np.clip((r - .87) / .13, -1, 1) * np.pi / 2) * 1.1 - .3 + .3 * lit))
    rgb = put(rgb, aa(np.abs(r - .71), .03, px), DEEP)
    rgb = put(rgb, aa(r, .34, px), DEEP)
    rgb = put(rgb, aa(r, .30, px), tone(STEEL, .5 - r / .3 + .3 * lit))
    rgb = put(rgb, aa(r, .26, px) * aa(np.abs(y), .04, px), STEEL['lo'])
    return finish(rng, rgb)


def plain(pal, seed):
    rng = np.random.default_rng(SEED + seed)
    return finish(rng, tone(pal, .18 * streaks(rng, 64, 64, 1)))


def build(radii=(3.0, 2.25, 1.55), top=(3.9, 3.0), arm_length=3.62):
    """name -> pixels. The ring radii, the base's top and the arms' length keep round things round."""
    out = {
        'bandout': band(BRASS, radii[0], 'slot', 1),
        'bandmid': band(STEEL, radii[1], 'holes', 2),
        'bandin': band(GILT, radii[2], 'slot', 3, 32),      # the small ring: fewer texels, as it is drawn smaller
        'geara': gear(BRASS, 24, 6, 256, 4),
        'gearb': gear(STEEL, 20, 5, 128, 5),
        'gearc': gear(BRASS, 16, 4, 64, 13),                # the small wheels behind the balance
        'geard': gear(STEEL, 14, 4, 64, 14),
        'balwheel': balance(6),
        'dialface': dial(7),
        'plate': plate(8, *top),
        'leather': leather(9),
        'armface': arm(10, arm_length),
        'bearcap': cap(11),
        'brass': plain(BRASS, 12),
    }
    SIZES.update({name: (pixels.shape[1], pixels.shape[0]) for name, pixels in out.items()})
    return out


if __name__ == '__main__':                 # a contact sheet, holes shown in magenta: python3 textures.py sheet.png
    import sys
    from PIL import Image
    made = build()
    sheet = Image.new('RGB', (1040, 800), (40, 40, 48))
    x = y = row = 8
    for name, pixels in made.items():
        image = Image.fromarray(np.where(pixels[..., 3:] > 0, pixels[..., :3], (255, 0, 255)).astype(np.uint8))
        if x + image.width > 1032:
            x, y = 8, y + row + 8
            row = 0
        sheet.paste(image, (x, y))
        x, row = x + image.width + 8, max(row, image.height)
    sheet.save(sys.argv[1])
