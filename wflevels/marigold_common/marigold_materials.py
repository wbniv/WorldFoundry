"""Marigold kit: what the surfaces are made of, for both villages (no bpy).

Two kinds of key. A texture map (MAPS) is one of Codex's pictures in textures/src, cooked at the size given here; the
tiling ones are laid at their real size (TILING) by marigold_mesh.Mesh.poly. A flat tone (COLORS) is one 64-pixel tile
of a 512 x 512 atlas, for parts with no picture: the clock's ink and gold, the niche, pine needles.
Plan docs/plans/2026-12-12-mexican-cuckoo-village.md, "Models and texture maps" (the 4096 x 4096 page plan).
"""
import random

COLORS = {
    'gold': (214, 182, 96), 'bone': (240, 234, 220), 'pine': (52, 92, 66), 'trunk': (112, 78, 56),
    # The clock. Ink is never pure black: the cook turns (0, 0, 0) into the transparent key.
    'ink': (29, 26, 34), 'niche': (48, 34, 36), 'glint': (250, 214, 190),
    'star-pink': (226, 62, 128), 'star-blue': (52, 150, 196), 'star-gold': (246, 184, 52), 'star-green': (112, 176, 72),
}
TILE = 64
SIZE = 512
KEYS = list(COLORS)
assert len(KEYS) <= (SIZE // TILE) ** 2

# Tiling map -> the metres one copy covers.
TILING = {'plaster-terracotta': 5.0, 'plaster-ochre': 5.0, 'plaster-cobalt': 5.0, 'plaster-rose': 5.0, 'plaster-turquoise': 5.0,
          'stone-cantera': 2.4, 'roof-tiles': 2.1, 'cobbles': 3.0, 'earth': 5.0, 'hill-grass': 6.0, 'timber': 1.5,
          'marigold-mass': 1.2, 'water': 12.0}
GROUND = ('cobbles', 'earth', 'hill-grass', 'water')                # laid from above
# Map -> (width, height) in the cooked page.
MAPS = {**{k: (512, 512) for k in TILING}, 'doors-windows': (1024, 1024), 'dial-face': (1024, 1024), 'clock-parts': (1024, 1024),
        'flowers': (1024, 1024), 'candles': (512, 512), 'papel-picado-strip': (2048, 256), 'pennants-tricolour': (1024, 256),
        'ofrenda': (1024, 1024)}
# Sampled at lower resolution far away, on textile's mip-safe page, which has no transparent key.
MIPMAPPED = (*TILING, 'doors-windows', 'dial-face')
CUTOUT = ('clock-parts', 'flowers', 'candles', 'papel-picado-strip')                     # black is a hole
GLOWING = ('dial-face', 'clock-parts', 'papel-picado-strip', 'pennants-tricolour')        # keep their colours at night
LOOSE = ('flowers', 'candles', 'papel-picado-strip', 'pennants-tricolour')                # single sheets, seen from both sides
# A picture or a tone used a second way: what it is drawn from, and how.
SPECIAL = {'lit-windows': dict(source='doors-windows', glowing=True), 'flame': dict(source='candles', glowing=True, cutout=True, loose=True),
           'spray': dict(source='water', opacity=.42, loose=True), 'glow': dict(source='candles', glowing=True, cutout=True, loose=True, opacity=.35)}


def look(key):
    """How a key is drawn: its picture (None for a flat tone), its own tone, and the exporter's material flags."""
    way = SPECIAL.get(key, {})
    source = way.get('source', key if key in MAPS else None)
    return dict(source=source, tone=way.get('tone'), glowing=way.get('glowing', key in GLOWING), cutout=way.get('cutout', key in CUTOUT),
                loose=way.get('loose', key in LOOSE), opacity=way.get('opacity'))


def map_image(textures, key):
    """A map at its cooked size, as a PIL image. A map with holes is never filtered: a filter blends the holes' black
    with the cloth, and the blend draws as a dark fringe (Phase 0, item 1)."""
    from PIL import Image, ImageOps
    im = Image.open(textures / f'{key}.png').convert('RGB')
    if key == 'water':                                       # its sunset purple, taken to the blue of the lake in the sky's picture
        blue = ImageOps.colorize(ImageOps.grayscale(im), (16, 84, 138), (150, 214, 226), mid=(40, 132, 182), midpoint=104)
        im = Image.blend(im, blue, .82)
    if key == 'candles':                                     # the halo's dim rim would darken what is behind it: a hole there
        box = tuple(round(f * n) for f, n in zip((.525, .525, .965, .965), (*im.size, *im.size)))
        halo = im.crop(box)
        im.paste(Image.composite(halo, Image.new('RGB', halo.size), halo.getchannel('R').point(lambda v: 255 * (v > 150))), box)
    return im.resize(MAPS[key], Image.NEAREST if key in CUTOUT else Image.LANCZOS)


def pixels():
    rng = random.Random(20261212)
    image = [0.0] * (SIZE * SIZE * 4)
    for index, rgb in enumerate(COLORS.values()):
        left, bottom = index % 8 * TILE, index // 8 * TILE
        for y in range(TILE):
            for x in range(TILE):
                s = rng.uniform(.97, 1.02)
                pos = ((bottom + y) * SIZE + left + x) * 4
                image[pos:pos + 4] = [min(1.0, c * s / 255) for c in rgb] + [1.0]
    return image


def uv_material(key, u, v):
    i = KEYS.index(key)
    return (i % 8 + .06 + .88 * u) / 8, (i // 8 + .06 + .88 * v) / 8


# The modelled figures have their own texture coordinates, on the cast's own atlas; every other model's faces name theirs.
CAST = ('Performer', 'Xolo')


def material_for(name):
    return 'cast' if name.startswith(CAST) else 'maps'
