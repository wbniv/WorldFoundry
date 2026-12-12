"""The worked example for water.md: a 12 x 3 m canal stretch with its glints and rain rings, and a 1.5 m waterfall.

    scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/water && python3 example_water.py'

Writes example-water.png (three panels: the canal from above with glints and one rain frame, all eight rain frames
overlaid by age, and the waterfall's three simplified streak layers at t = 0 and a quarter period later beside the
brink) and example-water.json (the counts a plan's budget table needs).
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / 'wflevels' / 'clock_common'))
import water as W  # noqa: E402
from clock_mesh import Mesh  # noqa: E402

SEED = 20261212
X0, X1, Y0, Y1 = 0.0, 12.0, 0.0, 3.0
FALL = dict(x=1.0, y=0.0, z0=6.0, z1=0.0, w=1.5)
PERIODS, SPACING, BRINK = (.9, 1.05, 1.2), 2.4, 2.5


def build():
    rng = random.Random(SEED)
    surface, glints = Mesh('Water'), Mesh('WaterGlints')
    surface.face([(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], 'water')
    W.scatter_glints(glints, rng, 24, (X0 + .3, X1 - .3), (Y0 + .2, Y1 - .2), W.GLINT_LIFT)
    rings = [Mesh(f'RainRings{f}') for f in range(8)]
    impacts = W.rain_rings(rings, rng, [((X0 + .3, X1 - .3), (Y0 + .2, Y1 - .2), 30)], .04)
    x0, x1 = FALL['x'] - FALL['w'] / 2, FALL['x'] + FALL['w'] / 2
    layers = []
    for g in range(3):
        m = Mesh(f'FallFast{g}')
        W.streak_layer(m, x0, x1, FALL['y'] - .01 * (g + 1) - .02, FALL['z0'], FALL['z1'] - 2.4, 3, .31, SPACING,
                       shift=(g - 1) * .09)
        layers.append(m)
    return surface, glints, rings, impacts, layers


def draw(path: Path, surface, glints, rings, layers):
    S = 80                                                   # pixels a metre, canal panels
    img = Image.new('RGB', (1440, 900), (246, 244, 238))
    d = ImageDraw.Draw(img)

    def plan(ox, oy, title):
        d.text((ox, oy - 22), title, fill=(30, 30, 30))
        d.rectangle([ox, oy, ox + (X1 - X0) * S, oy + (Y1 - Y0) * S], fill=(56, 94, 101))
        return lambda x, y: (ox + (x - X0) * S, oy + (Y1 - y) * S)

    p = plan(40, 50, 'Canal from above: one water face, 24 glints 3 cm up (pale), rain frame 0 (white)')
    for f in glints.faces:
        pts = [glints.vertices[i] for i in f]
        if all(abs(v[2] - (W.GLINT_LIFT + .005)) < 1e-9 for v in pts):
            d.polygon([p(v[0], v[1]) for v in pts], fill=(150, 190, 190))
    for f in rings[0].faces:
        d.polygon([p(v[0], v[1]) for v in (rings[0].vertices[i] for i in f)], outline=(255, 255, 255))

    p = plan(40, 360, 'All eight rain frames: each impact grows over five frames, then rests (colour = frame)')
    for k, m in enumerate(rings):
        c = (255, 200 - 18 * k, 80 + 20 * k)
        for f in m.faces:
            d.polygon([p(v[0], v[1]) for v in (m.vertices[i] for i in f)], outline=c)

    # the waterfall, front elevation, at t = 0 and t = a quarter of the middle period
    E = 55
    for col, t in enumerate((0.0, PERIODS[1] / 4)):
        ox, oy = 1130 + col * 180, 120
        d.text((ox - 30, oy - 70), f'Waterfall, t = {t:.2f} s', fill=(30, 30, 30))
        d.rectangle([ox - .9 * E, oy, ox + .9 * E, oy + 6 * E], fill=(90, 84, 78))      # the cliff
        shades = ((120, 170, 205), (150, 195, 225), (185, 215, 238))
        for g, m in enumerate(layers):
            dz = W.scroll_offset(t, PERIODS[g], SPACING, g / 3)
            for f, colour in zip(m.faces, m.colors):
                pts = [(ox + (m.vertices[i][0] - FALL['x']) * E, oy + (FALL['z0'] - m.vertices[i][2] - dz) * E)
                       for i in f]
                if min(y for _, y in pts) > oy + 6 * E:
                    continue
                d.polygon([(x, min(y, oy + 6 * E)) for x, y in pts],
                          outline=(255, 255, 255) if colour == 'foam' else shades[g])
        d.rectangle([ox - .81 * E, oy, ox + .81 * E, oy + BRINK * E], fill=(170, 210, 235))   # the opaque brink
        d.text((ox - .8 * E, oy + BRINK * E + 4), 'brink 2.5 m', fill=(30, 30, 30))
    d.text((1060, 470), 'Three layers, 3 columns each, spacing 2.4 m;', fill=(30, 30, 30))
    d.text((1060, 488), 'each falls one spacing per period (0.9, 1.05, 1.2 s)', fill=(30, 30, 30))
    d.text((1060, 506), 'and wraps unseen behind the brink.', fill=(30, 30, 30))
    img.save(path)


def main():
    surface, glints, rings, impacts, layers = build()
    draw(HERE / 'example-water.png', surface, glints, rings, layers)
    data = {
        'seed': SEED,
        'surface_faces': len(surface.faces),
        'glints': {'boards': 24, 'faces': len(glints.faces), 'lift_m': W.GLINT_LIFT},
        'rain_rings': {'impacts': len(impacts), 'frames': len(rings),
                       'faces_per_frame': [len(m.faces) for m in rings]},
        'waterfall': {'layers': len(layers), 'quads_per_layer': [len(m.faces) for m in layers],
                      'spacing_m': SPACING, 'periods_s': PERIODS, 'brink_m': BRINK,
                      'wrap_hidden': W.wrap_is_hidden(BRINK, (SPACING,))},
    }
    (HERE / 'example-water.json').write_text(json.dumps(data, indent=1) + '\n')
    print(json.dumps(data))


if __name__ == '__main__':
    main()
