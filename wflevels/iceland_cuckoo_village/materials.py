"""Yule Lads' Cove grey-box palette: one 512 x 512 atlas of flat 64-pixel tiles, one tile per colour key.

scene.py names faces by key and generate.py maps each face into its key's tile. Grey-box colours only, chosen so
the parts read apart (turf, basalt, timber, the dial's cream, each lad's robe); final art is plan build step 4.
"""
import random

COLORS = {
    'grass': (104, 140, 72), 'turf': (86, 120, 60), 'basalt': (58, 58, 62), 'sand': (46, 44, 46),
    'lane': (150, 140, 120), 'sea': (52, 92, 110), 'stream': (90, 140, 160), 'foam': (206, 222, 228),
    'cliff': (72, 70, 74), 'smoke': (226, 228, 230), 'ridge': (92, 96, 100), 'timber': (60, 46, 38), 'gable': (150, 52, 40),
    'dial': (244, 236, 214), 'dark': (24, 22, 22), 'gold': (206, 164, 64), 'niche': (30, 26, 24),
    'gate': (168, 60, 44), 'window': (36, 40, 52), 'glow': (255, 204, 120), 'wall': (196, 186, 166),
    'tar': (44, 40, 40), 'church': (236, 236, 228), 'wood': (124, 92, 60), 'boat': (176, 56, 44),
    'white': (240, 240, 236), 'orange': (236, 120, 36), 'black': (20, 20, 22), 'skin': (226, 184, 150),
    'wool': (226, 220, 206), 'oat': (196, 176, 136), 'iron': (110, 112, 118), 'tin': (180, 184, 190),
    'candle': (250, 238, 200),
    # the lads' robes, one each
    'slate': (96, 108, 124), 'moss': (110, 130, 70), 'rust': (170, 84, 48), 'heather': (150, 110, 160),
    'peat': (100, 74, 54), 'indigo': (60, 70, 140), 'oxblood': (120, 30, 36), 'mustard': (210, 168, 50),
    'teal': (40, 130, 130), 'sky': (120, 170, 210), 'plum': (110, 50, 90), 'pine': (40, 90, 60),
    'cream': (236, 226, 196),
}
TILE = 64
SIZE = 512
KEYS = list(COLORS)
assert len(KEYS) <= (SIZE // TILE) ** 2


def pixels():
    rng = random.Random(1213)
    image = [0.0] * (SIZE * SIZE * 4)
    for index, (key, rgb) in enumerate(COLORS.items()):
        left, bottom = index % 8 * TILE, index // 8 * TILE
        for y in range(TILE):
            for x in range(TILE):
                s = rng.uniform(.96, 1.03)
                pos = ((bottom + y) * SIZE + left + x) * 4
                image[pos:pos + 4] = [min(1.0, c * s / 255) for c in rgb] + [1.0]
    return image


def uv_material(key, u, v):
    i = KEYS.index(key)
    return (i % 8 + .06 + .88 * u) / 8, (i // 8 + .06 + .88 * v) / 8


# Which of generate.py's four materials a model gets, by its name: prelit for what stays readable at night (lit
# windows, lamps, the seasonal shoe and the dial with every Numerals style of its labels), double-sided for loose flat faces, translucent
# (layout.SMOKE_OPACITY) for the chimney smoke, the plain lit atlas for everything else.
GLOW = ('Lit', 'Dial', 'Runes', 'Roman', 'LampGlow', 'YuleShoe')
FLAT = ('Water', 'Wave', 'FallStreaks', 'Grass')
SMOKE = ('Smoke',)


def material_for(name):
    """'glow', 'flat', 'smoke' or 'plain' for the model called name."""
    return 'glow' if name.startswith(GLOW) else 'flat' if name.startswith(FLAT) else 'smoke' if name.startswith(SMOKE) \
        else 'plain'
