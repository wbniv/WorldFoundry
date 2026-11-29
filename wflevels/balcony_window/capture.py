#!/usr/bin/env python3
"""Capture actual native configurations; overrides use the public launch-property route."""
from pathlib import Path
import os,subprocess,time,sys,json,resource,shutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT/'tests'))
from debug_bridge_client import BridgeClient
OUT=ROOT/'docs/diagnostics/balcony-window';OUT.mkdir(exist_ok=True)
def capture(name,options):
 env=dict(os.environ,DISPLAY=(':79' if shutil.which('Xvfb') else os.environ.get('DISPLAY',':0')),LSAN_OPTIONS='detect_leaks=0',WF_REST_PORT='19887',LD_LIBRARY_PATH=str(ROOT/'engine/libs'))
 args=[str(ROOT/'engine/wf_game'),'-L'+str(ROOT/'wflevels/balcony_window-standalone.iff'),'-width=1280','-height=900','--debug-port','18887','--vram-width=5120','--vram-height=2048','--vram-slot-width=1024','--vram-slot-height=1024','--vram-perm-width=1024','--vram-perm-height=1024']
 args += ['--property=BalconySettings.'+k+'='+str(v) for k,v in options.items() if not k.startswith('_')]
 with (OUT/(name+'.log')).open('w') as log:
  p=subprocess.Popen(args,cwd=ROOT/'wfsource/source/game',env=env,stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_CORE,(0,0)))
  c=None
  try:
   c=BridgeClient(port=18887,timeout=30);time.sleep(1.5)
   ids=json.loads((HERE/'actor-map.json').read_text())['indices'];director=ids['Director']
   expected=options.get('Configuration',0)
   for mb in [1909,400,401,402,403,404,301,302,303,470,471,472]:c.watch(director,mb)
   for part in ['C3_rain','C3_pv60']:c.watch(ids[part],3010)
   for part in ['Aim4','View4','C3_catches','Camera','Aim6','View6']:
    for mb in [3009,3010,3011,3012,3013,3014]:c.watch(ids[part],mb)
   assert c.wait_for_mailbox(director,400,expected,timeout=8), 'Configuration consumer not applied'
   if name in ('settings-ui','quick-controls') or options.get('_keys'):
    from Xlib import X,XK,display,protocol
    from Xlib.ext import xtest
    d=display.Display()
    def windows(w):
     for child in w.query_tree().children:
      yield child
      yield from windows(child)
    owned=[w for w in windows(d.screen().root) if w.get_wm_name()=='World Foundry']
    assert len(owned)==1, 'UI test requires only its own World Foundry window'
    win=owned[0];previous_focus=d.get_input_focus().focus;win.set_input_focus(X.RevertToParent,X.CurrentTime);d.sync()
    def key(k,delay=.7):
     code=d.keysym_to_keycode(XK.string_to_keysym(k))
     for down in [True,False]:
      ev=(protocol.event.KeyPress if down else protocol.event.KeyRelease)(time=X.CurrentTime,root=d.screen().root,window=win,same_screen=1,child=X.NONE,root_x=0,root_y=0,event_x=0,event_y=0,state=0,detail=code)
      win.send_event(ev,event_mask=X.KeyPressMask if down else X.KeyReleaseMask);d.flush();time.sleep(delay if down else .6)

    if name=='quick-controls':
     key('2');assert c.wait_for_mailbox(director,400,1,timeout=8), 'Quick mode did not change to rain'
     key('2');assert c.wait_for_mailbox(director,400,2,timeout=8), 'Quick mode did not change to solar'
     key('3');key('4');key('6')
    elif name=='settings-ui':key('space',1.4)
    for k,delay in options.get('_keys',[]):key(k,delay)
    if options.get('_keys'):
     time.sleep(.2)
     with c._lock:
      zoom=c.mailbox_values.get((director,470),1)
      cut=bool(c.mailbox_values.get((director,472),0))
     assert zoom<.8 or options.get('_cutaway'), 'Native zoom did not approach the attachment'
     assert cut==bool(options.get('_cutaway')), 'Native cutaway state mismatch'
     if options.get('View')==4:
      with c._lock:
       ax=c.mailbox_values.get((ids['Aim4'],3009))
       cx=c.mailbox_values.get((ids['C3_catches'],3009))
      assert ax is not None and abs(ax-cx)<.001, 'Head camera must target selected catch'
    time.sleep(.3)

    if name=='settings-ui':c.send({'op':'screenshot','filename':str(OUT/'settings-form.png')});time.sleep(.4)
    if name=='settings-ui':
     key('Right');time.sleep(.5);c.send({'op':'screenshot','filename':str(OUT/'settings-draft.png')});time.sleep(.5);key('BackSpace');time.sleep(.7);c.send({'op':'screenshot','filename':str(OUT/'settings-after-back.png')});time.sleep(.5)
     applied=c.wait_for_mailbox(director,400,1,timeout=8)
    if hasattr(previous_focus,'set_input_focus'):previous_focus.set_input_focus(X.RevertToParent,X.CurrentTime)
    d.close()
    if name=='settings-ui':assert applied, 'UI Apply did not change to rain mode'
   if name!='settings-ui':
    time.sleep(.1)
    with c._lock:solar_on=bool(c.mailbox_values.get((director,301),0))
    assert solar_on==bool(options.get('Solar enabled',0) and expected==2)
   with c._lock:values={str(k):v for k,v in c.mailbox_values.items()}
   (OUT/(name+'-readback.json')).write_text(json.dumps(values,indent=2)+'\n')
   assert p.poll() is None,'Runtime exited: '+str(OUT/(name+'.log'))
   target=OUT/(name+'.png');target.unlink(missing_ok=True)
   c.send({'op':'screenshot','filename':str(target)})
   until=time.monotonic()+15
   while not target.exists() and time.monotonic()<until:
    if p.poll() is not None:raise RuntimeError('Runtime exited')
    time.sleep(.1)
   assert target.exists(),'Screenshot missing'
   errors=(OUT/(name+'.log')).read_text(errors='replace')
   assert 'zforth compile error' not in errors and 'zforth error' not in errors and 'not_a_word' not in errors and 'Abort:' not in errors and 'ASSERTION FAILED' not in errors,errors[-3000:]
   print(target,flush=True)
  finally:
   if c:c.close()
   p.terminate()
   try:p.wait(timeout=8)
   except subprocess.TimeoutExpired:p.kill();p.wait()
