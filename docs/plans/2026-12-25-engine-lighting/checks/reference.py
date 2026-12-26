"""Verification 4: the engine's ring shadows against a slow reference render of the same moment, at four moments.

    python3 reference.py shoot       (linux-test container) the engine's pictures, shadows off and on
    python3 reference.py [OUT.png]   the comparison: numpy and PIL only

The reference knows nothing of the engine's arithmetic. It draws the clock from its own meshes and poses (joints.py) with a
depth buffer, holes included. For each pixel it sends 64 lines to points spread over the lamp and walks each through the
three solid washers in small steps. The engine's shadow is its picture with shadows divided by the one without, in a dark
room with one lamp and plain surfaces, so the surface's own colour drops out.
"""
import os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / 'wflevels/triple_axis_tourbillon'), str(ROOT / 'wflevels/clock_common')]
import joints as J, lighting, model, textures  # noqa: E402
OUT = ROOT / 'build-docker/tourbillon-captures/sky'
W, H, SIZE = 1280, 720, .2
# moment -> clock time, the Distance row, Turn, Raise. The lamp of the scene One lamp stands at -40, 45.
MOMENTS = {'sun': ('10:08:27.0', 100, 0, 0), 'close': ('10:08:27.0', 0, 0, 0), 'side': ('10:10:12.0', 0, 80, -25), 'behind': ('10:06:49.0', 50, 170, 10)}


def shoot():
    base = 'Camera drift=1,Time of day=4,Metal=2,Lighting=1,Room light=0,Brightness=100'
    jobs = [f'ref-{name}-{on}={t},{base},Lamp distance={d},Turn={turn},Raise={up},Ring shadows={on}' for name, (t, d, turn, up) in MOMENTS.items() for on in (0, 1)]
    runs = [subprocess.Popen(['xvfb-run', '-a', sys.executable, str(ROOT / 'wflevels/triple_axis_tourbillon/capture_sky.py'), *jobs[i::4]]) for i in range(4)]
    assert not any([r.wait() for r in runs])


def scene(stamp):
    """Triangles of the clock at that moment: corners, texture corners, texture name."""
    hour, minute, second = (float(v) for v in stamp.split(':'))
    pose = {k: np.array(v) for k, v in J.pose(minute % 6 * 60 + second, second).items()}
    same, centre = np.eye(3), np.array(J.CENTRE)
    items = [(J.pedestal(), same, 0 * centre), (J.dial(), same, np.array(J.DIAL_POS)), (J.movement(), pose['InnerCage'], centre)]
    for name, meshes in J.parts().items():
        items += [(m, pose[name], centre) for m in meshes]
    tris = []
    for mesh, turn, at in items:
        points = np.array(mesh.vertices) @ turn.T + at
        for face, colour, uv in zip(mesh.faces, mesh.colors, mesh.uvs):
            for k in range(1, len(face) - 1):
                tris.append((points[[face[0], face[k], face[k + 1]]], [uv[0], uv[k], uv[k + 1]] if uv else None, colour))
    return tris, pose


