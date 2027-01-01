#!/usr/bin/env python3
"""Generate Marigold Plaza's source texture maps with Codex's built-in image generator, one per prompts/<name>.txt.

    python3 run_codex.py [-h] [--jobs N] [--redo] [NAME ...]   # default: every prompt whose src/<name>.png is missing

Each prompt runs as one `codex exec` (workspace-write sandbox in a scratch directory), with concept-ref.png attached as
the palette and material reference (a crop of the concept painting without its crosses, portraits or dog). The text
sent is the prompt file, then prompts/_common.txt: art direction only. Codex's image is kept as the raw output; the
committed src/<name>.png is the same image at the same resolution re-encoded as a 256-colour palettized PNG (the sky
keeps full colour), to hold the repository size down. PROVENANCE.md gets one line per image: tool, model, date, the
prompt file, and SHA-256 of both the raw output and the committed file.

Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Models and texture maps". Modelled on
wflevels/monastery_village/textures/run_codex.py.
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

HERE = Path(__file__).resolve().parent
SRC, PROMPTS, REF = HERE / 'src', HERE / 'prompts', HERE / 'concept-ref.png'
MODEL, EFFORT = 'gpt-6.1-terra', 'high'          # the HOWTO's Codex recipe (Will, 2026-12-01)
FULL_COLOUR = {'sky-panorama'}                   # smooth gradients band when palettized


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def store(raw, out, name):
    from PIL import Image
    im = Image.open(raw)
    if name in FULL_COLOUR:
        im.convert('RGB').save(out, optimize=True)
    else:
        im.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT,
                                   dither=Image.Dither.FLOYDSTEINBERG).save(out, optimize=True)
    return im.size


def run(name, common):
    prompt = (PROMPTS / f'{name}.txt').read_text().strip()
    text = (f'Use your built-in image generation tool to create this texture: {prompt} {common} '
            f'Then copy the PNG that you generated in this session (no other image) into the current working directory as {name}.png and reply only with its path.')
    with tempfile.TemporaryDirectory(dir=Path.home() / 'tmp', prefix='mx-codex-') as work:
        r = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-s', 'workspace-write', '-m', MODEL,
                            '-c', f'model_reasoning_effort={EFFORT}', '-C', work, text, '-i', str(REF)],
                           capture_output=True, text=True, timeout=1500, stdin=subprocess.DEVNULL)   # codex exec reads a piped stdin into the prompt
        raw = Path(work) / f'{name}.png'
        if not raw.exists():
            return name, None, (r.stdout + r.stderr)[-500:]
        keep = HERE / 'raw'
        keep.mkdir(exist_ok=True)
        # Parallel jobs once copied another job's image (2026-12-12: plaster-rose came back byte-identical to
        # plaster-turquoise), so an image identical to another map's is refused; run redos with --jobs 1.
        dup = [o.stem for o in keep.glob('*.png') if o.stem != name and sha(o) == sha(raw)]
        if dup:
            return name, None, f'identical to {dup}: another job\'s image'
        shutil.copy(raw, keep / f'{name}.png')      # scratch copy for review; raw/ is gitignored by convention here
        size = store(raw, SRC / f'{name}.png', name)
        return name, (sha(raw), sha(SRC / f'{name}.png'), size), ''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--jobs', type=int, default=1, help='parallel jobs; more than 1 risked one job copying another\'s image')
    ap.add_argument('--redo', action='store_true', help='regenerate the named maps even if they exist')
    a = ap.parse_args()
    common = (PROMPTS / '_common.txt').read_text().strip()
    every = sorted(p.stem for p in PROMPTS.glob('*.txt') if not p.stem.startswith('_'))
    names = a.names or [n for n in every if not (SRC / f'{n}.png').exists()]
    if not a.redo:
        names = [n for n in names if not (SRC / f'{n}.png').exists()]
    SRC.mkdir(exist_ok=True)
    failed = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for name, got, tail in ex.map(lambda n: run(n, common), names):
            if not got:
                failed.append(name)
                print(f'FAILED {name}: {tail}', flush=True)
                continue
            raw_sha, src_sha, size = got
            with open(HERE / 'PROVENANCE.md', 'a') as f:
                f.write(f'- `src/{name}.png` ({size[0]} × {size[1]}): generated {datetime.date.today().isoformat()} by Codex\'s built-in '
                        f'image generator (`codex exec -m {MODEL}`, effort {EFFORT}, `run_codex.py`, `concept-ref.png` attached). '
                        f'Prompt: [prompts/{name}.txt](prompts/{name}.txt) + [prompts/_common.txt](prompts/_common.txt). '
                        f'Raw output SHA-256 `{raw_sha}`; committed file SHA-256 `{src_sha}`.\n')
            print(f'ok {name} {size}', flush=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
