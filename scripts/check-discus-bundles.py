import os, subprocess
from pathlib import Path
r=Path("/src"); out=r/"docs/diagnostics/discus-bundle-pc"
engine=r/"build-docker/wf-game/src/engine/wf_game"
flags=(r/"wflevels/aquarium-wf_args.txt").read_text().splitlines()
for mode in ("menu", "dream"):
    args=[str(engine),"-rate20","-width=960","-height=540","-record_video",*flags, "--capture-frame=150="+str(out/mode/"frame.png")]
    if mode=="menu": args += ["--menu-input="+",".join(["down"]*11+["a","wait:180","quit"])]
    else: args += ["11"]
    with (out/mode/"engine.log").open("w") as f:
        try: result=subprocess.run(args,cwd=out/mode,env=dict(os.environ,DISPLAY=":99"),stdout=f,stderr=subprocess.STDOUT,timeout=100); print(mode,"exit",result.returncode,flush=True)
        except subprocess.TimeoutExpired: print(mode,"timeout",flush=True)
    print(mode,"capture",(out/mode/"frame.png").exists(),flush=True)
