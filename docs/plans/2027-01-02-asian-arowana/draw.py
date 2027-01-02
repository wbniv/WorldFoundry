"""Project the actual bind mesh, weight transitions and armature pivots."""

import sys
from pathlib import Path
from collections import defaultdict

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'wflevels/aquarium_tanks'))
import arowana as ar

parts,_=ar.models()
lines=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1020" width="1200" height="1020">
<rect width="1200" height="1020" rx="18" fill="#0c1927"/>
<g font-family="DejaVu Sans, sans-serif" fill="#eff9ff">''']


def text(x,y,value,size=18,color='#eff9ff'):
    lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')


def project(p):
    return round(600+(p[0]+.14)*145), round(mid-145*(p[1] if top else p[2]))


def path(a,b):
    return f'M{a[0]} {a[1]}L{b[0]} {b[1]}'


def point(name):
    return project(tuple(c*ar.MODEL_SCALE for c in ar.JOINTS[name][1]))


colors={'head':'#fabb54','spine':'#ffe89a','waist':'#3fe3c9','peduncle':'#59a7ff','tail':'#cd9ffa'}
for top,mid,label in [(False,209,'01    SIDE    /    9,436 TRIANGLES'),(True,544,'02    OVERHEAD    /    FIN ROOTS'),(False,865,'03    POSE    /    12 BONES')]:
    rig=mid==865
    text(38,mid-155,label,18,'#98c7db')
    edge=defaultdict(set)
    for m in parts:
        for face in m.faces:
            for i,j in zip(face,face[1:]+face[:1]):
                a,b=sorted([project(m.vertices[i]),project(m.vertices[j])])
                if a==b:continue
                if rig:
                    w=ar.weights(m.name,m.owners[i],m.vertices[i],m.uvs[i])
                    c=colors.get(max(w,key=w.get),'#ff907d')
                else:
                    c='#72d4d1' if m.name=='ar_body' else '#ffc56d'
                edge[c].add((a,b))
    for color,segments in edge.items():
        coords=''.join(path(a,b) for a,b in sorted(segments))
        lines.append(f'<path d="{coords}" stroke="{color}" stroke-width=".95" opacity="{.46 if rig else .8}" fill="none"/>')
    if rig or top:
        for name,(parent,_) in ar.JOINTS.items():
            x,y=point(name)
            if parent:
                lines.append(f'<path d="{path(point(parent),(x,y))}" stroke="#081524" stroke-width="9"/><path d="{path(point(parent),(x,y))}" stroke="#fff6dc" stroke-width="4"/>')
        for name in ar.JOINTS:
            x,y=point(name)
            lines.append(f'<circle cx="{x}" cy="{y}" r="7" stroke="#081524" stroke-width="3" fill="#fff8d4"/>')
    if rig:
        for name,title,x,y in [('head','Head',804,736),('jaw','Jaw',959,982),('tail','Tail fan',147,732),
                               ('peduncle','Peduncle',293,732),('spine','Spine',639,735),('waist','Waist',519,735)]:
            lines.append(f'<path d="{path(point(name),(x,y+6 if y<mid else y-20))}" stroke="#fff5df" stroke-width="1.3"/>')
            text(x-len(title)*4.6,y,title)
    if top:
        for label,x,y in [('Pelvic pair',577,437),('Pectoral pair',790,391),('Barbels',1029,428)]:
            text(x,y,label,17,'#ffdeaa')
lines.append('</g></svg>')
(HERE/'wireframe.svg').write_text('\n'.join(lines)+'\n')
