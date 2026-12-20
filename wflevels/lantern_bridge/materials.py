"""Paint Lantern Bridge's deterministic material atlas: whitewash, dark tiles, stone, lattice, lacquer, scales.

One 512 x 512 page of 64-pixel tiles, one tile per colour key; town.py names faces by key and generate.py maps
each face into its key's tile. Original procedural art (plan D1: a handcrafted diorama).
"""
import math
import random

COLORS = {
    'white': (232, 228, 214), 'wallshade': (205, 202, 190), 'tile': (58, 62, 68), 'ridge': (40, 43, 48),
    'stone': (150, 150, 142), 'quay': (128, 126, 118), 'pave': (170, 164, 150), 'square': (186, 176, 156),
    'wood': (108, 70, 44), 'darkwood': (64, 42, 30), 'lattice': (70, 48, 34), 'paper': (226, 210, 170),
    'red': (176, 38, 34), 'gold': (214, 166, 58), 'green': (46, 132, 84), 'jade': (92, 176, 120),
    'cream': (240, 230, 200), 'dark': (34, 32, 32), 'water': (66, 104, 104), 'poolwater': (52, 96, 102),
    'ripple': (150, 186, 180), 'glow': (255, 196, 110), 'blue': (52, 92, 168), 'plum': (122, 52, 98),
    'yellow': (232, 186, 52), 'skin': (222, 178, 140), 'black': (22, 20, 20), 'twig': (102, 79, 53),
    'bark': (92, 72, 56), 'lionred': (196, 44, 40), 'liongold': (226, 172, 48), 'pants': (236, 220, 170),
    'orange': (236, 132, 40), 'pearl': (246, 226, 150), 'earth': (122, 112, 90), 'fringe': (250, 240, 220),
    'canopy': (40, 40, 44), 'reflect': (255, 170, 80), 'grass': (96, 128, 70), 'brass': (178, 136, 66),
    'limestone': (196, 190, 172), 'ashlar': (165, 161, 149), 'walkway': (166, 159, 140),
}
TILE = 64
SIZE = 512
KEYS = list(COLORS)
assert len(KEYS) <= (SIZE // TILE) ** 2


def _shade(key, x, y, rng):
    s = rng.uniform(.95, 1.04)
    if key in ('white', 'wallshade'):
        s *= .97 + .03 * math.sin(x * .11 + math.sin(y * .07) * 2) - (.05 if y < 6 else 0)
    elif key in ('tile', 'ridge'):
        s *= .62 if y % 10 < 2 else .92 + .12 * math.cos((x + (y // 10) * 5) * .52)
    elif key in ('stone', 'quay', 'pave', 'square'):
        row = y // 16
        off = (x + (row % 2) * 16) % 32
        if y % 16 == 0 or off == 0:
            s *= .74
    elif key == 'walkway':
        # Longitudinal seams and one transverse joint per deck panel.
        if x % 16 == 0 or y < 4:
            s *= .78
    elif key in ('wood', 'darkwood'):
        s *= .9 + .1 * math.sin(y * .5 + .6 * math.sin(x * .15))
    elif key == 'lattice':
        if x % 16 < 3 or y % 16 < 3 or (x + y) % 22 < 2:
            return 1.0
        return 2.6                              # the paper between the bars glows warmer than the frame
    elif key in ('green', 'jade'):
        cell = ((x // 8) + (y // 8) % 2 * .5)
        s *= .82 + .22 * abs(math.sin(cell * 1.7 + y * .2))
    elif key in ('water', 'poolwater'):
        s *= .93 + .1 * math.sin(.18 * x + .5 * y + math.sin(x * .3))
    elif key in ('bark', 'twig'):
        # Narrow grooves wander along the trunk without changing the atlas layout.
        grain = x + 1.4 * math.sin(.11*y + .35*x) + .6 * math.sin(.23*y - .16*x)
        s *= .98 + .22 * math.sin(.82*grain) + .12 * math.sin(2.1*grain)
        if math.cos(.82*grain) > .89:
            s *= .63
    elif key in ('lionred', 'liongold'):
        s *= .9 + .1 * math.sin(y * .8)
    return s


def pixels():
    rng = random.Random(2112)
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
