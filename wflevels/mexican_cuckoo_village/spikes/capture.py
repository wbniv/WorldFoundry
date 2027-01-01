"""Desktop captures and frame counters for the Phase 0 spike levels (the Linux test container, under xvfb, Mesa).

    scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \
        python3 /src/wflevels/mexican_cuckoo_village/spikes/capture.py [fx] [mip] [strings]

fx       the effects level: every phase of its schedule forced through the debug bridge (mailbox 631) for 11 s,
         a front-view capture in each, and the `--frame-profile` windows that fall wholly inside a phase
         (CLOCK_MONOTONIC is shared by this script and the engine), summarised per phase: draws, triangles,
         CPU ms. Desktop counters say what each switch removes; frame times on llvmpipe say nothing about cast1.
strings  the papel picado close up (mailbox 630: down PapelW1's length, and from above its side), two frames
         0.55 s apart (half a flutter cycle at 0.9 Hz), and the portal string in the front view
mip      the three mip levels' views (front, lakeshore, lookout) with Mipmapping 0 and 1
lookout  open question 13: the front view and the lookout in the proposed layout (mcvs_proposed) and in the alternative, now the layout of record

Writes PNGs and summary.json under build-docker/mcv-spike/captures/. The engine is the container build
(scripts/build-wf-game-container.sh), the levels are build.sh's.
"""
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'tests'), str(ROOT / 'docs/howto/cuckoo-clock-village/measuring-on-cast1')]
from debug_bridge_client import BridgeClient  # noqa: E402
import frame_profile as FP  # noqa: E402

LEVELS = ROOT / 'build-docker/mcv-spike'
OUT = LEVELS / 'captures'
ENGINE = ROOT / 'build-docker/wf-game/src/engine/wf_game'
VIEW = {'front': 0, 'lake': 1, 'lookout': 2, 'along': 3, 'above': 4}     # 630 takes view + 1


