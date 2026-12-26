"""form.py NAME HH:MM:SS.s SETTING=VALUE... [sheet=Form]: the real settings form over the clock, saved to build-docker/ui/NAME.png."""
import os,subprocess,sys,socket
from pathlib import Path
root=Path('/src');sys.path.insert(0,str(root/'tests'))
from debug_bridge_client import BridgeClient
out=root/'build-docker/ui';out.mkdir(exist_ok=True)
def session(name,stamp,args,engine='',level='',speed='@0',extra=('--open-form=Lighting',)):
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    log=(out/f'{name}.log').open('w')
    p=subprocess.Popen([engine or os.environ.get('ENGINE') or str(root/'build-docker/tourbillon/src/engine/wf_game'),f'-L{level or root/"wflevels/triple_axis_tourbillon-standalone.iff"}','--debug-port',str(port),'--debug-bind','127.0.0.1','-width=1280','-height=720','--no-fps','-rate20',
      '--vram-width=4096','--vram-height=2048','--vram-slot-width=2048','--vram-slot-height=1024','--vram-perm-width=2048','--vram-perm-height=1024','--property=TourbillonSettings.Show framerate=0',*extra,
      *(f'--property=TourbillonSettings.{a}' for a in args)],cwd=out,env=dict(os.environ,WF_WALL_CLOCK=f'2026-12-24T{stamp}+00:00{speed}',WF_REST_PORT='0'),stdout=log,stderr=subprocess.STDOUT)
    c=BridgeClient(port=port,timeout=60)
    return p,c
def frames(c,n=1):
    k=[0]
    def f(m):
        k[0]+=m.get('op')=='perf';return k[0]>=n
    assert c.wait_for(f,timeout=90)
def shot(c,name):
    c.send({'op':'screenshot','filename':str(out/f'{name}.png')});assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=60)
def settled(c,name):
    seen=b''
    for _ in range(200):
        shot(c,name);b=(out/f'{name}.png').read_bytes()
        if b==seen:return
        seen=b
    raise AssertionError((name,'never settled'))
def end(p,c):
    c.close()
    if p.poll() is None:p.terminate()
    p.wait(timeout=30)
if __name__=='__main__':
    name,stamp,*args=sys.argv[1:]
    sheet=next((a[6:] for a in args if a.startswith('sheet=')),'Lighting')
    p,c=session(name,stamp,[a for a in args if not a.startswith('sheet=')],extra=(f'--open-form={sheet}',))
    try:frames(c,10);settled(c,name);print('shot',name)
    finally:end(p,c)
