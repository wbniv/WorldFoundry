"""Build the editable baseline-derived window scene. Run with Blender."""
from pathlib import Path
import sys, json, math, subprocess
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE));sys.path.insert(0,str(ROOT/'wflevels/baseline'))
import model
import generate as base
from wf_blender.export_level import export_scene_to_lev
base.wf_blender.register()
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'wflevels/baseline/baseline.blend'))
# Keep reviewed runtime infrastructure; source baseline is never saved over.
keep={'Level','Room','Director','Player','Camera','CameraOrigin','Directional','Ambient','Background'}
for obj in list(bpy.data.objects):
 if obj.name not in keep:bpy.data.objects.remove(obj,do_unlink=True)
base.COLLECTIONS.clear();base.MATERIALS.clear()
for c in bpy.data.collections:base.COLLECTIONS[c.name]=c
S=model.SCALE
colours={'frame':(.10,.14,.18),'stop':(.38,.45,.49),'seat':(.48,.54,.58),'screen':(.18,.25,.27),'mesh':(.28,.47,.40),'magnet':(.72,.30,.18),'seal':(.13,.17,.18),'rain':(.66,.57,.38),'rim':(.52,.59,.64),'pv50':(.08,.20,.38),'pv60':(.07,.27,.42),'filler50':(.55,.60,.64),'filler60':(.55,.60,.64),'shoe':(.64,.45,.20),'catch':(.83,.43,.19),'screenlock':(.45,.51,.55)}
colours.update(rainstrike=colours['rim'],pvstrike=colours['rim'],screenbase=colours['seat'],pvedge=(.07,.27,.42),raincaps=colours['rim'],rimadapter=colours['rim'],seatpad=colours['seal'],catchpad=colours['seal'],fixing=(.8,.83,.85),screensection=colours['screen'],rainsection=colours['rain'],pvsection=colours['rim'],catchbase=colours['seat'])
materials={k:base.material('bal_'+k,v) for k,v in colours.items()}
# A black-key cutout gives an open indicative mesh without physically modelling fibres.
materials['mesh']=base.material('petmesh',(1,1,1));m=materials['mesh'];m['wf_prelit']=True;m['wf_alpha_cutout']=True
node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(HERE/'pet-mesh.tga'));m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
m=materials['pv60'];m['wf_prelit']=True
node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(HERE/'pv60.tga'));m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def addgeo(name,kind,origin,boxes=(),quad=None,rotation=0,filler=None):
 g=base.Geometry(name)
 for j,(lo,hi) in enumerate(boxes):
  mat=materials[kind] if not kind.startswith('pv') or j==0 else materials['rim']
  if kind=='pvsection':mat=materials['pvedge'] if j%2==0 else materials['rim']
  g.box(model.world(lo),model.world(hi),mat if kind=='pvsection' else materials['rim'] if kind.startswith('pv') else mat)
  if kind=='pv60' and j==0:
   w,_,h=hi
   g.face([model.world(v) for v in [(0,-.1,0),(w,-.1,0),(w,-.1,h),(0,-.1,h)]],materials['pv60'],[(0,1),(1,1),(1,0),(0,0)])
 if quad:
  x,y,z,X,Y,Z=quad
  vs=[(x,y,z),(X,y,z),(X,Y,Z),(x,Y,Z)]
  # Repeat mesh in atlas image itself; UV orientation matches exporter examples.
  verts=[model.world(v) for v in vs];g.face(verts,materials[kind],[(0,1),(1,1),(1,0),(0,0)]);g.face(list(reversed(verts)),materials[kind],[(0,0),(1,0),(1,1),(0,1)])
 if filler:
  v=filler;a=math.radians(v['angle']);l=v['left'];rr=l+v['width'];z=65+v['stack']*math.sin(a);top=z+v['length']*math.cos(a);topY=5+v['length']*math.sin(a)
  # Continuous closed front surface around PV aperture: left/right wedge strips and top/bottom infill.
  outerL,outerR=10,model.CW-10
  for verts in [ [(outerL,30,35),(outerR,30,35),(rr,5,z),(l,5,z)], [(outerL,30,model.H-35),(outerR,30,model.H-35),(rr,topY,top),(l,topY,top)], [(outerL,30,35),(l,5,z),(l,topY,top),(outerL,30,model.H-35)], [(outerR,30,35),(rr,5,z),(rr,topY,top),(outerR,30,model.H-35)] ]:
   vs=[model.world(v) for v in verts];g.face(vs,materials[kind]);g.face(list(reversed(vs)),materials[kind])
 obj=base.actor(name,'platform','WINDOW',g.mesh(),pos=model.world(origin),fields={'Mass':0.0})
 obj.rotation_euler.x=math.radians(rotation)
 return obj
