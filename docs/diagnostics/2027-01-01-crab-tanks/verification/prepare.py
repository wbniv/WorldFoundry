"""Isolate a fixed-phase camera diagnostic from the shipping bundle."""
from pathlib import Path
import shutil

out = Path("build/ctperf/proof/crab_tanks")
shutil.copytree("build/crab_tanks/crab_tanks", out, dirs_exist_ok=True)
path = out / "director.fth"
script = path.read_text()
for word, value in [('phase', '0'), ('bubbles', '0'), ('water-surface', '0')]:
    start = script.index(': ' + word + ' ')
    script = script[:start] + f': {word} {value} ' + script[script.index(';', start):]
start = script.index('  camera-drift reduced')
script = script[:start] + '  610 @c\n' + script[script.index('  INDEXOF_X_POS wide', start):]
path.write_text(script)
path = out / 'crab_tanks.lev'
source = path.read_text()
start = source.index(': response ')
end = source.index('" }', start)
path.write_text(source[:start] + script.replace('\\', '\\\\').replace('\n', '\\n') + source[end:])
