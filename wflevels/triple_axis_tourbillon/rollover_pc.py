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
env=dict(os.environ,WF_WALL_CLOCK='11:59:30@1',WF_REST_PORT='0')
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
        def matrix(a,b,c_):return joints.mul(joints.rz(c_),joints.mul(joints.ry(b),joints.rx(a)))
        def fit(row):
            """(error, t): the moment of the six-minute cycle whose model pose this sample is. The outer ring
            gives the second within a minute; one of the six minutes must then fit the other two rings."""
            def error(t):
                pose=joints.pose(t,t%60)
                return max(abs(x-y) for ring,name in enumerate(('OuterCage','MiddleCage','InnerCage'))
                           for r,q in zip(matrix(*row[3*ring:3*ring+3]),pose[name]) for x,y in zip(r,q))
            return min((error(t),t) for t in (row[0]%1*60+60*k for k in range(6)))
        samples=[];moments=[]
        def crossed(message):
            # one sample every sixth frame, until the rings have been seen before the boundary and then after it
            if message.get('op')!='perf':return False
            v=dict(c.mailbox_values)
            if all(key in v for key in (watches[0],watches[3],watches[6])):
                samples.append(tuple(v.get(key,0.0) for key in watches))
                moments.append(fit(samples[-1]))
            return bool(moments) and any(t<60 for _,t in moments) and moments[0][1]>300
        assert c.wait_for(crossed,timeout=120),[round(t,2) for _,t in moments[:8]]
        # Every sample is the model's pose at some one moment, so no ring jumps as the cycle wraps,
        # however far apart the frames are.
        for (error,t),row in zip(moments,samples):
            assert error<.02,(error,t,row)
        print('rollover crossed in',len(samples),'samples, at cycle seconds',[round(t,1) for _,t in moments],flush=True)
        assert p.poll() is None,'engine exited during rollover'
        c.close()
    finally:
        if p.poll() is None:p.terminate()
        p.wait(timeout=30)
