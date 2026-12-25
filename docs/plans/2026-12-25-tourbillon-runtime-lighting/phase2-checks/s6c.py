import numpy as np;from PIL import Image
O='build-docker/others/';B=(slice(676,702),slice(1184,1241))
for l in ('baseline','faery_garden','midnight_painters'):
  for t in '4','10':
    im=lambda e:np.asarray(Image.open(f'{O}{l}-{t}-{e}.png').convert('RGB')).astype(int)
    for e,n in (('rep','itself'),('new','METL engine')):
        d=abs(im('old')-im(e)).max(-1);c=(d[B]>0).sum();d[B]=0
        print(f'{l} at {t} s: old engine vs {n}: {(d>0).sum()} of {d.size-26*57} pixels differ outside the frame-rate counter ({c} inside its 57x26 box)')