parts=model.parts();records=[]
for n,p in enumerate(parts):
 obj=addgeo(p['name'],p['kind'],p['origin'],p['boxes'],p.get('quad'),p.get('rotation',0),p.get('filler'))
 p['visibility']=100+n;obj['wf_Visibility Mailbox']=p['visibility'];records.append((p,obj))
# Small scene floor and context: no hidden collision walls over the opening.
g=base.Geometry('Floor');g.box((-60,-60,-1),(60,60,0),base.material('floor',(.16,.20,.23)))
base.actor('Floor','statplat','GROUND',g.mesh())
g=base.Geometry('WallContext');g.box((-18,-.2,0),(18,0,10.5),base.material('wall',(.65,.67,.66)));base.actor('WallContext','statplat','CONTEXT',g.mesh())
g=base.Geometry('StudioBackdrop');mat=base.material('studio',(.30,.40,.47))
g.box((-80,-65,0),(80,-64,60),mat);g.box((-80,64,0),(80,65,60),mat)
base.actor('StudioBackdrop','platform','CONTEXT',g.mesh())
# Real one-metre ruler with major divisions, not a scaled hardware fiction.
g=base.Geometry('MetreRuler');mat=base.material('ruler',(.9,.73,.35));g.box((-5,1,9.4),(5,1.06,9.46),mat)
for i in range(11):g.box((-5+i,1,9.4),(-4.96+i,1.06,9.65),mat)
base.actor('MetreRuler','platform','GUIDES',g.mesh())
# Existing equipment modelled as labelled indicative envelopes, no unselected hardware dimensions asserted.
equip=[]
for j,(name,colour) in enumerate([('MPPT',(.29,.47,.72)),('Battery_BMS',(.19,.26,.32)),('Protection',(.6,.39,.20)),('DC12V',(.3,.5,.42)),('DC24V',(.4,.5,.3))]):
 g=base.Geometry(name);g.box((0,0,0),(2.2,1.2,1.8),base.material(name,colour));o=base.actor(name,'platform','ELECTRICAL',g.mesh(),pos=(18+j*2.7,3,10));equip.append(o)
# Functional wiring diagram objects live beside the assembly; these routes are not to physical scale.
g=base.Geometry('DC_Wiring');red=base.material('wire_positive',(.75,.20,.12));black=base.material('wire_return',(.12,.13,.15))
for y,mat in [(2.5,red),(2.7,black)]:
 g.box((17,y,9.5),(31.5,y+.08,9.58),mat)
 for j in range(5):
  x=19+j*2.7;g.box((x,y,9.5),(x+.08,3.3,10.5),mat)
base.actor('DC_Wiring','platform','ELECTRICAL',g.mesh())
# The PV isolator state is visual; battery-fed strips are independently switched.
for name,visible,boxes,colour in [('PV_Isolated',302,[((16,2.5,10),(16.08,2.58,11)),((16,2.5,11),(16.8,2.58,11.08))],(.8,.4,.2)),('PV_Connected',301,[((16,2.5,10),(16.08,2.58,11.5))],(.25,.8,.4)),('Existing24VStrip',303,[((29,2,12),(32.5,2.1,12.12))],(.9,.85,.5))]:
 g=base.Geometry(name);mat=base.material(name,colour)
 for lo,hi in boxes:g.box(lo,hi,mat)
 base.actor(name,'platform','ELECTRICAL',g.mesh(),fields={'Visibility Mailbox':visible})
# Selection overlay is an inspection annotation, not extra structural framing.
for i in range(6):
 g=base.Geometry('Highlight'+str(i+1));x=(25+i*model.PITCH-model.W/2)*.01;right=x+model.CW*.01;mat=base.material('selection',(.95,.73,.22))
 for lo,hi in [((x,.96,10.75),(right,.99,10.78)),((x,.96,21.32),(right,.99,21.35)),((x,.96,10.75),(x+.03,.99,21.35)),((right-.03,.96,10.75),(right,.99,21.35))]:g.box(lo,hi,mat)
 base.actor('Highlight'+str(i+1),'platform','GUIDES',g.mesh(),fields={'Visibility Mailbox':304+i})

