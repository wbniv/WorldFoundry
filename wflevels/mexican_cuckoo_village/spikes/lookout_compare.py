"""Spike 5 (open question 13): what each lookout sees of the square and the dial, the proposed layout against the
alternative with the hillside on the east side of the square (decided 2026-12-12; now the layout of record). Pure
Python, from scene.py's two layouts: `behind` (the first proposal, layout_data.BEHIND) and `record` (layout_data.py).

    python3 lookout_compare.py

For each lookout eye it casts a segment to every point of a 0.5 m grid over the square at 1.0 m (a performer's torso
at 1.5x scale) and to the dial's centre, and reports the share that no solid blocks: each house as a box up to its
ridge (h + 0.45 d), the clock house up to its ridge, the portal roofs as slabs at 3.2 m, the lookout box, and the
ground (the hillside). It also reports whether the dial faces the eye (the dial is on the clock house's south face).
The engine captures from the same eyes are capture.py's (`lookout` with MCV_LAYOUT=alt built as mcvs_alt).
"""
from __future__ import annotations

import importlib
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def load(layout):
    os.environ['MCV_LAYOUT'] = layout
    import scene
    return importlib.reload(scene)


def solid(S, p):
    D = S.D
    x, y, z = p
    if z < S.ground_z(x, y) - .01:
        return 'ground'
    for cx, cy, w, d, h, rot, kind in D.HOUSES:
        a = math.radians(rot)
        lx = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        ly = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        if abs(lx) < w / 2 + .3 and abs(ly) < d / 2 + .3 and z < S.ground_z(cx, cy) + h + .45 * d:
            return 'house'
    C = D.CLOCK
    if abs(x - C['x']) < C['w'] / 2 and abs(y - C['y']) < C['d'] / 2 and z < C['h'] + .45 * C['d']:
        return 'clock house'
    for P in D.PORTALS:
        if P['y0'] - .4 < y < P['y1'] + .4 and abs(x - P['x']) < 2.4 and abs(z - 3.2) < .15:
            return 'portal roof'
    M = S.mirador()
    if math.dist((x, y), (M['x'], M['y'])) < M['r'] and z < S.ground_z(M['x'], M['y']) + 3.0:
        return 'lookout'
    return ''


def clear(S, a, b, step=.2):
    n = max(2, int(math.dist(a, b) / step))
    for k in range(1, n):
        p = tuple(a[i] + (b[i] - a[i]) * k / n for i in range(3))
        hit = solid(S, p)
        if hit:
            return hit
    return ''


def report(layout):
    S = load(layout)
    D = S.D
    eye, look = S.LOOKOUT[layout]
    x0, y0, x1, y1 = D.PLAZA
    pts = [(x0 + .25 + .5 * i, y0 + .25 + .5 * j, 1.0) for i in range(int((x1 - x0) / .5)) for j in range(int((y1 - y0) / .5))]
    blocked = {}
    seen = 0
    for p in pts:
        hit = clear(S, eye, p)
        if hit:
            blocked[hit] = blocked.get(hit, 0) + 1
        else:
            seen += 1
    loop = [(x, y, 1.0) for x, y in D.LOOP]
    loop_seen = sum(1 for p in loop if not clear(S, eye, p))
    dial = (D.CLOCK['x'], D.CLOCK['face_y'] - .05, D.CLOCK['dial_z'])
    faces = (eye[1] - dial[1]) < 0                                 # the dial faces -y (the front): the eye must be south of it
    dial_hit = clear(S, eye, dial)
    return {'layout': layout, 'eye': tuple(round(v, 1) for v in eye), 'square_seen': seen / len(pts),
            'loop_seen': f'{loop_seen}/{len(loop)}', 'blocked_by': blocked,
            'dial': 'visible' if faces and not dial_hit else ('faces away' if not faces else f'blocked by {dial_hit}'),
            'eye_height_over_ground': round(eye[2] - S.ground_z(eye[0], eye[1]), 1),
            'distance_to_square_centre': round(math.dist(eye, ((x0 + x1) / 2, (y0 + y1) / 2, 1.0)), 1)}


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    for layout in ('behind', 'record'):
        r = report(layout)
        print(f"{r['layout']:9s} eye {r['eye']}  square seen {r['square_seen']:.0%}  promenade loop {r['loop_seen']}  "
              f"dial: {r['dial']}  blocked by {r['blocked_by']}  eye {r['eye_height_over_ground']} m over the ground, "
              f"{r['distance_to_square_centre']} m from the square's centre")
