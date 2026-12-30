"""Check the bare trunk without building the level. Run with Blender --python."""
import math
import random
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tree
import trunk


def check():
    wood = tree.Group()
    sockets = trunk.sweep(wood,tree.AGES,random.Random(42))
    assert len(sockets) == 10
    rings = (len(trunk.STATIONS)-1)*trunk.STEPS+1
    start = rings*trunk.SIDES
    assert all(len(pose) == len(wood.shades) for pose in wood.pose)
    assert max(max(f) for f in wood.faces) < len(wood.shades)
    previous_width = 0.
    for j,(age,points) in enumerate(zip(tree.AGES,wood.pose,strict=True)):
        assert all(math.isfinite(x) for p in points for x in p)
        assert sockets[0][j].length < 1e-6
        assert all(a[j].z<=b[j].z for a,b in zip(sockets,sockets[1:]))
        base = points[:trunk.SIDES]
        width = max(p.x for p in base)-min(p.x for p in base)
        assert width > previous_width and max(p.z for p in base)<=0
        previous_width = width
        for i in range(len(trunk.ROOTS)):
            root = points[start+i*100:start+(i+1)*100]
            assert max(p.z for p in root[:10]) > 0 and max(p.z for p in root[-10:])<0
        print(f'{age:3} s  flare width {width:.3f} m  fork {sockets[3][j].z:.3f} m')
    # The first turn crosses the trunk axis and reverses above the fork.
    assert sockets[1][-1].x < -.1 and sockets[3][-1].x > .25 and sockets[5][-1].x < -.15
    assert .95 < sockets[3][-1].z < 1.05

    # A side shoot can appear between the two spans in the vertex buffer.
    # The bough must still join the previous ring, even when it is not last.
    bough = tree.Group()
    rng = random.Random(42)
    step = tree.Vector((-.5,-.1,.25))
    tip,edge = trunk.bough(bough,sockets[3],step,2,tree.AGES,rng,None,.08)
    bough.vertex(tip,(1,1,1))
    joint = len(bough.faces)
    end,_ = trunk.bough(bough,tip,step,7,tree.AGES,rng,edge,.08)
    assert all(face[0]==edge+i for i,face in enumerate(bough.faces[joint:joint+8]))
    assert (end[-1]-sockets[3][-1]-step*2).length < .00001
    assert end[0] == sockets[3][0]


if __name__ == '__main__':
    check()
