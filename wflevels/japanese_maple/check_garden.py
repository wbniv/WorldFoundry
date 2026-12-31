"""Compare both meshes before export. Run with Blender --python."""
from math import isfinite
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tree
import trunk


def count(groups):
    return sum(len(g.shades) for g in groups.values()), sum(
        len(face)-2 for g in groups.values() for face in g.faces)


def check():
    full,garden = tree.generate(),tree.generate(garden=True)
    print('Vertices, triangles', 'Full',count(full),'Garden',count(garden))
    assert len(garden)==4
    assert all(a*6<b for a,b in zip(count(garden),count(full)))
    for group in garden.values():
        assert all(len(pose)==len(group.shades) for pose in group.pose)
        assert all(isfinite(x) for pose in group.pose for v in pose for x in v)
        assert max(max(face) for face in group.faces)<len(group.shades)
        assert not group.uv or len(group.uv)==len(group.shades)
    for i in range(len(tree.AGES)):
        # Every retained trunk vertex must be an exact sample of the full stem.
        stem = full['WoodTrunk'].pose[i]
        kept = [stem[r*trunk.SIDES+j] for r in range(0,(len(trunk.STATIONS)-1)*trunk.STEPS+1,2)
                for j in range(0,trunk.SIDES,2)]
        assert garden['GardenWood'].pose[i][:len(kept)]==kept
        # The shoots follow the same moving endpoints. Card sizes differ.
        cards = [v for j in range(11) for v in full[f'FoliageSpray{j}'].pose[i]]
        for name,offset in [('GardenTips',8),('GardenSprays',0)]:
            verts = garden[name].pose[i]
            assert len(verts)*3==len(cards)
            for j in range(0,len(verts),4):
                a = 3*j+offset
                assert ((verts[j]+verts[j+1])-(cards[a]+cards[a+1])).length < 2e-6


if __name__=='__main__':
    check()
