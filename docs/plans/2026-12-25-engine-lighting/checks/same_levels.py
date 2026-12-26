"""Verification 2, other levels: the merged engine before this work (build-docker/before3) and after, on the same level files.

Runs in the linux-test container. 20 Hz clock, stopped at the same level time; the old engine runs twice to show it repeats."""
import time,subprocess,os,sys,socket,signal,concurrent.futures as cf,numpy as np
from PIL import Image
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[4]/'tests'))
from debug_bridge_client import BridgeClient
R=str(__import__('pathlib').Path(__file__).resolve().parents[4])+'/build-docker/';O=R+'others/';os.makedirs(O,exist_ok=True)
E={'old':R+'before3/wf_game','rep':R+'before3/wf_game','new':R+'tourbillon/src/engine/wf_game'}
L=('baseline','faery_garden','midnight_painters');T=(4.0,10.0)
def run(a):
    e,l=a
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    with open(f'{O}{l}-{e}.log','w') as log:
        g=subprocess.Popen(['xvfb-run','-a',E[e],f'-L{R}before/{l}-standalone.iff','-width=1280','-height=720','--no-fps','-rate20','--debug-port',str(port),'--debug-bind','127.0.0.1',
        '--vram-width=8192','--vram-height=4096','--vram-slot-width=2048','--vram-slot-height=2048','--vram-perm-width=4096','--vram-perm-height=2048'],
        env=dict(os.environ,WF_WALL_CLOCK='2026-12-24T10:08:27+00:00@0',WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            c=BridgeClient(port=port,timeout=120)
            def ask(msg,want,limit=120):            # the first matching answer after the question
                with c._lock:n=len(c._inbox)
                c.send(msg);end=time.time()+limit
                while time.time()<end:
                    with c._lock:new=c._inbox[n:];n=len(c._inbox)
                    for m in new:
                        if want(m):return m
                    time.sleep(.002)
                raise AssertionError((a,msg,'no answer'))
            now=-1.;clock=lambda m:m.get('op')=='mailbox' and m.get('mailbox')==1906 and m['value']>now
            for i in range(3,9):c.send({'op':'watch','idx':i,'mailbox':1906})
            now=ask({'op':'watch','idx':2,'mailbox':1906},clock)['value']
            ask({'op':'pause'},lambda m:m.get('op')=='paused');now=max([now]+[m['value'] for m in c._inbox if m.get('mailbox')==1906])
            now=ask({'op':'step','frames':1},clock)['value'];out=[]
            for t in T:
                assert now<t,(a,now)
                while now<t-.01:now=ask({'op':'step','frames':1},clock)['value']
                p=f'{O}{l}-{t:g}-{e}.png'
                ask({'op':'screenshot','filename':p},lambda m:m.get('op')=='screenshot_done');out.append(now)
            c.close();return a,out
        finally:
            try:os.killpg(g.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            g.wait()
if sys.argv[1:]!=['compare']:
    with cf.ThreadPoolExecutor(5) as x:
        for r in x.map(run,[(e,l) for l in L for e in E]):print(r)
def im(l,f,e):                                  # without the frame-rate counter, which differs from run to run
    p=np.asarray(Image.open(f'{O}{l}-{f:g}-{e}.png').convert('RGB')).astype(int);p[675:705,1180:1245]=0;return p
for l in L:
    for f in T:
        for e in ('rep','new'):
            d=abs(im(l,f,'old')-im(l,f,e)).max(-1);print(f'{l} at {f:g} s: old engine vs {"itself" if e=="rep" else "new engine"}: {(d>0).sum()} of {d.size} pixels differ, max {d.max()}; {len(np.unique(im(l,f,e).reshape(-1,3),axis=0))} colours')
