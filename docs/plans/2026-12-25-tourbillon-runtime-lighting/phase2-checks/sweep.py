# One turn of the outer ring in 60 steps under the test-only aimed light: how much of the ring is lit, and when.
from shots import *
V=R+'variants/aimed.iff';D={'Time of day':2,'Camera drift':1,'Metal':2}
K={'flat':{},'ggx':{'Rings':5},'brushed':{'Rings':6}}
go([(f'sw-{k}{p}','',V,[(str(i),f'10:06:{i:02d}.0',{**D,**v}) for i in range(p,60,2)]) for k,v in K.items() for p in (0,1)])
