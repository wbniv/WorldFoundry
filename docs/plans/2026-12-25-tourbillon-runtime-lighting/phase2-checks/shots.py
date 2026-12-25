import os,subprocess,sys,concurrent.futures as cf
"""shots.py: run capture_sky jobs in parallel. Each: (prefix, engine, level, [(name, stamp, {setting:value})])"""
R='/src/build-docker/'
OLD=(R+'before/wf_game',R+'before/triple_axis_tourbillon-standalone.iff');NEW=('','')
def run(prefix,engine,level,jobs):
    env=dict(os.environ,SKY_ENGINE=engine,SKY_LEVEL=level)
    args=[f"{prefix}-{n}={','.join([t]+[f'{k}={v}' for k,v in s.items()])}" for n,t,s in jobs]
    r=subprocess.run(['xvfb-run','-a','python3','/src/wflevels/triple_axis_tourbillon/capture_sky.py',*args],env=env,capture_output=True,text=True)
    return prefix,r.returncode,r.stdout[-300:]+r.stderr[-1500:]
def go(sets):
    with cf.ThreadPoolExecutor(6) as ex:
        for p,c,t in ex.map(lambda s:run(*s),sets):print(p,c,t if c else '')
def diff(a,b):
    import numpy as np;from PIL import Image
    O=R+'tourbillon-captures/sky/'
    x,y=(np.asarray(Image.open(O+n+'.png').convert('RGB')).astype(int) for n in (a,b));d=abs(x-y).max(-1)
    print(f'{a} vs {b}: {(d>0).sum()} of {d.size} pixels differ, max {d.max()}')
