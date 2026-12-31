"""Exercise the exported actors and envelope in a running desktop game."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'tests'))
from debug_bridge_client import BridgeClient

out = root/'build/crab_tanks'
actors=json.loads((out/'crab_tanks/actors.json').read_text())
game = os.environ['WF_GAME']
kinds=[name[4:] for name in actors if name.startswith('Crab') and name!='CrabTanksSettings']
assert len(kinds)==8
effects='--effects' in sys.argv
full='--full-detail' in sys.argv
rig='Detail' if full else 'Crab'
args=[a for a in sys.argv[1:] if a not in ('--effects','--full-detail')]
if full:
    args.append('--property=CrabTanksSettings.Full crab detail=1')
if effects:
    args+=['--property=LevelRenderSettings.Reflection=1','--property=CrabTanksSettings.Rising pulse=1']
inputs=[('quiet',[0]*8), ('mix',[.72,.26,.87,.34,.67,.14,.54,.79]), ('full',[1]*8)]
inputs += [('solo-'+kind,[float(j==i) for j in range(8)]) for i,kind in enumerate(kinds)]
inputs += [('reduced',[.72,.26,.87,.34,.67,.14,.54,.79]),('rest',[0]*8)]
offsets={}

with (out/'run.log').open('w') as log:
    proc=subprocess.Popen([game,'-L'+str(out/'crab_tanks-standalone.iff'),'-width=1280','-height=720',
        '--debug-port','17965','--debug-bind','127.0.0.1',*args],
        cwd=out,stdout=log,stderr=log,env=dict(os.environ,WF_REST_PORT='0',ASAN_OPTIONS='detect_leaks=0'))
    client=None
    try:
        client=BridgeClient(port=17965,timeout=25)
        for i in range(8):
            for base in (330,800):
                client.watch(3,base+i)
        for kind in kinds:
            for part in (rig,'Edge','Cap'):
                client.watch(actors[part+kind],3011)
            client.watch(actors['Point'+kind],3057)
        for slot in (260,261,340):
            client.watch(3,slot)
        for label,levels in inputs:
            client.set_mailbox(608,int(label=='reduced'),idx=3)
            for i,x in enumerate(levels):
                client.set_mailbox(600+i,x,idx=3)
            deadline=time.monotonic()+70
            while time.monotonic()<deadline:
                with client._lock:
                    vals=client.mailbox_values.copy()
                if all(abs(vals.get((3,330+i),-1)-x)<.004 and vals.get((3,800+i))==0 for i,x in enumerate(levels)):
                    break
                time.sleep(.08)
            else:
                raise AssertionError((label,vals))
            time.sleep(.55)
            with client._lock:
                vals=client.mailbox_values.copy()
            assert (vals[3,260],vals[3,261])==(int(not full),int(full))
            for i,kind in enumerate(kinds):
                z=vals[actors['Cap'+kind],3011]
                assert abs(z-(1.20+2.70*levels[i]))<.02,(label,kind,z)
                assert abs(z-vals[actors['Edge'+kind],3011])<.01
                offset=vals[actors[rig+kind],3011]-z
                assert abs(offset-offsets.setdefault(kind,offset))<.01,(label,kind,offset)
                power=vals[actors['Point'+kind],3057]
                goal=.35 if label=='reduced' else levels[i]
                assert abs(power-(.2+.8*goal))<.025,(label,kind,power)
            if effects and label.startswith('solo-'):
                assert vals[3,340]==levels.index(1.)+1,(label,vals[3,340])
            if label in ('quiet','rest','reduced'):
                assert vals[3,340]==0
            filename=('detail-' if full else '')+('fx-' if effects else '')+label+'.png'
            client.send({'op':'screenshot','filename':str(out/filename)})
            assert client.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15),label
            print('Captured',label,flush=True)
    finally:
        if client: client.close()
        proc.terminate()
        proc.wait(timeout=10)
