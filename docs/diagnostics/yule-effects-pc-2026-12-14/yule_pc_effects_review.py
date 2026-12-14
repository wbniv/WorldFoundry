import json, os, subprocess, sys, time
from pathlib import Path
ROOT=Path('/src'); sys.path.insert(0,str(ROOT/'tests'))
from debug_bridge_client import BridgeClient
OUT=ROOT/'docs/diagnostics/yule-effects-pc-2026-12-14';OUT.mkdir(parents=True,exist_ok=True)
ids=json.loads((ROOT/'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices']
cases=[('baseline',None,None),('smoke-off','Chimney smoke',0),('surf-off','Surf foam',0),('waterfall-off','Waterfall streaks',0),('grass-off','Grass',0),('puffins-off','Shore puffins',0),('sky-off','Sky',0),('show-off','Clockwork show',0),('sea-off','Sea motion',0),('boat-off','Boat motion',0),('wind-off','Changing wind',0),('wind-cycle','Wind cycle',0),('smoke-cycle','Smoke cycle',0),('spacing','Smoke phase spacing percent',0),('drift','Smoke drift cm',0),('rise','Smoke rise cm',0),('opacity','Smoke opacity percent',0),('size','Smoke starting size percent',10),('growth','Smoke growth percent',0),('fade-in','Smoke fade in percent',99),('fade-out','Smoke fade out start percent',1)]
results=[]
focus=os.environ.get('YULE_FOCUS')
if focus:
 if focus=='sky-modes':
  cases=[('sky-detail-full','Sky detail',0)]+[('preview-'+name,'Time of day',i) for i,name in enumerate(('local','dawn','day','dusk','night'))]
 elif focus=='smoke-close':
  cases=[('smoke-close-base','Chimney smoke',1),('smoke-close-off','Chimney smoke',0),('smoke-close-wind','Changing wind',0),('smoke-close-wind-cycle','Wind cycle',0),('smoke-close-cycle','Smoke cycle',0),('smoke-close-spacing','Smoke phase spacing percent',0),('smoke-close-drift','Smoke drift cm',0),('smoke-close-rise','Smoke rise cm',0),('smoke-close-opacity','Smoke opacity percent',0),('smoke-close-size','Smoke starting size percent',10),('smoke-close-growth','Smoke growth percent',0),('smoke-close-fade-in','Smoke fade in percent',99),('smoke-close-fade-out','Smoke fade out start percent',1)]
 else:
  field={'puffin':'Shore puffins','waterfall':'Waterfall streaks','show':'Clockwork show'}[focus]
  cases=[(focus+'-on-journey',field,1),(focus+'-off-journey',field,0)]
for i,(name,field,value) in enumerate(cases):
 port=18400+i; stamp={'puffin':'10:03:28','waterfall':'10:02:24','show':'10:00:10','smoke-close':'10:04:48'}.get(focus,'10:08:04'); env=dict(os.environ,WF_WALL_CLOCK='2026-12-14T'+stamp+'@0',WF_REST_PORT='0')
 args=['/build/wf-game/src/engine/wf_game','-L'+str(ROOT/'wflevels/iceland_cuckoo_village-standalone.iff'),'-rate20','-width=1280','-height=720','--no-fps','--vram-width=4096','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024','--debug-bind','127.0.0.1','--debug-port',str(port),'--property=IcelandVillageSettings.Camera motion=1']
 if field: args.append(f'--property=IcelandVillageSettings.{field}={value}')
 if focus in ('puffin','waterfall','smoke-close'):args[-2]='--property=IcelandVillageSettings.Camera motion=0'
 log=OUT/(name+'.log'); image=OUT/(name+'.png')
 with log.open('w') as f:
  p=subprocess.Popen(args,cwd=ROOT/'wfsource/source/game',env=env,stdout=f,stderr=subprocess.STDOUT)
  try:
   c=BridgeClient(port=port,timeout=45)
   try:
    k=(ids['Player'],1906);c.watch(*k)
    end=time.monotonic()+45
    while c.mailbox_values.get(k,0)<1:
     if p.poll() is not None or time.monotonic()>end: raise RuntimeError('level did not start: '+name)
     time.sleep(.1)
    time.sleep(.5)
    c.send({'op':'screenshot','filename':str(image)})
    if not c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=20): raise RuntimeError('no screenshot: '+name)
   finally:c.close()
  finally:
   p.terminate()
   try:p.wait(timeout=8)
   except subprocess.TimeoutExpired:p.kill();p.wait()
 if 'launch-override rejected' in log.read_text(errors='replace'): raise RuntimeError('override rejected: '+name)
 results.append({'case':name,'setting':field,'value':value,'image':image.name});print(name,flush=True)
(OUT/(('cases-'+focus+'.json') if focus else 'cases.json')).write_text(json.dumps(results,indent=2)+'\n')
