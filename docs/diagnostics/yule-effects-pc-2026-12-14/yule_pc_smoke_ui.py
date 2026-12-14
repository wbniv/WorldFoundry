import os,sys,time,subprocess
from pathlib import Path
R=Path('/src');sys.path.insert(0,str(R/'tests'));from debug_bridge_client import BridgeClient
out=R/'docs/diagnostics/yule-effects-pc-2026-12-14';log=(out/'smoke-ui.log').open('w')
env=dict(os.environ,WF_WALL_CLOCK='2026-12-14T10:08:04@0',WF_REST_PORT='0')
args=['/build/wf-game/src/engine/wf_game','-L'+str(R/'wflevels/iceland_cuckoo_village-standalone.iff'),'-rate20','-width=1280','-height=720','--vram-width=4096','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024','--debug-bind','127.0.0.1','--debug-port','18590','--property=IcelandVillageSettings.Camera motion=1']
p=subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT,cwd=R/'wfsource/source/game',env=env)
try:
 c=BridgeClient(port=18590,timeout=45)
 def tap(v,t=.23):
  c.inject_input('joystick1_raw',v,-1);time.sleep(t);c.inject_input('joystick1_raw',0,-1);time.sleep(.3)
 def shot(name):
  c.send({'op':'screenshot','filename':str(out/(name+'.png'))})
  if not c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=20):raise RuntimeError(name)
 time.sleep(3);tap(1,1.5);tap(1<<11)
 for i in range(3):tap(1<<12)
 tap(1<<13)
 for i,name in enumerate(['visibility','wind','wind-cycle','smoke-cycle','spacing','drift','rise','opacity','size','growth','fade-in','fade-out']):
  tap(1<<14);shot('ui-smoke-'+name);tap(1<<13)
  if i<11:tap(1<<12)
  print(name,flush=True)
 c.close()
finally:
 p.terminate()
 try:p.wait(timeout=8)
 except subprocess.TimeoutExpired:p.kill();p.wait()
 log.close()
