import ctypes,json,os,re,subprocess,sys,time
from pathlib import Path
root=Path('/home/will/WorldFoundry-wbniv');sys.path.insert(0,str(root/'tests'))
from debug_bridge_client import BridgeClient
out=Path('/tmp/arowana-level-audit')
cmd=['/tmp/wf-gompa-mipmap-production/engine/wf_game','-L'+'/home/will/WorldFoundry-wbniv/build-docker/aquarium_arowana-standalone.iff','-width=960','-height=540','--debug-bind','127.0.0.1','--debug-port','17996']
with (out/'pause.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=root/'wfsource/source/game',env=dict(os.environ,WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT)
 try:
  c=BridgeClient(port=17996,timeout=45)
  try:
   pairs=[(9,1906),(10,3009),(10,3010),(10,3011)]
   for idx,mb in pairs:c.watch(idx,mb)
   time.sleep(4)
   def sample(label):return {'label':label,'monotonic':time.monotonic(),'values':{f'{idx}:{mb}':c.mailbox_values.get((idx,mb)) for idx,mb in pairs}}
   rows=[sample('playing1')];time.sleep(2);rows.append(sample('playing2'))
   c.inject_input('joystick1_raw',1,-1);time.sleep(2);c.inject_input('joystick1_raw',0,-1);time.sleep(1)
   c.send({'op':'screenshot','filename':str(out/'settings-open.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   rows.append(sample('open1'));time.sleep(8);rows.append(sample('open2'))
   c.inject_input('joystick1_raw',0,1);time.sleep(.5)
   tree=subprocess.check_output(['xwininfo','-root','-tree']).decode();match=re.search(r'(0x[0-9a-f]+) "World Foundry"',tree);assert match
   x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.restype=ctypes.c_void_p;x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
   d=x.XOpenDisplay(None);assert d;x.XSetInputFocus(d,int(match.group(1),16),1,0);x.XFlush(d);time.sleep(.2);key=x.XKeysymToKeycode(d,0xff08);t.XTestFakeKeyEvent(d,key,1,0);x.XFlush(d);time.sleep(.3);t.XTestFakeKeyEvent(d,key,0,0);x.XFlush(d);time.sleep(3);rows.append(sample('resume'))
   c.send({'op':'screenshot','filename':str(out/'after-close.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   (out/'pause-values.json').write_text(json.dumps(rows,indent=2)+'\n')
  finally:c.close()
 finally:p.terminate();p.wait(timeout=15)
