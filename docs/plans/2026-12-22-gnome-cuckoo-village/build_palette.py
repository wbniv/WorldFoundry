"""Run via task linux-container -- python3 docs/plans/2026-12-22-gnome-cuckoo-village/build_palette.py"""
import sys, json
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[1]/'howto/cuckoo-clock-village/palette-study'))
import palette_study as p
import numpy as np
from PIL import Image
art=d/'art/cutaway.png'
out=d/'palette-study'
title='Under the Beech · Dusk washes'
p.main(['--art',str(art),'--out',str(out),'--title',title])
a=json.loads((out/'palette.json').read_text())
names=['Ivory','Oak','Honey','Sienna','Bark','Straw','Umber','Flame','Earth','Ink','Violet','Haze']
for e,n in zip(a['palette'],names):e['name']=n
a['bands']={label:next(v for k,v in a['bands'].items() if k.startswith(key)) for key,label in [('upper','1 · Roots and dial'),('middle','2 · Workers and hearth'),('lower','3 · Planks and paper')]}
im=Image.open(art).convert('RGB')
px=np.asarray(im)
a['samples']={}
for k,(x,y) in [('Cap',(505,486)),('Breast',(661,277))]:
 a['samples'][k]={'centre':[x,y],'radius':6,'hex':'#%02x%02x%02x'%tuple(np.median(px[y-6:y+7,x-6:x+7],axis=(0,1)).astype(int))}
colors={e['name']:e['hex'] for e in a['palette']}
colors.update({k:v['hex'] for k,v in a['samples'].items()})
a['contrast']=[]
for label,f,b,role in [('Hands and numbers','Ink','Ivory','Dial'),('Windows','Flame','Earth','Night'),('Felt on oak','Cap','Oak','Avoid'),('Felt on paper','Cap','Ivory','Light backing'),('Robin','Breast','Ink','Dark recess')]:
 fg,bg=colors[f],colors[b]
 a['contrast'].append(dict(pair=label,fg=fg,bg=bg,ratio=round(float(p.contrast(p.hex_rgb(fg),p.hex_rgb(bg))),2),use=role))
a['ramps']={n:p.ramp(colors[f],colors[b],6) for n,f,b in [('Hearth','Flame','Earth'),('Wood','Honey','Ink'),('Sky','Haze','Violet'),('Felt','Cap','Earth')]}
(out/'palette.json').write_text(json.dumps(a,indent=1)+'\n')
(out/'palette-study.html').write_text(p.page(a,im).replace('overflow:hidden','overflow:auto'))
(out/'palette.gpl').write_text('GIMP Palette\nName: '+title+'\nColumns: 4\n#\n'+''.join('%3d %3d %3d\t%s %s (%.1f%%)\n'%(*e['rgb'],e['name'],e['hex'],100*e['cover']) for e in a['palette']))
print(a['contrast'])
