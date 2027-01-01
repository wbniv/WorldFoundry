"""Run in a dedicated display with an isolated engine and a local debug bridge."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import tour

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/'tests'))
from debug_bridge_client import BridgeClient

OUT = Path(os.environ.get('MAPLE_OUT',ROOT/'build-docker/maple-evidence'))
LEVEL = Path(os.environ.get('MAPLE_LEVEL',HERE.parent/'japanese_maple-standalone.iff'))
ENGINE = os.environ.get('WF_GAME','/build/maple-engine/src/engine/wf_game')
ids = json.loads((HERE/'actor-map.json').read_text())['indices']
D, P = ids['Director'], ids['Player']
PORT = 17863


def check(client):
    def wait(until, description, timeout=15):
        end = time.monotonic()+timeout
        while not until():
            if time.monotonic()>end:
                raise AssertionError((description,client.mailbox_values))
            time.sleep(.05)

    def value(m, actor=D):
        return client.mailbox_values.get((actor,m))

    def shot(name):
        path = str(OUT/(name+'.png'))
        client.send(dict(op='screenshot',filename=path))
        assert client.wait_for(lambda m:m.get('op')=='screenshot_done' and m.get('filename')==path,
                               timeout=30),name
        print(name, value(121), value(130), flush=True)

    for m in [100,101,102,103,104,105,106,107,108,109,131,132,120,121,122,127,128,129,130,135,136,203,206,207,208,209,250,251]:
        client.watch(D,m)
    for m in [3009,3010,3011,3014]:
        client.watch(P,m)

    def camera():
        return tuple(value(m,ids[name]) for name in ('TreeView','TreeTarget')
                     for m in (3009,3010,3011))

    def check_pose(age):
        pos,focus = tour.pose(age)
        wait(lambda:all(a is not None and abs(a-b)<.025 for a,b in zip(camera(),pos+focus)),
             f'camera at {age}')

        # The engine limits camera travel per frame after large seeks.
        wait(lambda:all(value(m,ids['Camera']) is not None and
                        abs(value(m,ids['Camera'])-v)<.025
                        for m,v in zip((3009,3010,3011),pos)), f'settled at {age}')

    for name in ('TreeView','TreeTarget','Camera'):
        for m in (3009,3010,3011):
            client.watch(ids[name],m)
    wait(lambda:value(120)==1,'director started')
    assert value(129)==2, 'default foliage must be autumn'
    wait(lambda:(value(3011,ids['Camera']) or 9)<.62,'close-up')
    shot('entry')
    wait(lambda:(value(121) or 0)>.3,'time advances')
    assert value(130)==0, 'morph error'
    # Test-only harness uses the existing property setter once per change.
    # Keep the compiled director's m-tick intact.
    catalog = json.loads((HERE/'settings-capabilities.json').read_text())
    fields = {row['key']:int(row['id']) for section in catalog['objects'] for row in section['settings']}
    harness = (
        f'133 read-mailbox if 134 read-mailbox {ids["MapleSettings"]} 133 read-mailbox property! '
        '135 write-mailbox 0 133 write-mailbox then m-tick')
    client.send(dict(op='reload_script',idx=D,source=harness))
    time.sleep(.35)
    def set_field(key,n):
        client.set_mailbox(135,-1,D)
        wait(lambda:value(135)==-1,'reset write flag')
        client.set_mailbox(134,n,D)
        client.set_mailbox(133,fields[key],D)
        wait(lambda:value(135)==1,key)
        time.sleep(.2)

    set_field('Growth speed',0)
    paused = (value(121),value(122))
    time.sleep(.4)
    assert paused == (value(121),value(122))
    for field,age,pose in [('Sapling end',19,10),('Branching end',44,30),('Canopy end',89,60)]:
        set_field('Initial age',age)
        set_field(field,age)
        wait(lambda:value(136)==pose and value(121)==age,field)
        check_pose(pose)
        shot(f"stage-{age}")
    set_field('Initial age',52)
    wait(lambda:abs(value(136)-(30+8*30/45))<.002,'retimed growth')
    for field,end in [('Sapling end',10),('Branching end',30),('Canopy end',60)]:
        set_field(field,end)
    for age in [10,18,30,43,52,60,65,78,90,105,120]:
        set_field('Initial age',age)
        wait(lambda:value(121)==age,'seek')
        check_pose(age)
        shot(str(age))
        if age in (10,52,120):
            def layers():
                return tuple(value(m) for m in range(103,109))
            assert layers()==(1,1,1,0,0,0)
            assert tuple(value(m) for m in (109,131,132))==(1,0,0)
            set_field('Leaf cards',1)
            assert tuple(value(m) for m in (105,109,131,132))==(0,0,1,1)
            shot(f'trimmed-{age}')
            set_field('Early leaves',0)
            set_field('Tip leaves',0)
            assert tuple(value(m) for m in (104,131,132))==(0,0,1)
            set_field('Tree detail',1)
            wait(lambda:layers()==(0,0,0,1,1,1),'full tree')
            check_pose(age)
            assert tuple(value(m) for m in (109,131,132))==(0,0,0)
            shot(f'full-detail-{age}')
            set_field('Early leaves',1)
            set_field('Tip leaves',1)
            set_field('Leaf cards',0)
            set_field('Tree detail',0)
            wait(lambda:layers()==(1,1,1,0,0,0),'garden tree')
            assert value(121)==age and value(130)==0
        if age==52:
            pose = camera()
            set_field('Camera view',3)
            check_pose(120)
            assert value(121)==age
            shot('full')
            set_field('Camera view',0)
            check_pose(age)
            assert camera()==pose
    set_field('Leaf sprays',0)
    assert value(105)==0 and value(104)==1
    shot('individual')
    set_field('Leaf sprays',1)
    assert value(105)==1
    for season in [0,1,2,3]:
        set_field('Leaf colour',season)
        wait(lambda:value(129)==season,'season')
        shot(['summer','spring','autumn','winter'][season])
    assert value(104)==0 and value(105)==0
    # The growth tour turns with the seed. Compare forks in tree-local space.
    set_field('Sway',0)
    for seed in (43,42):
        set_field('Seed',seed)
        wait(lambda:value(203 if seed==43 else 103)==1,'winter specimen')
        wait(lambda:all(abs(value(m,ids['Camera'])-value(m,ids['TreeView']))<.025
                        for m in (3009,3010,3011)),'seed camera')
        shot(f'winter-{seed}')
    set_field('Sway',1)
    # Use repeatable close-ups to compare the bare trunk across builds.
    for name,eye in [('front',(0,-2.65,1.25)),('side',(2.65,0,1.25)),('rear',(-1.95,1.95,1.25))]:
        source = harness + ' 0 0 1.1 m-aim ' + ' '.join(map(str,eye)) + ' m-eye'
        client.send(dict(op='reload_script',idx=D,source=source))
        wait(lambda:all(abs(value(m,ids['Camera'])-v)<.025 for m,v in zip((3009,3010,3011),eye)),
             f'close-up {name}')
        shot('trunk-'+name)
    client.send(dict(op='reload_script',idx=D,source=harness))
    check_pose(120)
    for key in ['Wood','Player visible','Rulers']:
        set_field(key,0)
    shot('grid')
    for key in ['Wood','Player visible','Rulers']:
        set_field(key,1)
    set_field('Leaf colour',0)
    set_field('Leaves',0)
    assert value(104)==0 and value(105)==0
    set_field('Leaves',1)
    set_field('Grid',0)
    assert value(100)==0 and value(104)==1
    set_field('Grid',1)
    set_field('Camera view',2)
    wait(lambda:(value(128) or 0)>.02,'orbit')
    assert value(121)==120
    shot('orbit')
    set_field('Camera view',1)
    wait(lambda:abs(value(3009,ids['Camera'])-value(3009,ids['TreeView']))>.4,'following player')
    shot('follow')
    def hold(key,seconds):
        client.inject_input('joystick1_raw',key,-1)
        time.sleep(seconds)
        client.inject_input('joystick1_raw',0,-1)
        time.sleep(.7)
    hold(2048,.65)
    y = value(3010,P)
    assert y>.15, y
    time.sleep(.5)
    assert abs(y-value(3010,P))<.1
    hold(2,.22)
    assert abs(value(3010,P))<.1
    set_field('Camera view',0)
    angle = value(127)
    set_field('Seed',43)
    assert value(127)!=angle
    wait(lambda:value(203)==value(209)==1 and value(103)==0,'second specimen')
    set_field('Shoot density',1)
    wait(lambda:value(250)==value(251)==1 and value(209)==0,'reduced crown')
    set_field('Tree detail',1)
    wait(lambda:value(206)==value(207)==value(208)==1 and value(250)==0,'second full mesh')
    set_field('Tree detail',0)
    set_field('Shoot density',0)
    set_field('Initial age',10)
    rotated_view = camera()
    set_field('Seed',42)
    check_pose(10)
    assert camera() != rotated_view
    set_field('Growth speed',6)
    wait(lambda:value(121)>13,'resume')
    assert value(130)==0
    print('PASS',flush=True)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'engine.log').open('w') as log:
        engine = subprocess.Popen([ENGINE,'-L'+str(LEVEL),
                                   '--debug-port',str(PORT),'--debug-bind','127.0.0.1',
                                   '-width=1280','-height=720'],
                                  env=dict(os.environ,WF_REST_PORT='0'),cwd=ROOT/'wfsource/source/game',
                                  stdout=log,stderr=subprocess.STDOUT)
        try:
            client = BridgeClient(port=PORT,timeout=25)
            try:
                check(client)
            finally:
                client.close()
        finally:
            if engine.poll() is None:
                engine.terminate()
                engine.wait(timeout=15)


if __name__=='__main__':
    main()
