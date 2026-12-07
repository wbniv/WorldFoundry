import ctypes,json,os,re,subprocess,sys,time
from pathlib import Path
root=Path('/home/will/WorldFoundry-wbniv');sys.path.insert(0,str(root/'tests'))
from debug_bridge_client import BridgeClient
out=Path('/tmp/arowana-level-audit/settings-apply-verified');out.mkdir(exist_ok=True)
cmd=['/tmp/wf-gompa-mipmap-production/engine/wf_game','-L/tmp/arowana-level-audit/dream/aquarium_arowana_screensaver-standalone.iff','-width=960','-height=540','--debug-bind','127.0.0.1','--debug-port','17997']
with (out/'engine.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=root/'wfsource/source/game',env=dict(os.environ,WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT)
 try:
  c=BridgeClient(port=17997,timeout=45)
  try:
   c.watch(9,1906)
   def snap(name):
    c.send({'op':'screenshot','filename':str(out/(name+'.png'))});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
   def push(bits,duration=.35):
    c.inject_input('joystick1_raw',bits,-1);time.sleep(duration);c.inject_input('joystick1_raw',0,-1);time.sleep(.5)
   def open_form():push(1,2);time.sleep(.5)
   def close_form():
    x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.restype=ctypes.c_void_p;x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
    before=c.mailbox_values.get((9,1906),0)
    tree=subprocess.check_output(['xwininfo','-root','-tree']).decode();match=re.search(r'(0x[0-9a-f]+) "World Foundry"',tree);assert match
    d=x.XOpenDisplay(None);assert d;x.XSetInputFocus(d,int(match.group(1),16),1,0);x.XFlush(d);time.sleep(.2);key=x.XKeysymToKeycode(d,0xff08);t.XTestFakeKeyEvent(d,key,1,0);x.XFlush(d);time.sleep(.3);t.XTestFakeKeyEvent(d,key,0,0);x.XFlush(d)
    deadline=time.monotonic()+20
    while time.monotonic()<deadline and c.mailbox_values.get((9,1906),0)<before+.5:time.sleep(.1)
    if c.mailbox_values.get((9,1906),0)<before+.5:raise RuntimeError('settings did not close and resume')
    time.sleep(1)
   time.sleep(5);snap('initial-on');open_form();snap('form-initial');push(1<<14);snap('form-off');close_form();snap('applied-off')
   open_form();snap('form-after-off');push(1<<13);snap('form-on');close_form();snap('applied-on')
  finally:c.close()
 finally:p.terminate();p.wait(timeout=15)