# Labels use ordinary exportable meshes backed by an atlas, not viewport-only text.
labels=[('BALCONY WINDOW 2680 x 1110 mm',(-12,1,24.5),24),('100 mm TOTAL DEPTH  |  PROVISIONAL PROFILES',(-12,1,22.2),24),('1 METRE',(-1.5,2,7.4),3)]
for i in range(6):labels.append((f'C{i+1}  438.33 x 1058',(-13.15+i*model.PITCH*.01,2,9.0),model.PITCH*.01-.2))
labels += [('MPPT | BATTERY + BMS | FUSES | 12V | 24V',(18,4.4,13),15),('24V: EXISTING STRIPS | STRINGS VOLTAGE TBD',(18,4.4,12),15),('FUNCTIONAL EQUIPMENT ENVELOPES - NOT TO SCALE',(18,4.4,11),15)]
labels += [('2 MODE 3 VIEW 4 EXPLODE 5 REMOVE 6 SELECT',(-12,1,27),24),('ARROWS: UP/DOWN ZOOM | LEFT/RIGHT ORBIT',(-12,1,28.4),24),('0 RESET CAMERA | HOLD 0 CUTAWAY | 7 LABELS',(-12,1,29.8),24)]
# Atlas prepared by build.py; one board per row with no geometry smaller than the minimum area.
mat=base.material('WindowLabels',(1,1,1));mat['wf_prelit']=True;node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(HERE/'labels.tga'));mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
g=base.Geometry('Labels')
widths=json.loads((HERE/'label-widths.json').read_text())
# Stack coplanar text by its real quad height, not a fixed baseline interval.
# The atlas row's aspect ratio changes with each cropped string width.
def stack_rows(indices,bottom):
 for i in indices:
  title,(x,y,_),width=labels[i]
  labels[i]=(title,(x,y,bottom),width)
  bottom+=width*32/widths[i]+.3
stack_rows(range(11,8,-1),11)
stack_rows(range(12,15),labels[0][1][2]+labels[0][2]*32/widths[0]+.5)
for i,(_,pos,w) in enumerate(labels):
 x,y,z=pos;u=widths[i]/512;h=w*32/widths[i];v=i/16;verts=[(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)]
 g.face(list(reversed(verts)),mat,[(u,v),(0,v),(0,v+1/16),(u,v+1/16)])
labelsobj=base.actor('Labels','platform','GUIDES',g.mesh(),fields={'Visibility Mailbox':300})
# Record actual authored face bounds so verification can reject coplanar overlap.
label_bounds=[]
for title,face in zip((item[0] for item in labels),g.faces):
 vertices=[g.vertices[j] for j in face]
 label_bounds.append({'text':title,'bounds':[min(v[k] for v in vertices) for k in range(3)]+[max(v[k] for v in vertices) for k in range(3)]})
(HERE/'label-layout.json').write_text(json.dumps(label_bounds,indent=2)+'\n')
# Settings owner and stable view targets.
settings=base.actor('WindowOptions','balconysettings','CONFIG',pos=(0,3,15),fields={'Editor Label':'Balcony window'})
cat=json.loads(subprocess.check_output([str(ROOT/'wftools/wf_attr_edit/target/release/catalog'),settings['wf_schema_path']],text=True));fields={f['key']:f['index'] for f in cat['fields']}
viewposes=model.VIEWPOSES
for i,(cam,target) in enumerate(viewposes):
 base.actor('Aim'+str(i),'target',pos=tuple(q*10 for q in target))
 base.actor('View'+str(i),'camshot',pos=tuple(q*10 for q in cam),fields={'Follow':'Aim'+str(i),'Target':'Aim'+str(i),'Track Object':'Aim'+str(i),'Rotation':'Fixed','Position X':'Absolute','Position Y':'Absolute','Position Z':'Absolute','Hither':.003,'Yon':300.0,'FOV':50.0,'Pan Time In Seconds':0.0})
