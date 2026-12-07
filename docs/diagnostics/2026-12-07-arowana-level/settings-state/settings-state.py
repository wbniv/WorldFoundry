import ctypes,json,os,re,subprocess,sys,time
from pathlib import Path
from PIL import Image
root=Path('/home/will/WorldFoundry-wbniv');sys.path.insert(0,str(root/'tests'))
from debug_bridge_client import BridgeClient
out=Path('/tmp/arowana-level-audit/settings-state');out.mkdir(exist_ok=True)
cmd=['/tmp/wf-gompa-mipmap-production/engine/wf_game','-L/tmp/arowana-level-audit/dream/aquarium_arowana_screensaver-standalone.iff','-width=960','-height=540','--debug-bind','127.0.0.1','--debug-port','17998']
with (out/'engine.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=root/'wfsource/source/game',env=dict(os.environ,WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT)
 try:
  c=BridgeClient(port=17998,timeout=45)
  try:
   serial=[0];events=[]
   def snap(label):
    serial[0]+=1;path=out/('%02d-%s.png'%(serial[0],label));c.send({'op':'screenshot','filename':str(path)})
    assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=15)
    until=time.monotonic()+10
    while not path.exists() and time.monotonic()<until:time.sleep(.05)
    with Image.open(path) as im:r,g,b,*_=im.getpixel((100,70))
    modal=g>r*1.6 and g>b*1.1
    events.append(dict(label=label,path=path.name,pixel=[r,g,b],modal=modal));return modal
   def wait_state(modal,label):
    for i in range(20):
     if snap(label+'-'+str(i))==modal:return
     time.sleep(.5)
    raise RuntimeError('state not reached: '+label)
   def push(bits,duration=.35):
    c.inject_input('joystick1_raw',bits,-1);time.sleep(duration);c.inject_input('joystick1_raw',0,-1);time.sleep(.5)
   def open_form():push(1,2);wait_state(True,'form')
   def close_form():
    x=ctypes.CDLL('libX11.so.6');t=ctypes.CDLL('libXtst.so.6');x.XOpenDisplay.restype=ctypes.c_void_p;x.XKeysymToKeycode.argtypes=[ctypes.c_void_p,ctypes.c_ulong];x.XSetInputFocus.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];x.XFlush.argtypes=[ctypes.c_void_p];t.XTestFakeKeyEvent.argtypes=[ctypes.c_void_p,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
    tree=subprocess.check_output(['xwininfo','-root','-tree']).decode();match=re.search(r'(0x[0-9a-f]+) "World Foundry"',tree);assert match
    d=x.XOpenDisplay(None);assert d;x.XSetInputFocus(d,int(match.group(1),16),1,0);x.XFlush(d);time.sleep(.2);key=x.XKeysymToKeycode(d,0xff08);t.XTestFakeKeyEvent(d,key,1,0);x.XFlush(d);time.sleep(.3);t.XTestFakeKeyEvent(d,key,0,0);x.XFlush(d);wait_state(False,'scene')
   time.sleep(5);wait_state(False,'initial');open_form();push(1<<14);snap('off-form');close_form();snap('off-scene');open_form();snap('off-reopened');push(1<<13);snap('on-form');close_form();snap('on-scene')
  finally:
   (out/'events.json').write_text(json.dumps(events,indent=2)+'\n');c.close()
 finally:p.terminate();p.wait(timeout=15)
