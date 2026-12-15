"""Camera-facing inspection legends and part keys, authored as ordinary level meshes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROWS=[
 'RAIN/PV: two head retainers + two lower shoes (P)',
 'A turn tab | B fixed pivot/base | C receiver/cap',
 'P: cap 10 mm | capture 6 | lift 8 | remaining gap 2',
 'Receiver captures both wind directions, not friction',
 'SILL: D padded bearing shoe | E retaining lip',
 'The foot bears on the shoe; the lip retains inward',
 'P: lift 8 mm clears the 6 mm lip by 2 mm',
 'P: 10 mm foot + 1/2 mm pads in a 13 mm pocket',
 'JOINT: F magnets link neighbouring screen edges',
 'Magnets do not carry rain/solar insert loads',
 'G edge seal is present in rain / solar modes',
 'Cutaway skin is omitted to reveal the magnet',
 'CASSETTE: C common rim/cap uses the same seats',
 'J laminate 2 mm; total support stack 20 mm (P)',
 '4.4 deg tray; rear Y92.84 / maximum 100 mm',
 'Rain and solar use the same 10 mm contact depth',
 '0 FITTED: feet bearing; both retainers engaged',
 '1 RELEASE: open both captive head retainers',
 '2 LIFT: raise 8 mm, then clear the lower lips',
 '3 REMOVE: bring the supported insert inward',
 '4 RESEAT: return and lower; next 5 locks it',
 'Inner insert out; release four locks; tilt top inward',
 'SOLAR: isolate, disconnect unloaded branch first',
 'P = proposed target; actual hardware / cuts TBD',
 '5 NEXT STEP | 4 EXPLODE | 7 LABELS | hold 0 CUT',
 '2 SCREEN: lift 18 mm clear of inner insert shoes',
 'RAIN: 6 mm sheet retained in slim 10 mm caps (P)',
 'Head gap 10 - lift 8 = 2 mm remaining (P)',
 'Shoe and catch stay fixed; the insert moves',
 'Screens remain independently supported',
 'SCREEN: A upper / D lower locks (four total)',
 '',
]
PANELS=[('HeadLegend',520,(0,1,2,3)),('SillLegend',521,(4,5,6,7)),('JointLegend',522,(8,9,10,11)),('PVLegend',523,(12,13,14,15)),('OverviewLegend',524,(0,27,28,29)),('ScreenLegend',544,(30,21,25,29))]
BADGES=[('TagA','A',4,-1,1),('TagB','B',4,1,1),('TagC','C',4,1,-1),('TagD','D',5,-1,-1),('TagE','E',5,1,1),('TagF','F',6,1,1),('TagG','G',6,-1,-1),('TagJ','J',3,-1,1),('TagRim','C',3,1,-1)]
def assets(directory):
 im=Image.new('RGB',(512,512),(15,25,35));draw=ImageDraw.Draw(im)
 f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
 for i,t in enumerate(ROWS):
  assert f.getlength(t)<500,t
  draw.text((6,i*16+1),t,font=f,fill=(237,242,246))
 for i,c in enumerate('ABCDEFGJ'):
  draw.rectangle((i*32,496,i*32+31,511),fill=(245,211,112))
  draw.text((i*32+11,496),c,font=f,fill=(15,25,35))
 im.save(Path(directory)/'inspection.tga')
def build(base,bpy,directory):
 mat=base.material('InspectionText',(1,1,1));mat['wf_prelit']=True
 node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(Path(directory)/'inspection.tga'))
 mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 actors=[];w=1.72;rh=w/32
 def row(g,idx,slot):
  z=slot*rh;v=idx/32
  g.face([(0,0,z),(w,0,z),(w,0,z+rh),(0,0,z+rh)],mat,[(0,v+1/32),(1,v+1/32),(1,v),(0,v)])
 def board(name,mailbox,rows):
  g=base.Geometry(name)
  for idx,slot in rows:row(g,idx,slot)
  base.actor(name,'platform','ANNOTATIONS',g.mesh(),fields={'Visibility Mailbox':mailbox,'Mass':0.0})
  actors.append(name)
 for name,mb,rs in PANELS:board(name,mb,[(r,6-i) for i,r in enumerate(rs)])
 for i in range(5):board('StepLegend'+str(i),525+i,[(16+i,2)])
 board('ScreenRelease',542,[(21,2)])
 board('ScreenLift',543,[(25,2)])
 board('InspectionFooter',530,[(23,0)])
 board('InspectionKeys',531,[(24,1)])
 board('SolarHandling',532,[(22,1)])
 white=base.material('InspectionLeader',(.96,.88,.60));white['wf_prelit']=True
 for i,(name,letter,view,side,up) in enumerate(BADGES):
  g=base.Geometry(name);x=side*1.5;z=up*.75
  # A thin ribbon ends at a keyed label; inspection geometry is not a physical fixing.
  endx=side*.95;endz=up*.475
  g.face([(0,0,-.025),(endx,0,endz-.025),(endx,0,endz+.025),(0,0,.025)],white)
  left=x-.5;right=x+.5;bottom=z-.25;top=z+.25;col='ABCDEFGJ'.index(letter);u=col/16
  g.face([(left,0,bottom),(right,0,bottom),(right,0,top),(left,0,top)],mat,[(u,1),(u+1/16,1),(u+1/16,31/32),(u,31/32)])
  base.actor(name,'platform','ANNOTATIONS',g.mesh(),fields={'Visibility Mailbox':533+i,'Mass':0.0})
  actors.append(name)
 # True-length dimension witnesses are annotations, not fabricated parts.
 import model
 for name,mb,x,z0,z1,extra in [('HeadGapWitness',545,100,model.H-35,model.H-25,model.H-27),('LiftWitness',546,85,35,43,41),('ScreenLiftWitness',547,85,25,43,None)]:
  g=base.Geometry(name)
  def box(a,b):g.box(model.world(a),model.world(b),white)
  box((x,53,z0),(x+.5,53.5,z1))
  for z in (z0,z1):box((x-2,53,z),(x+3,53.5,z+.5))
  if extra is not None:box((x-2,53,extra),(x+3,53.5,extra+.5))
  base.actor(name,'platform','ANNOTATIONS',g.mesh(),fields={'Visibility Mailbox':mb,'Mass':0.0})

 return actors

def runtime(actor,n):
 import model
 cam=actor('Camera');lines=[];S=model.SCALE
 for mb,field in [(550,'X_POS'),(551,'Y_POS'),(552,'Z_POS'),(553,'ROTATION_C'),(554,'ROTATION_B')]:
  lines.append(f' INDEXOF_{field} {cam} read-actor-mailbox {mb} bw!')
 lines += [' 553 bw@ bw-sin 555 bw! 553 bw@ bw-cos 556 bw! 554 bw@ bw-sin 557 bw! 554 bw@ bw-cos 558 bw!',
 ' 555 bw@ 558 bw@ * 559 bw! 556 bw@ 558 bw@ * 560 bw! 557 bw@ 561 bw!',
 ' 556 bw@ 562 bw! 555 bw@ negate 563 bw! 555 bw@ 557 bw@ * negate 564 bw! 556 bw@ 557 bw@ * negate 565 bw! 558 bw@ 566 bw!',
 f' 401 bw@ 0 > if 401 bw@ else 3 then 1 - {n(model.PITCH*S)} * {n((25-model.W/2)*S)} + 569 bw!']
 # Native camera-oriented panels, just beyond the 1-unit near plane.
 for name in [p[0] for p in PANELS]+['StepLegend'+str(i) for i in range(5)]+['InspectionFooter','InspectionKeys','SolarHandling','ScreenRelease','ScreenLift']:
  ref=actor(name)
  lines += [f' 550 bw@ 559 bw@ 1.2 * + 562 bw@ -.86 * + 564 bw@ -.65 * + {ref} bw-x',
   f' 551 bw@ 560 bw@ 1.2 * + 563 bw@ -.86 * + 565 bw@ -.65 * + {ref} bw-y',
   f' 552 bw@ 561 bw@ 1.2 * + 566 bw@ -.65 * + {ref} bw-z',
   f' 554 bw@ {ref} bw-a 0 {ref} bw-b 553 bw@ negate {ref} bw-c']
 conditions=['402 bw@ 4 = 400 bw@ 0 > &','402 bw@ 5 = 400 bw@ 0 > &','402 bw@ 6 =','402 bw@ 3 = 400 bw@ 2 = &','402 bw@ 3 < 402 bw@ 7 = | 402 bw@ 3 = 400 bw@ 2 < & | 400 bw@ 0 > &','400 bw@ 0 = 402 bw@ 6 <> &']
 for (_,mb,_),cond in zip(PANELS,conditions):lines.append(f' 405 bw@ {cond} & {mb} bw!')
 for i in range(5):lines.append(f' 405 bw@ 489 bw@ {i} = & '+('400 bw@ 0 > &' if i in (1,2) else '')+f' {525+i} bw!')
 lines += [' 405 bw@ 400 bw@ 0 = & 489 bw@ 1 = & 542 bw!', ' 405 bw@ 400 bw@ 0 = & 489 bw@ 2 = & 543 bw!']
 lines += [' 405 bw@ 530 bw!', ' 400 bw@ 2 = 404 bw@ 0 > & dup 570 bw! 0 = 405 bw@ & 531 bw! 570 bw@ 405 bw@ & 532 bw!']
 anchors={
  'A':(70,47,1050+model.H-37,False),
  'B':(70,51,1050+model.H-7,False),
  'C':(90,51,1050+model.H-45,True),
  'D':(47.5,37,1050+35,False),
  'E':(47.5,45,1050+38,False),
  'F':(model.CW-7,22,1050+509,False),
  'G':(model.CW-2,30,1050+500,True),
  'J':(model.CW/2+175,39,1558,True)}
 for i,(name,letter,view,side,up) in enumerate(BADGES):
  ref=actor(name);x,y,z,moving=anchors[letter]
  if name=='TagRim':x=model.CW-15;y=34;z=1558
  cond=f'405 bw@ 402 bw@ {view} = &'
  if letter=='F':cond+=' 400 bw@ 2 < &'
  elif letter=='J' or name=='TagRim':cond+=' 400 bw@ 2 = &'
  elif letter in ('B','C','G'):cond+=' 400 bw@ 0 > &'
  lines.append(f' {cond} {533+i} bw!')
  lines.append(f' {n(x*S)} 569 bw@ + 571 bw! {n(y*S)} 572 bw! {n(z*S)} 573 bw!')
  if letter in ('F','G'):lines.append(f' 401 bw@ 6 = if {n((model.CW-x)*S)} 569 bw@ + 571 bw! then')
  if letter=='D':lines.append(f' 400 bw@ 0 = if {n(50*S)} 569 bw@ + 571 bw! {n(55*S)} 572 bw! {n(1065*S)} 573 bw! then')
  if letter=='F':lines.append(f' 400 bw@ 0 = if 25 3 579 bw@ * - 484 578 bw@ * + 487 bw@ + {n(S)} * 572 bw! 1075 3 578 bw@ * + 484 579 bw@ * + 486 bw@ + {n(S)} * 573 bw! then')
  if letter=='A':
   lines.append(f' 400 bw@ 0 = if {n(50*S)} 569 bw@ + 571 bw! {n(29*S)} 572 bw! {n((1050+model.H-32)*S)} 573 bw! then')
  if letter=='A':lines.append(f' 488 bw@ if {n(40*S)} 569 bw@ + 571 bw! {n(47*S)} 572 bw! {n((1050+model.H-15)*S)} 573 bw! then')
  if letter=='A':lines.append(f' 400 bw@ 0 = 488 bw@ & if {n(32*S)} 569 bw@ + 571 bw! {n(29*S)} 572 bw! {n((1050+model.H-19)*S)} 573 bw! then')
  if moving:lines.append(f' 572 bw@ 487 bw@ {n(S)} * + 572 bw! 573 bw@ 486 bw@ {n(S)} * + 573 bw!')
  # Project the true part anchor onto a camera-facing annotation plane.
  # This keeps keys readable and visible through hardware without enlarging parts.
  lines += [' 571 bw@ 550 bw@ - 559 bw@ * 572 bw@ 551 bw@ - 560 bw@ * + 573 bw@ 552 bw@ - 561 bw@ * + 580 bw!',
   ' 1.3 580 bw@ 1 max / 581 bw!',
   ' 571 bw@ 550 bw@ - 562 bw@ * 572 bw@ 551 bw@ - 563 bw@ * + 581 bw@ * 582 bw!',
   ' 571 bw@ 550 bw@ - 564 bw@ * 572 bw@ 551 bw@ - 565 bw@ * + 573 bw@ 552 bw@ - 566 bw@ * + 581 bw@ * 583 bw!',
   f' {533+i} bw@ 580 bw@ 1 > & 582 bw@ -.9 >= & 582 bw@ .9 <= & 583 bw@ -.7 >= & 583 bw@ .7 <= & if',
   ' else 0 582 bw! 0 583 bw! 0 '+str(533+i)+' bw! then',
   f' 550 bw@ 559 bw@ 1.3 * + 562 bw@ 582 bw@ * + 564 bw@ 583 bw@ * + {ref} bw-x',
   f' 551 bw@ 560 bw@ 1.3 * + 563 bw@ 582 bw@ * + 565 bw@ 583 bw@ * + {ref} bw-y',
   f' 552 bw@ 561 bw@ 1.3 * + 566 bw@ 583 bw@ * + {ref} bw-z',
   f' 554 bw@ {ref} bw-a 0 {ref} bw-b 553 bw@ negate {ref} bw-c']
  for field in ('X_SCALE','Y_SCALE','Z_SCALE'):lines.append(f' .045 INDEXOF_{field} {ref} write-actor-mailbox')
 for name,mb,view,mode in [('HeadGapWitness',545,4,'400 bw@ 0 >'),('LiftWitness',546,5,'400 bw@ 0 >'),('ScreenLiftWitness',547,5,'400 bw@ 0 =')]:
  ref=actor(name)
  lines += [f' 405 bw@ 402 bw@ {view} = & {mode} & 403 bw@ 0 = & {mb} bw!',f' 569 bw@ {ref} bw-x 0 {ref} bw-y {n(1050*S)} {ref} bw-z']
 return lines
