"""Millimetre geometry and reversible independent screen/insert poses."""
from pathlib import Path
import json, math
HERE=Path(__file__).resolve().parent
SPEC=json.loads((HERE/'window-spec.json').read_text())
SCALE=SPEC['world_units_per_metre']/1000
W,H,D=(SPEC['opening'][k] for k in ('width','height','depth'))
PITCH=(W-2*SPEC['perimeter_face'])/6
CW,CH=PITCH, H-2*SPEC['perimeter_face']-SPEC['screen_head_gap']
RW,RH=CW-20,H-2*SPEC['perimeter_face']-20
I=SPEC['interface']
HANDLING=['Fitted / locked','Release retainers','Lift clear','Remove inward','Return / reseat']
VIEWS=['Inside','Outside','Oblique 3D','Carrier detail','Head and catches','Sill and shoes','Neighbour magnets','Electrical equipment']
# Metres, uniformly converted to the level's units by the authoring/runtime code.
VIEWPOSES=[((0,3.2,1.65),(0,0,1.65)),((0,-3.2,1.65),(0,0,1.65)),((3,-3.5,2.8),(0,0,1.65)),((.32,.65,1.65),(0,.03,1.65)),((-.06,.24,2.07),((I['catch_end_offset']-CW/2)/1000,.042,2.133)),((-.12,.24,1.27),(-CW/2000+.0475,.039,1.085)),((CW/2000+.13,.24,1.56),(CW/2000-.007,.017,1.559)),((2.6,6,2),(2.6,.3,1.2))]
def explode_mm(kind):
 return {'screen':180,'screensection':180,'mesh':180,'magnet':180,'rain':450,'rainsection':450,'raincaps':450,'rainstrike':450,'pvstrike':450,'seal':450,'rim':450,'rimadapter':450,'filler60':650,'pv60':850,'pvsection':850}.get(kind,0)
def world(mm):return tuple(v*SCALE for v in mm)
def fit(variant):
 v=SPEC['variants'][variant];a=math.radians(v['angle'])
 return dict(depth=v['length']*math.sin(a)+v['stack']*math.cos(a),height=v['length']*math.cos(a)+v['stack']*math.sin(a),rotation=-v['angle']/360)
def selected(i,carrier):return carrier==0 or carrier==i+1
def pose(part,mode=0,carrier=0,exploded=0,handling=0,cutaway=0):
 """Return visible, additional inward displacement, released clips. No hidden physics."""
 i=part.get('carrier',-1);kind=part['kind'];pick=selected(i,carrier)
 if kind in ('screen','mesh','magnet'):visible=mode<2
 elif kind=='screensection':visible=mode<2 and cutaway and pick
 elif kind in ('raincaps','rainstrike'):visible=mode==1
 elif kind=='pvstrike':visible=mode==2
 elif kind=='rain':visible=mode==1 and not (cutaway and pick)
 elif kind=='rainsection':visible=mode==1 and cutaway and pick
 elif kind=='pvsection':visible=mode==2 and cutaway and pick
 elif kind=='seal':visible=mode>0
 elif kind in ('rim','rimadapter','filler60','pv60'):
  visible=mode>=2 and (not kind.endswith('60') or mode==2)
 else:visible=True
 if cutaway and pick and kind in ('screen','mesh','pv60','filler60'):visible=False
 if cutaway and kind=='frame':visible=False
 dy=explode_mm(kind) if pick and exploded else 0
 dz=0
 moving=kind in (('screen','screensection','mesh','magnet') if mode==0 else ('rain','rainsection','raincaps','rainstrike','pvstrike','rim','rimadapter','seal','filler60','pv60','pvsection'))
 if pick and moving:
  if handling in (2,3):dz=I['screen_lift'] if mode==0 else I['removal_lift']
  if handling==3:dy+=I['removed_inward']
 return visible,dy,dz,pick and handling>0

