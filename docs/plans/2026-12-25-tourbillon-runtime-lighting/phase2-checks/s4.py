# Step 4: the outer ring at eight angles, camera still. Prints where the added highlight sits on it.
from shots import *
import sys,numpy as np
from PIL import Image,ImageDraw
V=R+'variants/';D={'Time of day':2,'Camera drift':1}
T=[f'10:06:{s:04.1f}' for s in (0,7.5,15,22.5,30,37.5,45,52.5)]
K={'painted':{},'flat':{'Metal':2},'bp':{'Metal':2,'Rings':4},'ggx':{'Metal':2,'Rings':5},'brushed':{'Metal':2,'Rings':6}}
light=sys.argv[1]
go([(f'e{light}-{k}','',V+light+'.iff',[(str(i),t,{**D,**v}) for i,t in enumerate(T)]) for k,v in K.items()])
s=Image.new('RGB',(8*320,5*320))
O=R+'tourbillon-captures/sky/'
for y,k in enumerate(K):
    for i,t in enumerate(T):
        im=Image.open(f'{O}e{light}-{k}-{i}.png').convert('RGB');s.paste(im.crop((440,110,840,510)).resize((320,320)),(i*320,y*320));ImageDraw.Draw(s).text((i*320+4,y*320+4),f'{k} {i*45} deg')
s.save(R+f'eight-{light}.png')
