"""Render the proposed settings card with ReportLab, Lato and Poppler."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

here = Path(__file__).resolve().parent
temp = TemporaryDirectory()
pdf = Path(temp.name)/'form.pdf'
c = Canvas(str(pdf),pagesize=(1200,510))
for weight in ['Regular','Bold','Black']:
    pdfmetrics.registerFont(TTFont(weight,'/usr/share/fonts/truetype/lato/Lato-'+weight+'.ttf'))
paper,mint,ink,card,rule,gold = map(HexColor,('#FFF9EB','#B9E4C3','#102C2B','#193A38','#3E605A','#FFCA69'))

def label(x,y,s,size=20,col=paper,weight='Bold',right=False):
    c.setFont(weight,size)
    c.setFillColor(col)
    (c.drawRightString if right else c.drawString)(x,510-y,s)

def bar(x,y,w,h,col):
    c.setFillColor(col)
    c.rect(x,510-y-h,w,h,fill=1,stroke=0)

bar(0,0,1200,510,ink)
label(34,42,'JAPANESE MAPLE     /     SETTINGS STUDY',18,mint,'Black')
label(1164,42,'PROPOSAL',18,gold,'Black',True)
for left,title,sub,rows in [
        (32,'During playback','Apply at the current age',[
            ('Growth rhythm','Steady',None),('Stop at age','120 s',1),
            ('Repeat growth','Off',None),('Sway strength','100%',1),('Sway period','4 s',.25)]),
        (616,'Tree form','Choose a generated preset or rebuild',[
            ('Trunk bend','100%',.8),('First fork','0.99 m',.32),
            ('Root flare','100%',.5),('Root spread','100%',.5),('Crown spread','100%',.5)])]:
    bar(left,70,552,410,card)
    label(left+24,115,title,29,paper,'Black')
    label(left+24,147,sub,20,mint,'Regular')
    for i,(key,value,f) in enumerate(rows):
        y=207+i*58
        bar(left+24,y-35,504,1,rule)
        label(left+24,y,key,21)
        if f is not None:
            x = left+242
            bar(x,y-10,155,4,rule)
            bar(x,y-10,155*f,4,gold)
            c.circle(x+155*f,510-y+8,7,stroke=0,fill=1)
        else:
            value = '‹    '+value+'    ›'
        label(left+528,y,value,21,gold,'Bold',True)
c.save()
run(['pdftoppm','-singlefile','-png','-r','96',str(pdf),str(here/'settings')],check=True)
