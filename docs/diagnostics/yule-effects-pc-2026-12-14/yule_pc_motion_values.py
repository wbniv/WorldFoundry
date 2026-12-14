import json,os,subprocess,sys,time
from pathlib import Path
R=Path('/src');sys.path[:0]=[str(R/'tests'),str(R/'wflevels/iceland_cuckoo_village')]
from debug_bridge_client import BridgeClient
import timeline as tl
ids=json.loads((R/'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices'];out=[]
for i,(field,arg,actor,axis,mb,second,value) in enumerate((('Sea motion','sea_motion','Sea','z',3011,s,v) for s in (3,4) for v in (0,1))):
 out.append((field,arg,actor,axis,mb,second,value))
out += [('Boat motion','boat_motion','Boat','b',3013,s,v) for s in (3,4) for v in (0,1)]
results=[]
for i,(field,arg,actor,axis,mb,second,value) in enumerate(out):
 port=18800+i;env=dict(os.environ,WF_WALL_CLOCK=f'2026-12-14T10:08:{second:02}@0',WF_REST_PORT='0')
 cmd=['/build/wf-game/src/engine/wf_game','-L'+str(R/'wflevels/iceland_cuckoo_village-standalone.iff'),'-rate20','-width=640','-height=360','--vram-width=4096','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024','--debug-bind','127.0.0.1','--debug-port',str(port),f'--property=IcelandVillageSettings.{field}={value}']
 with open('/tmp/yule-motion-value.log','w') as log:
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=R/'wfsource/source/game',env=env)
  try:
   c=BridgeClient(port=port,timeout=45);key=(ids[actor],mb);c.watch(*key);c.watch(ids['Player'],1906);end=time.monotonic()+30
   while key not in c.mailbox_values or c.mailbox_values.get((ids['Player'],1906),0)<.5:
    if p.poll() is not None or time.monotonic()>end:raise RuntimeError(field+' timed out')
    time.sleep(.1)
   actual=c.mailbox_values[key];expected=tl.frame(10,8,second,**{arg:value})[0][(actor,axis)]
   error=abs(actual-expected) if axis=='z' else abs((actual-expected+.5)%1-.5)
   results.append({'field':field,'value':value,'second':second,'actual':actual,'expected':expected,'error':error});print(field,value,second,'PASS' if error<.005 else 'FAIL',flush=True);c.close()
  finally:
   p.terminate()
   try:p.wait(timeout=8)
   except subprocess.TimeoutExpired:p.kill();p.wait()
(R/'docs/diagnostics/yule-effects-pc-2026-12-14/motion-engine-values.json').write_text(json.dumps(results,indent=2)+'\n')
if any(x['error']>=.005 for x in results):sys.exit(1)