def draw(tris, holes, fov=60.):
    """World place and normal of what each pixel shows."""
    eye = np.array(model.CAMERA_STILL[:3], float)
    ahead = np.array(model.CAMERA_STILL[3:]) - eye; ahead /= np.linalg.norm(ahead)
    right = np.cross(ahead, (0, 0, 1)); right /= np.linalg.norm(right)
    up, k = np.cross(right, ahead), H / 2 / np.tan(np.radians(fov / 2))
    depth, place, normal = np.zeros((H, W)), np.zeros((H, W, 3)), np.zeros((H, W, 3))       # depth: 1 / distance ahead
    for corners, uv, colour in tris:
        r = corners - eye; z = r @ ahead
        if z.min() < 1: continue
        x, y = W / 2 + k * (r @ right) / z, H / 2 - k * (r @ up) / z
        x0, x1, y0, y1 = int(max(x.min(), 0)), int(min(x.max() + 1, W)), int(max(y.min(), 0)), int(min(y.max() + 1, H))
        area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if x0 >= x1 or y0 >= y1 or abs(area) < 1e-9: continue
        px, py = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        b1 = ((px - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (py - y[0])) / area
        b2 = ((x[1] - x[0]) * (py - y[0]) - (px - x[0]) * (y[1] - y[0])) / area
        b = np.stack([1 - b1 - b2, b1, b2], -1) / z
        near = b.sum(-1); inside = (b.min(-1) >= 0) & (near > depth[y0:y1, x0:x1])
        b = b / near[..., None]
        if uv and colour in holes:
            solid = holes[colour]; h, w = solid.shape
            u, v = np.moveaxis(b @ np.array(uv), -1, 0)
            inside &= solid[(v * h).astype(int).clip(0, h - 1), (u * w).astype(int).clip(0, w - 1)]
        depth[y0:y1, x0:x1][inside] = near[inside]
        place[y0:y1, x0:x1][inside] = (b @ corners)[inside]
        n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        normal[y0:y1, x0:x1][inside] = n / max(np.linalg.norm(n), 1e-12)
    return depth > 0, place, normal


def open_part(places, pose, lamp, sun, rng):
    """How much of the lamp each place sees past the three washers."""
    seen = np.zeros(len(places)); rays = 64
    for _ in range(rays):
        spot = rng.normal(size=3); spot *= SIZE * rng.random() ** (1 / 3) / np.linalg.norm(spot)
        way = np.broadcast_to(lamp + spot / 10, places.shape) if sun else lamp + spot - places      # a sun is measured ten units away
        free = np.ones(len(places), bool)
        for name, radius, axis in (('OuterCage', J.R_OUTER, 1), ('MiddleCage', J.R_MIDDLE, 1), ('InnerCage', J.R_INNER, 2)):
            a, d = (places - np.array(J.CENTRE)) @ pose[name], way @ pose[name]             # into the ring's own frame
            flat = [i for i in range(3) if i != axis]
            with np.errstate(divide='ignore', invalid='ignore'):
                t = np.stack([(s * J.THICK - a[:, axis]) / d[:, axis] for s in (-1, 1)])
            enter = np.maximum(t.min(0), .02 / np.linalg.norm(d, axis=1)); leave = np.minimum(t.max(0), 60 if sun else 1)
            for s in np.linspace(0, 1, 24):
                p = a[:, flat] + d[:, flat] * (enter + (leave - enter) * s)[:, None]
                far = np.hypot(p[:, 0], p[:, 1])
                free &= ~((leave > enter) & (far > radius - J.HALF) & (far < radius + J.HALF))
        seen += free
    return seen / rays


def main(out=None):
    painted = textures.build(radii=(J.R_OUTER, J.R_MIDDLE, J.R_INNER), top=J.TOP, arm_length=J.ARM_LENGTH)
    holes = {key: painted[key][..., 3] > 127 for key in textures.CUTOUT}
    rows = []
    for name, (stamp, distance, turn, up) in MOMENTS.items():
        tris, pose = scene(stamp)
        hit, place, normal = draw(tris, holes)
        off, on = (np.asarray(Image.open(OUT / f'ref-{name}-{i}.png').convert('RGB')).astype(float).max(-1) for i in (0, 1))
        bearing, height = np.radians(-40 + turn), np.radians(45 + up)
        way = np.array([np.sin(bearing) * np.cos(height), -np.cos(bearing) * np.cos(height), np.sin(height)])
        sun, q = distance == lighting.FAR, distance / 100
        lamp = way if sun else way / ((1 - q) / lighting.CLOSEST + q / lighting.FARTHEST) + J.CENTRE
        # Where the engine's lamp gives enough light to divide by, on a surface the reference has too, off its outline.
        use = hit & (off > 14)
        use &= np.all([np.roll(use, s, a) & (abs(np.roll(normal, s, a) - normal).max(-1) < .2) & (np.linalg.norm(np.roll(place, s, a) - place, axis=-1) < .15) for s in (-1, 1) for a in (0, 1)], axis=0)
        want = np.ones((H, W)); want[use] = open_part(place[use], pose, lamp, sun, np.random.default_rng(1))
        got = np.where(use, on / np.maximum(off, 1), 1).clip(0, 1)
        gap = abs(got - want)[use]
        wrong = ((got < .5) != (want < .5)) & use
        # A half-shadow line may lie a pixel off: wrong only if no neighbour within one pixel agrees with the reference.
        lone = wrong & ~np.any([(np.roll(want < .5, (a, b), (0, 1)) == (got < .5)) & np.roll(use, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
        print(f'{name:7s} {use.sum():6d} pixels, {100 * (want[use] < .5).mean():4.1f}% in shadow | mean difference {gap.mean():.4f}, over a quarter {100 * (gap > .25).mean():.2f}% | '
              f'wrong side of half {100 * wrong.sum() / use.sum():.2f}%, by more than a pixel {100 * lone.sum() / use.sum():.2f}% (those differ by {np.median(abs(got - want)[lone]) if lone.any() else 0:.2f} in the middle, {np.quantile(abs(got - want)[lone], .9) if lone.any() else 0:.2f} at nine in ten)')
        show = lambda v: np.where(use[..., None], np.stack([v] * 3, -1), [.12, .16, .3])
        rows.append(np.concatenate([show(got), show(want), show(np.where(use, 1 - abs(got - want), 1))], 1))
    if out:
        Image.fromarray((np.concatenate(rows) * 255).astype(np.uint8)).resize((1920, 360 * len(rows)), Image.BOX).save(out)


if __name__ == '__main__':
    shoot() if sys.argv[1:] == ['shoot'] else main(*sys.argv[1:])
