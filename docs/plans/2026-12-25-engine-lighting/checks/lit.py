"""Verification 3: with the room light at zero a lamp still lights the clock, and the three rings show their highlights at
different angles.

    python3 lit.py shoot     (linux-test container)
    python3 lit.py           numpy and PIL only
"""
import subprocess, sys
import numpy as np
from PIL import Image
import reference as R
STAMP = '10:08:27.0'
BASE = 'Camera drift=1,Time of day=4,Lighting=1,Room light=0'
SHINY = 'Metal=2,Rings=6,Wheels=6,Base and arms=6,Dial=6'
SHOTS = {'none': f'{BASE},Metal=0,Brightness=0', 'plain': f'{BASE},Metal=0,Lamp distance=0', 'metal': f'{BASE},{SHINY},Lamp distance=0',
         'metal-sun': f'{BASE},{SHINY}', 'metal-strip': f'{BASE},{SHINY},Lamp distance=0,Lamp shape=1', 'metal-matte': f'{BASE},Metal=2,Rings=0,Lamp distance=0'}


def main():
    pictures = {n: np.asarray(Image.open(R.OUT / f'lit-{n}.png').convert('RGB')).astype(float).max(-1) for n in SHOTS}
    tris, pose = R.scene(STAMP)
    holes = {k: v[..., 3] > 127 for k, v in R.textures.build(radii=(R.J.R_OUTER, R.J.R_MIDDLE, R.J.R_INNER), top=R.J.TOP, arm_length=R.J.ARM_LENGTH).items() if k in R.textures.CUTOUT}
    hit, place, normal = R.draw(tris, holes)
    for name in ('none', 'plain', 'metal'):
        print(f'{name:12s} room light 0: mean brightness of the clock {pictures[name][hit].mean():6.1f}, {100 * (pictures[name][hit] > 40).mean():4.1f}% of it above 40')
    for name in ('metal', 'metal-sun', 'metal-strip'):
        found = []
        for ring, radius, axis in (('OuterCage', R.J.R_OUTER, 1), ('MiddleCage', R.J.R_MIDDLE, 1), ('InnerCage', R.J.R_INNER, 2)):
            local = (place - np.array(R.J.CENTRE)) @ pose[ring]
            flat = [i for i in range(3) if i != axis]
            on = hit & (abs(np.hypot(local[..., flat[0]], local[..., flat[1]]) - radius) < R.J.HALF) & (abs(local[..., axis]) < R.J.THICK + .02)
            # Where round its own ring, and which way on the screen from the rings' middle, the brightest hundredth lies.
            top = on & (pictures[name] >= np.quantile(pictures[name][on], .99))
            way = place[top] - np.array(R.J.CENTRE)
            bearing = np.degrees(np.angle(np.exp(1j * np.arctan2(way[:, 2], way[:, 0])).mean()))
            tilt = pose[ring][:, axis]
            found.append(bearing)
            print(f'{name:12s} {ring:10s} faces {np.round(tilt, 2)}: {top.sum():4d} brightest pixels, value {pictures[name][top].mean():5.1f}, at {bearing:6.1f} degrees round the middle')
        gaps = [abs((a - b + 180) % 360 - 180) for i, a in enumerate(found) for b in found[i + 1:]]
        print(f'{name:12s} the three lie {", ".join(f"{g:.0f}" for g in gaps)} degrees apart')


if __name__ == '__main__':
    if sys.argv[1:] == ['shoot']:
        jobs = [f'lit-{n}={STAMP},{s}' for n, s in SHOTS.items()]
        runs = [subprocess.Popen(['xvfb-run', '-a', sys.executable, str(R.ROOT / 'wflevels/triple_axis_tourbillon/capture_sky.py'), *jobs[i::3]]) for i in range(3)]
        assert not any([r.wait() for r in runs])
    else:
        main()
