#!/usr/bin/env python3
"""Make title-screen concept art (the Aquarium's tanks, and five WF Clocks levels) with Codex's built-in image generator.

    python3 make_art.py [-h] [--jobs N] [--redo] [NAME ...]   # default: every tank whose art/<name>.png is missing

One `codex exec` per prompts/<tank>.txt (+ _common.txt), with the reef poster's painting attached as the style
reference and the tank's About picture as the content reference. The output is centre-cropped to 16:9 and stored as
art/<name>.png at 1280 x 720. The clocks (CLOCKS below) take _common_clocks.txt and only a content reference.
aquarium_thai_reef is not generated: it is a crop of the reef painting itself.
"""
import argparse
import concurrent.futures as cf
import datetime
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART, PROMPTS = HERE / 'art', HERE / 'prompts'
STYLE = ROOT / 'docs/reference/gulf-of-thailand-reef-poster/reef-hero-illustration.png'
ABOUT = ROOT / 'docs/plans/2026-12-15-aquarium-about/art'
CONTENT = {'aquarium': ROOT / 'docs/plans/2026-09-30-aquarium-chromecast/frame-b-1920x1080.png',
           'aquarium_plants': ABOUT / 'planted-tank.png'}
CLOCKS = {'minute_machine': ROOT / 'docs/diagnostics/clocks-title-review-2026-12-14/minute_machine.png',
          'tide_harbour': ROOT / 'docs/plans/2026-12-15-tide-harbour-temples-skyline-concept.png',
          'anamorphic_shards': HERE / 'refs/anamorphic_shards.png',  # the plan's original-illustration.svg
          'corolla_gauge': ROOT / 'docs/plans/2026-11-24-corolla-gauge/concept-mockup.png',
          'lantern_bridge': ROOT / 'docs/plans/2026-12-04-lantern-bridge-water-from-dutch-village/after.png'}
MODEL, EFFORT = 'gpt-6.1-terra', 'high'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def store(source, name):
    ImageOps.fit(Image.open(source).convert('RGB'), (1280, 720), Image.Resampling.LANCZOS).save(
        ART / f'{name}.png', optimize=True)


def run(name):
    common = '_common_clocks.txt' if name in CLOCKS else '_common.txt'
    prompt = (PROMPTS / f'{name}.txt').read_text().strip() + ' ' + (PROMPTS / common).read_text().strip()
    content = CLOCKS.get(name) or CONTENT.get(name, ABOUT / (name.removeprefix('aquarium_').replace('_', '-') + '.png'))
    references = ['-i', str(content)] if name in CLOCKS else ['-i', str(STYLE), '-i', str(content)]
    text = (f'Use your built-in image generation tool to create this picture: {prompt} '
            f'Then copy the PNG that you generated in this session (no other image) into the current working '
            f'directory as {name}.png and reply only with its path.')
    with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp', prefix='aq-codex-') as work:
        result = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-s', 'workspace-write', '-m', MODEL,
                                 '-c', f'model_reasoning_effort={EFFORT}', '-C', work, text,
                                 *references],
                                capture_output=True, text=True, timeout=1500, stdin=subprocess.DEVNULL)
        raw = Path(work) / f'{name}.png'
        if not raw.exists():
            return name, (result.stdout + result.stderr)[-600:]
        keep = Path.home() / 'tmp/aq-titles/raw'
        keep.mkdir(parents=True, exist_ok=True)
        if any(sha(other) == sha(raw) for other in keep.glob('*.png') if other.stem != name):
            return name, "identical to another tank's image"
        shutil.copy(raw, keep / f'{name}.png')
        store(raw, name)
        with open(HERE / 'PROVENANCE.md', 'a') as out:
            out.write(f'- `art/{name}.png`: {datetime.date.today().isoformat()}, Codex built-in image generator '
                      f'(`codex exec -m {MODEL}`, effort {EFFORT}), prompt `prompts/{name}.txt` + `{common}`; '
                      f'raw SHA-256 `{sha(raw)}`, committed SHA-256 `{sha(ART / (name + ".png"))}`.\n')
    return name, ''


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('names', nargs='*')
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--redo', action='store_true')
    args = parser.parse_args()
    ART.mkdir(exist_ok=True)
    reef = ART / 'aquarium_thai_reef.png'
    if not reef.exists():
        store(STYLE, 'aquarium_thai_reef')
    every = sorted(p.stem for p in PROMPTS.glob('*.txt') if not p.stem.startswith('_'))
    names = [n for n in (args.names or every) if args.redo or not (ART / f'{n}.png').exists()]
    failed = []
    with cf.ThreadPoolExecutor(args.jobs) as pool:
        for name, problem in pool.map(run, names):
            print(f'FAILED {name}: {problem}' if problem else f'ok {name}', flush=True)
            failed += [name] if problem else []
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
