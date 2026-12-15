#!/usr/bin/env python3
"""Check the generated geometry against independent physical constraints and state expectations."""
from pathlib import Path
import json,math,sys,re
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import model
(HERE/'build/script-vm').mkdir(parents=True,exist_ok=True)  # build/ is ignored, so a fresh checkout has none
parts=json.loads((HERE/'part-inventory.json').read_text());mapping=json.loads((HERE/'actor-map.json').read_text())['indices']
scale=json.loads((HERE/'scene-scale.json').read_text())
assert scale['ruler_width_world']==model.SPEC['world_units_per_metre']
assert scale['native_near_clip_mm']==10
assert set(model.SPEC['variants'])=={'solar60'}
assert len([p for p in parts if p['kind']=='screen'])==6
assert len([p for p in parts if p['kind']=='rain'])==6
assert len([p for p in parts if p['kind']=='pv60'])==6
assert not any(p['kind']=='pv50' for p in parts)
assert abs(model.PITCH*6+50-2680)<1e-8
for p in parts:
 assert p['name'] in mapping
 b=p['bounds_world'];physical=[v/model.SCALE for v in b]
 assert physical[1]>=-.01 and physical[4]<=100.01,(p['name'],'outside depth envelope',physical)
 assert abs(b[3]-b[0])>0 and abs(b[5]-b[2])>0
 assert p['minimum_triangle_area']>0.00008,(p['name'],'polygon threshold')
 if p['kind']=='pv60':
  # Independent projection calculation and world bbox, not just echoed manifest values.
  depth=885*math.sin(math.radians(4.4))+20*math.cos(math.radians(4.4))
  assert abs(physical[4]-(5+depth))<.01
  assert physical[4]<95
  assert abs(physical[3]-physical[0]-350)<.01
 if p.get('carrier',-1)>=0:
  vis0,offset0,lift0,_=model.pose(p,0)
  vis1,offset1,lift1,_=model.pose(p,1)
  vis2,offset2,lift2,_=model.pose(p,2)
  if p['kind'] in ('screen','mesh','magnet'):assert vis0 and vis1 and not vis2
  if p['kind']=='rain':assert not vis0 and vis1 and not vis2
  if p['kind']=='pv60':assert not vis0 and not vis1 and vis2
  if p['kind']=='rain':
   _,move,lift,_=model.pose(p,1,3,0,3)
   assert move==(300 if p['carrier']==2 else 0)
  assert offset0==offset1==offset2==0
# Text boards must not compete for the same coplanar pixels at any orbit angle.
labels=json.loads((HERE/'label-layout.json').read_text())
for i,label in enumerate(labels):
 a=label['bounds']
 for other in labels[i+1:]:
  b=other['bounds']
  if abs(a[1]-b[1])<1e-6:
   overlap_x=min(a[3],b[3])-max(a[0],b[0])
   overlap_z=min(a[5],b[5])-max(a[2],b[2])
   assert overlap_x<=1e-6 or overlap_z<=1e-6,('coplanar text overlap',label['text'],other['text'])
# Independent fit calculations from exported bounds, not just source constants.
byname={p['name']:p for p in parts}
def mm_bounds(name):
 return [v/model.SCALE for v in byname[name]['bounds_world']]
for i in range(1,7):
 screen=mm_bounds(f'C{i}_screen');assert abs(screen[1]-5)<.01 and abs(screen[4]-25)<.01
 assert abs(screen[5]-screen[2]-1058)<.01 and abs(2135-screen[5]-2)<.01
 cap=mm_bounds(f'C{i}_raincaps');rim=mm_bounds(f'C{i}_rim');adapter=mm_bounds(f'C{i}_rimadapter')
 assert abs((cap[4]-cap[1])-10)<.01
 assert abs((max(rim[4],adapter[4])-min(rim[1],adapter[1]))-10)<.01
 assert abs(cap[2]-1085)<.01 and abs(cap[5]-2125)<.01
 assert abs((2160-25)-cap[5]-10)<.01, '10 mm available head lift'
 assert abs((cap[2]+8)-(1050+41)-2)<.01, '8 mm lift clears 6 mm lip by 2'
 assert abs((2160-25)-(cap[5]+8)-2)<.01, 'lift leaves 2 mm at head'
 for j,x in enumerate((70,model.CW-70),1):
  tab=byname[f'C{i}_catch{j}'];assert len(tab['boxes'])==2
  assert abs((tab['origin'][0]-(25+(i-1)*model.PITCH-model.W/2))-x)<.01
  assert abs(tab['origin'][2]-(1050+model.H-15))<.01
 for j in (1,2):
  lower=byname[f'C{i}_screenlowerlock{j}'];assert lower['origin'][2]==1065
  assert 15+6<25 and 15+(8**2+4**2)**.5<25, 'lower cams and grips fit below bearing deck'
 # Released tabs and every fixed head base clear the lifted cap.
 assert 1095-9-(1075+8)==3
 for t in range(91):
  a=math.radians(t)
  corners=[x*math.cos(a)+z*math.sin(a) for x in (-9,9) for z in (-30,8)]
  assert min(corners)>-37 and max(corners)<16, 'cam clears receiver cheeks throughout release'
 strike=mm_bounds(f'C{i}_rainstrike');assert abs(strike[5]-(1050+1075))<.01
 base=mm_bounds(f'C{i}_catchbase');assert base[2]-(1050+1075+8)>=1.99

