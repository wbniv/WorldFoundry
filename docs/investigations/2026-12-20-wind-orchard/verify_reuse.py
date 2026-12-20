"""Check the 21 single-room clock exports against the pre-reuse revision.

Run after rebuilding from the project root. Optional --captures expects
base/ID-fixed.png and after/ID-fixed.png, 800 x 450 with the FPS overlay.
"""
import argparse
import csv
import re
import struct
import subprocess
import sys
from pathlib import Path

from mesh_census import ROOT, MESH, OBJ, read


def snapshot(data, source):
    # Each of these clocks has one asset slot per filename. Check that premise.
    names, meshes = {}, {}
    start = data.index(b"ASMP", data.index(b"FAKE")+4)
    length = struct.unpack_from("<I", data, start+4)[0]
    mapping = data[start+8:start+8+length]
    for match in re.finditer(rb'(.{4})STR\x00(.{4})([^\x00]+\.iff)\x00', mapping, re.S | re.I):
        asset, length = struct.unpack('<II', match[1]+match[2])
        if asset >> 24 == 3 and length == len(match[3])+1:
            names[asset] = match[3].decode().lower()
    for match in re.finditer(rb'ASS\x00(.{4})(.{4})MODL(.{4})VRTX', data, re.S):
        size, asset, length = struct.unpack('<III', b''.join(match.groups()))
        assert size == length+12 and match.start()+20+length <= len(data)
        name = names[asset]
        assert name not in meshes, name
        meshes[name] = ((asset >> 12) & 4095, data[match.start()+12:match.start()+20+length])
    actors, used = [], set()
    for obj in OBJ.split(source)[1:]:
        actor = re.search(r"""\{ 'NAME' "([^"]+)" \}""", obj)[1]
        match = MESH.search(obj)
        name = match[1].lower() if match else ''
        if name:
            used.add(name)
        actors.append((actor, meshes[name] if name else None))
    assert used == set(meshes) and meshes
    return actors, len(meshes), len(data)


def comparison(revision, captures):
    for row in read(revision,'clocks-menu.manifest').splitlines():
        if not row.startswith('level '):
            continue
        filename = row.split()[1]
        level = filename.removesuffix('-standalone.iff')
        source = f'{level}/{level}.lev'
        data = subprocess.check_output(['git','show',f'{revision}:wflevels/{filename}'], cwd=ROOT)
        old, a, size_a = snapshot(data, read(revision,source))
        new, b, size_b = snapshot((ROOT/'wflevels'/filename).read_bytes(), (ROOT/'wflevels'/source).read_text())
        assert old == new, f'{level}: actor order, name, asset slot or model payload changed'
        changed = ''
        if captures:
            from PIL import Image, ImageChops
            before, after = [Image.open(captures/d/f'{level}-fixed.png').convert('RGB') for d in ('base','after')]
            assert before.size == after.size == (800,450)
            diff = ImageChops.difference(before,after)
            diff.paste((0,0,0),(736,418,792,446))
            red, green, blue = diff.split()
            mask = ImageChops.lighter(ImageChops.lighter(red, green), blue)
            changed = sum(mask.histogram()[1:])
        yield level, sum(m is not None for _,m in new), a, b, size_a, size_b, changed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', default='fe3e01d90')
    parser.add_argument('--captures', type=Path)
    args = parser.parse_args()
    output = csv.writer(sys.stdout,lineterminator='\n')
    output.writerow(('clock','mesh_actors','old_models','new_models','old_bytes','new_bytes','changed_pixels'))
    output.writerows(comparison(args.revision,args.captures))