class Run:
    def __init__(self, level, port, profile=False):
        self.log = OUT / f'{level}.log'
        args = [str(ENGINE), f'-L{LEVELS}/{level}-standalone.iff', '-width=1280', '-height=720',
                '--vram-perm-width=8192', '--vram-perm-height=8192', '--vram-width=8192', '--vram-height=8192',
                '--debug-bind', '127.0.0.1', '--debug-port', str(port)] + (['--frame-profile'] if profile else [])
        self.handle = self.log.open('w')
        self.proc = subprocess.Popen(args, cwd=ROOT / 'wfsource/source/game', stdout=self.handle, stderr=subprocess.STDOUT,
                                     env=dict(os.environ, WF_WALL_CLOCK='10:00:00@1', WF_REST_PORT='0'))
        self.client = BridgeClient(port=port, timeout=120)

    def mailbox(self, box, value):
        self.client.send({'op': 'set_mailbox', 'idx': 0, 'mailbox': box, 'value': value})

    def shot(self, name):
        path = OUT / f'{name}.png'
        self.client.send({'op': 'screenshot', 'filename': str(path)})
        reply = self.client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=60)
        assert reply and reply['op'] == 'screenshot_done', (name, reply)
        return path

    def settle(self, frames=3):
        """Let `frames` screenshots' worth of frames render: a screenshot reply means a frame was drawn."""
        for _ in range(frames):
            self.client.send({'op': 'screenshot', 'filename': str(OUT / '_settle.png')})
            self.client.wait_for(lambda m: m.get('op') in ('screenshot_done', 'error'), timeout=60)

    def still(self, limit=200):
        """Wait until the camera has arrived: two successive frames whose bottom quarter (ground, no strings) agrees
        to within 1 % of its pixels. The camera follows its camshot over several frames."""
        from PIL import Image, ImageChops
        last = None
        for _ in range(limit):
            path = self.shot('_still')
            im = Image.open(path).convert('L')
            w, h = im.size
            cur = im.crop((0, h * 3 // 4, w, h))
            if last is not None:
                moved = sum(1 for v in ImageChops.difference(cur, last).getdata() if v > 24)
                if moved < .01 * cur.size[0] * cur.size[1]:
                    path.unlink()
                    return
            last = cur
        raise AssertionError('the camera never settled')

    def close(self):
        self.client.close()
        self.proc.terminate()
        self.proc.wait(timeout=30)
        self.handle.close()
        (OUT / '_settle.png').unlink(missing_ok=True)


def fx(summary):
    run = Run('mcvs_fx', 17910, profile=True)
    spans = []
    try:
        run.settle(10)
        for phase in range(1, 12):
            run.mailbox(631, phase + 1)
            run.settle(2)
            t0 = time.monotonic_ns()
            deadline = t0 + 11_000_000_000            # hold the phase long enough for one whole 5 s window
            run.shot(f'fx-phase{phase:02}')
            while time.monotonic_ns() < deadline:
                run.settle(1)
            spans.append((phase, t0, time.monotonic_ns()))
    finally:
        run.close()
    wins = FP.windows(run.log.read_text())
    rows = {}
    for phase, a, b in spans:
        inside = [w for w in wins if w['start_ns'] >= a and w['end_ns'] <= b]
        if not inside:
            rows[phase] = None
            continue
        def med(name, key='mean', kind='counts'):
            vals = [w[kind][name][key] for w in inside if name in w[kind]]
            return round(statistics.median(vals), 2) if vals else None
        rows[phase] = {'windows': len(inside), 'draws': med('draws'), 'triangles': med('triangles'),
                       'render_actors': med('render-actors'), 'cpu_total_p50': med('total', 'p50', 'sections'),
                       'render_p50': med('render', 'p50', 'sections'), 'director_p50': med('director', 'p50', 'sections'),
                       'animation_p50': med('animation', 'p50', 'sections')}
    summary['fx'] = rows


def strings(summary):
    run = Run('mcvs_fx', 17911)
    try:
        run.settle(10)
        for view in ('along', 'above'):
            run.mailbox(630, VIEW[view] + 1)
            run.still()
            run.shot(f'strings-{view}-0')
            t = time.monotonic()
            while time.monotonic() - t < .55:          # half a flutter cycle: the deformer's phase is the clock's
                pass
            run.shot(f'strings-{view}-1')
        run.mailbox(630, VIEW['front'] + 1)
        run.still()
        run.shot('strings-front')
    finally:
        run.close()
    summary['strings'] = 'captured'


def mip(summary):
    for n, level in enumerate(('mcvs_mip0', 'mcvs_mip1')):
        run = Run(level, 17920 + n)
        try:
            run.settle(10)
            for view in ('front', 'lake', 'lookout'):
                run.mailbox(630, VIEW[view] + 1)
                run.still()
                run.shot(f'{level}-{view}')
        finally:
            run.close()
    summary['mip'] = 'captured'


def lookout(summary):
    """Open question 13: the front view and the lookout, the proposed layout (mcvs_proposed) and the alternative, now of record (mcvs_mip1)."""
    for n, level in enumerate(('mcvs_proposed', 'mcvs_mip1')):
        run = Run(level, 17930 + n)
        try:
            run.settle(10)
            for view in ('front', 'lookout'):
                run.mailbox(630, VIEW[view] + 1)
                run.still()
                run.shot(f'q13-{level}-{view}')
        finally:
            run.close()
    summary['lookout'] = 'captured'


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = sys.argv[1:] or ['strings', 'fx', 'mip']
    path = OUT / 'summary.json'
    summary = json.loads(path.read_text()) if path.exists() else {}
    for job in jobs:
        {'fx': fx, 'strings': strings, 'mip': mip, 'lookout': lookout}[job](summary)
        path.write_text(json.dumps(summary, indent=1) + '\n')
    print(json.dumps(summary, indent=1))
