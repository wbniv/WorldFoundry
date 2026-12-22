"""Run from this folder. Concept coordinates in WF units."""

import sys, math, json, random
from pathlib import Path

sys.path.insert(0, "../../howto/cuckoo-clock-village")
import village_layout_checks as C

rng = random.Random(2212)
foot = (-30, -20, 30, 20)
keep = [(-12, -16, 12, 8)]
eye = (0, -20, 8.75)
dial = (0, -1.4, 10.4)
radius = 6
assert dial[2] - 1.16 * radius > 3.15  # the wooden surround clears the bays
marks = [(-6, -2), (-2, -2), (2, -2), (6, -2)]
houses = []
for _ in range(2000):
    x, y = round(rng.uniform(-27, 27), 1), round(rng.uniform(-17, 17), 1)
    h = (
        x,
        y,
        3.2,
        2.6,
        2.1,
        rng.randint(-26, 26),
        rng.choice(["larder", "loft", "hearth"]),
    )
    if C.house_problems(houses + [h], foot, keep) or any(
        math.dist(h[:2], o[:2]) < 4.3 for o in houses
    ):
        continue
    houses.append(h)
    if len(houses) == 32:
        break
assert len(houses) == 32 and not C.sight_problems(houses, 11, -14, 1)
assert not C.mark_problems(marks)
fraction = C.dial_fraction(eye, dial, radius)
assert fraction >= 0.1
route = [
    [0, *eye],
    [42, -17, -9, 5],
    [86, -22, 12, 5],
    [123, 0, 15, 6],
    [164, 22, 10, 5],
    [209, 16, -12, 5],
    [240, *eye],
]
# One world unit represents 10 cm. The original site remains the central inset.
world = (-300, -200, 300, 200)
trips = {}
districts = []
for name, sx, sy, sites in [
    ("Hare bank", -1, 1, [(74, 53), (205, 126)]),
    ("Windfall", 1, 1, [(108, 65), (235, 132)]),
    ("Fern hollow", 1, -1, [(90, 62), (212, 138)]),
    ("Winter stores", -1, -1, [(98, 77), (232, 109)]),
]:
    # Travel above the core rooftops. Descend alongside the distant doors.
    (nx, ny), (fx, fy) = sites
    path = [
        [0, *eye],
        [14, sx * 32, -12, 6],
        [48, sx * nx, sy * (ny - 6), 1.3],
        [100, sx * fx, sy * (fy - 6), 1.3],
        [128, sx * 263, sy * 161, 16],
        [171, sx * 150, sy * 133, 9],
        [216, sx * 46, sy * 30, 6],
        [231, sx * 29, -11, 6],
        [240, *eye],
    ]
    trips[name] = path
    for x, y in sites:
        districts.append((sx * x, sy * y))

def distance_to_leg(x, y, a, b):
    dx, dy = b[1] - a[1], b[2] - a[2]
    u, v = x - a[1], y - a[2]
    t = max(0, min(1, (u * dx + v * dy) / (dx * dx + dy * dy)))
    return math.hypot(u - t * dx, v - t * dy)


# Preserve the seeded eight rounds. Give each route one extra near home.
for round_index in range(9):
    for cx, cy in (districts if round_index < 8 else districts[::2]):
        for attempt in range(500):
            x, y = (
                round(cx + rng.uniform(-16, 16), 1),
                round(cy + rng.uniform(-13, 13), 1),
            )
            h = (
                x,
                y,
                3.2,
                2.6,
                2.1,
                rng.randint(-36, 36),
                rng.choice(["larder", "loft", "hearth"]),
            )
            if any(
                math.dist(h[:2], p[1:3]) < 5
                for route_ in trips.values()
                for p in route_
            ):
                continue
            if round_index == 8 and any(
                distance_to_leg(x, y, a, b) < 5
                for path in trips.values()
                for a, b in zip(path, path[1:])
            ):
                continue
            if any(math.dist(h[:2], o[:2]) < 5 for o in houses):
                continue
            if C.house_problems(houses + [h], world, keep):
                continue
            houses.append(h)
            break
assert len(houses) == 100 and not C.sight_problems(houses, 11, -14, 1)
for path in trips.values():
    assert path[0][1:] == path[-1][1:] == list(eye)
    for t, x, y, z in path:
        assert abs(x) < 300 and abs(y) < 200
    for a, b in zip(path, path[1:]):
        assert 0 < math.dist(a[1:], b[1:]) < 4 * (b[0] - a[0])
print("outer legs checked", len(houses), "homes")
# District review cameras relative to the landmark, 16 units south of each hub.
# Keep the same sightlines in the engine and the browser.
closeups = [
    ((1.6, -7.2, 2.45), (0, 0, 2.87)),
    ((6, -10, 6), (-6, 17, 3)),
    ((1, -13, 4), (-4, 0, 5)),
    ((6.3, -5.6, 2.2), (0, 0, 2.25)),
]
cameras = [
    [[round(x + u, 2), round(y - 16 + v, 2), z] for u, v, z in pair]
    for (x, y), pair in zip(districts[1::2], closeups, strict=True)
]
# The south edge of the original neighbourhood has space for a working section.
# Keep the other homes as entrance markers until their districts are designed.
# Keep the cutaway first without changing the seeded layout.
houses.insert(0, houses.pop(27))
site = 1
sx, sy = houses[site - 1][:2]
assert all(
    not (sx - 3 < x < sx + 14 and sy - 14 < y < sy + 5)
    for i, (x, y, *_) in enumerate(houses, 1)
    if i != site
)


def local(x, y, z):
    return [round(sx + x, 2), round(sy + y, 2), z]


burrow = dict(
    site=site,
    front=round(sy - 1.85, 2),
    door=[local(0.7, -6.0, 1.6), local(0, -1.1, 1.02)],
    section=[local(5.35, -10.8, -0.84), local(5.35, -0.7, -1.94)],
)
Path("layout.json").write_text(
    json.dumps(
        dict(
            footprint=world,
            core=foot,
            keep=keep,
            metres_per_unit=0.1,
            houses=houses,
            marks=marks,
            eye=eye,
            dial=dial,
            radius=radius,
            fraction=fraction,
            route=route,
            trips=trips,
            districts=districts,
            cameras=cameras,
            burrow=burrow,
        ),
        indent=1,
    )
    + "\n"
)
print("layout holds together", fraction)
# file:// browsers cannot fetch a sibling JSON file directly.
Path("layout-data.js").write_text(
    "const layout=" + json.dumps(json.loads(Path("layout.json").read_text())) + ";\n"
)
