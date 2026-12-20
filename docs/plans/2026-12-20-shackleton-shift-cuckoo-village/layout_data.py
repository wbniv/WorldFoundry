"""Resolve the initial art blocking into the review layout, dimensions in metres."""
import json
import math
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1] / 'howto/cuckoo-clock-village'))
import village_layout_checks as checks

source = json.loads((here / 'site.json').read_text())
source['journey'][5] = [50, 72, 16]
source['journey'][7] = [-72, 68, 14]
source['journey'][8] = [-83, 25, 8]
source['journey'][9] = [-81, -12, 4]
sites = source['optional']
houses = [(*sites[i], 9, 4, 4.5, 0, ('lab', 'stores', 'workshop')[j % 3])
          for j, i in enumerate([0, 4, 1, 5, 8, 10, 2, 6, 9, 11, 3, 7])]
bays = source['bays']
marks = [(x, -8) for x, y in bays]
footprint = [-100, -45, 100, 90]
eye = source['journey'][0]
dial = [0, 0, 6.5]
radius = 1.65
core = [(-9, 9), (9, 9), (0, 19)]
arrays = [(x, 49 + (x + 58)*.09) for x in range(-58, 51, 27)]
road = [(-100,-35),(-66,-29),(-29,-15),(30,-15),(59,-24),(79,-21),
        (88,-8),(82,0),(60,1),(43,-2),(25,-2)]
spur = [(-66,-29),(-63,-11)]
cargo = [(-68+i%3*5, -3+i//3*5) for i in range(6)]
relay = (85, 18)
keep = [(-15,-11,15,24),(-95,-40,95,4),(-93,43,93,68)]
assert checks.dial_fraction(eye, dial, radius) >= .10
for n in range(len(houses)+1):
    errors = checks.house_problems(houses[:n], footprint, keep, overlap_k=1)
    errors += checks.sight_problems(houses[:n], 12, -19, 0)
    errors += checks.mark_problems(marks)
    assert not errors, errors

def distance(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    t = ((p[0]-a[0])*dx + (p[1]-a[1])*dy)/(dx*dx + dy*dy)
    t = min(1, max(0, t))
    return math.dist(p[:2], (a[0]+t*dx, a[1]+t*dy))

obstacles = [(p, 5) for p in houses] + [(p, 3.25) for p in core]
obstacles += [(p, 2.5) for p in cargo] + [(p, 5.3) for p in arrays]
obstacles += [(relay, 3), ((0,1), 4)] + [(p, 1.35) for p in bays+marks]
for path, gap in [(road, 3), (spur, 3), (source['journey'], 3)]:
    for a,b in zip(path, path[1:]):
        for p,r in obstacles:
            assert distance(p,a,b) >= gap+r, (p,a,b)
for a,b in zip(bays,marks):
    for p,r in obstacles:
        if p not in (a,b):
            assert distance(p,a,b) > r+1.35, (p,a,b)
data = dict(footprint=footprint, eye=eye, dial=dial, radius=radius, core=core,
            houses=houses, arrays=arrays, road=road, spur=spur, cargo=cargo, relay=relay,
            journey=source['journey'], bays=bays, marks=marks)
(here/'layout.json').write_text(json.dumps(data, indent=2)+'\n')
print('layout holds together', checks.dial_fraction(eye, dial, radius))