def parts():
 """Part definitions use local mm coordinates; each includes its authoring origin."""
 out=[]
 def add(name,kind,origin,boxes=None,carrier=-1,**extra):
  out.append(dict(name=name,kind=kind,origin=list(origin),boxes=boxes or [],carrier=carrier,**extra))
 # Structural perimeter and seat rails, without permanent vertical mullions.
 bars=[([0,0,0],[W,100,3]),([0,0,3],[W,3,25]),([0,97,3],[W,100,25]),([0,0,22],[W,24,25]),([0,20,3],[W,23,22]),([0,27,22],[W,48,25]),([0,27,3],[W,30,22]),([0,0,H-3],[W,100,H]),([0,0,H-25],[W,3,H-3]),([0,97,H-25],[W,100,H-3]),([0,0,25],[25,100,H-25]),([W-25,0,25],[W,100,H-25])]
 add('Perimeter','frame',[-W/2,0,1050],bars)
 add('OuterStops','stop',[-W/2,0,1050],[([25,0,25],[W-25,5,32]),([25,0,H-32],[W-25,5,H-25])])
 add('InsertRail','seat',[-W/2,0,1050],[([25,27,25],[W-25,48,28]),([25,27,28],[W-25,29,35])])
 for i in range(6):
  x=25+i*PITCH-W/2;org=[x,0,1050]
  edge=SPEC['carrier_edge']
  screen=[([0,5,25],[CW,25,45]),([0,5,H-47],[CW,25,H-27]),([0,5,45],[20,25,H-47]),([CW-20,5,45],[CW,25,H-47])]
  add(f'C{i+1}_screen','screen',org,screen,carrier=i)
  section=screen[:2]
  for a,b in [(0,20),(CW-20,CW)]:
   section += [([a,5,45],[b,25,490]),([a,5,490],[b,12,528]),([a,5,528],[b,25,H-47])]
  add(f'C{i+1}_screen_section','screensection',org,section,carrier=i)
  add(f'C{i+1}_mesh','mesh',org,carrier=i,quad=[20,10,45,CW-20,10,H-47])
  # Two magnet markers are entirely in the side edges, independently visible with screen.
  add(f'C{i+1}_magnets','magnet',org,[([2,12,500],[12,22,518]),([CW-12,12,500],[CW-2,22,518])],carrier=i)
  add(f'C{i+1}_rain','rain',org,[([10,32,40],[CW-10,38,H-40])],carrier=i)
  # Cutaway duplicate preserves actual edge/thickness, with the central material omitted.
  add(f'C{i+1}_rainsection','rainsection',org,[([10,32,40],[CW-10,38,70]),([10,32,H-70],[CW-10,38,H-40]),([10,32,70],[30,38,H-70]),([CW-30,32,70],[CW-10,38,H-70])],carrier=i)
  caps=[]
  for z in (35,H-60):
   caps += [([10,30,z],[CW-10,31.5,z+25]),([10,38.5,z],[CW-10,40,z+25])]
  caps += [([10,31.5,35],[CW-10,38.5,37]),([10,31.5,H-37],[CW-10,38.5,H-35]),([10,38.5,60],[25,40,H-60]),([CW-25,38.5,60],[CW-10,40,H-60])]
  add(f'C{i+1}_raincaps','raincaps',org,caps,carrier=i)
  strikes=[]
  for cx in (70,CW-70):
   strikes += [([cx-40,40,H-48],[cx-37,51,H-35]),([cx+16,40,H-48],[cx+19,51,H-35]),([cx-37,42,H-48],[cx+16,44,H-35]),([cx-37,49,H-48],[cx+16,51,H-35])]
  add(f'C{i+1}_rainstrike','rainstrike',org,strikes,carrier=i)
  add(f'C{i+1}_pvstrike','pvstrike',org,strikes,carrier=i)
  # Vertical common mounting rim; solar cassette changes independently from outer screen.
  b=35;t=H-35
  rim=[([10,30,b],[CW-10,34,b+10]),([10,30,t-10],[CW-10,34,t]),([10,30,b+10],[20,34,t-10]),([CW-20,30,b+10],[CW-10,34,t-10])]
  add(f'C{i+1}_rim','rim',org,rim,carrier=i)
  add(f'C{i+1}_rimadapter','rimadapter',org,[([10,34,35],[CW-10,40,60]),([10,34,H-60],[CW-10,40,H-35])],carrier=i)
  for key in ['solar60']:
   v=SPEC['variants'][key];suffix=key[-2:];angle=math.radians(v['angle']);left=(CW-v['width'])/2
   # Whole normal stack, two layers; PV face cannot silently stand in for the complete stack.
   add(f'C{i+1}_pv{suffix}',f'pv{suffix}',[x+left,5,1050+65+v['stack']*math.sin(angle)],
       [([0,0,0],[v['width'],2,v['length']]),([0,2,0],[v['width'],v['stack'],v['length']])],carrier=i,rotation=-v['angle'])
   add(f'C{i+1}_pvsection','pvsection',[x+left,5,1050+65+v['stack']*math.sin(angle)],
       [( [a,yy,b],[c,YY,d]) for a,b,c,d in [(0,0,v['width'],15),(0,v['length']-15,v['width'],v['length']),(0,15,15,v['length']-15),(v['width']-15,15,v['width'],v['length']-15)] for yy,YY in [(0,2),(2,v['stack'])]],carrier=i,rotation=-v['angle'])
   add(f'C{i+1}_fill{suffix}',f'filler{suffix}',org,carrier=i,filler=dict(width=v['width'],length=v['length'],angle=v['angle'],left=left,stack=v['stack']))
  add(f'C{i+1}_seals','seal',org,[([0,29,35],[10,30,H-35]),([CW-10,29,35],[CW,30,H-35])],carrier=i)
  shoes=[];pads=[]
  for a,b in ((30,65),(CW-65,CW-30)):
   shoes += [([a,29,28],[b,45,34]),([a,42,34],[b,45,41])]
   pads += [([a,29,34],[b,42,35]),([a,29,35],[b,30,41]),([a,40,35],[b,42,41])]
  add(f'C{i+1}_shoes','shoe',org,shoes,carrier=i)
  add(f'C{i+1}_seatpads','seatpad',org,pads,carrier=i)
  bases=[];fixings=[]
  for j,cx in enumerate((70,CW-70),1):
   local=cx-CW/2
   for xa,za,xb,zb in [(-18,-10,18,-6),(-18,6,18,12),(-18,-6,-6,6),(6,-6,18,6)]:
    bases += [([local+xa,2,za],[local+xb,5,zb])]
   bases += [([local-18,-8,9],[local+18,8,12]),([local-4,-2,-4],[local+4,5,4])]
   for sx in (-12,12):fixings += [([local+sx-2.5,5,0],[local+sx+2.5,8,5])]
   pivot=[x+cx,46,1050+H-15]
   add(f'C{i+1}_catch{j}','catch',pivot,[([-9,-1,-30],[9,1,8]),([-9,5,-5],[9,8,5])],carrier=i)
   add(f'C{i+1}_catchpad{j}','catchpad',pivot,[([-9,-2,-30],[9,-1,8]),([-9,1,-30],[9,3,8])],carrier=i)
  add(f'C{i+1}_catchbase','catchbase',[x+CW/2,46,1050+H-15],bases,carrier=i)
  add(f'C{i+1}_fixings','fixing',[x+CW/2,46,1050+H-15],fixings,carrier=i)
  screenbases=[]
  for j,cx in enumerate((50,CW-50),1):
   add(f'C{i+1}_screenlock{j}','screenlock',[x+cx,26,1050+H-19],[([-6,0,-18],[6,2,7]),([-5,5,-5],[5,8,5])],carrier=i)
   local=cx-CW/2
   for xa,za,xb,zb in [(-10,0,10,2),(-10,10,10,22),(-10,2,-4,10),(4,2,10,10)]:
    screenbases += [([local+xa,2,za],[local+xb,5,zb])]
   screenbases += [([local-10,-2,19],[local+10,10,22]),([local-3,-1,3],[local+3,5,9])]
   add(f'C{i+1}_screenlowerlock{j}','screenlock',[x+cx,25,1050+15],[([-6,0,0],[6,1.5,18]),([-8,26,-4],[8,30,4])],carrier=i)
   # Lower thumb turn operates in the inward service bay, with its cam below the foot when open.
   for xa,za,xb,zb in [(-10,3,10,11),(-10,19,10,22),(-10,11,-4,19),(4,11,10,19)]:
    screenbases += [([local+xa,2,za-1085],[local+xb,5,zb-1085])]
   screenbases += [([local-10,-2,3-1085],[local+10,10,6-1085]),([local-3,-1,12-1085],[local+3,25,18-1085])]
  add(f'C{i+1}_screenbase','screenbase',[x+CW/2,26,1050+H-25],screenbases,carrier=i)

 for p in out:
  if p['kind'] not in ('screen','screensection','mesh','magnet'):continue
  p['origin'][1]=25;p['origin'][2]=1050+25
  p['boxes']=[([a[0],a[1]-25,a[2]-25],[b[0],b[1]-25,b[2]-25]) for a,b in p['boxes']]
  if 'quad' in p:
   q=p['quad'];p['quad']=[q[0],q[1]-25,q[2]-25,q[3],q[4]-25,q[5]-25]
 return out
