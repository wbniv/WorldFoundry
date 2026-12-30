"""The tourbillon's unlit textures, for the runtime lighting study: flat colour, and relief to light it by.

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phase 1. textures.py and the Codex pictures paint the
light in; here a texel's colour is its material's colour and a little grain, and every bevel, groove, screw and
jewel is a height instead. The cut-outs are textures.py's own, so the faces and corners in joints.py still fit.

    flat, relief = build()          # name -> (rows, columns, 4) and (rows, columns, 3) uint8, top row first
    python3 metal.py sheet.png      # a contact sheet: flat colour above, relief below

Relief is worked out along u and v: red and green carry minus the slope, neutral 132 (the middle of a five-bit step)
and 120 a unit, and blue is how much the surface shines. The metal shader wants it in the frame of the brushing
instead, which every corner of the mesh carries: along_grain() turns it.
"""
from __future__ import annotations

import numpy as np

import textures
from textures import BLUED, BRASS, CREAM, GILT, INK, RUBY, SLATE, STEEL, TAU, aa, box, grid, polar, rings, streaks

SEED = 25122027
GRAIN = .035                       # how far brushing moves a colour: about one five-bit step
NEUTRAL, SCALE = 132, 120
LEATHER = (34, 28, 26)


class Tile:
    """Colour, height and shine over one texture. Heights and distances share a unit; px is one texel of it,
    and step is a texel's width and height, which differ where a picture is stretched over its face."""

    def __init__(self, solid, colour, px, grain=None, shine=1.0, wrap=False, step=None):
        h, w = solid.shape
        self.solid, self.px, self.wrap = solid, px, wrap
        self.rgb = np.broadcast_to(np.asarray(colour, float), (h, w, 3)).copy()
        self.grain = np.zeros((h, w)) if grain is None else np.asarray(grain, float)
        self.height, self.shine = np.zeros((h, w)), np.full((h, w), float(shine))
        self.step = step or (px, px)

    def paint(self, amount, colour, shine=None):
        self.rgb = textures.put(self.rgb, amount, colour)
        if shine is not None:
            m = np.clip(np.asarray(amount, float), 0, 1)
            self.shine = self.shine * (1 - m) + shine * m

    def chamfer(self, d, width, slope=.6):
        """Fall away over the last `width` before d reaches 0 (d grows inward from an edge)."""
        self.height = np.minimum(self.height, -slope * np.clip(width - d, 0, width))

    def groove(self, d, width, slope=.7):
        """A V cut along d = 0."""
        self.height -= slope * np.clip(width - np.abs(d), 0, None)

    def dome(self, d, r, slope=.9):
        """A shallow round cap of radius r, as steep as `slope` at its edge."""
        self.height += slope * r / 2 * (1 - np.clip(d / r, 0, 1) ** 2)

    def hoop(self, d, half, slope=.9):
        """A half-round ridge along d = 0."""
        self.dome(np.abs(d), half, slope)

    def screw(self, d, r, across):
        self.paint(aa(d, r, self.px), GILT['mid'], 1)
        self.groove(d - r * 1.15, r * .3)
        self.dome(d, r, .6)
        self.height -= .5 * np.clip(r * .25 - np.abs(across), 0, None) * (d < r * .9)

    def cut_edges(self, texels):
        """A small bevel round every hole."""
        soft = self.solid.astype(float)
        for axis in (0, 1):
            soft = box(soft, texels, axis)
        self.height -= .9 * texels * self.px * (1 - np.clip(2 * soft - 1, 0, 1)) * self.solid

    def pixels(self, rng):
        h, w = self.solid.shape
        rgb = self.rgb * (1 + GRAIN * np.clip(self.grain, -2, 2))[..., None] + rng.uniform(-2.5, 2.5, (h, w))[..., None]
        flat = np.empty((h, w, 4), np.uint8)
        flat[..., :3], flat[..., 3] = np.clip(np.rint(rgb), 9, 255), 255
        flat[~self.solid] = 0
        pad = ((1, 1), (1, 1))
        z = np.pad(np.pad(self.height, (pad[0], (0, 0)), 'edge'), ((0, 0), pad[1]), 'wrap' if self.wrap else 'edge')
        slopes = np.stack([z[1:-1, :-2] - z[1:-1, 2:], z[:-2, 1:-1] - z[2:, 1:-1]], -1) / (2 * np.array(self.step))
        # Red and green carry minus the slope along u and v, so adding them to the normal tips it downhill.
        relief = np.empty((h, w, 3), np.uint8)
        relief[..., :2] = np.clip(np.rint(NEUTRAL + SCALE * np.clip(slopes, -1, .96)), 0, 255)   # no dither: it only roughened highlights
        relief[..., 2] = np.clip(np.rint(248 * self.shine), 0, 248)
        relief[~self.solid] = (NEUTRAL, NEUTRAL, 0)
        return flat, relief


