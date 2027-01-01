"""Prove that the diagnostic level selects the right live layers on each lap."""
import json
import os
import subprocess
import sys
import time

from density import MODES, OUT, replay

sys.path.insert(0,str(replay.ROOT/'tests'))
from debug_bridge_client import BridgeClient

director = json.loads((replay.SOURCE/'actor-map.json').read_text())['indices']['Director']
channels = (109,105,150,151,154,155)
for minute,mode in enumerate(MODES):
    target = {m:int(i//2==mode) for i,m in enumerate(channels)}
    target.update({103:1,104:1,121:120,130:0,136:120})
    path = str(OUT/f'lap{minute}.png')
    with (OUT/f'lap{minute}.log').open('w') as log:
        proc = subprocess.Popen(['/build/maple-engine/src/engine/wf_game',
            '-L'+str(OUT/'bamboo_tipper_pond-standalone.iff'),'--debug-port','17871',
            '--debug-bind','127.0.0.1','-width=1280','-height=720'],
            env=dict(os.environ,WF_WALL_CLOCK=f'10:{12+minute:02}:10@0',WF_REST_PORT='0'),
            stdout=log,stderr=subprocess.STDOUT)
        try:
            c = BridgeClient(port=17871,timeout=60)
            for m in target:
                c.watch(director,m)
            end = time.monotonic()+40
            while any(c.mailbox_values.get((director,m))!=v for m,v in target.items()):
                assert time.monotonic()<end,(minute,c.mailbox_values)
                time.sleep(.1)
            c.send(dict(op='screenshot',filename=path))
            assert c.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=40)
            c.close()
            print('verified lap',minute,mode,flush=True)
        finally:
            proc.terminate()
            proc.wait(timeout=20)
