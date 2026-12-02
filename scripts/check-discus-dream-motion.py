import json,os,subprocess,sys,time
from pathlib import Path
r=Path('/src');o=r/'docs/diagnostics/discus-bundle-pc/dream';sys.path.insert(0,str(r/'tests'));from debug_bridge_client import BridgeClient
flags=(r/'wflevels/aquarium-wf_args.txt').read_text().splitlines();idx=json.loads((r/'wflevels/aquarium_discus/actor-map.json').read_text())['indices'];log=(o/'motion.log').open('w');p=subprocess.Popen([str(r/'build-docker/wf-game/src/engine/wf_game'),'-rate20','-width=960','-height=540','--debug-port','7791',*flags,'11'],cwd=o,env=dict(os.environ,DISPLAY=':99'),stdout=log,stderr=subprocess.STDOUT);c=None
try:
 c=BridgeClient(port=7791,timeout=40); names=['discus-player','discus-1','discus-2']; boxes=[3009,3010,3011]
 for n in names:
  for b in boxes:c.watch(idx[n],b)
 def sample():
  with c._lock:return {n:[c.mailbox_values.get((idx[n],b)) for b in boxes] for n in names}
 time.sleep(4);a=sample();c.send({'op':'screenshot','filename':str(o/'motion-before.png')});c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15);time.sleep(5);b=sample();c.send({'op':'screenshot','filename':str(o/'motion-after.png')});c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15);(o/'motion.json').write_text(json.dumps({'before':a,'after':b},indent=2));print(json.dumps({'before':a,'after':b}),flush=True)
 if any(not all(x is not None for x in a[n]+b[n]) or a[n]==b[n] for n in names):raise RuntimeError('fish positions missing or unchanged')
finally:
 if c:c.close()
 p.terminate();p.wait(timeout=10);log.close()