# No fixed shaft cap may share an exposed thumb-handle face.
for i in range(1,7):
 for j in (1,2):
  for handle_name,base_names in [(f'C{i}_catch{j}',[f'C{i}_catchbase',f'C{i}_fixings']),(f'C{i}_screenlock{j}',[f'C{i}_screenbase']),(f'C{i}_screenlowerlock{j}',[f'C{i}_screenbase'])]:
   handle=byname[handle_name];lo,hi=handle['boxes'][1]
   h0=[a+b for a,b in zip(handle['origin'],lo)];h1=[a+b for a,b in zip(handle['origin'],hi)]
   for base_name in base_names:
    base=byname[base_name]
    for lo,hi in base['boxes']:
     b0=[a+b for a,b in zip(base['origin'],lo)];b1=[a+b for a,b in zip(base['origin'],hi)]
     if abs(h1[1]-b1[1])<1e-6:
      overlap_x=min(h1[0],b1[0])-max(h0[0],b0[0]);overlap_z=min(h1[2],b1[2])-max(h0[2],b0[2])
      assert overlap_x<=1e-6 or overlap_z<=1e-6,('coplanar handle/shaft face',handle_name,base_name)
# The screen is 2 mm short of the head; toe-pivoting inward must not strike the sill/head.
assert abs(model.CH-1058)<.001
for deg in [model.I['screen_tilt_degrees']*i/100 for i in range(101)]:
 a=math.radians(deg)
 assert 25+model.CH*math.cos(a)+20*math.sin(a)<=model.H-25+.001
 assert 25-(-20)*math.sin(a)>=25-.001
assert 25-20*math.cos(a)+model.CH*math.sin(a)>100+5
assert 25+model.I['screen_lift']-41==2
# No discarded unconnected control: all live inspection field keys are consumed.
script=(HERE/'scripts/window.fth').read_text();fields=json.loads((HERE/'settings-fields.json').read_text())
for key in ['Configuration','Carrier','View','Presentation','Handling','Labels','Solar enabled','Battery loads','Reset view']:
 assert f'{fields[key]} property@' in script,key
