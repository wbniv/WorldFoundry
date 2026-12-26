#!/usr/bin/env python3
"""Isolated build: baseline source remains untouched; no main-CD modification."""
from pathlib import Path
import argparse, subprocess, json, hashlib,sys
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def run(*args,**kw):subprocess.run([str(a) for a in args],check=True,cwd=ROOT,**kw)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def assets():
 import inspection
 inspection.assets(HERE)
 im=Image.new('RGB',(256,512),(0,0,0));d=ImageDraw.Draw(im)
 for x in range(0,256,8):d.line((x,0,x,512),fill=(85,110,99),width=1)
 for y in range(0,512,8):d.line((0,y,256,y),fill=(85,110,99),width=1)
 im.save(HERE/'pet-mesh.tga')
 texts=['BALCONY WINDOW 2680 x 1110 mm','100 mm TOTAL DEPTH | PROVISIONAL PROFILES','1 METRE']+[f'C{i} 438.33 x 1058' for i in range(1,7)]+['MPPT | BATTERY+BMS | FUSES | 12V | 24V','24V EXISTING STRIPS | STRINGS VOLTAGE TBD','EQUIPMENT ENVELOPES - NOT TO SCALE','2 MODE 3 VIEW 4 EXPLODE 5 REMOVE 6 SELECT', 'ARROWS: UP/DOWN ZOOM | LEFT/RIGHT ORBIT', '0 RESET CAMERA | HOLD 0 CUTAWAY | 7 LABELS']
 im=Image.new('RGB',(512,512),(20,30,39));d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
 for i,t in enumerate(texts):d.text((12,i*32+7),t,font=font,fill=(224,232,235))
 im.save(HERE/'labels.tga')
 (HERE/'label-widths.json').write_text(json.dumps([min(512,int(font.getlength(t))+24) for t in texts]))
 im=Image.new('RGB',(256,512),(18,28,43));d=ImageDraw.Draw(im)
 for row in range(19):
  for col in range(2):
   x=10+col*120;y=14+row*25;d.rectangle((x,y,x+115,y+22),fill=(33,65,100),outline=(105,135,155))
 im.save(HERE/'pv60.tga')
def build():
 assets()
 oas=ROOT/'wfsource/source/oas'
 run(ROOT/'wftools/oas2oad-rs/target/release/oas2oad','--types='+str(oas/'types3ds.s'),'--prep='+str(ROOT/'wftools/prep/prep'),'-o',oas/'balconysettings.oad',oas/'balconysettings.oas')
 run('blender','--background','--python-exit-code','1','--python',HERE/'build_window.py')
 (HERE/'textile.flags').write_text('PAGEX=1024\nPAGEY=1024\nPERMPAGEX=1024\nPERMPAGEY=1024\n')
 (HERE/'balcony_window-standalone.iff.txt').write_text('''{ 'L4' { 'ALGN' .align(2048) } { 'RAM' 'OBJD' 1000000l 'PERM' 8000000l 'ROOM' 12000000l 'FLAG' 1l 1l } { 'ALGN' .align(2048) } [ "../balcony_window.iff" ] }\n''')
 run('bash',ROOT/'wftools/wf_blender/build_level_binary.sh','balcony_window')
 out=HERE/'build';out.mkdir(exist_ok=True)
 run(ROOT/'wftools/cdpack-rs/target/release/cdpack',ROOT/'wfsource/source/game/shell.fth',ROOT/'wflevels/balcony_window-standalone.iff','-o',out/'cd.iff')
 receipt={str(p.relative_to(ROOT)):digest(p) for p in [HERE/'window-spec.json',HERE/'balcony_window.blend',HERE/'balcony_window.lev',ROOT/'wflevels/balcony_window-standalone.iff']}
 if (ROOT/'engine/wf_game').is_file():receipt['engine/wf_game']=digest(ROOT/'engine/wf_game')
 (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
if __name__=='__main__':build()
