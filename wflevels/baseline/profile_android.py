"""Freeze diagnostic APKs from an exported Baseline without changing its reviewed scene."""
import argparse
import json
import os
from pathlib import Path
import shutil

import build
from memory_settings_fixture import load, project_legacy

HERE, ROOT = build.HERE, build.ROOT

# Use wall time because simulation delta can be clamped on expensive frames.
# Local second within the hour fits the mailbox even on fixed-point builds.
TRIAL = """
: trial-clock INDEXOF_WALL_MINUTE read-mailbox 60 * INDEXOF_WALL_SECOND read-mailbox + ;
: trial-elapsed
  base-init read-mailbox 0 = if trial-clock 132 write-mailbox then
  trial-clock 132 read-mailbox - dup 0 < if 3600 + then
  dup 150 < if else drop trial-clock 132 write-mailbox 0 then ;
: base-pots
  0 base-cel-pots write-mailbox 0 base-cel-solo write-mailbox
  1 base-lower-pots write-mailbox 0 base-upper-pots write-mailbox
  trial-elapsed dup 50 < if drop 0 else 100 < if 1 else 0 then then
  dup base-solo-label read-mailbox <> if dup base-set-teapot then
  dup 0 = if 1 else 0 then base-flat-label write-mailbox
  base-solo-label write-mailbox ;
"""


def build_disc(out):
    source = out/'baseline'
    source.mkdir(parents=True, exist_ok=True)
    for pattern in ('*.iff', '*.tga', '*.oad', '*.flags', 'baseline-standalone.iff.txt'):
        for path in HERE.glob(pattern):
            shutil.copyfile(path, source/path.name)
    text = (HERE/'baseline.lev').read_text()
    start = text.index(': base-pots')
    end = text.index(': base-reset', start)
    text = text[:start] + TRIAL.replace('\n', r'\n') + text[end:]
    assert text.count(': base-look-sod base-tod') == 1
    text = text.replace(': base-look-sod base-tod', ': base-look-sod 2')
    (source/'baseline.lev').write_text(text)
    build.run('bash', ROOT/'wftools/wf_blender/build_level_binary.sh', 'baseline',
              cwd=ROOT, env=dict(os.environ, WF_LEVEL_DIR=str(source), WF_LEVEL_OUT_DIR=str(out)))
    level = out/'baseline-standalone.iff'
    level.write_bytes(project_legacy(level.read_bytes(), load()))
    build.run(ROOT/'wftools/cdpack-rs/target/release/cdpack', ROOT/'wfsource/source/game/shell.fth',
              level, '-o', out/'cd.iff')
    return level


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime', type=Path)
    parser.add_argument('--refresh-runtime', action='store_true')
    args = parser.parse_args()
    base = build.OUT
    level = build_disc(base/'phong-profile')
    print(level)
    if args.runtime:
        for mode in ('static', 'streaming'):
            out = level.parent/mode
            out.mkdir(exist_ok=True)
            build.OUT = out
            key = out/'development-signing.p12'
            if not key.exists():
                key.symlink_to(base/key.name)
            shutil.copyfile(level.parent/'cd.iff', out/'cd.iff')
            (out/'build-receipt.json').write_text(json.dumps(dict(
                path=mode, levelSha256=build.digest(level), cdSha256=build.digest(out/'cd.iff'))))
            build.package(args.runtime, args.refresh_runtime, profile_path=mode)


if __name__ == '__main__':
    main()
