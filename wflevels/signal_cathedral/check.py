"""Run the standalone level in a debug-bridge-enabled native game."""
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/"tests"))
from debug_bridge_client import BridgeClient

out = root/"build/signal_cathedral"
game = Path(os.environ.get("WF_GAME",root/"build-docker/wf-game-dev/src/engine/wf_game"))
with (out/"run.log").open("w") as log:
    proc = subprocess.Popen([game, "-L"+str(out/"signal_cathedral-standalone.iff"),
        "-width=1280","-height=720","--debug-port","17949","--debug-bind","127.0.0.1"],
        cwd=out, stdout=log,stderr=log,
        env=dict(os.environ,LD_LIBRARY_PATH=str(root/"engine/libs"),WF_REST_PORT="0",ASAN_OPTIONS="detect_leaks=0"))
    client=None
    try:
        client=BridgeClient(port=17949,timeout=20)
        for n in [*range(300,310),*range(240,258),264,281,282,*range(350,358),*range(360,366),324,320,321,608,*range(500,516)]:
            client.watch(idx=3,mailbox=n)
        def read(n):
            return client.mailbox_values.get((3,n))
        def write(n,v):
            client.set_mailbox(n,v,idx=3)
        def capture(name):
            time.sleep(.6)
            client.send({"op":"screenshot","filename":str(out/(name+".png"))})
            msg=client.wait_for(lambda m:m.get("op") in ("screenshot_done","error"),timeout=15)
            assert msg and msg["op"]=="screenshot_done",msg
        def wait(test):
            deadline=time.monotonic()+24
            while time.monotonic()<deadline:
                if test(): return
                time.sleep(.05)
            raise AssertionError(client.mailbox_values.copy())
        wait(lambda: read(300)==1)
        write(320,1)
        time.sleep(.55)
        capture("quiet")
        assert all(read(i)==0 for i in range(500,516))
        assert read(301)==0 and read(264)==0
        for i in range(8):
            if i: write(599+i,0)
            write(600+i,1)
            wait(lambda: (read(350+i) or 0)>.91)
            k=(0,1,2,2,3,4,5,5)[i]
            wait(lambda: read(500+i)==1 and read(508+i)==1 and read(360+k)>.42)
            print("band",i,"mix",k,read(360+k),flush=True)
            if i==0: capture("bass")
            if i==7: capture("air")
        for i in range(8): write(600+i,1)
        wait(lambda: all((read(350+i) or 0)>.92 for i in range(8)))
        capture("all")
        write(608,1)
        time.sleep(.6)
        capture("reduced")
        for i in range(8): write(600+i,0)
        wait(lambda: read(324)==0 and read(264)==0)
        wait(lambda: all(read(i)==0 for i in range(500,516)))
        write(608,0)
        write(320,0)
        write(309,43)
        time.sleep(.7)
        capture("flight")
        write(320,1)
        write(321,1)
        write(300,0)
        deadline=time.monotonic()+160
        while time.monotonic()<deadline:
            if read(301)==37 and read(303)==1:
                write(308,1)
                break
            time.sleep(.013)
        time.sleep(.3)
        print([read(n) for n in range(300,310)],flush=True)
        capture("miss")
        assert read(301)==37 and read(304)>.7 and read(305)==0 and read(306)<-.7
    finally:
        if client: client.close()
        proc.terminate()
        proc.wait(timeout=6)
