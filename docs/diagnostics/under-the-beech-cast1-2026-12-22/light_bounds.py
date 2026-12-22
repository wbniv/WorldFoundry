"""Count cottage boxes inside authored Beech light ranges, before animation."""

from pathlib import Path
import re
from math import dist

level = Path("wflevels/gnome_cuckoo_village/gnome_cuckoo_village.lev")
sites = {}
lights = {}


def values(obj, name):
    line = next(s for s in obj.splitlines() if f'"{name}"' in s)
    return [float(x) for x in re.findall(r"(-?[\d.]+)\(1\.15\.16\)", line)]


for obj in level.read_text().split("{ 'OBJ'")[1:]:
    if '"Point range"' in obj:
        name = re.search(r"""'NAME' "([^"]+)" """, obj)[1]
        if name in (
            "WickLight",
            "TrailLight",
            "FireLight",
            "RoomLight",
            "PorchLight",
            "PerchLight",
        ):
            lights[name] = values(obj, "Position"), values(obj, "Point range")[0]
    gate = re.search(r""""Visibility Mailbox" } { 'DATA' (\d+)l""", obj)
    if not gate or not 800 <= int(gate[1]) < 1100:
        continue
    assert not any(values(obj, "Orientation"))
    assert '"Scale"' not in obj
    pos = values(obj, "Position")
    bounds = values(obj, "Global Bounding Box")
    assert len(bounds) == 6
    assert int(gate[1]) not in sites
    sites[int(gate[1])] = [
        tuple(pos[j] + bounds[3 * i + j] for j in range(3)) for i in range(2)
    ]
assert len(sites) == 300 and len(lights) == 6


def intersects(bounds, center, radius):
    low, high = bounds
    nearest = [min(max(v, a), b) for v, a, b in zip(center, low, high, strict=True)]
    return dist(center, nearest) <= radius


for group in (("WickLight", "TrailLight"), tuple(lights)):
    touched = {
        gate
        for gate, box in sites.items()
        if any(intersects(box, *lights[key]) for key in group)
    }
    print(
        group,
        len(touched),
        "of 300 meshes,",
        len({g % 100 for g in touched}),
        "of 100 sites",
        sorted({g % 100 for g in touched}),
    )
