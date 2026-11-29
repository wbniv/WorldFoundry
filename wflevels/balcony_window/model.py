"""Millimetre geometry and reversible independent screen/insert poses."""
from pathlib import Path
import json, math
HERE=Path(__file__).resolve().parent
SPEC=json.loads((HERE/'window-spec.json').read_text())
SCALE=SPEC['world_units_per_metre']/1000
W,H,D=(SPEC['opening'][k] for k in ('width','height','depth'))
PITCH=(W-2*SPEC['perimeter_face'])/6
CW,CH=PITCH, H-2*SPEC['perimeter_face']
RW,RH=CW-20,CH-20
VIEWS=['Inside','Outside','Oblique 3D','Carrier detail','Head and catches','Sill and shoes','Neighbour magnets','Electrical equipment']
# Metres, uniformly converted to the level's units by the authoring/runtime code.
VIEWPOSES=[((0,3.2,1.65),(0,0,1.65)),((0,-3.2,1.65),(0,0,1.65)),((3,-3.5,2.8),(0,0,1.65)),((.32,.65,1.65),(0,.03,1.65)),((.10,.24,2.13),(0,.035,2.12)),((-.12,.24,1.14),(-CW/2000+.0475,.039,1.085)),((CW/2000+.13,.24,1.56),(CW/2000-.007,.017,1.559)),((2.6,6,2),(2.6,.3,1.2))]
def explode_mm(kind):
 return {'screen':180,'screensection':180,'mesh':180,'magnet':180,'rain':450,'rainsection':450,'seal':450,'rim':450,'filler60':650,'pv60':850,'pvsection':850}.get(kind,0)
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
 elif kind=='rain':visible=mode==1 and not (cutaway and pick)
 elif kind=='rainsection':visible=mode==1 and cutaway and pick
 elif kind=='pvsection':visible=mode==2 and cutaway and pick
 elif kind=='seal':visible=mode>0
 elif kind in ('rim','filler60','pv60'):
  visible=mode>=2 and (not kind.endswith('60') or mode==2)
 else:visible=True
 if cutaway and pick and kind in ('screen','mesh','pv60','filler60'):visible=False
 if cutaway and kind=='frame':visible=False
 dy=0
 if pick and exploded:
  dy=explode_mm(kind)
 if pick and handling==2:
  if mode==0 and kind in ('screen','screensection','mesh','magnet'):dy+=900
  elif mode>0 and kind in ('rain','rainsection','rim','seal','filler60','pv60','pvsection'):dy+=900
 return visible,dy,pick and handling>0

