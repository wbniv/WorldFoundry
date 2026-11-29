"""Vector axonometric mounting views for the existing balcony brief."""
from math import sin, cos, radians

def build_3d(Drawing):
 d=Drawing('six-solar-mounting-3d',1330)
 d.text(25,38,'3D mounting views · mesh normally; solar/rain cassette when wanted',28,'bold')
 d.text(25,77,'Orthographic views · all parts 1:20 at A4 100%; 45 mm frame-depth envelope assumed.',20)
 d.text(25,104,'Backing 2 mm; PV is a face (thickness TBC). Orange dots are catch locations, not hardware size.',19)
 def poly(points,fill,stroke='#536575',width=1.2):
  pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
  d.a.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>')
 def view(ox,oy,solar=False,exploded=False):
  scale=.3125;W,H=438.333333,1060
  ca,sa=cos(radians(30)),sin(radians(30));ce,se=cos(radians(20)),sin(radians(20))
  def q(x,dep,z):return ox+scale*(ca*x+sa*dep),oy+scale*(se*sa*x-se*ca*dep-ce*z)
  def plane(x,z,w,h,dep,fill):poly([q(x,dep,z),q(x+w,dep,z),q(x+w,dep,z+h),q(x,dep,z+h)],fill)
  def cuboid(x,z,w,h,dep,thick,fill):
   poly([q(x+w,dep,z),q(x+w,dep+thick,z),q(x+w,dep+thick,z+h),q(x+w,dep,z+h)],'#40515d')
   poly([q(x,dep,z+h),q(x+w,dep,z+h),q(x+w,dep+thick,z+h),q(x,dep+thick,z+h)],'#748795')
   plane(x,z,w,h,dep,fill)
  # Retained mesh behind the removable cassette.
  plane(20,20,W-40,H-40,45,'#e4eee8')
  for x in range(30,418,24):
   a,b=q(x,45,20),q(x,45,H-20);d.path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}','#91a89c',.6)
  for z in range(30,1040,28):
   a,b=q(20,45,z),q(W-20,45,z);d.path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}','#91a89c',.6)
  for x,z,w,h in [(0,0,W,20),(0,H-20,W,20),(0,20,20,H-40),(W-20,20,20,H-40)]:
   cuboid(x,z,w,h,0,45,'#26343d')
  if solar:
   dep=-755 if exploded else -5
   cuboid(10,10,W-20,H-20,dep,2,'#c7d4dc')
   plane(54.1665,40,330,810,dep,'#163d61')
   for i in range(1,4):
    a,b=q(54.1665+330*i/4,dep,40),q(54.1665+330*i/4,dep,850)
    d.path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}','#7899b0',.7)
   for i in range(1,13):
    a,b=q(54.1665,dep,40+810*i/13),q(384.1665,dep,40+810*i/13)
    d.path(f'M{a[0]} {a[1]}L{b[0]} {b[1]}','#7899b0',.7)
   # Grips are on the backing header, not on the laminate.
   # Handles and clip shapes omitted: their real dimensions are unconfirmed.
  for x,z in [(5,180),(5,530),(5,880),(W-5,180),(W-5,530),(W-5,880),(W/2,5),(W/2,1055)]:
   cx,cy=q(x,0,z)
   d.a.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#c67a22"/>')
  return q
 d.rect(25,125,560,495,'#f7fafb','#cad5dc',12)
 d.rect(615,125,560,495,'#f7fafb','#cad5dc',12)
 d.text(45,148,'A · Normal use: mesh only',25,'bold')
 d.text(635,148,'B · Solar/rain cassette fitted',25,'bold')
 q1=view(185,540)
 q2=view(775,540,solar=True)
 d.lines(45,589,['Solar cassette stored indoors.', 'Mesh carrier stays in window.'],18,25)
 d.lines(635,589,['PV faces outdoors; mesh stays behind.', 'Captive clips retain the cassette.'],18,25)
 # Annotate the closed catch without hiding the solar face.
 a=q2(428,0,850);d.path(f'M{a[0]} {a[1]}H1100V240','#0057b8',1.8)
 d.text(1000,215,'Turn clips',19,'bold','#0057b8')
 d.text(1000,240,'release plate',18)
 d.rect(25,650,1150,600,'#f7fafb','#cad5dc',12)
 d.text(45,690,'C · Exploded view: cassette removed; mesh stays in the same carrier',25,'bold')
 q3=view(745,1055,solar=True,exploded=True)
 # Caption positions are fixed outside the projected components.
 d.lines(45,760,['Carrier is brought indoors first.', 'Turn the captive clips by hand.', 'Lift off the supported PV cassette.', 'No routine screw removal.', 'Return the mesh-only carrier.'],21,34)
 a=q3(220,-750,1030);d.path(f'M{a[0]} {a[1]}V770H530','#0057b8',1.7)
 d.lines(350,715,['Removable solar/rain cassette:', 'PV + 2 mm backing; seal behind'],19,25)
 a=q3(430,10,1040);d.path(f'M{a[0]} {a[1]}V850H1110V825','#26794c',1.7)
 d.lines(945,750,['Same aluminium', 'carrier and', 'retained pet mesh'],20,29)
 a=q3(50,-740,500);b=q3(50,-80,500)
 d.path(f'M{b[0]} {b[1]}L{a[0]} {a[1]}','#0057b8',3)
 d.path(f'M{a[0]+17} {a[1]-3}L{a[0]} {a[1]}L{a[0]+10} {a[1]+14}','#0057b8',3)
 d.lines(45,1210,['Exploded offset: 750 mm along depth for visibility; parts remain 1:20. Assembled gap is not 750 mm.'],19,25)
 d.lines(25,1290,['Default access: take carrier indoors to work on its outdoor face; direct in-place removal is not promised.'],20,25)
 return d.finish()
