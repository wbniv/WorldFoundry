"""Read back each lap in the desktop engine on the same camera frame."""
import json
import os
import subprocess
import sys
import time

from replay import KEYS, LEVEL, MODES, OUT, ROOT, SOURCE, settings

sys.path.insert(0, str(ROOT/'tests'))
from debug_bridge_client import BridgeClient


def check(i, name, values, keys=KEYS, out=OUT):
    _, fields = settings()
    ids = json.loads((SOURCE/'actor-map.json').read_text())['indices']
    actor = ids['Director']
    file = out/(name+'.png')
    env = dict(os.environ, WF_REST_PORT='0', WF_WALL_CLOCK=f'10:{6+i:02}:11@0')
    cmd = [os.environ.get('WF_GAME', '/build/maple-engine/src/engine/wf_game'),
           '-L'+str(out/(LEVEL+'-standalone.iff')), '--debug-port', '17869',
           '--debug-bind', '127.0.0.1', '-width=1280', '-height=720']
    with file.with_suffix('.log').open('w') as log:
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                             cwd=ROOT/'wfsource/source/game', env=env)
        try:
            c = BridgeClient(port=17869, timeout=45)
            expected = dict(zip(keys, values, strict=True))
            expected.update({'Mipmapping': 1, 'Show framerate': 1})
            reads = ' '.join(f'{fields[k]} bench-get {180+j} write-mailbox'
                             for j, k in enumerate(expected))
            for m in [103, 104, 105, 109, 131, 132, 110, 111, 112, 113, 114, 115, 121, 130, *range(180, 187)]:
                c.watch(actor, m)
            for obj in [ids['Camera'], ids['cs_wide']]:
                for m in range(3009, 3012):
                    c.watch(obj, m)
            time.sleep(1.5)
            c.send(dict(op='reload_script', idx=actor,
                        source='bp-tick '+reads+' bench-mode 1 + 186 write-mailbox'))
            deadline = time.monotonic()+60
            read = c.mailbox_values
            while read.get((actor, 186)) != i+1 or any(
                    abs(read.get((ids['Camera'], m), -200)-read.get((ids['cs_wide'], m), 100)) > .01
                    for m in range(3009, 3012)):
                assert time.monotonic() < deadline, read
                time.sleep(.1)
            time.sleep(.4)
            assert [read[actor, 180+j] for j in range(len(expected))] == list(expected.values()), read
            tree = expected.get('Japanese maple', 1)
            sway = expected.get('Sway', 1)
            leaves = tree*expected.get('Leaves', 1)
            early = leaves*expected.get('Early leaves', 1)
            tips = leaves*expected.get('Tip leaves', 1)
            sprays = leaves*expected['Leaf sprays']
            trimmed = expected.get('Leaf cards', 0)
            square = 1-trimmed
            assert [read[actor, m] for m in (103, 104, 105, 109, 131, 132)] == [
                tree, early, sprays*square, tips*square, tips*trimmed, sprays*trimmed], read
            assert read[actor, 130] == 0 and read[actor, 121] == 120, read
            assert all(read[actor, m] == 0 for m in range(110, 115))
            assert bool(read[actor, 115]) == bool(sway)
            c.send(dict(op='screenshot', filename=str(file)))
            assert c.wait_for(lambda msg: msg.get('op') == 'screenshot_done', timeout=30)
            print(name, expected, read[actor, 115], flush=True)
            c.close()
        finally:
            if p.poll() is None:
                p.terminate()
            p.wait(timeout=20)


if __name__ == '__main__':
    for i, (name, values) in enumerate(MODES.items()):
        check(i, name, values)
