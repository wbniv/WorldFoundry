"""Test the mature crown against the pond camera at both wind extremes, seed 42."""
from itertools import groupby
import math

import numpy as np

from foliage import OUT, replay
from projection import camera_pose, unit
from wood import wind_mesh

RATE = 60
LAYER = ('gardenwood', 'gardenleaves', 'gardentips', 'gardensprays', 'trimtips', 'trimsprays')


def endpoints(name):
    points, wind, _ = wind_mesh(OUT/replay.LEVEL/(name+'.iff'))
    rest = np.array(points)/65536 + [-6.2, .95, -.14]
    return np.vstack((rest-wind, rest+wind))


def outside(points, t):
    pose = np.array(camera_pose(t))
    eye, target = pose[:3], pose[3:]
    ahead = unit(target-eye)
    right = unit(np.cross(ahead, [0, 0, 1]))
    up = np.cross(right, ahead)
    slope = math.tan(math.radians(30))
    h, w = ahead*slope, ahead*slope*16/9
    # A single side plane must exclude every vertex at BOTH ends. A linear
    # morph and every triangle between those points then stay on that side.
    normals = np.array([w+right, w-right, h+up, h-up])
    distances = points @ normals.T - normals @ eye
    return (distances.max(axis=0) < 0).any()


def excluded(name, points):
    steps = range(60*RATE)
    absent = [outside(points, i/RATE) for i in steps]
    intervals = []
    for hidden, group in groupby(steps, key=absent.__getitem__):
        if hidden:
            run = list(group)
            intervals.append((round(run[0]/RATE, 3), round(run[-1]/RATE, 3)))
    print(name, len(points)//2, 'vertices, first and last excluded camera samples', intervals)


if __name__ == '__main__':
    sets = {k: endpoints(k) for k in LAYER}
    for name, points in sets.items():
        excluded(name, points)
    excluded('all six meshes', np.vstack(list(sets.values())))
