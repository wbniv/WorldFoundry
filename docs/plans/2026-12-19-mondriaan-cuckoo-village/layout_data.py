"""Pier Boogie. Run from this directory before building the review drawings."""
import json
from pathlib import Path
import sys

sys.path.insert(0, '../../howto/cuckoo-clock-village')
import village_layout_checks as checks

foot = [-24, -18, 24, 14]
eyes = [[0,-14,6.6], [-17,-13,8.5], [-18,6,10], [0,12,12],
        [17,6,10], [17,-13,8.5], [0,-14,6.6]]
aims = [[0,0,4],[-11,1,2],[-13,-4,1],[0,0,4],[12,0,2],[8,0,3],[0,0,4]]
tour = [[-23,-9,11],[-23,9,11],[0,12,13],[23,9,11],[23,-9,11],[0,-17,11]]
# Build both waterfronts first, then fill the cross streets. Leave the pier clear.
default_houses = 30
blocks = [(row, col) for row in range(5) for col in range(5)]
blocks.sort(key=lambda rc: (rc[1] >= 2 and sum(rc) % 3 != 0, -rc[0], rc[1]))
houses = []
for row, col in blocks:
    for side in (-1, 1):
        variant = (row + 2 * col + side) % 3
        x = side * (8.95 + 3.04 * col)
        y = -9.7 + 4.05 * row + .25 * variant
        h = round(1.85 + .56 * row + .27 * variant, 2)
        houses.append((round(x, 2), round(y, 2), 2.6, 2.4, h, 0,
                       ['loft', 'studio', 'shed'][variant]))
        assert 7.5 < abs(x) - 1.35 and abs(x) + 1.35 < 22.5
        assert -12 < y - 1.3 and y + 1.3 < 9
marks = [[x,-3,0.45] for x in [-4.5,-1.5,1.5,4.5]]
dial = [0,-.15,5.3]
radius = 1.5
problems = checks.house_problems(houses,foot,[(-6,-5,6,4)],rows_max=None)
problems += checks.sight_problems(houses,7,-14,0)
problems += checks.mark_problems(marks)
assert not problems, problems
fraction = checks.dial_fraction(eyes[0],dial,radius)
assert fraction >= .10
print('layout holds together', fraction)
Path('layout.json').write_text(json.dumps(dict(default_houses=default_houses,foot=foot,eyes=eyes,aims=aims,tour=tour,houses=houses,
    marks=marks,dial=dial,radius=radius),indent=1)+'\n')
