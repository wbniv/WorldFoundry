"""One-frame flashes: a pixel brighter (or darker) by over 48 levels than in the frame before AND the frame after."""
import numpy as np;from PIL import Image
O='build-docker/tourbillon-captures/sky/'
BOX={'balance and its gears':(540,220,780,420),'gears on the base':(510,600,760,720)}
def load(l,k): return np.stack([np.asarray(Image.open(f'{O}fl-{l}-{k}-{i//10}-{i:02d}.png').convert('RGB')).astype(np.int16).max(-1) for i in range(30)])
print(f'{"light":8} {"version":9} | flashes a frame: whole picture | '+' | '.join(BOX))
for l in ('default','aimed'):
    for k in ('painted','hybrid','runtime','unsteady'):
        f=load(l,k);hit=((f[1:-1]-np.maximum(f[:-2],f[2:]))>48)|((np.minimum(f[:-2],f[2:])-f[1:-1])>48)
        n=[hit]+[hit[:,y0:y1,x0:x1] for x0,y0,x1,y1 in BOX.values()]
        print(f'{l:8} {k:9} | '+' | '.join(f'{x.sum((1,2)).mean():6.0f} ({100*x.mean():.2f}%)' for x in n))
