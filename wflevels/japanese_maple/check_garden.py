"""Compare both meshes before export. Run with Blender --python."""
from math import isfinite, tau
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import tree
import trunk


def count(groups):
    return sum(len(g.shades) for g in groups.values()), sum(
        len(face)-2 for g in groups.values() for face in g.faces)


def check_cutout():
    # Blender supplies rows bottom first, the exported texture uses top-first V.
    image = bpy.data.images.load(str(Path(__file__).with_name('spray.tga')))
    assert tuple(image.size) == (256,256)
    (left,base),(right,_),(top_right,top),(top_left,_) = tree.TRIM
    assert base == 256 and (top_left,top_right) == (0,256) and left == 256-right
    alpha = image.pixels[:][3::4]
    assert any(alpha)
    for pixel, opacity in enumerate(alpha):
        if opacity:
            row, x = divmod(pixel,256)
            y = 255-row
            inset = left*(y+1-top)/(base-top)
            # Two texels of clearance beside each cut, including the whole texel.
            assert y >= top+2 and min(x,255-x) >= inset+2, (x,y)
    ratio = (256+right-left)*(base-top)/(2*256**2)
    assert ratio < .82
    print(f'Trim keeps all visible texels in {ratio:.2%} of the square area')


def check(seed):
    full,garden = tree.generate(seed=seed),tree.generate(garden=True,seed=seed)
    assert garden.keys() == tree.GARDEN.keys()
    for regular, clipped in [('GardenTips','TrimTips'), ('GardenSprays','TrimSprays')]:
        source, trim = garden[regular], garden.pop(clipped)
        assert trim.faces == source.faces and trim.shades == source.shades
        assert len(trim.uv) == 1760
        for old, new in zip(source.pose, trim.pose, strict=True):
            for a,b,c,d in source.faces:
                assert ((old[a]+old[b])-(new[a]+new[b])).length < 2e-6
                for j in (a,b,c,d):
                    u,v = trim.uv[j]
                    expect = old[a].lerp(old[b],u).lerp(old[d].lerp(old[c],u),1-v)
                    assert (expect-new[j]).length < 2e-6
    print('Vertices, triangles', 'Full',count(full),'Active Garden',count(garden))
    assert len(garden)==4
    assert all(a*(6 if seed==42 else 3)<b for a,b in zip(count(garden),count(full)))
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
    check_cutout()
    crowns = []
    for seed in tree.SPECIMENS:
        check(seed)
        meshes = tree.garden_meshes(seed)
        again = tree.generate(garden=True,seed=seed)
        for name in again:
            assert meshes[name].pose == again[name].pose
        crowns.append(meshes)
        for name in ('GardenTips','GardenSprays','TrimTips','TrimSprays'):
            prev = meshes[name]
            for percent in tree.DENSITIES[1:]:
                group = meshes[name+str(percent)]
                assert len(group.faces)==440*percent//100
                for pose,base in zip(group.pose,prev.pose,strict=True):
                    assert set(map(tuple,pose)) <= set(map(tuple,base))
                prev = group
        for name in ('GardenTips','GardenSprays'):
            for k in range(24):
                for slope in (-2,-1,0,1,2):
                    axis = tree.unit(k*tau/24)+tree.Z*slope
                    assert max(p.dot(axis) for p in meshes[name].pose[-1]) == max(
                        p.dot(axis) for p in meshes[name+'50'].pose[-1])
    for name in ('GardenWood','GardenTips'):
        a,b = (g[name].pose[-1] for g in crowns)
        # Distances to the base are invariant under a rotation.
        assert max(abs(u.length-v.length) for u,v in zip(a,b))>.25
    print('PASS: matching sockets, nested shoots and distinct specimens')
