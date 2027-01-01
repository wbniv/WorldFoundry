"""Let the exported level swim by itself: patrol.fth takes the place of the Player's tick.

The Aquarium's screensavers press the joystick's buttons instead, through
scripts/build-aquarium-screensaver-levels.py. This fish needs a finer hand: it turns either way.
"""
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'wflevels/aquarium_tanks')]
import clumps

spec = importlib.util.spec_from_file_location('screensaver_levels', ROOT / 'scripts/build-aquarium-screensaver-levels.py')
levels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(levels)
ENTRY = 'tk-player-tick'


def zone(x):
    return 'right' if x > 2 else 'middle' if x > -1.6 else 'left'


def tables(setups):
    """tb-route, which writes the stops for this set-up's pavilion where tb-stop finds them."""
    out = ''.join(line + '\n' for line in clumps.forth(setups['plants'], [0] * 6).split(': pl-put')[0].splitlines())
    for name, route in setups['routes'].items():
        out += f': tb-{name}\n'
        for k, ((_, pace, side, near, stay, show), to) in enumerate(zip(setups['stops'], route['to'])):
            for j, v in enumerate((*to, pace, side, near, stay, show)):
                out += f'  {clumps.num(v)} {1040 + 8 * k + j} tk!'
            out += '\n'
        # With the pavilion on the right, every turn goes the other way round.
        out += f'  {clumps.num(route["look"])} tb-look tk! {clumps.num(route["meet"])} tb-meet tk! {-1 if name == "right" else 1} tb-flip tk! ;\n'
    out += ': tb-route\n'
    for n, (x, _, _) in enumerate(setups['places']):
        out += f'  {clumps.SETUP} tk@ {n + 1} = if tb-{zone(x)} then\n'
    return out + ';\n'


def swim(text):
    blocks = text.split("\t{ 'OBJ'")
    at, = [i for i, block in enumerate(blocks) if "{ 'NAME' \"Player\" }" in block]
    found = levels.SCRIPT_FIELD.search(blocks[at])
    script = json.loads(found.group(2)).rstrip()
    assert script.endswith(ENTRY)
    patrol = (HERE / 'patrol.fth').read_text()
    assert patrol.count('\\ TB-TABLES\n') == 1
    script = script[:-len(ENTRY)] + patrol.replace('\\ TB-TABLES\n', tables(json.loads((HERE / 'setups.json').read_text()))) + '\ntb-tick\n'
    blocks[at] = blocks[at][:found.start(2)] + json.dumps(script) + blocks[at][found.end(2):]
    return "\t{ 'OBJ'".join(blocks)


if __name__ == '__main__':
    lev = HERE / 'tm30_betta.lev'
    lev.write_text(swim(lev.read_text()))
