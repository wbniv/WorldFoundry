"""Cloudgate Gompa's material atlas: one 512 x 512 page of 64-pixel tiles, one tile per colour key.
Original procedural art (plan: a handcrafted model village)."""
import math
import random

COLORS = {
    'rock': (118, 114, 112), 'rockdark': (86, 84, 88), 'earth': (150, 128, 90), 'snow': (240, 244, 250),
    'white': (234, 228, 212), 'wallshade': (206, 200, 186), 'red': (160, 36, 32), 'darkred': (112, 28, 28),
    'gold': (222, 170, 58), 'wood': (104, 68, 44), 'darkwood': (60, 40, 30), 'stone': (170, 164, 150),
    'court': (200, 184, 150), 'cream': (242, 232, 204), 'dark': (34, 30, 30), 'glow': (255, 196, 110),
    'yak': (46, 36, 32), 'yakpale': (96, 74, 58), 'horn': (222, 214, 190), 'bell': (214, 160, 50),
    'blue': (50, 92, 170), 'green': (46, 130, 84), 'plum': (120, 52, 98), 'yellow': (232, 186, 52),
    'skin': (222, 178, 140), 'black': (22, 20, 20), 'orange': (232, 130, 40), 'brass': (178, 136, 66),
    'cloud': (246, 248, 252), 'sky': (150, 190, 232), 'snowflake': (255, 255, 255), 'water': (170, 210, 235),
    'roofred': (130, 40, 34), 'vulture': (58, 46, 40), 'linen': (230, 224, 205), 'foam': (232, 242, 250),
    'flagblue': (46, 112, 210), 'flagwhite': (238, 238, 232), 'flagred': (196, 50, 44),
    'flaggreen': (64, 143, 80), 'flagyellow': (228, 181, 44),
    'rubble-step': (170, 164, 150), 'foliage-red': (143, 77, 56), 'robe': (255, 255, 255),
}
TILE = 64
SIZE = 512
KEYS = list(COLORS)
assert len(KEYS) <= (SIZE // TILE) ** 2


def _shade(key, x, y, rng):
    s = rng.uniform(.95, 1.04)
    if key in ('rock', 'rockdark', 'earth'):
        s *= .85 + .2 * abs(math.sin(x * .13 + math.sin(y * .21) * 2.4)) * (1 if (x // 9 + y // 7) % 2 else .9)
    elif key in ('white', 'wallshade'):
        s *= .97 + .03 * math.sin(x * .11 + math.sin(y * .07) * 2)
    elif key in ('stone', 'court'):
        row = y // 16
        off = (x + (row % 2) * 16) % 32
        if y % 16 == 0 or off == 0:
            s *= .76
    elif key in ('wood', 'darkwood'):
        s *= .9 + .1 * math.sin(y * .5 + .6 * math.sin(x * .15))
    elif key in ('gold', 'roofred'):
        s *= .62 if y % 10 < 2 else .92 + .12 * math.cos((x + (y // 10) * 5) * .52)
    elif key in ('yak', 'yakpale'):
        s *= .8 + .35 * abs(math.sin(x * .7 + y * .21))
    elif key in ('cloud', 'snow'):
        s *= .93 + .07 * math.sin(x * .2 + y * .3)
    return s


def pixels():
    rng = random.Random(2603)
    image = [0.0] * (SIZE * SIZE * 4)
    for index, (key, rgb) in enumerate(COLORS.items()):
        left, bottom = index % 8 * TILE, index // 8 * TILE
        for y in range(TILE):
            for x in range(TILE):
                s = _shade(key, x, y, rng)
                pos = ((bottom + y) * SIZE + left + x) * 4
                image[pos:pos + 4] = [min(1.0, c * s / 255) for c in rgb] + [1.0]
    return image


def uv_material(key, u, v):
    i = KEYS.index(key)
    return (i % 8 + .04 + .92 * u) / 8, (i // 8 + .04 + .92 * v) / 8