player=bpy.data.objects['Player'];player.location=(0,25,9.2);player['wf_Visibility Mailbox']=0;player['wf_Script']='0 INDEXOF_INPUT write-mailbox';player['wf_Max Ground Speed']=0.0
bpy.data.objects['Ambient']['wf_lightRed']=.65;bpy.data.objects['Ambient']['wf_lightGreen']=.65;bpy.data.objects['Ambient']['wf_lightBlue']=.65
bpy.data.objects['Background']['wf_Background Color']=0x202d36
camera=bpy.data.objects['Camera'];camera['wf_FoggingStartDistance']=900.;camera['wf_FoggingCompleteDistance']=1000.
bpy.data.objects['Room']['wf_original_bbox']=(-90,-90,-20,90,90,80)
level=bpy.data.objects['Level'];level['wf_Number Of Mailboxes']=768;level['wf_Number Of Scratch Mailboxes']=64
# Include the full allowed far zoom/orbit plus annotation planes in the room.
# Offscreen/hidden badges are parked near the camera, never at an unbounded projection.
reach=max(max(abs(t[0]),abs(t[1]))+3*math.hypot(c[0]-t[0],c[1]-t[1]) for c,t in model.VIEWPOSES)
room_half=(reach+model.W/2000+2)*10
room=bpy.data.objects['Room'];bounds=list(room['wf_original_bbox'])
bounds[0]=bounds[1]=-room_half;bounds[3]=bounds[4]=room_half
room['wf_original_bbox']=tuple(bounds)
# Convert all context, labels, camera presets and baseline bounds from their 10-units/m authoring basis.
factor=model.SPEC['world_units_per_metre']/10
for obj in bpy.context.scene.objects:
 if obj.get('wf_baseline_collection')=='WINDOW':continue
 obj.location*=factor
 if obj.type=='MESH':
  for v in obj.data.vertices:v.co*=factor
 if 'wf_original_bbox' in obj:obj['wf_original_bbox']=tuple(v*factor for v in obj['wf_original_bbox'])
import inspection
annotation_actors=inspection.build(base,bpy,HERE)
# Main script is generated with exporter-resolved references, so no actor index literals in source.
import runtime
script=runtime.director(parts,fields)
bpy.data.objects['Director']['wf_Script']=script
(HERE/'scripts/window.fth').write_text(script+'\n')
(HERE/'scene-scale.json').write_text(json.dumps({'units_per_metre':model.SPEC['world_units_per_metre'],'ruler_width_world':10*factor,'context_uniform_factor':factor,'native_near_clip_mm':1000/model.SPEC['world_units_per_metre']},indent=2)+'\n')
# Produce reference geometry for independent verification; always update matrices before export.
bpy.context.view_layer.update()
inventory=[];min_area=1e9
for p,o in records:
 o.data.calc_loop_triangles()
 areas=[t.area for t in o.data.loop_triangles];min_area=min(min_area,min(areas))
 # Matrices include tilt and placement. Records remain in physical mm relative opening.
 points=[o.matrix_world@v.co for v in o.data.vertices]
 bounds=[min(v[k] for v in points) for k in range(3)]+[max(v[k] for v in points) for k in range(3)]
 inventory.append(dict(**p,bounds_world=bounds,minimum_triangle_area=min(areas)))
assert min_area>0.00008, f'Export polygon threshold: {min_area}'
(HERE/'part-inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
(HERE/'settings-fields.json').write_text(json.dumps(fields,indent=2)+'\n')
# Save authoring camera too; never export it as a runtime actor.
data=bpy.data.cameras.new('InspectionAuthoring');o=bpy.data.objects.new('InspectionAuthoring',data);bpy.context.scene.collection.objects.link(o);o.location=(30*factor,35*factor,28*factor);o.rotation_euler=(Vector((0,0,16.5*factor))-o.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o
bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'balcony_window.blend'))
ok,msg=export_scene_to_lev(bpy.context,str(HERE/'balcony_window.lev'));assert ok,msg
ids={o.name:i+1 for i,o in enumerate(o for o in bpy.context.scene.objects if o.get('wf_schema_path'))}
(HERE/'actor-map.json').write_text(json.dumps(dict(indices=ids,fields=fields),indent=2)+'\n')
print(msg, 'min triangle area',min_area)
