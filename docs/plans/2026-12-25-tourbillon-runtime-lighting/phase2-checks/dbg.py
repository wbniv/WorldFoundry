# The Debug, ASan engine: asserts are in. Default, everything on, and each map with mixed shaders.
from shots import *
E=R+'wf-game-dev/src/engine/wf_game';V=R+'cast/shipped.iff';D={'Time of day':2}
G=('Rings','Wheels','Base and arms','Dial')
def a(*n,**k):return {**D,**dict(zip(G,n)),**k}
T='10:08:27.0'
go([('dbg',E,V,[('default',T,D),('ggx',T,a(5,5,5,5,Metal=2))]),('dbg',E,V,[('brushed',T,a(6,6,6,6)),('mixed',T,a(6,5,3,2,Metal=1))])])
