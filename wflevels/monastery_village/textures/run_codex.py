#!/usr/bin/env python3
"""Generate Cloudgate Gompa's source textures with Codex's built-in image generator, from prompts.json.

    python3 run_codex.py [-h] [--jobs N] [NAME ...]     # default: every prompt whose src/<name>.png is missing

Each prompt runs as one `codex exec` (workspace-write sandbox in src/), with the concept painting attached as the style
reference; Codex copies its image to src/<name>.png. PROVENANCE.md gets a line per image (date, SHA-256, the prompt).
Plan: docs/plans/2026-12-04-gompa-rocks-cliffs-wheel.md (Will, 2026-12-04: "codex to paint all textures").
"""
import argparse
import concurrent.futures as cf
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src'
REF = HERE / 'concept-ref.png'


def run(name, prompt, common):
    text = (f'Use your built-in image generation tool to create {prompt} {common} '
            f'Then copy the generated PNG file into the current working directory as {name}.png and reply only with its path.')
    r = subprocess.run(['codex', 'exec', '--skip-git-repo-check', '-s', 'workspace-write', '-C', str(SRC), text, '-i', str(REF)],
                       capture_output=True, text=True, timeout=900)
    out = SRC / f'{name}.png'
    return name, prompt, out.exists(), (r.stdout + r.stderr)[-400:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--jobs', type=int, default=3)
    a = ap.parse_args()
    prompts = json.loads((HERE / 'prompts.json').read_text())
    common = prompts['_common']
    names = a.names or [k for k in prompts if not k.startswith('_') and not (SRC / f'{k}.png').exists()]
    SRC.mkdir(exist_ok=True)
    failed = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for name, prompt, ok, tail in ex.map(lambda n: run(n, prompts[n], common), names):
            if not ok:
                failed.append(name)
                print(f'FAILED {name}: {tail}', flush=True)
                continue
            sha = hashlib.sha256((SRC / f'{name}.png').read_bytes()).hexdigest()
            with open(HERE / 'PROVENANCE.md', 'a') as f:
                f.write(f'- `src/{name}.png`: generated {datetime.date.today().isoformat()} by Codex\'s built-in image generator '
                        f'(`run_codex.py`, the concept painting attached as reference). SHA-256 `{sha}`. Prompt: "{prompt}" + the common style line.\n')
            print(f'ok {name}', flush=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
