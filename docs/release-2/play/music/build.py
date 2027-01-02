#!/usr/bin/env python3
"""Rebuild the gallery's music from its public domain sources. Needs the network and FFmpeg.

Each original is checked against its recorded SHA-256. Pass --pin after changing a source
to record the new hash.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pin', action='store_true', help='record the hash of each downloaded original')
    args = parser.parse_args()
    path = HERE / 'pieces.json'
    data = json.loads(path.read_text())

    def download(piece):
        request = urllib.request.Request(piece['original'], headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=120) as reply:
            return reply.read()

    with ThreadPoolExecutor(2) as pool:
        originals = list(pool.map(download, data['pieces']))
    for piece, original in zip(data['pieces'], originals):
        digest = hashlib.sha256(original).hexdigest()
        if args.pin:
            piece['sha256'] = digest
        elif piece['sha256'] != digest:
            raise SystemExit(f"{piece['file']}: the original has changed ({digest})")
        fade = piece.get('fade')
        edges = [f"afade=t=in:d={piece.get('rise', 0.03)}"] if piece['start'] else []
        if fade:
            edges.append(f"afade=t=out:st={piece['seconds'] - fade}:d={fade}")
        filters = ['-af', ','.join(edges)] if edges else []
        with tempfile.NamedTemporaryFile(suffix='.mp3') as source:
            source.write(original)
            source.flush()
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(piece['start']), '-i', source.name,
                            '-t', str(piece['seconds']), *filters, '-map', '0:a', '-map_metadata', '-1',
                            '-metadata', 'title=' + piece['title'], '-metadata', 'comment=' + piece['page'],
                            '-ac', '2', '-ar', '48000', '-b:a', '128k', HERE / piece['file']], check=True)
        print(piece['file'], (HERE / piece['file']).stat().st_size)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
