import os,sys,time,subprocess,json
from pathlib import Path
R=Path('/src');sys.path.insert(0,str(R/'tests'));from debug_bridge_client import BridgeClient
name=sys.argv[1];stamp={'dawn':'2026-12-14T05:05:00@240','dusk':'2026-12-14T17:05:00@240'}[name]
out=Path('/build/yule-transition-'+name);out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,WF_WALL_CLOCK=stamp,WF_REST_PORT='0')
args=['/build/wf-game/src/engine/wf_game','-L'+str(R/'wflevels/iceland_cuckoo_village-standalone.iff'),'-rate20','-width=1280','-height=720','--no-fps','--vram-width=4096','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024','--debug-bind','127.0.0.1','--debug-port','18640','--property=IcelandVillageSettings.Camera motion=1']
with (out/'engine.log').open('w') as log:
 p=subprocess.Popen(args,cwd=R/'wfsource/source/game',env=env,stdout=log,stderr=subprocess.STDOUT)
 try:
  c=BridgeClient(port=18640,timeout=45)
  ids=json.loads((R/'wflevels/iceland_cuckoo_village/actor-map.json').read_text())['indices'];k=(ids['Player'],1906);c.watch(*k)
  deadline=time.monotonic()+45
  while c.mailbox_values.get(k,0)<.5:
   if p.poll() is not None or time.monotonic()>deadline:raise RuntimeError('level did not start')
   time.sleep(.1)
  timings=[];start=time.monotonic()
  for i in range(65):
   target=out/f'frame-{i:03}.png';c.send({'op':'screenshot','filename':str(target)})
   if not c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=20):raise RuntimeError('screenshot timeout')
   timings.append(round(time.monotonic()-start,3));time.sleep(.25)
  (out/'timings.json').write_text(json.dumps({'override':stamp,'elapsed':timings},indent=2)+'\n');c.close()
 finally:
  p.terminate()
  try:p.wait(timeout=8)
  except subprocess.TimeoutExpired:p.kill();p.wait()
print(name,'captured',len(timings),'frames in',timings[-1],'seconds',flush=True)