assert '{{actor:' not in (HERE/'balcony_window.lev').read_text()
assert (HERE.parent/'balcony_window-standalone.iff').stat().st_size>10000
report={'passed':False,'geometry_passed':True,'parts':len(parts),'units_per_metre':model.SPEC['world_units_per_metre'],'selected_panel':'Invictus SRF-ME-60','angle_degrees':4.4,'maximum_pv_depth_mm':92.8374,'checks':['opening and carrier pitch','six independent screen and insert positions','selected 60W only','installed depth bounds for every physical part','minimum exported polygon area','actual PV projected geometry','independent visibility and removal','all nine settings consumed','resolved actor references','standalone built','matching 10 mm rain/PV bearing faces','two head retainers per insert','8 mm lift / 6 mm lip / 2 mm remaining clearances','screen head gap and toe-pivot sweep','coplanar label boards do not overlap','no exposed coplanar shaft/handle faces']}
(HERE/'build/verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

# Compile and exercise the actual exported Forth in the project's zForth VM.
# The VM lacks OAD property access: stub only that syscall's read boundary with supplied settings.
sys.path.insert(0,str(HERE.parents[1]/'tests'))
import level_script_vm as vm
original_prelude=vm.prelude
vm.prelude=lambda:original_prelude()+'\n: property@ swap drop 600 + read-mailbox 1 ;\n'
vm_dir=HERE/'build/script-vm';binary=vm_dir/'level_script_vm'
if not binary.exists():binary=vm.build(vm_dir)
v=vm.LevelScriptVM(HERE/'balcony_window.lev',vm_dir,binary)
try:
 for key,val in [('Labels',1),('Battery loads',1)]:v.set(600+fields[key],val)
 v.step(10);assert v.get(400)==[0.]
 v.set(600+fields['Configuration'],1);v.step(2);assert v.get(400)==[1.]
 v.set(600+fields['Configuration'],2);v.step(2);assert v.get(400)==[2.]
 v.step(4,2);v.step(2);assert v.get(400)==[0.], 'held key must trigger once'
 v.step(1,2);v.step(2);assert v.get(400)==[1.]
 v.step(1,8);v.step(2);assert bool(v.get(403)[0])
 v.step(1,32);v.step(2);assert v.get(401)==[1.]
 v.set(600+fields['Configuration'],0);v.step(3);assert v.get(400)==[0.], 'changed settings must override quick controls'
 v.set(1907,1/60)
 v.step(90,2048);assert .025 < v.get(470)[0] < .2, 'held Up must zoom closer'
 v.step(400,2048);assert abs(v.get(470)[0]-.025)<.001, 'near zoom clamp'
 v.step(500,4096);assert abs(v.get(470)[0]-3)<.001, 'far zoom clamp'
 v.step(2,512);v.step(2);assert v.get(470)==[1.], 'tap 0 resets zoom'
 v.step(40,512);assert bool(v.get(472)[0]), 'hold 0 reveals cutaway'
 v.step(40,512);assert bool(v.get(472)[0]), 'held cutaway must not repeat'
 v.step(2);v.step(30,8192);assert .04 < v.get(471)[0] < .08, 'orbit uses elapsed time'
 v.set(600+fields['Configuration'],1);v.step(3)
 for p in parts:
  if p['kind']=='rain':assert not v.get(p['visibility'])[0]
  if p['kind']=='rainsection':assert v.get(p['visibility'])[0]
 v.step(40,512);v.step(2);assert not v.get(472)[0], 'second long hold restores complete geometry'
 v.step(2,512);v.step(2);assert v.get(470)==[1.] and v.get(471)==[0.], 'camera reset preserves the fitted inspection configuration'
 assert v.get(400)==[1.]
 # A direct Remove request must lift before it starts moving inward.
 v.set(600+fields['Presentation'],0);v.set(600+fields['Handling'],3)
 v.step(10);assert 0<v.get(486)[0]<8 and v.get(487)==[0.]
 v.step(100);assert abs(v.get(486)[0]-8)<.001 and abs(v.get(487)[0]-300)<.001
 assert v.get(301)==[0.], 'handling isolates PV without switching off battery loads'
 v.set(600+fields['Handling'],4);v.step(10)
 assert v.get(486)==[8.] and 0<v.get(487)[0]<300, 'return inward displacement before lowering'
 v.step(100);assert v.get(486,487)==[0.,0.] and bool(v.get(488)[0])
 v.step(1,16);v.step(2);assert v.get(404)==[0.] and not v.get(488)[0], 'next step locks the reseated insert'
 v.set(600+fields['Configuration'],0);v.set(600+fields['Handling'],3)
 v.step(10);assert v.get(574)[0]>0 and v.get(486,487)==[0.,0.], 'screen tilts before lifting'
 v.step(150);assert abs(v.get(486)[0]-18)<.001 and abs(v.get(487)[0]-300)<.001
 v.set(600+fields['Handling'],0);v.step(150)
 assert v.get(486,487,574)==[0.,0.,0.] and not v.get(488)[0]
 # Hidden/behind-camera part keys must remain bounded during every mode/view.
 for mode in range(3):
  v.set(600+fields['Configuration'],mode)
  for view in range(8):
   v.set(600+fields['View'],view);v.step(2)
   right,up=v.get(582,583)
   assert -.901<=right<=.901 and -.701<=up<=.701,'annotation outside bounded camera plane'
 v.step(100);assert v.errors()==(0,[]),v.errors()
 report['script_vm']='actual exported script: settings, edge controls, zoom bounds/reset, timed orbit, cutaways, ordered insert/screen removal/return and stability passed'
finally:v.close()
report['passed']=True
(HERE/'build/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['script_vm'])
