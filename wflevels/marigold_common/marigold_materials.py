"""Marigold kit: the grey-box palette both villages use: one 512 x 512 atlas of flat 64-pixel tiles, one tile per colour key.

The tones are the plan's grey-box views' (docs/plans/2026-12-12-mexican-cuckoo-village/scene3d.js, TONE), so engine
captures read beside them. No texture maps: those are Phase 4. The dial's cream is exact (no noise) and prelit, so a
capture can find the dial by its colour (capture.py measures its height in the frame).
"""
import random

COLORS = {
    'ground': (196, 188, 172), 'hill': (176, 172, 150), 'pave': (214, 206, 192), 'water': (150, 178, 196),
    'clock': (178, 170, 162), 'roof': (150, 136, 128), 'plaster': (205, 200, 192), 'plaster2': (192, 186, 178),
    'stone': (170, 166, 160), 'dial': (246, 242, 228), 'gold': (214, 182, 96), 'aperture': (120, 160, 200),
    'hatch': (130, 110, 92), 'bay': (92, 82, 80), 'figure': (60, 58, 66), 'bone': (240, 234, 220),
    'timber': (140, 112, 84), 'ridge': (150, 156, 132), 'slope': (164, 162, 138),
    # Phase 2, the clock. Ink is never pure black: the cook turns (0, 0, 0) into the transparent key.
    'ink': (29, 26, 34), 'niche': (48, 34, 36), 'day': (126, 190, 226), 'sun': (242, 168, 44), 'night': (38, 44, 84),
    'moon': (238, 234, 214), 'xolo': (118, 122, 138), 'marigold': (244, 150, 28),
}
EXACT = ('dial',)                # no noise: the capture's colour key
TILE = 64
SIZE = 512
KEYS = list(COLORS)
assert len(KEYS) <= (SIZE // TILE) ** 2


def pixels():
    rng = random.Random(20261212)
    image = [0.0] * (SIZE * SIZE * 4)
    for index, (key, rgb) in enumerate(COLORS.items()):
        left, bottom = index % 8 * TILE, index // 8 * TILE
        for y in range(TILE):
            for x in range(TILE):
                s = 1.0 if key in EXACT else rng.uniform(.97, 1.02)
                pos = ((bottom + y) * SIZE + left + x) * 4
                image[pos:pos + 4] = [min(1.0, c * s / 255) for c in rgb] + [1.0]
    return image


def uv_material(key, u, v):
    i = KEYS.index(key)
    return (i % 8 + .06 + .88 * u) / 8, (i // 8 + .06 + .88 * v) / 8


# Which material a model gets, by name: prelit for the dial (it stays readable at night; HOWTO, and its colour is the
# capture's key), double-sided for models of loose flat faces (the backdrop sheets), the plain lit atlas otherwise.
GLOW = ('Dial',)
FLAT = ('Backdrop',)
CAST = ('Performer', 'Xolo')    # the modelled figures, with their own texture coordinates on the cast's atlas


def material_for(name):
    return 'cast' if name.startswith(CAST) else 'glow' if name.startswith(GLOW) else 'flat' if name.startswith(FLAT) else 'plain'
