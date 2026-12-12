"""The smoke-and-translucency sub-HOWTO's z-fighting checks over the spike's grey-box scene (the plan's layout and kit
as built so far: ground, square, lake, houses, clock house, portales, stair, lookout, papel picado, candles, mounds).

    python3 zfight_check.py

coplanar_overlaps: no two differently coloured faces in one plane (all parts merged, colour = material).
stacked_problems: no flat upward layer less than 3 cm over another that it overlaps in plan.
Docs: docs/howto/cuckoo-clock-village/smoke-and-translucency.md ("Coplanar faces and stacked layers").
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'docs/howto/cuckoo-clock-village/smoke-and-translucency')]
import scene as S          # noqa: E402
import zfight as Z         # noqa: E402
from string_check import to_world   # noqa: E402


class Mesh:
    def __init__(self, parts):
        self.vertices, self.faces, self.colors, self.name = [], [], [], 'scene'
        for p in parts:
            base = len(self.vertices)
            self.vertices += [to_world(v, p.location, p.yaw) for v in p.vertices]
            self.faces += [tuple(base + i for i in f) for f in p.faces]
            self.colors += [p.material] * len(p.faces)


def run(parts=None):
    mesh = Mesh(parts or S.parts())
    coplanar = Z.coplanar_overlaps(mesh)
    flats = Z.upward_faces(mesh)
    stacked = Z.stacked_problems(flats, flats)
    return mesh, coplanar, flats, stacked


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    mesh, coplanar, flats, stacked = run()
    print(f'{len(mesh.faces)} faces, {len(flats)} flat upward faces')
    print(f'coplanar overlaps of different colours: {len(coplanar)}')
    for i, j, ci, cj, area, at in coplanar[:10]:
        print(f'  {ci} / {cj}: {area:.3f} m2 near ({at[0]:.1f}, {at[1]:.1f}, {at[2]:.2f})')
    print(f'flat layers closer than {Z.GAP * 100:.0f} cm: {len(stacked)}')
    seen = set()
    for lm, li, um, ui, dz, area in stacked:
        key = (mesh.colors[li], mesh.colors[ui], round(dz, 3))
        if key not in seen:
            seen.add(key)
            print(f'  {key[0]} under {key[1]}: {dz * 100:.1f} cm, e.g. {area:.3f} m2')
