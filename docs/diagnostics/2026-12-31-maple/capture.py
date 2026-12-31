"""Check filter readback and save matched desktop views in the build directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'build-docker/maple-filter'
sys.path.insert(0,str(ROOT/'tests'))
from debug_bridge_client import BridgeClient


def capture(level,tick,mode,minute,sec):
    ids = json.loads((ROOT/'wflevels'/level/'actor-map.json').read_text())['indices']
    actor = ids['Director']
    camera = ids['Camera']
    eye = ids['TreeView' if level=='japanese_maple' else 'cs_wide']
    file = OUT/f'{level}-{mode}.png'
    env = dict(os.environ,WF_REST_PORT='0',WF_WALL_CLOCK=f'10:{minute:02}:{sec}@0')
    command = [os.environ.get('WF_GAME','/build/maple-engine/src/engine/wf_game'),
               '-L'+str(OUT/(level+'-standalone.iff')),'--debug-port','17866',
               '--debug-bind','127.0.0.1','-width=1280','-height=720']
    with file.with_suffix('.log').open('w') as log:
        p = subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,
                             cwd=ROOT/'wfsource/source/game',env=env)
        try:
            c = BridgeClient(port=17866,timeout=45)
            for m in [103,104,105,121,130,180]:
                c.watch(actor,m)
            for obj in [camera,eye]:
                for mb in range(3009,3012):
                    c.watch(obj,mb)
            time.sleep(2)
            c.send(dict(op='reload_script',idx=actor,source=f'{tick} bench-read 180 write-mailbox'))
            time.sleep(2)
            deadline = time.monotonic()+30
            while any(abs(c.mailbox_values.get((camera,mb),-1000)-
                          c.mailbox_values.get((eye,mb),3000))>.01 for mb in range(3009,3012)):
                assert time.monotonic()<deadline,c.mailbox_values
                time.sleep(.25)
            time.sleep(1.5)
            assert c.mailbox_values[actor,180]==mode
            assert all(c.mailbox_values[actor,m]==1 for m in (103,104,105))
            assert c.mailbox_values[actor,130]==0
            assert c.mailbox_values[actor,121]==(120 if level.startswith('bamboo') else 55)
            c.send(dict(op='screenshot',filename=str(file)))
            assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=30)
            print(file,flush=True)
            c.close()
        finally:
            if p.poll() is None:
                p.terminate()
            p.wait(timeout=20)


if __name__=='__main__':
    for level,tick,minute,sec in [('bamboo_tipper_pond','bp-tick',9,10),('japanese_maple','m-tick',10,55)]:
        for mode in (0,1):
            capture(level,tick,mode,minute if mode else 8,sec)
