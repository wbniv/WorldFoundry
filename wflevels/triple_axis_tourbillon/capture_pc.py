"""Verify real desktop actor phases and capture the tourbillon."""
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

root=Path('/src');sys.path[:0]=[str(root/'tests'),str(root/'wflevels/clock_common'),str(root/'wflevels/triple_axis_tourbillon')]
from debug_bridge_client import BridgeClient
import joints
import model

stamp,output=sys.argv[1:3];args=sys.argv[3:]
ids=json.loads((root/'wflevels/triple_axis_tourbillon/actor-map.json').read_text())['indices']
path=root/'build-docker/tourbillon-captures'/output;path.parent.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,WF_WALL_CLOCK=stamp+'@0',WF_REST_PORT='0')
with path.with_suffix('.log').open('w') as log:
    p=subprocess.Popen([str(root/'build-docker/tourbillon/src/engine/wf_game'),
        '-L'+str(root/'wflevels/triple_axis_tourbillon-standalone.iff'),
        '--debug-port','17798','--debug-bind','127.0.0.1','-width=1280','-height=720','--no-fps',
        '--vram-width=4096','--vram-height=2048',   # room for the night sky's perm page
        '--vram-slot-width=2048','--vram-slot-height=1024','--vram-perm-width=2048','--vram-perm-height=1024',*args],env=env,stdout=log,stderr=subprocess.STDOUT)
    try:
        c=BridgeClient(port=17798,timeout=90)
        # Each ring's three angles (mailboxes 3012 to 3014 are a, b, c); the outer one only rolls.
        rings={'OuterCage':(3012,),'MiddleCage':(3012,3013,3014),'InnerCage':(3012,3013,3014),'Balance':(3012,3013,3014),'Movement':(3012,3013,3014),
               **{name:(3012,3013,3014) for name in joints.GEARS}}
        for name,boxes in rings.items():
            for mb in boxes:c.watch(ids[name],mb)
        for name,mb in (('HourHand',3013),('MinuteHand',3013),('SecondBead',3010),('SecondBead',3011)):c.watch(ids[name],mb)
        for name in ('cs_wide','LookAt',*joints.GEARS):
            for mb in (3009,3010,3011):c.watch(ids[name],mb)
        frames=[]             # the engine reports every sixth frame; wait until the level has drawn sixty
        assert c.wait_for(lambda m:m.get('op')=='perf' and (frames.append(m) or len(frames)>=10),timeout=90)
        v=dict(c.mailbox_values)
        h,mi,s=map(float,re.match(r'(\d+):(\d+):(\d+(?:\.\d+)?)',stamp).groups())
        phase=model.phases(int(h),int(mi),s)
        t=(int(mi)%6)*60+s
        pose=joints.pose(t,s)
        for name,boxes in rings.items():
            expected=joints.euler(pose['InnerCage' if name=='Movement' else name])
            for mb,angle in zip(boxes,expected):
                value=v.get((ids[name],mb),0.0)
                assert abs((value-angle+.5)%1-.5)<.003,(name,mb,value,angle)
        for name,key in (('HourHand','hour'),('MinuteHand','minute')):
            assert abs((v[(ids[name],3013)]-phase[key]+.5)%1-.5)<.003,(name,v[(ids[name],3013)],phase[key])
        assert math.dist((v[(ids['SecondBead'],3010)],v[(ids['SecondBead'],3011)]),joints.bead_position(t)[1:])<.04
        for n,name in enumerate(joints.GEARS):
            assert math.dist([v[(ids[name],mb)] for mb in (3009,3010,3011)],joints.gear_position(t,n))<.04,name
        camera=model.CAMERA_STILL if '--property=TourbillonSettings.Camera drift=1' in args else model.camera_pose(s)
        for i,expected in enumerate(camera):
            name='cs_wide' if i<3 else 'LookAt'
            assert abs(v[(ids[name],3009+i%3)]-expected)<.04,(name,i,v,expected)
        c.send({'op':'screenshot','filename':str(path)})
        assert c.wait_for(lambda x:x.get('op')=='screenshot_done',timeout=30)
        print('verified',stamp,v,flush=True);c.close()
    finally:
        if p.poll() is None:p.terminate()
        p.wait(timeout=30)
