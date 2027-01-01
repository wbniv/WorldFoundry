"""Marigold Plaza texture catalogue: every source map, the engine cell it is packed into, whether it tiles, its UV grid
and the models that use it. One source of truth for the plan's catalogue table (docs/plans/2026-12-12-mexican-cuckoo-village/
build_catalogue.py) and, later, the level's pack script.

Budget: a one-room level keeps every texture in its perm page. textile-rs doubles it from -permpage* up to 4096 x 4096
until everything fits (wftools/textile-rs/src/main.rs); the engine's default perm slot limit is 2048 x 2048, cast1's
measured 16 MiB per-level budget (docs/level-building.md). This allocation starts inside 2048 x 2048: 64 cells of
256 x 256, of which it uses the number cells() prints. A larger page is the plan's open question, to measure on cast1.
The source maps are Codex's images (about 1024 to 1536 px); the pack script downsamples each into its cell.
"""

# name: (cell w, cell h in the engine page, tiles?, UV grid, palette note, models)
PAGES = {
    'plaster-terracotta': (256, 256, True, '1 x 1', 'terracotta #a44834', 'houses (casa, casona), clock house walls'),
    'plaster-ochre': (256, 256, True, '1 x 1', 'ochre, sand #d99b76', 'houses, tiendas'),
    'plaster-cobalt': (256, 256, True, '1 x 1', 'cobalt, violet #635a94', 'houses'),
    'plaster-rose': (256, 256, True, '1 x 1', 'rose, coral #e18058', 'houses, tiendas'),
    'plaster-turquoise': (256, 256, True, '1 x 1', 'turquoise #3aa0c8', 'houses, lookout'),
    'stone-cantera': (256, 256, True, '1 x 1', 'cream #f1c397', 'arches, piers, portales, steps, stair, fountain, lookout, window surrounds'),
    'roof-tiles': (256, 256, True, '1 x 1', 'terracotta, oxblood #6f3228', 'every roof, cupolas, portal roofs'),
    'cobbles': (256, 256, True, '1 x 1', 'cream, sand', 'the square'),
    'earth': (256, 256, True, '1 x 1', 'oxblood, sand', 'lanes, ground'),
    'hill-grass': (256, 256, True, '1 x 1', 'dry gold-green', 'the hillside'),
    'timber': (256, 256, True, '1 x 1', 'brown, faded turquoise', 'doors, hatch doors, dock, canoe, balconies'),
    'marigold-mass': (256, 256, True, '1 x 1', 'marigold #f29a1d', 'marigold mounds and planters, ofrenda arches, petal path'),
    'water': (256, 256, True, '1 x 1', 'violet, teal', 'lake (one face), fountain sheets (moving layers, not scrolled UVs)'),
    'doors-windows': (512, 512, False, '2 x 2', 'timber, cream', 'every house: door, window unlit and lit (UV swap), shop window'),
    'flowers': (512, 512, False, '2 x 2, black key', 'magenta #c2337a, marigold', 'flower clusters on walls, balconies and pots (cutout cards)'),
    'papel-picado': (0, 0, False, '4 x 2 sheet, black key (source only)', 'all accents', 'source of papel-picado-strip; not packed itself'),
    'papel-picado-strip': (1024, 128, False, '1 x 8 strip: design by u, v = 0 cord to 1 tip; black = holes (alpha cutout)', 'all accents',
                           'papel picado strings: 5 strings, one coarse mesh each on the fin deformer (re-cut by slice_papel_picado.py)'),
    'pennants-tricolour': (512, 128, False, '1 x 3 strip: panel by u, v = 0 hem (cord) to 1 tip', 'green, white, red',
                           'Independence bunting: 2 strings of triangular pennants (seasonal)'),
    'ofrenda': (512, 512, False, '2 x 2', 'cream, orange, purple', 'the seasonal ofrenda tables'),
    'candles': (512, 512, False, '2 x 2, black key', 'cream, gold', 'candles, the two flame shapes, glow halo'),
    'clock-parts': (512, 512, False, '2 x 2, black key', 'blue-black, gold', 'hour and minute hands, day-night aperture discs'),
    'dial-face': (512, 512, False, '1 x 1, numerals composited', 'cream, gold, marigold', 'the dial (Roman numerals by compose_dial.py)'),
    'xolo': (512, 512, False, '2 x 2, black key', 'slate grey, marigold', 'the Xoloitzcuintli (default hour animal)'),
    'hummingbird': (512, 512, False, '2 x 2, black key', 'emerald, magenta', 'the hummingbird (bird alternative; takes the xolo cell if chosen)'),
    'mariachi': (512, 512, False, '2 x 2', 'black, silver, bone', 'guitarist, violinist, trumpeter'),
    'catrina': (512, 512, False, '2 x 2', 'magenta, purple, bone', 'the catrina dancer'),
    'instruments': (512, 512, False, '2 x 2', 'honey wood, brass', 'guitar, violin, trumpet'),
    'sky-panorama': (768, 256, False, 'panorama, 3:1 band', 'warm sky, pine, blue cones', 'the skydome (day; night and twilight tinted from it by sky_dome.py)'),
}
ALTERNATIVES = {'hummingbird'}     # not counted in the budget: it replaces the xolo cell only if Will picks the bird


def cells(names=None):
    """Area in 256 x 256 cells (a 1024 x 128 strip is two)."""
    return sum(w * h / 65536 for n, (w, h, *_rest) in PAGES.items()
               if n not in ALTERNATIVES and (names is None or n in names))


if __name__ == '__main__':
    print(f'{len(PAGES)} maps ({len(ALTERNATIVES)} alternative); {cells():g} of 64 cells of 256 x 256 in a 2048 x 2048 perm page')
