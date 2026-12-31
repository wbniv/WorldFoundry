"""Build a separate, timed Director for device profiling from an exported level."""
from pathlib import Path
import shutil
import subprocess
import os

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "build/crab_tanks/crab_tanks"
OUT = ROOT / "build/ctperf/replay/crab_tanks"

# Allow 50 seconds for launch, GPU warmup and the coordinator's settling reads.
# Full / light / light / full. Repeat with a stationary camera for comparison.
TIMELINE = """
: elapsed INDEXOF_TIME @c 50 - 0 max ;
: pass-number elapsed 60 / floor ;
: replay elapsed pass-number 60 * - ;
: original pass-number 4 mod dup 0 = swap 3 = | ;
: requested
  replay 10 < if 0 exit then
  replay 26 < if replay 10 - 2 / floor col = 1 & exit then
  replay 50 < if replay 4 * floor col + 2 mod if .35 else 1 then exit then
  0 ;
"""


def build():
    shutil.copytree(SOURCE, OUT, dirs_exist_ok=True)
    level = OUT / "crab_tanks.lev"
    script = OUT / "director.fth"
    text = level.read_text()
    a = script.read_text()
    b = a[:a.index(": setup")] + TIMELINE + a[a.index(": setup"):a.index(": requested")] + a[a.index(": speed"):]
    b = b.replace("clock-t dt + dup 120 >= if 120 - then", "replay")
    b = b.replace("full-crab-detail 1 &", "full-crab-detail original 1 & + 2 mod")
    b = b.replace("camera-drift reduced", "pass-number 4 < reduced")
    fps = """ "Show framerate" } { 'DATA' 0l } { 'STR' "0" }"""
    assert text.count(fps) == 1
    text = text.replace(fps, fps.replace("0", "1"))

    def escaped(s):
        return s.replace("\\", "\\\\").replace("\n", "\\n")

    assert text.count(escaped(a)) == 1
    level.write_text(text.replace(escaped(a), escaped(b)))
    script.write_text(b)
    bundle = OUT.parent
    subprocess.run(['bash', 'wftools/wf_blender/build_level_binary.sh', 'crab_tanks'],
                   cwd=ROOT, check=True, env=dict(os.environ, WF_LEVEL_DIR=str(OUT),
                                                  WF_LEVEL_OUT_DIR=str(bundle)))
    subprocess.run(['wftools/cdpack-rs/target/release/cdpack', 'wfsource/source/game/shell.fth',
                    str(bundle/'crab_tanks-standalone.iff'), '-o', str(bundle/'cd.iff')],
                   cwd=ROOT, check=True)
    (bundle/'wf_args.txt').write_text('--render-profile\n')


if __name__ == "__main__":
    build()