def along_grain(relief, way):
    """The same relief with red along the brushing and green across it, as the METL shader reads it (docs/howto/shaders.md).

    `way` is how the picture is brushed (generate.py, GRAIN). Each corner's grain is normal x w, where w is the direction
    across the brushing that the picture itself fixes: down its rows, along them, or outward from its middle. So `across`
    is minus w on either face of a part, and only the sense along the grain turns over with a mirrored picture."""
    h, w = relief.shape[:2]
    tilt = (relief[..., :2].astype(float) - NEUTRAL) / SCALE
    if way == 'centre':
        x, y = np.meshgrid(np.arange(w) - (w - 1) / 2, np.arange(h) - (h - 1) / 2)
        r = np.maximum(np.hypot(x, y), 1e-6)
        wx, wy = x / r, y / r
    else:
        wx, wy = (1., 0.) if way == 'up' else (0., 1.)
    turned = np.stack([tilt[..., 0] * wy - tilt[..., 1] * wx, -(tilt[..., 0] * wx + tilt[..., 1] * wy)], -1)
    out = relief.copy()
    out[..., :2] = np.clip(np.rint(NEUTRAL + SCALE * turned), 0, 255)
    return out


def band(solid, pal, radius, style, rng):
    h, w = solid.shape
    aspect = TAU * radius / 8 / textures.BAND_WIDTH
    u, v = grid(h, w)
    X, Xw, Y = (u - .5) * aspect, ((u + .5) % 1 - .5) * aspect, v - .5
    t = Tile(solid, pal['mid'], 1 / h, streaks(rng, h, w, 1), wrap=True, step=(aspect / w, 1 / h))
    rim = np.minimum(v, 1 - v)
    t.chamfer(rim, .10)
    reach = aspect / 2 - .78
    if style == 'slot':
        t.chamfer(np.hypot(np.maximum(np.abs(X) - (reach - .17), 0), Y) - .17, .075)
    else:
        pitch = 2 * reach / 5
        t.chamfer(np.min([np.hypot(X - (k - 2) * pitch, Y) for k in range(5)], axis=0) - .15, .075)
        for k in range(11):
            for side in (-.3, .3):
                t.height -= .8 * np.clip(.045 - np.hypot(X - (k - 5) * pitch / 2, Y - side), 0, None)
    t.groove(rim - .115, .02)
    for side in (-1, 1):
        t.screw(np.hypot(Xw - side * .58, Y), .07, Xw - side * .58 + Y)
    jewel(t, np.hypot(Xw, Y), .34, .24, .19)
    return t


def jewel(t, d, outer, inner, stone):
    """A ruby dome in a gold setting."""
    t.paint(aa(d, outer, t.px), GILT['mid'], 1)
    t.hoop(d - (outer + inner) / 2, (outer - inner) / 2)
    t.paint(aa(d, inner, t.px), RUBY, 1)
    t.groove(d - (inner + stone) / 2, (inner - stone) / 2)
    t.dome(d, stone, .95)


