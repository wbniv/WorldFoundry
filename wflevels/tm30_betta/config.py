# The betta of the TM.30 assistant's unlock page: a copy of aquarium_betta, changed here only.
# The page shows it as a picture 460 by 144 px, so the camera never leaves the close shot.
KIND='betta'
TITLE='TM.30 Betta'
COUNT=1
import json
from pathlib import Path
# The pavilion's places, the plants and the stops, as the plan's mockup checked them.
SETUPS=json.loads((Path(__file__).with_name('setups.json')).read_text())
SPAWN=tuple(SETUPS['start'])
BOTTOM=1.56
TOP=3.90
SPEED=.85
# Exactly level, from half the height of the pavilion: seen from above, its columns lean.
CLOSE_LOOK=(0,-.15,1.9)
CLOSE_CAMERA=(0,-3.7,1.9)
CLOSE_ONLY=True
# The page draws the number. A text here would need the font.
FRAMERATE=0
RESIDENTS=[]
ROCKS=[]
# The colours of the assistant's Betta theme: indigo, blue, turquoise, violet and magenta.
WATER=((.055,.060,.27),(.13,.24,.60))
COLORS=dict(sand=(.50,.50,.74),frame=(.20,.26,.62),rim=(.30,.42,.80))
