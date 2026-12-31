"""Make test-only copies with alternating filtering. Rebuild both levels first."""
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'build-docker/maple-filter'


def prepare(level,period):
    source = ROOT/'wflevels'/level
    path = OUT/level
    path.mkdir(parents=True,exist_ok=True)
    for pattern in ('*.iff','*.tga','*-standalone.iff.txt'):
        for f in source.glob(pattern):
            shutil.copy(f,path)
    settings, = json.loads((source/'settings-capabilities.json').read_text())['objects']
    field, = [s['id'] for s in settings['settings'] if s['key']=='Mipmapping']
    owner = settings['owner']
    script = (source/(level+'.lev')).read_text()
    # Replay each route at normal speed. Synchronise the breeze to wall time
    # and keep both clock hands on the same paths for every repetition.
    if period==60:
        textures = sorted(f.name for f in source.glob('*-texture.tga'))
        assert len(textures)==7, textures
        script = script.replace('INDEXOF_WALL_HOUR read-mailbox','10').replace('INDEXOF_WALL_MINUTE read-mailbox','8')
        tick = 'bp-tick'
        age = ''
    else:
        textures = ['grid.tga']
        tick = 'm-tick'
        age = 'INDEXOF_WALL_MINUTE read-mailbox 2 mod 60 * INDEXOF_WALL_SECOND read-mailbox + 121 write-mailbox '
    # property! goes through the live settings registry. Require a successful
    # readback before drawing the tree, making a failed switch visible.
    controls = (f': bench-mip INDEXOF_WALL_MINUTE read-mailbox {period//60} / floor 2 mod ; '
                f': bench-read {owner} {field} property@ drop ; '
                f': bench-switch bench-read bench-mip <> if bench-mip {owner} {field} property! drop then ; '
                f': bench-time {age}INDEXOF_WALL_SECOND read-mailbox 4 / dup floor - 122 write-mailbox ; ')
    start = f': {tick} '
    assert script.count(start)==1
    before,body = script.split(start)
    assert body.count('m-clock ')==1
    body = body.replace('m-clock ','m-clock bench-switch bench-time ')
    assert body.count('m-tree')==1
    body = body.replace('m-tree','bench-read bench-mip = if m-tree else 0 103 write-mailbox 0 104 write-mailbox 0 105 write-mailbox then ')
    (path/(level+'.lev')).write_text(before+controls+start+body)
    (path/'textile.flags').write_text('PERMPAGEX=512\nPERMPAGEY=256\nMIPMAP_TEXTURES='+','.join(textures)+'\n')
    subprocess.run(['bash','wftools/wf_blender/build_level_binary.sh',level],cwd=ROOT,check=True,
                   env=dict(os.environ,WF_LEVEL_DIR=str(path),WF_LEVEL_OUT_DIR=str(OUT),
                            WF_ROTATION_TIMER='1' if period==60 else '0'))
    data = (path/'Perm.ruv').read_bytes()
    flags = [struct.unpack_from('<H',data,i+46)[0] for i in range(12,len(data),48)]
    assert sum(f&1 for f in flags)==len(textures),flags
    print('Mipmapped',textures,flags)


if __name__=='__main__':
    prepare('bamboo_tipper_pond',60)
    prepare('japanese_maple',120)
