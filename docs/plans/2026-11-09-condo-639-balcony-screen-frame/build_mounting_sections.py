"""Uniform-scale proposed shared-interface sections from the level manifest."""
from pathlib import Path
import json,html
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'wflevels/balcony_window/window-spec.json').read_text())
I=SPEC['interface'];H=SPEC['opening']['height'];S=4
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="850" viewBox="0 0 1000 850">','<rect width="1000" height="850" fill="white"/>']
def text(x,y,t,size=18,colour='#213746'):
 out.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{colour}">{html.escape(t)}</text>')
def section(x,y,zmax,zmin,title):
 text(x,y-25,title,23);y+=8
 def point(Y,Z):return x+Y*S,y+(zmax-Z)*S
 def box(Y,Z,YY,ZZ,fill,stroke='#45535d',dash=''):
  a,b=point(Y,ZZ);out.append(f'<rect x="{a}" y="{b}" width="{(YY-Y)*S}" height="{(ZZ-Z)*S}" fill="{fill}" stroke="{stroke}" stroke-width="1"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
 def dim(Y,Z,ZZ,label):
  a,b=point(Y,Z);_,bb=point(Y,ZZ)
  out.append(f'<path d="M {a} {b} V {bb} M {a-5} {b} h 10 M {a-5} {bb} h 10" fill="none" stroke="#0057b8" stroke-width="1.5"/>')
  text(a+9,(b+bb)/2+6,label,17,'#0057b8')
 for Y in (0,25,30,40,100):
  a,b=point(Y,zmax);_,bb=point(Y,zmin)
  out.append(f'<path d="M {a} {b} V {bb}" stroke="#d5dee4" stroke-dasharray="3 4"/>')
 text(x,y+(zmax-zmin)*S+25,'Y0 exterior  →  Y100 balcony side',16)
 return box,dim,point
text(30,32,'COMMON RAIN / FUTURE SOLAR INTERFACE · P = PROPOSED',24)
text(30,61,'Both sections: 4 drawing units = 1 mm. Dashed blue = lifted 8 mm. Not released shop cuts.',17)
b,dim,_=section(40,110,1110,1030,'HEAD · common cap and two fixed retainers')
b(0,H-3,100,H,'#dce3e8');b(0,H-25,3,H-3,'#dce3e8');b(97,H-25,100,H-3,'#dce3e8')
top=I['head_cap_top'];lift=I['removal_lift'];clear=I['head_clearance_z'];pivot=H-I['catch_pivot_below_head']
b(30,top-25,40,top,'#c5a476');b(30,top-25+lift,40,top+lift,'none','#0057b8','5 3')
# True-sized depth projection of receiver jaws and normal-axis cam.
b(42,1062,44,top,'#a8956b');b(49,1062,51,top,'#a8956b')
b(42,1062+lift,44,top+lift,'none','#0057b8','5 3');b(49,1062+lift,51,top+lift,'none','#0057b8','5 3')
b(48,1085,51,1107,'#95a4af');b(38,1104,54,1107,'#95a4af')
b(45,pivot-30,47,pivot+8,'#c26c32');b(44,pivot-30,45,pivot+8,'#263d37');b(47,pivot-30,49,pivot+8,'#263d37')
b(51,pivot-5,54,pivot+5,'#c26c32')
dim(58,top,clear,'10 head gap');dim(83,top+lift,clear,'2 clear')
text(480,139,'A  Two quarter-turn cams: pivot Z1095',18)
text(480,174,'B  Fixed base / cleat at Z1085–1107',18)
text(480,209,'C  Receiver jaws on removable edge cap',18)
text(480,244,'Slot 5 = cam 2 + compressed pads 1 / 2',18)
text(480,279,'Released cam lowest Z1086 > lifted top 1083',18)
text(480,314,'Access below head; positive closed lock required',18)
b,dim,_=section(40,520,75,20,'SILL · shoe, pads and retaining lip')
b(0,22,24,25,'#dce3e8');b(27,22,48,25,'#dce3e8');b(97,20,100,25,'#dce3e8');b(27,25,48,28,'#95a4af');b(27,28,29,35,'#95a4af')
b(29,28,45,34,'#a8956b');b(42,34,45,41,'#a8956b');b(29,34,42,35,'#263d37');b(29,35,30,41,'#263d37');b(40,35,42,41,'#263d37')
b(30,35,40,60,'#c5a476');b(30,43,40,68,'none','#0057b8','5 3');b(32,40,38,75,'#d8c8a7')
dim(57,35,41,'6 capture');dim(82,41,43,'2 clear')
text(480,551,'D  Padded lower bearing: datum Z35',18)
text(480,586,'E  Lip top Z41: lift foot to Z43',18)
text(480,621,'10 mm cap + 1 / 2 mm compressed pads',18)
text(480,656,'inside a 13 mm receiver pocket',18)
text(480,691,'The same feet/seats accept the future solar rim',18)
text(30,815,'Sections project hardware at its fixing stations. Screen service locks are separate; see native screen view.',16)
text(30,838,'Material, loading, thermal allowance, drainage and actual profiles require installer/supplier details.',16)
out.append('</svg>');(HERE/'shared-mounting-sections.svg').write_text('\n'.join(out)+'\n')
print(HERE/'shared-mounting-sections.svg')
