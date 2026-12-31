"""Extract the front projection of the maple's lower wood in Blender."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'wflevels/japanese_maple'))
import tree
import trunk


def profile(groups, age):
    """Use the unrotated rest pose, with the same floor as the level."""
    i = tree.AGES.index(age)
    base = groups['WoodTrunk'].pose[i][:trunk.SIDES]
    faces = []
    for key in ('WoodTrunk', 'Wood0', 'Wood1'):
        group = groups[key]
        vertices = group.pose[i]
        for face in group.faces:
            points = [(vertices[k].x,vertices[k].z) for k in face]
            if min(z for x,z in points) <= 2.0 and max(z for x,z in points) >= 0:
                faces.append(points)
    return dict(age=age, width=max(v.x for v in base)-min(v.x for v in base), faces=faces)


groups = tree.generate()
out = Path(sys.argv[sys.argv.index('--')+1])
out.write_text(json.dumps({
    'ages': tree.AGES,
    'fork': trunk.STATIONS[trunk.SOCKETS[3]][2],
    'roots': len(trunk.ROOTS),
    'profiles': [profile(groups,t) for t in (*tree.AGES[1:4],tree.AGES[-1])],
}))