def gear(solid, pal, rng):
    size = solid.shape[0]
    x, y, r, th, px = polar(size)
    t = Tile(solid, pal['mid'], px, rings(rng, r, size // 2))
    t.cut_edges(max(1, size // 64))
    t.groove(r - .68, max(.012, 1.5 * px))
    t.groove(r - .80, max(.012, 1.5 * px))
    t.paint(aa(r, .06, px), STEEL['mid'], 1)
    t.dome(r, .11, .8)
    return t


def balance(solid, rng):
    size = solid.shape[0]
    x, y, r, th, px = polar(size)
    spoke = np.zeros(r.shape, bool)
    for k in range(3):
        a = th - TAU * (k / 3 + .25)
        spoke |= (np.cos(a) > 0) & (np.abs(r * np.sin(a)) < .04 + .03 * (1 - r)) & (r < .85)
    spring = solid & (r >= .17) & (r <= .60) & ~spoke                  # the hairspring is what is left between the spokes
    t = Tile(solid, GILT['mid'], px, rings(rng, r, size // 2))
    t.paint(spring, BLUED['mid'], 1)
    t.grain[spring] = 0
    t.cut_edges(2)
    jewel(t, r, .15, .085, .07)
    return t


def dial(solid, rng):
    size = solid.shape[0]
    x, y, r, th, px = polar(size)
    t = Tile(solid, CREAM, px, rings(rng, r, size // 2), shine=.5)
    t.paint(aa(np.abs(r - .80), .006, px) * .8, INK, 0)
    minute = np.abs(((th * 60 / TAU) + .5) % 1 - .5) * TAU / 60 * r
    t.paint(aa(minute, .006, px) * ((r >= .745) & (r < .80)) * .8, INK, 0)
    hour = np.abs(((th * 12 / TAU) + .5) % 1 - .5) * TAU / 12 * r
    t.paint(aa(hour, .038, px) * ((r >= .49) & (r <= .73)), INK, 0)     # an inked outline, so the hours read in any light
    baton = (r >= .50) & (r <= .72)
    t.paint(aa(hour, .028, px) * baton, GILT['mid'], 1)
    t.height += .7 * np.clip(.028 - hour, 0, None) * baton
    t.paint(aa(-r, -.88, px), GILT['mid'], 1)
    t.hoop(r - .94, .06)
    t.paint(aa(np.abs(r - .885), .008, px), INK, 0)
    return t


def plate(solid, rng, half_x, half_y):
    h, w = solid.shape
    u, v = grid(h, w)
    X, Y, px = (u - .5) * 2 * half_x, (.5 - v) * 2 * half_y, 2 * half_x / w
    t = Tile(solid, SLATE['mid'], px, streaks(rng, h, w, 1, 12), shine=.6, step=(px, 2 * half_y / h))
    edge = np.minimum(half_x - np.abs(X), half_y - np.abs(Y))
    pad = (np.abs(X) > 3.0) & (np.abs(Y) < .55)
    t.paint(np.maximum(aa(edge, .32, px), pad), BRASS['mid'], 1)
    t.chamfer(edge, 2 * px)
    t.height -= .6 * np.clip(2 * px - np.abs(edge - .35), 0, None) * ~pad
    rr = np.hypot(X, Y)
    t.height -= .06 * aa(rr, 1.5, 3 * px)                                # the well
    t.paint(aa(np.abs(rr - 1.5), .09, px), GILT['mid'], 1)
    t.hoop(rr - 1.5, .09)
    for sx in (-2.4, 2.4):
        for sy in (-1.9, 1.9):
            t.screw(np.hypot(X - sx, Y - sy), .12, X - sx + Y - sy)
    for sx in (-3.2, 3.2):
        for sy in (-.36, .36):
            t.screw(np.hypot(X - sx, Y - sy), .07, X - sx - Y + sy)
    return t


def leather(solid, rng):
    h, w = solid.shape
    fine = box(box(rng.normal(size=(h, w)), 1, 0), 1, 1)
    coarse = box(box(rng.normal(size=(h, w)), 3, 0), 3, 1)
    pebble = .6 * fine / fine.std() + .7 * coarse / coarse.std()
    t = Tile(solid, LEATHER, 1 / h, rng.normal(size=(h, w)), shine=.15)
    t.height = .006 * np.clip(np.abs(pebble) / .5, 0, 1)                 # creases where the pebbles meet
    return t


def arm(solid, rng, length):
    h, w = solid.shape
    u, v = grid(h, w)
    X, Y = u - .5, (v - .5) * length / .25
    t = Tile(solid, BRASS['mid'], 1 / w, streaks(rng, h, w, 0), step=(1 / w, length / .25 / h))
    rim = np.minimum(u, 1 - u)
    t.chamfer(rim, .10)
    for centre, half in ((-2.75, 2.15), (3.0, 2.3)):
        d = np.hypot(X, np.maximum(np.abs(Y - centre) - (half - .2), 0))
        t.height = np.minimum(t.height, -.7 * np.clip(.275 - d, 0, .075))   # a sunk panel with sloping sides
    t.screw(np.hypot(X, Y - 6.4), .16, X + Y - 6.4)
    return t


def cap(solid, rng):
    size = solid.shape[0]
    x, y, r, th, px = polar(size)
    t = Tile(solid, BRASS['mid'], px, rings(rng, r, size // 2))
    t.paint(aa(-r, -.74, px), GILT['mid'], 1)
    t.hoop(r - .87, .13)
    t.groove(r - .71, .03)
    t.paint(aa(r, .32, px), STEEL['mid'], 1)
    t.groove(r - .32, .02)
    t.dome(r, .30, .6)
    t.height -= .5 * np.clip(.06 - np.abs(y), 0, None) * (r < .26)
    return t


def build(radii=(3.0, 2.25, 1.55), top=(3.9, 3.0), arm_length=3.62):
    """The same names, sizes, layouts and holes as textures.build()."""
    lit = textures.build(radii, top, arm_length)
    solid = {name: pixels[..., 3] == 255 for name, pixels in lit.items()}
    makers = {
        'bandout': lambda s, g: band(s, BRASS, radii[0], 'slot', g),
        'bandmid': lambda s, g: band(s, STEEL, radii[1], 'holes', g),
        'bandin': lambda s, g: band(s, GILT, radii[2], 'slot', g),
        'geara': lambda s, g: gear(s, BRASS, g), 'gearb': lambda s, g: gear(s, STEEL, g),
        'gearc': lambda s, g: gear(s, BRASS, g), 'geard': lambda s, g: gear(s, STEEL, g),
        'balwheel': balance, 'dialface': dial,
        'plate': lambda s, g: plate(s, g, *top), 'leather': leather,
        'armface': lambda s, g: arm(s, g, arm_length), 'bearcap': cap,
        'brass': lambda s, g: Tile(s, BRASS['mid'], 1 / 64, streaks(g, 64, 64, 1), wrap=True),
    }
    flat, relief = {}, {}
    for n, name in enumerate(lit):
        rng = np.random.default_rng(SEED + n)
        flat[name], relief[name] = makers[name](solid[name], rng).pixels(rng)
    return flat, relief


if __name__ == '__main__':
    import sys
    from PIL import Image
    flat, relief = build()
    sheet = Image.new('RGB', (1040, 1560), (40, 40, 48))
    y = 8
    for made in (flat, relief):
        x = row = 8
        for name, p in made.items():
            image = Image.fromarray(np.where(flat[name][..., 3:] > 0, p[..., :3], (255, 0, 255)).astype(np.uint8))
            if x + image.width > 1032:
                x, y, row = 8, y + row + 8, 0
            sheet.paste(image, (x, y))
            x, row = x + image.width + 8, max(row, image.height)
        y += row + 24
    sheet.crop((0, 0, 1040, min(y, 1560))).save(sys.argv[1])
