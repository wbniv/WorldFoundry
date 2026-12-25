# Step 6's flicker, on the desktop engine: 30 frames a thirtieth of a second apart in the close-up, same instants for each version.
from shots import *
V=R+'variants/';D={'Time of day':2};B={k:6 for k in('Rings','Wheels','Base and arms','Dial')}
K={'painted':{},'hybrid':B,'runtime':{'Metal':2,**B},'unsteady':{**B,'Steady small parts':0}}
T=[27+i/30 for i in range(30)]
go([(f'fl-{l}-{k}-{p}','',V+l+'.iff',[(f'{i:02d}',f'10:08:{T[i]:06.3f}',{**D,**v}) for i in range(p*10,p*10+10)]) for l in('default','aimed') for k,v in K.items() for p in range(3)])
