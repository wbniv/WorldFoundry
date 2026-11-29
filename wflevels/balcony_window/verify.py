#!/usr/bin/env python3
"""Check the generated geometry against independent physical constraints and state expectations."""
from pathlib import Path
import json,math,sys,re
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import model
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
  vis0,offset0,_=model.pose(p,0)
  vis1,offset1,_=model.pose(p,1)
  vis2,offset2,_=model.pose(p,2)
  if p['kind'] in ('screen','mesh','magnet'):assert vis0 and vis1 and not vis2
  if p['kind']=='rain':assert not vis0 and vis1 and not vis2
  if p['kind']=='pv60':assert not vis0 and not vis1 and vis2
  if p['kind']=='rain':
   _,move,_=model.pose(p,1,3,0,2)
   assert move==(900 if p['carrier']==2 else 0)
  assert offset0==offset1==offset2==0
# No discarded unconnected control: all live inspection field keys are consumed.
script=(HERE/'scripts/window.fth').read_text();fields=json.loads((HERE/'settings-fields.json').read_text())
for key in ['Configuration','Carrier','View','Presentation','Handling','Labels','Solar enabled','Battery loads','Reset view']:
 assert f'{fields[key]} property@' in script,key
assert '{{actor:' not in (HERE/'balcony_window.lev').read_text()
assert (HERE.parent/'balcony_window-standalone.iff').stat().st_size>10000
report={'passed':True,'parts':len(parts),'units_per_metre':model.SPEC['world_units_per_metre'],'selected_panel':'Invictus SRF-ME-60','angle_degrees':4.4,'maximum_pv_depth_mm':92.8374,'checks':['opening and carrier pitch','six independent screen and insert positions','selected 60W only','installed depth bounds for every physical part','minimum exported polygon area','actual PV projected geometry','independent visibility and removal','all nine settings consumed','resolved actor references','standalone built']}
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
 v.step(100);assert v.errors()==(0,[]),v.errors()
 report['script_vm']='actual exported script: settings, edge controls, zoom bounds/reset, timed orbit, cutaway visibility/hold debounce and stability passed'
finally:v.close()
(HERE/'build/verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['script_vm'])