def parts():
 """Part definitions use local mm coordinates; each includes its authoring origin."""
 out=[]
 def add(name,kind,origin,boxes=None,carrier=-1,**extra):
  out.append(dict(name=name,kind=kind,origin=origin,boxes=boxes or [],carrier=carrier,**extra))
 # Structural perimeter and seat rails, without permanent vertical mullions.
 bars=[([0,0,0],[W,100,25]),([0,0,H-25],[W,100,H]),([0,0,25],[25,100,H-25]),([W-25,0,25],[W,100,H-25])]
 add('Perimeter','frame',[-W/2,0,1050],bars)
 add('OuterStops','stop',[-W/2,0,1050],[([25,0,25],[W-25,5,32]),([25,0,H-32],[W-25,5,H-25])])
 add('InsertRail','seat',[-W/2,0,1050],[([25,26,25],[W-25,48,28]),([25,26,28],[W-25,29,35]),([25,26,H-28],[W-25,48,H-25]),([25,26,H-35],[W-25,29,H-28])])
 for i in range(6):
  x=25+i*PITCH-W/2;org=[x,0,1050]
  edge=SPEC['carrier_edge']
  screen=[([0,0,25],[CW,25,45]),([0,0,H-45],[CW,25,H-25]),([0,0,45],[20,25,H-45]),([CW-20,0,45],[CW,25,H-45])]
  add(f'C{i+1}_screen','screen',org,screen,carrier=i)
  section=screen[:2]
  for a,b in [(0,20),(CW-20,CW)]:
   section += [([a,0,45],[b,25,490]),([a,0,490],[b,12,528]),([a,0,528],[b,25,H-45])]
  add(f'C{i+1}_screen_section','screensection',org,section,carrier=i)
  add(f'C{i+1}_mesh','mesh',org,carrier=i,quad=[20,10,45,CW-20,10,H-45])
  # Two magnet markers are entirely in the side edges, independently visible with screen.
  add(f'C{i+1}_magnets','magnet',org,[([2,12,500],[12,22,518]),([CW-12,12,500],[CW-2,22,518])],carrier=i)
  add(f'C{i+1}_rain','rain',org,[([10,30,35],[CW-10,36,H-35])],carrier=i)
  # Cutaway duplicate preserves actual edge/thickness, with the central material omitted.
  add(f'C{i+1}_rainsection','rainsection',org,[([10,30,35],[CW-10,36,65]),([10,30,H-65],[CW-10,36,H-35]),([10,30,65],[30,36,H-65]),([CW-30,30,65],[CW-10,36,H-65])],carrier=i)
  # Vertical common mounting rim; solar cassette changes independently from outer screen.
  b=35;t=H-35
  rim=[([10,30,b],[CW-10,34,b+10]),([10,30,t-10],[CW-10,34,t]),([10,30,b+10],[20,34,t-10]),([CW-20,30,b+10],[CW-10,34,t-10])]
  add(f'C{i+1}_rim','rim',org,rim,carrier=i)
  for key in ['solar60']:
   v=SPEC['variants'][key];suffix=key[-2:];angle=math.radians(v['angle']);left=(CW-v['width'])/2
   # Whole normal stack, two layers; PV face cannot silently stand in for the complete stack.
   add(f'C{i+1}_pv{suffix}',f'pv{suffix}',[x+left,5,1050+65+v['stack']*math.sin(angle)],
       [([0,0,0],[v['width'],2,v['length']]),([0,2,0],[v['width'],v['stack'],v['length']])],carrier=i,rotation=-v['angle'])
   add(f'C{i+1}_pvsection','pvsection',[x+left,5,1050+65+v['stack']*math.sin(angle)],
       [([0,0,0],[v['width'],v['stack'],15]),([0,0,v['length']-15],[v['width'],v['stack'],v['length']]),([0,0,15],[15,v['stack'],v['length']-15]),([v['width']-15,0,15],[v['width'],v['stack'],v['length']-15])],carrier=i,rotation=-v['angle'])
   add(f'C{i+1}_fill{suffix}',f'filler{suffix}',org,carrier=i,filler=dict(width=v['width'],length=v['length'],angle=v['angle'],left=left,stack=v['stack']))
  add(f'C{i+1}_seals','seal',org,[([0,30,35],[10,36,H-35]),([CW-10,30,35],[CW,36,H-35])],carrier=i)
  add(f'C{i+1}_shoes','shoe',org,[([30,30,28],[65,48,35]),([30,45,35],[65,48,45]),([CW-65,30,28],[CW-30,48,35]),([CW-65,45,35],[CW-30,48,45])],carrier=i)
  add(f'C{i+1}_catchbase','catchbase',[x+CW/2,40,1050+H-30],[([-18,0,-10],[18,5,10]),([-5,-6,-5],[5,0,5])],carrier=i)
  add(f'C{i+1}_catches','catch',[x+CW/2,38,1050+H-30],[([-9,-2,-30],[9,1,8]),([-13,1,-5],[13,6,5])],carrier=i)
  add(f'C{i+1}_screenlock','screenlock',org,[([35,20,H-38],[65,32,H-26]),([CW-65,20,H-38],[CW-35,32,H-26])],carrier=i)
 return out