if __name__=='__main__':
 xvfb=subprocess.Popen(['Xvfb',':79','-screen','0','1280x960x24'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) if shutil.which('Xvfb') else None
 try:
  time.sleep(.7)
  scenarios=[('mesh-inside',{}),('rain-inside',{'Configuration':1}),('solar-oblique',{'Configuration':2,'View':2}),('solar-detail',{'Configuration':2,'View':3,'Carrier':3}),('solar-exploded',{'Configuration':2,'Presentation':1,'View':2,'Carrier':3}),('rain-removed',{'Configuration':1,'Handling':2,'Carrier':3,'View':2}),('catch-released',{'Configuration':1,'Handling':1,'Carrier':3,'View':4}),('solar-outside',{'Configuration':2,'View':1}),('electrical',{'Configuration':2,'View':7}),('solar-connected',{'Configuration':2,'View':7,'Solar enabled':1}),('battery-loads-off',{'Configuration':2,'View':7,'Battery loads':0}),('quick-controls',{})]
  close_scenarios=[
   ('head-close-fitted',{'Configuration':1,'View':4,'Carrier':3,'Labels':0,'_keys':[('Up',.8)]}),
   ('head-close-released',{'Configuration':1,'View':4,'Carrier':3,'Handling':1,'Labels':0,'_keys':[('Up',.7),('0',.9)],'_cutaway':True}),
   ('head-close-cutaway',{'Configuration':1,'View':4,'Carrier':3,'Labels':0,'_keys':[('Up',.7),('0',.9)],'_cutaway':True}),
   ('sill-close-cutaway',{'Configuration':1,'View':5,'Carrier':3,'Labels':0,'_keys':[('Up',.7),('Right',.6),('0',.9)],'_cutaway':True}),
   ('solar-layers-exploded',{'Configuration':2,'View':3,'Carrier':3,'Presentation':1,'Labels':0,'_keys':[('Up',.3)]}),
   ('solar-edge-cutaway',{'Configuration':2,'View':3,'Carrier':3,'Labels':0,'_keys':[('Up',1.1),('Right',.9),('0',.9)],'_cutaway':True}),
   ('joint-c1-close',{'View':6,'Carrier':1,'Labels':0,'_keys':[('Up',.6),('0',.9)],'_cutaway':True}),
   ('joint-c6-close',{'View':6,'Carrier':6,'Labels':0,'_keys':[('Up',.6),('0',.9)],'_cutaway':True})]
  if '--head-only' in sys.argv:scenarios=close_scenarios[:3]
  elif '--close-only' in sys.argv:scenarios=close_scenarios
  elif '--quick-only' not in sys.argv and '--ui-only' not in sys.argv and '--first' not in sys.argv:scenarios+=close_scenarios
  if '--first' in sys.argv:scenarios=scenarios[:1]
  if '--ui-only' in sys.argv:scenarios=[('settings-ui',{})]
  if '--quick-only' in sys.argv:scenarios=scenarios[-1:]
  for name,options in scenarios:capture(name,options)
  (OUT/('close-scenarios.json' if '--close-only' in sys.argv or '--head-only' in sys.argv else 'scenarios.json')).write_text(json.dumps(scenarios,indent=2)+'\n')
  if not any(a in sys.argv for a in ['--first','--ui-only','--quick-only','--close-only','--head-only']):
   import hashlib
   sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
   (OUT/'acceptance.json').write_text(json.dumps({'passed':True,'native_scenarios':len(scenarios),'scenarios':[n for n,_ in scenarios],'engine_sha256':sha(ROOT/'engine/wf_game'),'level_sha256':sha(ROOT/'wflevels/balcony_window-standalone.iff'),'settings_form_apply':'unverified; direct numbered and continuous zoom/orbit/cutaway controls are verified','units_per_metre':100},indent=2)+'\n')
 finally:
  if xvfb:xvfb.terminate();xvfb.wait()
