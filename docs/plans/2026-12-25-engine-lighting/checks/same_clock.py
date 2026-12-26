"""Verification 2, the clock: this work at its defaults against the merged engine and level before it (build-docker/before3).

Runs in the linux-test container. Same pixels, same linked programs, and no lamp program."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'2026-12-25-tourbillon-runtime-lighting/phase2-checks'))
from shots import *
B=(R+'before3/wf_game',R+'before3/triple_axis_tourbillon-standalone.iff')
T='10:08:27.0'
M={'Metal':2,'Rings':6,'Wheels':5,'Base and arms':4,'Dial':1,'Lighting':3}
J=[('day',T,{'Time of day':2}),('night',T,{'Time of day':4}),('dawn','05:47:10.0',{}),('close','10:08:05.0',{'Time of day':2}),
   ('metal',T,{'Time of day':2,**M}),('metalclose','10:08:05.0',{'Time of day':4,**M,'Lighting':2})]
if __name__=='__main__':
    go([("b3a",*B,J[:3]),("b3a",*B,J[3:]),("e3",*NEW,J[:3]),("e3",*NEW,J[3:])])
    for n,_,_ in J:
        diff('b3a-'+n,'e3-'+n)
        log=open(R+f'tourbillon-captures/sky/e3-{n}.log').read();assert 'Lamp program' not in log,n
        a,b=(sorted(l for l in open(R+f'tourbillon-captures/sky/{p}-{n}.log') if 'linked' in l) for p in ('b3a','e3'));assert a==b;print('   same programs:',len(a))
