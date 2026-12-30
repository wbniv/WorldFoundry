"""Compare the proposed centreline with the current terrain, before rebuilding it."""
import importlib.util
import math
from pathlib import Path

root = Path(__file__).resolve().parents[3]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

layout = load('gompa_layout', root / 'wflevels/monastery_village/layout.py')
# Keep these coordinates in sync with the ridge-study generator.
points = [(-45,-24),(-32,-26),(-15,-25),(-4,-22),(-8,-17),(-22,-17),(-37,-18),(-43,-14),(-38,-10),(-25,-11),(-13,-10),(-9,-6),(-14,-3),(-22,-4),(-24,1),(-19,4),(-12,5),(-6,5),(-.3,5)]
lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
total = sum(lengths)
counts = {'void': 0, 'below ground': 0, 'above ground': 0, 'near ground': 0}
travelled = 0
for (a, b), length in zip(zip(points, points[1:]), lengths):
    n = math.ceil(length / .25)
    for i in range(n):
        u = (i + .5) / n
        x, y = (a[j] + (b[j] - a[j]) * u for j in range(2))
        z = .5 + 17.5 * (travelled + u * length) / total
        ground = layout.top_z(x, y)
        key = ('void' if ground is None else 'below ground' if z < ground - .25
               else 'above ground' if z > ground + .25 else 'near ground')
        counts[key] += 1
    travelled += length
print(f'Centreline length: {total:.2f} m; sampling spacing at most 0.25 m')
for key, value in counts.items():
    print(f'{key}: {value} samples')
print('Centreline-only comparison; does not check corridor width, walls, houses or yak clearance.')
