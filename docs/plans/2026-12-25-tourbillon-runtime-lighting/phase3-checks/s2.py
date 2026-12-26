"""Step 2: this phase at its defaults against Phase 2 (build-docker/before2). Needs phase2-checks/shots.py beside it in build-docker."""
from shots import *
P2=(R+'before2/wf_game',R+'before2/triple_axis_tourbillon-standalone.iff')
T='10:08:27.0'
J=[('day',T,{'Time of day':2}),('night',T,{'Time of day':4}),('dawn','05:47:10.0',{}),('close','10:08:05.0',{'Time of day':2})]
go([("p2",*P2,J),("p3",*NEW,J)])
for n,_,_ in J: diff('p2-'+n,'p3-'+n)
