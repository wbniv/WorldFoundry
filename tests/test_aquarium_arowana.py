"""Species rig, bare scene and scale/clearance contract for Asian Arowana."""
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wflevels/aquarium_tanks'))
import arowana
HERE=ROOT/'wflevels/aquarium_arowana'


def test_species_geometry_and_animated_envelope():
    meshes,offsets=arowana.models()
    assert len(meshes)==10
    assert sum(sum(len(f)-2 for f in m.faces) for m in meshes) in range(6000,10001)
    assert {m.name for m in meshes}=={'ar_body','ar_tail','ar_dorsal','ar_anal','ar_pec_near','ar_pec_far','ar_pelvic_near','ar_pelvic_far','ar_barbel_near','ar_barbel_far'}
    for m,off in zip(meshes,offsets):
        assert all(abs(x+off[0])<3.70 and abs(y+off[1])<1.23 and abs(z+off[2])<1.19 for x,y,z in m.vertices)
    assert abs(max(x for x,y,z in meshes[0].vertices)-min(x for x,y,z in meshes[1].vertices)-6.5)<1e-6
    assert all(off==(0,0,0) for off in offsets)
    assert max(y for x,y,z in meshes[4].vertices)<0<min(y for x,y,z in meshes[5].vertices)
    assert max(y for x,y,z in meshes[8].vertices)<0<min(y for x,y,z in meshes[9].vertices)
    assert all(len(m.uvs)==len(m.vertices) for m in meshes)


def test_export_has_one_animal_and_bare_tank():
    mapping=json.loads((HERE/'actor-map.json').read_text())
    assert mapping['count']==1 and mapping['rows']==[] and mapping['feeding'] is None
    assert [n for n in mapping['indices'] if n.startswith('animal-')]==['animal-00-ar_body']
    assert mapping['rig']['joints']==list(arowana.joint_order())
    assert mapping['rig']['first_cell']==800 and mapping['rig']['status']==799
    assert not any(any(word in n for word in ['plant','rock','goldfish','bubble','sand','pavilion']) for n in mapping['indices'])
    text=(HERE/'aquarium_arowana.lev').read_text()
    assert 'ar-rig-tick' in text and 'ar-player-tick' in text and '800 36 8 10 deform-block 799 write-mailbox' in text
    assert (ROOT/'wflevels/aquarium_arowana-standalone.iff').read_bytes()[:4]==b'L4\x00\x00'


def test_broad_tank_configuration_and_remote_profile():
    spec=importlib.util.spec_from_file_location('ar_config',HERE/'config.py')
    c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
    assert c.DIMENSIONS_M==(4,3,1.2) and c.WORLD_SCALE==10
    mapping=json.loads((HERE/'actor-map.json').read_text())
    player,director,values=arowana.scripts(mapping['indices'],mapping['parts'],mapping['offsets'],'remote',c)
    assert values['aq-ix']==19.77 and values['aq-iy']==14.77
    assert ': aq-remote 1.0000000' in player and 'ar-read-remote' in player
    assert 'ar-neutral fish!' in player and 'aq-dart-req fish!' in player
    assert 'ar-rig-tick ar-camera-tick' in director


def test_weights_and_moving_envelope():
    # Bound all bend, scull and braking angles independently. Yaw pivots
    # displace a point by at most radius times the angle (radians).
    import math
    meshes,_=arowana.models()
    for mesh in meshes:
        for p,uv,owner in zip(mesh.vertices,mesh.uvs,mesh.owners):
            assert all(0<=c<=1 for c in uv)
            weights=arowana.weights(mesh.name,owner,p,uv)
            assert 1<=len(weights)<=4 and min(weights.values())>=0
            assert abs(sum(weights.values())-1)<1e-8
            for bone,w in weights.items():
                if not w: continue
                x,y,z=map(abs,p)
                yaw=tilt=0
                while bone!='head':
                    parent,pivot=arowana.JOINTS[bone]
                    axis,_,lo,hi,bias=arowana.STROKE[bone]
                    extent=max(abs(lo),abs(hi))+.35*bias+(.023 if bone.startswith('pec_') else 0)
                    radius=math.dist(p,[c*arowana.MODEL_SCALE for c in pivot])
                    if axis==2: yaw+=radius*extent*math.tau
                    else: tilt+=radius*extent*math.tau
                    bone=parent
                assert math.hypot(x,y+yaw+tilt,z+tilt)+.03<4.25
                assert x*math.sin(math.tau*(1/12+.002))+(y+yaw+tilt)*math.sin(math.radians(8))+z+tilt+.018<3.30


def test_skeleton_and_maps_reach_the_standalone():
    data=(ROOT/'wflevels/aquarium_arowana-standalone.iff').read_bytes()
    assert b'POSE' in data
    for name in (b'dragon.tga', b'rays.tga', b'depth.tga'):
        assert name in data and name in (HERE/'Room0.ruv').read_bytes()
    assert arowana.JOINTS['barbel_far'][0]==arowana.JOINTS['barbel_near'][0]=='jaw'
    assert arowana.JOINTS['tail'][0]=='peduncle'
    assert 'tail' in arowana.weights('ar_tail','spine',(arowana.TAIL_X,0,0),(0,1))
