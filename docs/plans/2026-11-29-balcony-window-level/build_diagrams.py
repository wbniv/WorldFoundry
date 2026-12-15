from pathlib import Path
import math
a=Path(__file__).resolve().parent
def svg(name,w,h,body):
 s=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>text{{font:14px sans-serif;fill:#213746}}.title{{font-size:21px;font-weight:bold}}.small{{font-size:12px}}.dim{{stroke:#316c91;stroke-width:1;fill:none}}.part{{stroke:#263c4a;stroke-width:1.2}}</style><rect width="100%" height="100%" fill="#fafcfe"/>{body}</svg>'''
 (a/name).write_text(s)
def text(x,y,s,cl=''):return f'<text x="{x}" y="{y}" class="{cl}">{s}</text>'
def rect(x,y,w,h,c):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" class="part"/>'
def line(x,y,x2,y2):return f'<path d="M{x},{y} L{x2},{y2}" class="dim"/>'
# Exact proportional front projection, 0.28 screen units per physical millimetre.
k=.28;ox=65;oz=115
b=text(30,35,'Front elevation · six independent mesh carriers','title')+text(30,61,'All physical outlines share one scale: 0.28 drawing units/mm. Dimensions in mm.')
b+=rect(ox,oz,2680*k,1110*k,'#687985')+rect(ox+25*k,oz+25*k,2630*k,1060*k,'#f4f7fa')
for i in range(6):
 x=ox+(25+i*2630/6)*k
 b+=rect(x,oz+25*k,2630/6*k,1058*k,'#a2adb4')+rect(x+20*k,oz+45*k,(2630/6-40)*k,1018*k,'#e0ebe7')
 b+=text(x+45,oz+165,f'C{i+1}')
b+=line(ox,91,ox+2680*k,91)+text(365,85,'2680 opening width')
b+=line(ox+2680*k+22,oz,ox+2680*k+22,oz+1110*k)+text(30,461,'Opening height 1110 · perimeter face 25 assumed · carrier edges 20 assumed')
b+=text(30,486,'Each carrier: 438.33 W × 1058 H · clear face: 398.33 W × 1018 H (provisional)')
b+=text(30,511,'Side magnets join C1 ↔ C2 ↔ C3 ↔ C4 ↔ C5 ↔ C6; perimeter retention is mechanical.')
b+=line(65,544,65+500*k,544)+text(65,566,'500 mm scale bar')
svg('front-elevation.svg',920,590,b)
# True isometric parts, same projection for every part; exploded translations explicit.
def iso(x,y,z):return (155+.22*(x-y)*math.sqrt(3)/2,395+.22*(x+y)/2-.22*z)
def poly(points,c):return '<polygon points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+f'" fill="{c}" fill-opacity=".74" class="part"/>'
def plane(dx,dy,dz,w,h,c):return poly([iso(dx,dy,dz),iso(dx+w,dy,dz),iso(dx+w,dy,dz+h),iso(dx,dy,dz+h)],c)
b=text(25,32,'Exploded 3D · one carrier and alternative inserts','title')+text(25,57,'Isometric projection; equal scale on X/Y/Z. Exploded offsets are display spacing, not installed depth.')
b+=plane(0,0,0,438.333,1058,'#758795')+plane(20,-200,20,398.333,1018,'#bad9c7')+plane(10,-400,10,418.333,1040,'#dcc48b')
b+=plane(10,-650,10,418.333,1040,'#a9b6c2')+plane(44.1665,-670,30,350,885,'#314e77')
for x in [35,403]:
 px,py=iso(x,-430,500);b+=f'<circle cx="{px}" cy="{py}" r="5" fill="#aa4d36"/>'
b+=text(500,111,'A  Rigid carrier: 438.33 × 1058')+text(500,138,'B  Fixed plastic pet mesh, outside')+text(500,165,'C  Rain insert + slim edge caps')+text(500,192,'D  Optional supported solar cassette')
b+=text(500,232,'A/B remain together when rain sheet is removed.')+text(500,260,'C: independent sill shoes + head catches.')+text(500,288,'D: independent inner insert row; release its catches')+text(500,311,'Solar mode stores the independent screen.')
b+=text(25,533,'C: outer cap envelope 418.33 × 1040; proposed sheet height 1030 inside caps. Final cuts: shop return.')
b+=text(25,558,'Clip dots locate the interface; current pair of head retainers and shoes is detailed in the mounting sections.')
b+=text(25,583,'C and D are alternatives here, not a required stack of every available insert.')
svg('exploded-isometric.svg',1000,610,b)
# Section envelope proportional dimensions, schematic detail separately clearly marked.
k=.39;x=160;y=90
b=text(25,31,'Side section · hard exterior boundary and depth budget','title')+text(25,56,'Physical envelope uses 0.39 drawing units/mm on both axes; depth is intentionally narrow.')
b+=rect(x,y,100*k,1110*k,'#e2e9ee')+line(x,y-10,x,y+1110*k+10)
b+=text(25,150,'OUTSIDE')+text(235,150,'BALCONY / INSIDE')
b+=line(x,y-14,x+100*k,y-14)+text(225,88,'100 maximum total assembly depth')
b+=text(235,206,'Exterior face = Y 0')+text(235,235,'Every installed component remains at Y ≥ 0.')+text(235,264,'Envelope ends at Y 100 mm.')
b+=text(235,310,'Total frame + attachments: 100 mm maximum.')+text(235,339,'Plain rain candidate: 6 mm hollow polycarbonate.')+text(235,368,'Unallocated depth is not verified clearance.')
b+=text(235,412,'Mesh / sheet / clips / gasket offsets: TBD.')+text(235,441,'Exact section comes from the fabricator;')+text(235,464,'do not invent a fitted cross-section in the model.')
b+=text(25,560,'Order from outside → inside: mesh → rain sheet → balcony-side hand-turn clips.')+text(25,585,'Lower supports carry sheet weight. Mechanical carrier stops/retainers are separate from these clips.')
svg('depth-envelope.svg',950,610,b)
# Concrete mockup uses proportional mini-front, but controls are UI not engineering drawing.
b=text(25,32,'Proposed inspection screen · desktop / remote','title')
b+=rect(20,55,650,400,'#edf2f5')+rect(690,55,290,400,'#ffffff')
b+=text(40,84,'BALCONY WINDOW  ·  Rain sheets  ·  Inside view')
for i in range(6):
 b+=rect(45+i*99,135,94,238,'#99aaa8')+rect(50+i*99,140,84,228,'#c9dacf')+text(75+i*99,398,f'C{i+1}')
b+=text(710,85,'Window inspection')+text(710,121,'Mode          [ Rain sheets       ▾ ]')+text(710,156,'Carrier        [ 3 of 6                  ]')+text(710,191,'View            [ Inside / Outside ]')+text(710,226,'Assembly    [ Fitted / Exploded ]')+text(710,261,'Labels         [ On ]')+text(710,296,'Clip detail   [ Show ]')+text(710,331,'Dimensions [ Show ]')+text(710,378,'[ Apply / Back ]     [ Cancel ]')
b+=text(40,435,'398.33 mm clear width · assumed profile, not a verified manufacturing measurement','small')
b+=text(25,493,'Selection highlights one carrier. Details identify its clips, lower supports and neighbour magnets.')+text(25,522,'Shared settings form controls state; no custom drag-and-drop interface is assumed.')+text(25,551,'Display is a proposed mockup. Final layout follows the existing World Foundry settings host.')
svg('inspection-mockup.svg',1000,575,b)
