#!/usr/bin/env python3
"""Paint the poster's artwork with Codex's image generator: one image per prompts/<name>.txt, following the pose guide.

    python3 run_codex.py [-h] [NAME ...]      # default: every prompt whose art/<name>.png is missing; one at a time

The text sent is prompts/<name>.txt and prompts/_pose.txt with art/pose-guide.png attached: art direction only. A
body-<style> prompt is sent with that style's hero instead, to repaint it without legs for the animation frames. Each image
is logged in art/PROVENANCE.md. Check every result's legs by eye (the plan, docs/plans/2026-12-15-yak-walk-poster.md, "Artwork").
Modelled on wflevels/mexican_cuckoo_village/textures/run_codex.py.
"""
import argparse
import datetime
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL, EFFORT = 'gpt-6.1-terra', 'high'          # the village HOWTO's Codex recipe (Will, 2026-12-01)


def run(name):
    body = name.startswith('body-')                  # body-<style>: the hero of that style again, without its legs
    pose, ref = ('', f'hero-{name[5:]}.png') if body else ((HERE / 'prompts/_pose.txt').read_text().strip(), 'pose-guide.png')
    text = (f'Use your built-in image generation tool to create this picture. {pose} '
            f'{(HERE / f"prompts/{name}.txt").read_text().strip()} Then copy the PNG that you generated in this session (no other '
            f'image) into the current working directory as {name}.png and reply only with its path.')
    with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp', prefix='yak-codex-') as work:
        r = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-s', 'workspace-write', '-m', MODEL, '-c',
                            f'model_reasoning_effort={EFFORT}', '-C', work, text, '-i', str(HERE / 'art' / ref)],
                           capture_output=True, text=True, timeout=1500, stdin=subprocess.DEVNULL)
        raw = Path(work) / f'{name}.png'
        if not raw.exists():
            sys.exit(f'{name}: no image\n{(r.stdout + r.stderr)[-600:]}')
        out = HERE / 'art' / f'{name}.png'
        shutil.copy(raw, out)
    log = HERE / 'art/PROVENANCE.md'
    if not log.exists():
        log.write_text('# Where the artwork came from\n\n')
    with open(log, 'a') as f:
        f.write(f'- `{name}.png`: Codex image generator ({MODEL}, {EFFORT}), {datetime.date.today()}, `prompts/{name}.txt`' +
                ('' if body else ' + `prompts/_pose.txt`') + f' + `{ref}`; SHA-256 `{hashlib.sha256(out.read_bytes()).hexdigest()}`\n')
    print('painted', name, flush=True)


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('names', nargs='*')
    for n in a.parse_args().names or [p.stem for p in sorted((HERE / 'prompts').glob('[!_]*.txt')) if not (HERE / f'art/{p.stem}.png').exists()]:
        run(n)
