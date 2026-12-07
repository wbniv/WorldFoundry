import ctypes,json,os,re,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,'/home/will/WorldFoundry-wbniv/tests')
from debug_bridge_client import BridgeClient
root=Path('/home/will/WorldFoundry-wbniv');out=Path('/tmp/arowana-level-audit/long-pause')
cmd=['/tmp/wf-gompa-mipmap-production/engine/wf_game','-L'+'/tmp/arowana-level-audit/dream/aquarium_arowana_screensaver-standalone.iff','-width=960','-height=540','--debug-bind','127.0.0.1','--debug-port','17996']
with (out/'pause-values.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=root/'wfsource/source/game',env=dict(os.environ,WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT)
 try:
  c=BridgeClient(port=17996,timeout=45)
  try:
   for mb in (1906,3009,3010,3011): c.watch(9,mb)
   for mb in (3009,3010,3011): c.watch(10,mb)
   time.sleep(3)
   def sample(label):
    return {'label':label,'monotonic':time.monotonic(),'values':{str(m):c.mailbox_values.get((9,m)) for m in (1906,3009,3010,3011)},'body':{str(m):c.mailbox_values.get((10,m)) for m in (3009,3010,3011)}}
   values=[sample('playing1')];time.sleep(2);values.append(sample('playing2'))
   c.inject_input('joystick1_raw',1,-1);time.sleep(2);c.inject_input('joystick1_raw',0,-1);time.sleep(1)
   values.append(sample('open1'));c.send({'op':'screenshot','filename':str(out/'settings-open.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   c.inject_input('joystick1_raw',1<<14,-1);time.sleep(.3);c.inject_input('joystick1_raw',0,-1);time.sleep(.5)
   c.send({'op':'screenshot','filename':str(out/'settings-toggle.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   c.inject_input('joystick1_raw',1<<13,-1);time.sleep(.3);c.inject_input('joystick1_raw',0,-1);time.sleep(.5);c.send({'op':'screenshot','filename':str(out/'settings-restored.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15);time.sleep(60);values.append(sample('open2'))
   x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.restype=ctypes.c_void_p;x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p]
   (out/'xtree.txt').write_bytes(subprocess.check_output(['xwininfo','-root','-tree']));d=x.XOpenDisplay(None);assert d;x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];match=re.search(r'(0x[0-9a-f]+) \"World Foundry\"',(out/'xtree.txt').read_text());assert match;x.XSetInputFocus(d,int(match.group(1),16),1,0);x.XFlush(d);time.sleep(.2);key=x.XKeysymToKeycode(d,0xff08);t.XTestFakeKeyEvent(d,key,1,0);x.XFlush(d);time.sleep(.3);t.XTestFakeKeyEvent(d,key,0,0);x.XFlush(d);time.sleep(3);values.append(sample('resume'));c.send({'op':'screenshot','filename':str(out/'after-close.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   (out/'pause-values.json').write_text(json.dumps(values,indent=2)+'\n')
  finally:c.close()
 finally:p.terminate();p.wait(timeout=15)
