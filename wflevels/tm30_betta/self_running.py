"""Let the exported level swim by itself: patrol.fth replaces the Player's joystick.

The Aquarium's screensavers do the same through scripts/build-aquarium-screensaver-levels.py;
this level does it at build time because it is only ever a picture."""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location('screensaver_levels', SCRIPTS / 'build-aquarium-screensaver-levels.py')
levels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(levels)

lev = HERE / 'tm30_betta.lev'
lev.write_text(levels.player_script(lev.read_text(), 'tm30_betta', (HERE / 'patrol.fth').read_text()))
