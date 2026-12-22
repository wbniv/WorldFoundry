"""Exercise the standalone collector and both views on small local inputs."""
import json
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'


def chunk(tag, data):
    return tag + struct.pack('<I', len(data)) + data


def fixture():
    vertices = b''.join(struct.pack('<12xiii', *v) for v in
                        [(0, 0, 0), (2, 0, 0), (0, 2, 0), (0, -2, 2)])
    materials = struct.pack('<I260xI260x', 2, 4)
    faces = struct.pack('<12H', 0, 1, 2, 0, 1, 0, 3, 0, 0, 1, 2, 1)
    return chunk(b'MODL', chunk(b'VRTX', vertices) + chunk(b'MATL', materials)
                 + chunk(b'FACE', faces) + chunk(b'POSE', b''))


def run(script, *args):
    subprocess.run([sys.executable, SCRIPTS/script, *args], check=True)


def test_catalogue(tmp_path):
    root = tmp_path/'levels'
    folder = root/'example'
    folder.mkdir(parents=True)
    (folder/'example.lev').write_text("{ 'LVL' { 'OBJ' } { 'OBJ' } }")
    (folder/'textile.flags').write_text('PERMPAGEX=256\nPERMPAGEY=128\n')
    (root/'example-standalone.iff').write_bytes(fixture())
    supplement = tmp_path/'extra'
    supplement.mkdir()
    (supplement/'example-standalone.iff').write_bytes(b'ignored')
    (supplement/'other-standalone.iff').write_bytes(fixture())
    for group in ('a', 'b'):
        (root/(group+'.manifest')).write_text('level example-standalone.iff | Fish & <chips>\n'
                                              'level missing-standalone.iff | Absent\n')
    snapshot = tmp_path/'levels.json'
    run('level_catalogue.py', '--root', root, '--supplement', supplement, snapshot)
    row, missing, other = json.loads(snapshot.read_text())['levels']
    assert row['manifests'] == ['a', 'b']
    assert row['source']['actors'] == 2
    assert missing['packed'] is None
    assert other['packed']['origin'] == 'supplement'
    model, = row['packed']['models']
    assert (model['triangles'], model['lit'], model['prelit'], model['bends']) == (3, 2, 1, 1)
    assert model['features'] == ['POSE'] and model['textured_slots'] == 1
    root.rename(tmp_path/'offline')
    for ext in ('html', 'md'):
        out = snapshot.with_suffix('.'+ext)
        run('view_level_catalogue.py', snapshot, out)
        text = out.read_text()
        assert 'Fish &amp; &lt;chips&gt;' in text
        assert '256×128' in text and 'Absent' in text and 'POSE' in text
