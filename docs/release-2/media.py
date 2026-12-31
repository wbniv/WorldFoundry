"""Refresh the standalone gallery from reviewed repository images."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MEDIA = HERE / 'media'
SOURCES = HERE / 'sources.json'
LOCK = HERE / 'media-lock.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='report drift without writing files')
    args = parser.parse_args()
    sources = json.loads(SOURCES.read_text())
    previous = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    records = {}
    expected = set()
    errors = []
    if not args.check:
        MEDIA.mkdir(exist_ok=True)
    for name, recipe in sources.items():
        if not re.fullmatch('[a-z0-9_-]+', name):
            raise ValueError(name)
        src = (ROOT / recipe['source']).resolve()
        if not src.is_relative_to(ROOT) or not src.is_file():
            errors.append(f'{name}: missing source {src}')
            continue
        suffix = '.svg' if src.suffix == '.svg' and 'width' not in recipe else '.webp'
        target = MEDIA / (name + suffix)
        expected.add(target)
        record = dict(recipe, source_hash=digest(src))
        for dependency in recipe.get('inputs', []):
            source = (ROOT / dependency).resolve()
            if not source.is_relative_to(ROOT) or not source.is_file():
                errors.append(f'{name}: missing input {dependency}')
                continue
            record.setdefault('input_hashes', {})[dependency] = digest(source)
        if target.exists():
            record['output_hash'] = digest(target)
        if not target.exists() or previous.get(name) != record:
            if args.check:
                errors.append(f'{name}: refresh from {src.relative_to(ROOT)}')
                continue
            with tempfile.TemporaryDirectory(dir=MEDIA) as tmp:
                output = Path(tmp) / target.name
                if 'width' in recipe:
                    picture = src
                    if 'time' in recipe:
                        picture = Path(tmp) / 'frame.png'
                        subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(recipe['time']),
                                        '-i', str(src), '-frames:v', '1', str(picture)], check=True)
                    crop = ['-crop', recipe['crop'], '+repage'] if 'crop' in recipe else []
                    subprocess.run(['convert', str(picture), *crop, '-resize', f"{recipe['width']}x>",
                                    '-quality', str(recipe['quality']), str(output)], check=True)
                else:
                    if src.suffix not in ('.webp', '.svg'):
                        raise ValueError(f'{name}: only SVG or WebP can be copied directly')
                    shutil.copyfile(src, output)
                output.replace(target)
            record['output_hash'] = digest(target)
            print('Updated', target.name)
        records[name] = record

    for path in MEDIA.iterdir():
        if path not in expected:
            errors.append(f'Unreferenced output {path.name}')
    if args.check and previous.keys() != sources.keys():
        errors.append('Source list changed')
    if errors:
        raise SystemExit('\n'.join(errors))
    if not args.check:
        LOCK.write_text(json.dumps(records, indent=2, sort_keys=True) + '\n')
    print(f'{len(records)} images verified')


if __name__ == '__main__':
    main()
