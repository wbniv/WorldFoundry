"""Watch the three real engine cage phases across a six-minute boundary."""
import json
import os
from pathlib import Path
import subprocess
import sys

root=Path('/src');sys.path[:0]=[str(root/'tests'),str(root/'wflevels/clock_common'),str(root/'wflevels/triple_axis_tourbillon')]
from debug_bridge_client import BridgeClient
import joints

idx=json.loads((root/'wflevels/triple_axis_tourbillon/actor-map.json').read_text())['indices']
env=dict(os.environ,WF_WALL_CLOCK='11:59:55@1',WF_REST_PORT='0')
with (root/'build-docker/tourbillon-captures/rollover.log').open('w') as log:
    p=subprocess.Popen([str(root/'build-docker/tourbillon/src/engine/wf_game'),
        '-L'+str(root/'wflevels/triple_axis_tourbillon-standalone.iff'),
        '--debug-port','17798','--debug-bind','127.0.0.1','-width=1280','-height=720','--no-fps',
        '--vram-width=4096','--vram-height=2048','--vram-slot-width=2048','--vram-slot-height=1024','--vram-perm-width=2048','--vram-perm-height=1024'],
        env=env,stdout=log,stderr=subprocess.STDOUT)
    try:
        c=BridgeClient(port=17798,timeout=60)
        watches=[(idx[name],mb) for name in ('OuterCage','MiddleCage','InnerCage') for mb in (3012,3013,3014)]
        for a,b in watches:c.watch(a,b)
        samples=[]
        def crossed(message):
            # one sample every sixth frame, until the outer ring has been seen on both sides of the boundary
            if message.get('op')!='perf':return False
            v=dict(c.mailbox_values)
            if (idx['OuterCage'],3012) in v and (idx['InnerCage'],3012) in v:
                samples.append(tuple(v.get(key,0.0) for key in watches))
            turns=[row[0]%1 for row in samples]
            return any(x>.9 for x in turns) and any(.02<x<.1 for x in turns)
        assert c.wait_for(crossed,timeout=120),samples[-5:]
        def matrix(a,b,c_):return joints.mul(joints.rz(c_),joints.mul(joints.ry(b),joints.rx(a)))
        for before,after in zip(samples,samples[1:]):   # no ring may jump as the six-minute cycle wraps
            for ring in range(3):
                one,two=matrix(*before[3*ring:3*ring+3]),matrix(*after[3*ring:3*ring+3])
                step=max(abs(x-y) for r,q in zip(one,two) for x,y in zip(r,q))
                assert step<.25,(ring,step,before,after)
        print('rollover crossed in',len(samples),'samples; last:',[round(x,3) for x in samples[-1]],flush=True)
        assert p.poll() is None,'engine exited during rollover'
        c.close()
    finally:
        if p.poll() is None:p.terminate()
        p.wait(timeout=30)
