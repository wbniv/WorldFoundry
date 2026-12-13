#!/usr/bin/env python3
"""Draw the current level's house geometry and camera route, not the original plan layout."""
from pathlib import Path
import math
import os
import sys

os.environ.setdefault('MPLCONFIGDIR', '/tmp/yule-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'wflevels/iceland_cuckoo_village'))
import layout as L
import scene
import timeline

models = scene.build().models
fig, (plan, view) = plt.subplots(1, 2, figsize=(18, 8), constrained_layout=True)
fig.suptitle("Yule Lads' Cove — current farmsteads and camera", fontsize=18, weight='bold')
plan.set_title('Overhead: all sites and the Journey')
plan.axhline(L.RIDGE_Y, color='#4c5362', lw=3, label='Cliff front')
for i, (x, y, w, d, h, angle, kind) in enumerate(L.HOUSES):
    a = math.radians(angle)
    corners = []
    for lx, ly in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2), (-w/2, -d/2)):
        corners.append((x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a)))
    color = '#20765b' if kind == 'farm' else '#b16b2c' if kind == 'hut' else '#66758b'
    xy = np.asarray(corners)
    plan.fill(xy[:, 0], xy[:, 1], color=color, alpha=.30 if i < L.DEFAULT_HOUSES else .10)
    plan.plot(xy[:, 0], xy[:, 1], color=color, lw=1.4, ls='-' if i < L.DEFAULT_HOUSES else '--')
    plan.text(x, y, str(i + 1), ha='center', va='center', fontsize=7)
    if kind in ('farm', 'hut', 'church'):
        front = -d / 2 - (.9 if kind == 'church' else 0)
        door = [(x + lx * math.cos(a) - ly * math.sin(a), y + lx * math.sin(a) + ly * math.cos(a))
                for lx, ly in ((-.4, front-.04), (.4, front-.04), (.4, front-1.3), (-.4, front-1.3), (-.4, front-.04))]
        dd = np.asarray(door)
        plan.plot(dd[:, 0], dd[:, 1], color='#ad42b5', lw=1.0, ls='-' if i < L.DEFAULT_HOUSES else '--')
    if L.chimney(i):
        chimney = L.chimney(i)
        plan.plot(chimney[0], chimney[1], '.', color='#7c335b', markersize=4)
route = np.asarray([timeline.journey(i / 500)[:2] for i in range(501)])
plan.plot(route[:, 0], route[:, 1], color='#c43139', lw=1.5)
plan.scatter([stop[0] for stop in L.JOURNEY], [stop[1] for stop in L.JOURNEY], c='#c43139', s=12)
for i, stop in enumerate(L.JOURNEY):
    plan.annotate(str(i), stop[:2], xytext=(3, 3), textcoords='offset points', color='#9c1d28', fontsize=8)
plan.scatter([p[0] for p in L.MARKS], [p[1] for p in L.MARKS], s=9, c='#304b85', label='Performer marks')
plan.set_aspect('equal'); plan.set_xlim(-35, 35); plan.set_ylim(-31, 29)
plan.set_xlabel('world x (m)'); plan.set_ylabel('world y (m)')
plan.grid(alpha=.18)
plan.legend(handles=[Line2D([0], [0], color='#20765b', label='Turf farm (connected gables)'),
                     Line2D([0], [0], color='#b16b2c', label='Hut / outbuilding'),
                     Line2D([0], [0], color='#66758b', label='Fish rack / church'),
                     Line2D([0], [0], color='#c43139', marker='o', label='Camera stops and path'),
                     Line2D([0], [0], color='#ad42b5', label='1.3 m door approach'),
                     Line2D([0], [0], color='#7c335b', marker='.', ls='', label='Chimney')], loc='lower left', fontsize=8)

view.set_title('Front camera: actual mesh wireframe (hidden edges shown)')
eye = np.asarray(L.FRONT[:3], dtype=float)
forward = np.asarray(L.FRONT[3:], dtype=float) - eye
forward /= np.linalg.norm(forward)
right = np.cross(forward, (0, 0, 1)); right /= np.linalg.norm(right)
up = np.cross(right, forward)
tan_v = math.tan(math.radians(L.FOV_V / 2)); tan_h = tan_v * 16 / 9
def project(p):
    p = np.asarray(p) - eye
    depth = np.dot(p, forward)
    return None if depth <= L.HITHER else (np.dot(p, right) / (depth * tan_h), np.dot(p, up) / (depth * tan_v))

for name, (mesh, at, cell) in models.items():
    if name.startswith('House'):
        if int(name[5:]) > L.DEFAULT_HOUSES:
            continue
        color, alpha, width = '#20765b', .58, .4
    elif name in ('Bank', 'Gable', 'Ridge'):
        color, alpha, width = '#607086', .20, .3
    else:
        continue
    edges = set()
    for face in mesh.faces:
        for a, b in zip(face, face[1:] + face[:1]):
            edges.add(tuple(sorted((a, b))))
    points = [project(np.asarray(v) + at) for v in mesh.vertices]
    segments = [(points[a], points[b]) for a, b in edges if points[a] is not None and points[b] is not None]
    view.add_collection(LineCollection(segments, colors=color, linewidths=width, alpha=alpha))
view.set_xlim(-1, 1); view.set_ylim(-1, 1); view.set_aspect(9/16)
view.set_xlabel('horizontal field of view'); view.set_ylabel('vertical field of view')
view.grid(alpha=.15)
fig.savefig(OUT / 'current-farmsteads-wireframe.png', dpi=150, facecolor='white')
print(OUT / 'current-farmsteads-wireframe.png')
