"""Capture the private diagnostic bundle through the desktop bridge."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, 'tests')
from debug_bridge_client import BridgeClient

out = Path('build/ctperf/proof').resolve()
actors = json.loads((out/'crab_tanks/actors.json').read_text())
for spill in (1, 0, 2):
    with (out/f'game-{spill}.log').open('w') as log:
        game = subprocess.Popen([os.environ['WF_GAME'], '-L'+str(out/'crab_tanks-standalone.iff'),
            '-width=1280', '-height=720', '--debug-port', '17967', '--debug-bind', '127.0.0.1',
            f'--property=CrabTanksSettings.Point lights={int(bool(spill))}'], cwd=out, stdout=log, stderr=log,
            env=dict(os.environ, WF_REST_PORT='0', ASAN_OPTIONS='detect_leaks=0'))
        client = None
        try:
            client = BridgeClient(port=17967, timeout=40)
            keys = [(actors[x+'Fiddler'], 3011) for x in ['Crab','Cap','Edge']] + [(32,3057)]
            for key in keys:
                client.watch(*key)
            for view, x in [('front',0),('side',1.55)]:
                client.set_mailbox(610,x,idx=3)
                for label,level in [('quiet',0),('half',.5),('full',1)]:
                    if spill!=1 and (view!='front' or level!=1):
                        continue
                    for i in range(8):
                        client.set_mailbox(600+i,level,idx=3)
                    for attempt in range(500):
                        time.sleep(.1)
                        with client._lock:
                            crab,cap,edge,power = (client.mailbox_values.get(k,-99) for k in keys)
                        if abs(cap-1.2-2.7*level)<.0005 and abs(edge-cap)<.01 and abs(power-bool(spill)*(.2+.8*level))<.01:
                            break
                    else:
                        raise ValueError((label,cap,edge,power))
                    if spill==2:
                        client.set_mailbox(3054,0,idx=actors['Floor'])
                    time.sleep(1)
                    name = f'fiddler-{label}-{view}' if spill==1 else ('receiver-off' if spill else 'spill-off')
                    print(name,crab,cap,edge,power,flush=True)
                    client.send({'op':'screenshot','filename':str(out/'native'/f'{name}.png')})
                    assert client.wait_for(lambda m:m.get('op')=='screenshot_done',timeout=30)
        finally:
            if client:
                client.close()
            game.terminate()
            game.wait(timeout=20)
