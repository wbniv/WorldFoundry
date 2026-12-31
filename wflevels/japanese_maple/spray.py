"""Draw a short leafy twig for the cutout surfaces behind the individual leaves."""
from math import sin, cos
from pathlib import Path
from random import Random
import sys
from PIL import Image, ImageDraw

rng = Random(7)
img = Image.new('RGBA',(256,256))
draw = ImageDraw.Draw(img)
for j in range(-2,3):
    end = (128+j*39,57+15*abs(j))
    for k in range(1,6):
        x = 128+(end[0]-128)*k/5
        y = 248+(end[1]-248)*k/5
        draw.line((128,254,x,y),fill=(152,128,87,255),width=2)
        for side in [-1,1]:
            a = rng.uniform(.5,1.8)*side+j*.18
            u,v = x+13*sin(a), y-13*cos(a)
            draw.line((x,y,u,v),fill=(207,194,153,255),width=2)
            width = rng.uniform(25,32)
            points = [(u,v)]
            for i in range(-7,8):
                d = a+i*.26
                r = width*(1-.013*i*i)*(.45 if i%2 else 1.)
                points.append((u+sin(d)*r,v-cos(d)*r))
            grey = rng.randint(152,255)
            draw.polygon(points,fill=(grey,grey,grey,255))
img.save(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('spray.tga'))
