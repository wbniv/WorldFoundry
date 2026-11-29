from pathlib import Path
from math import *
import json, urllib.request
base=Path(__file__).resolve().parent
(base/'solar-fit').mkdir(exist_ok=True)
rows=[]
for L,a,w in [(810,4.8,50),(885,4.4,60),(1040,3.8,None)]:
 t=20;D=L*sin(radians(a))+t*cos(radians(a))
 rows.append(dict(length=L,thickness=t,angle=a,depth=D,max_angle=degrees(asin(90/hypot(L,t))-atan2(t,L)),front=5,back=5+D,power=w))
(base/'solar-fit/geometry.json').write_text(json.dumps(rows,indent=2)+'\n')
for a in [4.4,4.8]:
 path=base/f'solar-fit/pvgis-{a}.json'
 if not path.exists():
  url=f'https://re.jrc.ec.europa.eu/api/v5_3/PVcalc?lat=13.70&lon=100.55&peakpower=0.3&loss=14&angle={90-a}&aspect=90&pvtechchoice=crystSi&mountingplace=free&raddatabase=PVGIS-ERA5&outputformat=json'
  try:
   with urllib.request.urlopen(url,timeout=35) as r: data=json.load(r)
   path.write_text(json.dumps(dict(source_url=url,response=data),indent=2)+'\n')
   print(a,data['outputs']['totals']['fixed']['E_y'])
  except Exception as e:print('FETCH ERROR',a,str(e))
# Exact side outlines share 0.48 drawing units/mm in both axes.
def txt(x,y,s,size=14):return f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>'
def line(x,y,X,Y,c='#496777'):return f'<path d="M{x},{y} L{X},{Y}" stroke="{c}" fill="none"/>'
def polygon(pts,fill):return '<polygon points="'+' '.join(f'{x:.3f},{y:.3f}' for x,y in pts)+f'" fill="{fill}" stroke="#213746"/>'
def write(name,w,h,b):
 (base/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="#fafcfe"/><g font-family="sans-serif" fill="#213746">{b}</g></svg>')
b=txt(25,29,'100 mm total assembly · separate screen and interchangeable insert seats',21)+txt(25,55,'True side projections: one scale in depth and height (0.48 drawing units/mm). All dimensions in mm.')
k=.48; z0=620
for col,(name,L,a,screen,fill) in enumerate([('Rain + screen',1040,0,True,'#d8c58c'),('Selected 60 W · no screen',885,4.4,False,'#5077a4')]):
 x=140+col*450;b+=txt(x-40,90,name,16)
 b+=f'<rect x="{x}" y="{z0-1110*k}" width="{100*k}" height="{1110*k}" fill="#e7edf1" stroke="#adb9c1"/>'
 b+=line(x,z0-1110*k-8,x,z0+8,'#a84535')+line(x+100*k,z0-1110*k-8,x+100*k,z0+8,'#a84535')
 if screen:
  b+=line(x+10*k,z0-(25+1060)*k,x+10*k,z0-25*k,'#33856c')
  b+=polygon([(x+30*k,z0-35*k),(x+36*k,z0-35*k),(x+36*k,z0-(35+1040)*k),(x+30*k,z0-(35+1040)*k)],fill)
  b+=txt(x+63,200,'Mesh at Y10')+txt(x+63,229,'Rain at Y30–36')
 else:
  t=20;r=radians(a)
  # bottom/outside corner, bottom/back, top/back, top/outside
  pts=[(5,0),(5+t*cos(r),t*sin(r)),(5+L*sin(r)+t*cos(r),L*cos(r)+t*sin(r)),(5+L*sin(r),L*cos(r))]
  b+=polygon([(x+y*k,z0-(65+z)*k) for y,z in pts],fill)
  b+=line(x+30*k,z0-(35+1040)*k,x+30*k,z0-35*k,'#aa8d42')
  b+=txt(x+63,200,f'{a}° inward')+txt(x+63,229,f'{L} long × 20 deep')+txt(x+63,258,f'Y5 → {max(p[0] for p in pts):.2f}')+txt(x+63,287,'Vertical cassette rim')+txt(x+63,309,'at Y30 (gold line)')
 b+=line(x,z0+21,x+100*k,z0+21)+txt(x-12,z0+43,'100 total')
b+=txt(25,700,'Depth budget: screen seat Y0–25 · common insert rim Y30 · installed hard limits Y0–100.')
b+=txt(25,726,'Solar uses the vacated screen space: front corner Y5; rear design limit Y95. Tray thickness 20 is an assumption.')
b+=txt(25,752,'Base elevations above sill: screen 25; rim/rain 35; PV tray 65. Wedges/fillers/seals are required; this is a fit study.')
write('shared-insert-side-sections.svg',1030,780,b)
# Isometric cassette rim and tilted panel, same projection for all physical parts.
def iso(x,y,z):return (150+.34*(x-y)*sqrt(3)/2,510+.34*(x+y)/2-.34*z)
def plane(x,y,z,w,h,c):return polygon([iso(x,y,z),iso(x+w,y,z),iso(x+w,y,z+h),iso(x,y,z+h)],c)
b=txt(25,30,'3D solar retrofit · vertical mounting rim, tilted tray, screen removed',21)+txt(25,57,'Equal scale on all axes. Physical offsets are installed positions; rim face shown as an outline.')
# rim rectangle opening approximated useouterplane theninner aperture
b+=plane(0,30,0,418.333,1040,'#b5bcc2')+plane(10,29.5,10,398.333,1020,'#f6f8fa')
r=radians(4.4);px=34.1665;pz=30
pts=[iso(px,5,pz),iso(px+350,5,pz),iso(px+350,5+885*sin(r),pz+885*cos(r)),iso(px,5+885*sin(r),pz+885*cos(r))]
b+=polygon(pts,'#44688e')
# Side infill faces, onlyrepresentwedge surface notframeprofiles
b+=polygon([iso(px,30,pz),iso(px,5,pz),iso(px,5+885*sin(r),pz+885*cos(r)),iso(px,30,pz+885*cos(r))],'#c1a773')
b+=txt(405,125,'Same outer mounting rim as rain insert')+txt(405,155,'Common lower shoes + head catches')+txt(405,185,'Panel tray tilts top inward by 4.4°')+txt(405,215,'Solid infill closes side/top/bottom gaps')+txt(405,260,'Independent outer screen can be stored')+txt(405,290,'No mesh shadows in the power-first mode')+txt(405,335,'All installed geometry stays within 100 mm')+txt(405,365,'Actual module box / cable bend / latch sizes: TBD')
b+=txt(25,625,'Rim benchmark 418.33 × 1040; module 350 × 885. Final rim/rebate and all hardware dimensions require shop sections.')
write('shared-insert-solar-3d.svg',960,650,b)
print(json.dumps(rows))
