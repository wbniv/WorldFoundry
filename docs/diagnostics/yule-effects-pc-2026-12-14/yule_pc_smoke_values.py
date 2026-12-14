import json,os,subprocess,sys,time
from pathlib import Path
R=Path('/src');sys.path[:0]=[str(R/'tests'),str(R/'wflevels/iceland_cuckoo_village')]
from debug_bridge_client import BridgeClient
import timeline as tl
ids=json.loads((R/'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices']
cases=[('Changing wind','wind',0),('Wind cycle','wind_cycle',0),('Smoke cycle','smoke_cycle',0),('Smoke phase spacing percent','smoke_spacing',0),('Smoke drift cm','smoke_drift',0),('Smoke rise cm','smoke_rise',0),('Smoke opacity percent','smoke_opacity',0),('Smoke starting size percent','smoke_size',10),('Smoke growth percent','smoke_growth',0),('Smoke fade in percent','smoke_fade_in',99),('Smoke fade out start percent','smoke_fade_out',1)]
axes={'x':3009,'y':3010,'z':3011,'a':3012,'b':3013,3040:3040,3041:3041,3042:3042};results=[]
for i,(field,arg,value) in enumerate(cases):
 port=18700+i;env=dict(os.environ,WF_WALL_CLOCK='2026-12-14T10:08:04@0',WF_REST_PORT='0')
 args=['/build/wf-game/src/engine/wf_game','-L'+str(R/'wflevels/iceland_cuckoo_village-standalone.iff'),'-rate20','-width=640','-height=360','--vram-width=4096','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024','--debug-bind','127.0.0.1','--debug-port',str(port),'--property=IcelandVillageSettings.Camera motion=1',f'--property=IcelandVillageSettings.{field}={value}']
 with open('/tmp/yule-smoke-value.log','w') as log:
  p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=R/'wfsource/source/game',env=env)
  try:
   c=BridgeClient(port=port,timeout=45)
   names=['Smoke01','Smoke02'];watch=[(ids[name],mb) for name in names for mb in axes.values()]
   for key in watch:c.watch(*key)
   c.watch(ids['Player'],1906);deadline=time.monotonic()+30
   while not all(k in c.mailbox_values for k in watch) or c.mailbox_values.get((ids['Player'],1906),0)<.5:
    if p.poll() is not None or time.monotonic()>deadline:raise RuntimeError(field+': watches timed out')
    time.sleep(.1)
   want,_=tl.frame(10,8,4,still=1,**{arg:value});worst=0;issues=[]
   for name in names:
    for a,mb in axes.items():
     expected=want[(name,a)];actual=c.mailbox_values[(ids[name],mb)];error=abs(actual-expected)
     if a in ('a','b'):error=abs((actual-expected+.5)%1-.5)
     worst=max(worst,error)
     if error>.03:issues.append((name,str(a),actual,expected))
   results.append({'field':field,'value':value,'max_error':worst,'issues':issues});print(field,'PASS' if not issues else str(issues),flush=True);c.close()
  finally:
   p.terminate()
   try:p.wait(timeout=8)
   except subprocess.TimeoutExpired:p.kill();p.wait()
(R/'docs/diagnostics/yule-effects-pc-2026-12-14/smoke-engine-values.json').write_text(json.dumps(results,indent=2)+'\n')
if any(x['issues'] for x in results):sys.exit(1)
