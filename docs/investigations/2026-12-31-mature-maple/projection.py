"""Estimate the visible motion envelope on the authored pond path at 1080p."""
import math
import sys

import numpy as np

from replay import SOURCE
from wood import describe

sys.path.insert(0, str(SOURCE))
from model import camera_pose


def unit(v):
    return v / np.linalg.norm(v)


def project(t, points):
    pose = np.array(camera_pose(t))
    eye, target = pose[:3], pose[3:]
    ahead = unit(target-eye)
    right = unit(np.cross(ahead, [0, 0, 1]))
    up = np.cross(right, ahead)
    camera = (points-eye) @ np.array([right, -up, ahead]).T
    screen = camera[:, :2] / camera[:, 2:] * (540/math.tan(math.radians(30)))
    visible = (camera[:, 2] > 1) & (abs(screen[:, 0]) < 960) & (abs(screen[:, 1]) < 540)
    return screen, visible


def inspect():
    wood = np.array(describe()['vertices'])
    local = wood[:, :3]/65536
    rest = local+[-6.2, .95, -.14]  # seed 42 has zero azimuth adjustment
    motion = wood[:, 3:6]/65536
    parts = wood[:, 6]
    subsets = {'roots': parts == 1, 'lower stem': (parts == 0) & (local[:, 2] <= 1),
               'whole stem': parts == 0, 'boughs and twigs': parts >= 2}
    peak = np.zeros(len(wood))
    absent = []
    for step in range(600):
        t = step/10
        screen, seen = project(t, rest)
        if not seen.any():
            absent.append(t)
        for sign in (-1, 1):
            moved, visible = project(t, rest+motion*sign)
            d = np.linalg.norm(moved-screen, axis=1)
            peak = np.maximum(peak, np.where(seen & visible, d, 0))
    for label, mask in subsets.items():
        mm = np.linalg.norm(motion[mask], axis=1).max()*1000
        print(f'{label}: {mask.sum()} vertices, {mm:.3f} mm, {peak[mask].max():.3f} px')
    print('Samples without any in-frame wood vertex', len(absent))
    if absent:
        print('First and last', min(absent), max(absent))


if __name__ == '__main__':
    inspect()
