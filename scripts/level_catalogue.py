"""Collect World Foundry level source and packed model metadata as JSON."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import level_manifest

from audit_face_hand import chunks, cross, dot, find_models, sub


def inspect(data):
    parts = {tag: data[a:b] for tag, _, a, b in chunks(data, 8, 8 + struct.unpack_from('<I', data, 4)[0])}
    verts = list(struct.iter_unpack('<12xiii', parts[b'VRTX']))
    materials = [flags for flags, in struct.iter_unpack('<I260x', parts[b'MATL'])]
    edges = defaultdict(list)
    lit = prelit = 0
    for i, j, k, slot in struct.iter_unpack('<4H', parts[b'FACE']):
        if materials[slot] & 4:
            prelit += 1
            continue
        lit += 1
        a, b, c = verts[i], verts[j], verts[k]
        n = cross(sub(b, a), sub(c, a))
        length = math.hypot(*n)
        if length:
            normal = tuple(x/length for x in n)
            for p, q in ((a, b), (b, c), (c, a)):
                edges[slot, min(p, q), max(p, q)].append(normal)
    low, high = math.cos(math.radians(75)), math.cos(math.radians(3))
    bends = sum(len(ns) == 2 and low <= dot(*ns) <= high for ns in edges.values())
    shaders = parts.get(b'MSHD', b'')
    codes = {tag.decode() for tag, *_ in chunks(shaders, 0, len(shaders))}
    extras = sorted(tag.decode().strip() for tag in parts if tag in
                    (b'NORM', b'POSE', b'RAGD', b'DFRM', b'MRPH', b'LRIG', b'UV2 ', b'OPAC'))
    return dict(vertices=len(verts), triangles=lit+prelit, lit=lit, prelit=prelit,
                bends=bends, slots=len(materials), textured_slots=sum(bool(f & 2) for f in materials),
                features=extras, shaders=sorted(codes or {'STND'}))


def scan(data):
    names = {data[m.start()-4:m.start()]: m[1].decode('ascii')
             for m in re.finditer(rb'STR\0....([ -~]+?)\.iff\0', data, re.S | re.I)}
    for offset, model in find_models(data):
        key = data[offset-4:offset]
        yield dict(name=names.get(key, key.hex()), **inspect(model))


ROOT = Path(__file__).resolve().parents[1]
SUFFIX = level_manifest.SUFFIX
TARGETS = ROOT / 'docs/plans/2026-12-22-phong/targets.json'


def packed(path, origin):
    data = path.read_bytes()
    models = list(scan(data))
    if not models:
        raise ValueError(f'No MODL records in {path}')
    result = dict(origin=origin, file=path.name, bytes=len(data),
                  sha256=hashlib.sha256(data).hexdigest(), models=models)
    for key in ('vertices', 'triangles', 'lit', 'prelit', 'bends', 'slots', 'textured_slots'):
        result[key] = sum(m[key] for m in models)
    for key in ('features', 'shaders'):
        result[key] = sorted({item for m in models for item in m[key]})
    return result


def source(folder, key):
    lev = folder / (key + '.lev')
    if not lev.exists() and key == folder.name and len(list(folder.glob('*.lev'))) == 1:
        lev = next(folder.glob('*.lev'))
    flags = folder / 'textile.flags'
    atlas = {}
    if flags.exists():
        atlas = {k: int(v) for k, v in re.findall(
            r'^(PERMPAGEX|PERMPAGEY|PAGEX|PAGEY)\s*=\s*(\d+)', flags.read_text(), re.M)}
    settings = folder / 'settings-capabilities.json'
    controls = None
    if settings.exists():
        controls = [s['label'] for o in json.loads(settings.read_text())['objects']
                    for s in o['settings']]
    return dict(folder=folder.name, actors=len(re.findall(rb"\{\s*'OBJ'\s", lev.read_bytes()))
                if lev.exists() else None, atlas=atlas, controls=controls,
                files=sorted(p.name for p in folder.iterdir() if p in (lev, flags, settings)
                             or p.name in ('README.md', 'build.sh', 'build.py', 'generate.py')
                             or p.suffix == '.blend'))


def collect(root, fallback=None, targets=TARGETS):
    names, folders = {}, {}
    bundles = defaultdict(list)
    for file in sorted(root.glob('*.manifest')):
        for entry in level_manifest.read(file).entries:
            names.setdefault(entry.id, entry.menu_name)
            bundles[entry.id].append(file.stem)
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        if any((folder / name).exists() for name in ('build.sh', folder.name+'.lev')):
            folders[folder.name] = folder
        for recipe in sorted(folder.glob('*'+SUFFIX+'.txt')):
            folders.setdefault(recipe.name.removesuffix(SUFFIX+'.txt'), folder)
        for lev in sorted(folder.glob('*.lev')):
            folders.setdefault(lev.stem, folder)
    files = {p.name.removesuffix(SUFFIX): (p, 'local') for p in root.glob('*'+SUFFIX)}
    for p in sorted(root.glob('*/*'+SUFFIX)):
        files.setdefault(p.name.removesuffix(SUFFIX), (p, p.parent.name))
    if fallback:
        for p in fallback.glob('*'+SUFFIX):
            files.setdefault(p.name.removesuffix(SUFFIX), (p, 'supplement'))
    notes = json.loads(targets.read_text()) if targets else {}
    levels = []
    for key in sorted(set(folders) | set(names) | set(files)):
        folder = root/key if (root/key).is_dir() else folders.get(key)
        variant = key.removesuffix('_screensaver')
        row = dict(id=key, title=names.get(key, key.replace('_', ' ')), manifests=bundles[key],
                   source=source(folder, key) if folder else None,
                   phong=notes.get(key, notes.get(variant)),
                   packed=packed(*files[key]) if key in files else None)
        levels.append(row)
    return dict(schema=1, levels=levels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT/'wflevels')
    parser.add_argument('--supplement', type=Path, help='Additional wflevels directory for missing builds')
    parser.add_argument('--targets', type=Path, default=TARGETS)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = collect(args.root, args.supplement, args.targets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    print(f"{len(data['levels'])} levels → {args.output}")


if __name__ == '__main__':
    main()
