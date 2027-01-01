"""Build a test-only copy of the pond with six wall-clock laps."""
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEVEL = 'bamboo_tipper_pond'
SOURCE = ROOT/'wflevels'/LEVEL
OUT = ROOT/'build-docker/maple-wood'
# Minute modulo six. Each lap lasts one real minute, including the tipper.
KEYS = ('Japanese maple', 'Sway', 'Leaf sprays', 'Leaves')
MODES = {
    'normal': (1, 1, 1, 1),
    'still': (1, 0, 1, 1),
    'hidden': (0, 1, 1, 1),
    'no-sprays': (1, 1, 0, 1),
    'wood-still': (1, 0, 1, 0),
    'wood-sway': (1, 1, 1, 0),
}


def settings():
    obj, = json.loads((SOURCE/'settings-capabilities.json').read_text())['objects']
    fields = {v['key']: v for v in obj['settings']}
    for key, value in {'Camera drift': '0', 'Seed': '42', 'Initial age': '120',
                       'Growth speed': '3', 'Random seed on entry': 'false', 'Leaf colour': '2',
                       'Show framerate': 'true', 'Mipmapping': 'true', 'Wood': 'true',
                       'Water motion': 'true', 'Ripples': 'true', 'Time of day': '0'}.items():
        assert fields[key]['value'] == value, key
    assert all(not fields[k]['readonly'] for k in KEYS)
    return obj['owner'], {k: int(v['id']) for k, v in fields.items()}


def director(script, keys=KEYS, modes=MODES):
    assert len(modes) == 6 and all(len(row) == len(keys) for row in modes.values())
    owner, fields = settings()
    script = script.replace('INDEXOF_WALL_HOUR read-mailbox', '10').replace(
        'INDEXOF_WALL_MINUTE read-mailbox', '8')
    # Write only on a change, then check the live value. A mismatch
    # suppresses all maple layers. Use the same checks every lap.
    words = [
        ': bench-mode INDEXOF_WALL_MINUTE read-mailbox 6 mod ;',
        f': bench-get {owner} swap property@ drop ;',
        f': bench-set >r dup r@ bench-get <> if dup {owner} r@ property! drop then r> bench-get = ;',
    ]
    checks = []
    for n, key in enumerate(keys):
        off = [i for i, values in enumerate(modes.values()) if not values[n]]
        assert off and key in fields
        condition = ' '.join(f'bench-mode {i} ='+(' |' if j else '') for j, i in enumerate(off))
        checks.append(f'{condition} if 0 else 1 then {fields[key]} bench-set')
    checks.extend(f"{fields[key]} bench-get 1 =" for key in ['Show framerate', 'Mipmapping'])
    words.append(': bench-ok '+' '.join(v+(' *' if i else '') for i, v in enumerate(checks))+' ;')
    hidden = ' '.join(f'0 {i} write-mailbox' for i in (103,104,105,109,131,132))
    words.append(': bench-tree INDEXOF_WALL_SECOND read-mailbox 4 / dup floor - 122 write-mailbox '
                 f'bench-ok if m-tree else {hidden} then ;')
    assert script.count(': bp-tick ') == script.count('m-clock m-tree') == 1
    return script.replace(': bp-tick ', ' '.join(words)+' : bp-tick ').replace(
        'm-clock m-tree', 'm-clock bench-tree')


def prepare(out=OUT, keys=KEYS, modes=MODES, compile_director=director):
    dest = out/LEVEL
    dest.mkdir(parents=True, exist_ok=True)
    for pattern in ('*.iff', '*.tga', '*-standalone.iff.txt', 'textile.flags'):
        for f in SOURCE.glob(pattern):
            shutil.copy(f, dest/f.name)
    lev = LEVEL+'.lev'
    (dest/lev).write_text(compile_director((SOURCE/lev).read_text(), keys, modes))
    subprocess.run(['bash', 'wftools/wf_blender/build_level_binary.sh', LEVEL], cwd=ROOT,
                   env=dict(os.environ, WF_LEVEL_DIR=str(dest), WF_LEVEL_OUT_DIR=str(out),
                            WF_ROTATION_TIMER='1'), check=True)
    data = (dest/'Perm.ruv').read_bytes()
    assert data == (SOURCE/'Perm.ruv').read_bytes()
    assert any(struct.unpack_from('<H', data, i+46)[0] & 1 for i in range(12, len(data), 48))
    assert (dest/'Perm.tga').read_bytes() == (SOURCE/'Perm.tga').read_bytes()


if __name__ == '__main__':
    prepare()
