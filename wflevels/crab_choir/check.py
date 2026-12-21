"""Exercise the packed level in the native desktop engine, with no Android dependencies."""
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "tests"))
from debug_bridge_client import BridgeClient

out = root / "build/crab_choir"
game = Path(os.environ.get("WF_GAME",root/"build-docker/wf-game-dev/src/engine/wf_game"))
with (out/"run.log").open("w") as log:
    p = subprocess.Popen([game,"-L"+str(out/"crab_choir-standalone.iff"),"-width=960","-height=540",
        "--debug-port","17946","--debug-bind","127.0.0.1"], cwd=root/"wfsource/source/game",
        env=dict(os.environ, LD_LIBRARY_PATH=str(root/"engine/libs"), WF_REST_PORT="0",ASAN_OPTIONS="detect_leaks=0"),
        stdout=log,stderr=log)
    client=None
    try:
        client=BridgeClient(port=17946,timeout=12)
        for n in [*range(240,264),*range(800,824),*range(330,338)]:
            client.watch(idx=3,mailbox=n)
        for label,levels in [("quiet",[0]*8),("loud",[1]*8),("solo",[0,0,0,.55,0,0,0,0])]:
            for i,x in enumerate(levels):
                client.set_mailbox(600+i,x,idx=3)
            expected = {240+3*i for i in range(8)}
            for i,level in enumerate(levels):
                if level > .40: expected.add(241+3*i)
                if level > .70: expected.add(242+3*i)
            deadline = time.monotonic()+100
            while time.monotonic() < deadline:
                with client._lock:
                    vals = client.mailbox_values.copy()
                active = {k for k in range(240,264) if vals.get((3,k)) == 1}
                if (active == expected
                        and all(abs(vals.get((3,330+i),-1)-v)<.02 for i,v in enumerate(levels))
                        and all(vals.get((3,k+560))==0 for k in expected)):
                    break
                time.sleep(.1)
            else:
                raise AssertionError((label,active,expected,vals))
            for _ in range(2):
                client.send({"op":"screenshot","filename":str(out/(label+".png"))})
                result=client.wait_for(lambda m:m.get("op") in ("screenshot_done","error"),timeout=10)
                assert result and result["op"]=="screenshot_done",result
            with client._lock:
                vals=client.mailbox_values.copy()
            print(label,[vals.get((3,i)) for i in range(330,338)],sum(vals.get((3,i),0) for i in range(240,264)),
                  set(vals.get((3,i)) for i in range(800,824)),flush=True)
    finally:
        if client: client.close()
        p.terminate()
        p.wait(timeout=5)
