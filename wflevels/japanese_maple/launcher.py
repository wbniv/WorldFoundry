"""Generate the maple launcher's seven-lobed leaf and standard WF badge."""
import math
from pathlib import Path
import runpy
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[2]
add_logo = runpy.run_path(str(root/'scripts/add-wf-logo.py'))['add_logo']
res = root/'android/app/src/maple/res'


def art(w,h,scale):
    im = Image.new('RGB',(w,h),'#152B31')
    draw = ImageDraw.Draw(im)
    x,y = w*.48,h*.64
    r = scale*h
    for i in range(-8,9):
        draw.line((x,y-10,x+h*i*.45,h),fill='#365056',width=3)
    for j in range(1,6):
        draw.line((0,y+h*.013*j*j,w,y+h*.013*j*j),fill='#365056',width=3)
    draw.line((x,y,x-r*.15,y+r*.48),fill='#FD9B41',width=13)
    for i in range(-3,4):
        a = i*.565-.155
        points = [(x,y)]
        for offset,f in [(-.29,.29),(-.155,.63),(-.092,.6),(0,1),(.092,.6),(.155,.63),(.29,.29)]:
            b = a+offset
            s = f*r*(1-.044*i*i)
            points.append((x+s*math.sin(b),y-s*math.cos(b)))
        draw.polygon(points,fill=['#FF6437','#FA4825','#E8301B'][abs(i)%3])
        draw.line((x,y,*points[4]),fill='#FFAD50',width=6)
    return im


def save(im,size,path,**kw):
    im = im.resize(size,Image.Resampling.LANCZOS)
    path.parent.mkdir(parents=True,exist_ok=True)
    add_logo(im,**kw).save(path)


square = art(1024,1024,.48)
adaptive = art(1024,1024,.36)
for i,d in enumerate(['mdpi','hdpi','xhdpi','xxhdpi','xxxhdpi']):
    folder = res/f'mipmap-{d}'
    n = [48,72,96,144,192][i]
    save(square,(n,n),folder/'ic_launcher.png')
    save(square,(n,n),folder/'ic_launcher_round.png',scale=.24,circle=True)
    size = n*108//48
    save(adaptive,(size,size),folder/'ic_launcher_foreground.png',scale=.17,safe_circle=72/108)
banner = art(1920,1080,.56)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',87)
ImageDraw.Draw(banner).text((56,1010),'Japanese Maple',font=font,anchor='ls',fill='white')
save(banner,(640,360),res/'drawable/tv_banner.png',scale=.22)
