"""Measure the actual packed tree. Export sorts vertices, so find the stem by connected faces."""
from collections import Counter
from math import dist
from struct import iter_unpack
import sys

from viewer import embed
from replay import LEVEL, OUT, ROOT

sys.path.insert(0, str(ROOT/'wftools/wf_blender'))
from mrph_chunk import decode, find_chunk


def mesh(name):
    return wind_mesh(OUT/LEVEL/('garden'+name+'.iff'))


def wind_mesh(path):
    data = path.read_bytes()
    targets, positions, shades, n = decode(find_chunk(data))
    assert targets == ['age0', 'age10', 'age30', 'age60', 'age90', 'wind']
    assert not any(any(s) for table in shades for s in table)
    points = [(x, y, z) for *_, x, y, z in iter_unpack('<iiIiii', find_chunk(data, b'VRTX'))]
    assert len(points) == n
    faces = [(a, b, c) for a, b, c, _ in iter_unpack('<hhhh', find_chunk(data, b'FACE'))]
    return points, positions[-1], faces


def connected(n, faces):
    adjacent = [set() for i in range(n)]
    for face in faces:
        for v in face:
            adjacent[v].update(face)
    unseen = set(range(n))
    while unseen:
        todo = [unseen.pop()]
        group = set()
        while todo:
            v = todo.pop()
            group.add(v)
            more = adjacent[v] & unseen
            unseen.difference_update(more)
            todo.extend(more)
        yield group


def describe():
    points, wind, faces = mesh('wood')
    parts = list(connected(len(points), faces))
    # See trunk.sweep, roots and bough. Check every component in this export.
    sizes = Counter(map(len, parts))
    assert sizes == {297: 1, 20: 8, 104: 3, 8: 38, 6: 88, 3: 438, 4: 1}, sizes
    labels = {297: 'Stem', 20: 'Roots', 104: 'Low boughs'}
    tags = [None]*len(points)
    for part in parts:
        for i in part:
            tags[i] = labels.get(len(part), 'Other wood')
    result = {}
    for label in ['Stem', 'Roots', 'Low boughs', 'Other wood']:
        selected = [i for i, tag in enumerate(tags) if label == tag]
        assert all(tags[a] == tags[b] == tags[c] for a,b,c in faces)
        result[label] = summary([wind[i] for i in selected], sum(tags[a] == label for a,b,c in faces))
    for name in ('leaves', 'tips', 'sprays'):
        _, motion, triangles = mesh(name)
        result[name.title()] = summary(motion, len(triangles))
    # Retain packed units for the interactive drawing. Vertices are local to the bank.
    display = {'vertices': [[*p, *(round(x*65536) for x in d), list(result).index(tag)]
                            for p, d, tag in zip(points, wind, tags, strict=True)],
               'faces': faces, 'parts': result}
    return display


def summary(wind, triangles):
    lengths = [1000*dist(d, (0,0,0)) for d in wind]
    return dict(vertices=len(wind), triangles=triangles, zero=lengths.count(0),
                under1=sum(k < 1 for k in lengths), max_mm=round(max(lengths), 3))


if __name__ == '__main__':
    data = describe()
    for name, row in data['parts'].items():
        print(name, row)
    embed('wood', data)
