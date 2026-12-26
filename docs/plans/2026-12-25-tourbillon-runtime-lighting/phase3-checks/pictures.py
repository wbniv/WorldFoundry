"""The pictures in the results: every scene with the painted and the runtime metal, brushed; the scenes at Night; the form's two sheets."""
import concurrent.futures as cf, os, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
P = 'Rings=6,Wheels=6,Base and arms=6,Dial=6'
sky = [f'p3-{metal}-{scene}=10:08:27.0,Time of day={tod},Metal={2 if metal == "runtime" else 0},{P},Lighting={scene}'
       for metal, tod in (('painted', 2), ('runtime', 2), ('night', 4)) for scene in range(6)]
form = [('sheet-lighting', '10:08:27.0', 'Time of day=2', *P.split(','), 'Lighting=1'),
        ('sheet-form', '10:08:05.0', 'Time of day=2', *P.split(','), 'Lighting=3', 'sheet=Form'),
        ('sheet-locked', '10:08:27.0', 'Time of day=2', *P.split(','), 'Lighting=1', 'Movement=3')]
jobs = [['/src/wflevels/triple_axis_tourbillon/capture_sky.py', *sky[i::4]] for i in range(4)] + [[str(here / 'form.py'), *f] for f in form]
with cf.ThreadPoolExecutor(4) as pool:
    for r in pool.map(lambda j: subprocess.run(['xvfb-run', '-a', sys.executable, *j], capture_output=True, text=True), jobs):
        print(r.stdout, end=''); assert r.returncode == 0, r.stderr[-1500:]
