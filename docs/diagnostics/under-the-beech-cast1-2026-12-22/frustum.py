"""Offline conservative house bounds test. Run at the repository root with numpy."""

from pathlib import Path
import json
import re
import sys
import numpy as np

level = Path("wflevels/gnome_cuckoo_village")
sys.path.insert(0, str(level))
from timeline import shots  # noqa: E402

layout = json.loads(
    Path("docs/plans/2026-12-22-gnome-cuckoo-village/layout.json").read_text()
)
boxes = {}
for obj in (level / "gnome_cuckoo_village.lev").read_text().split("{ 'OBJ'")[1:]:
    match = re.search(r""""Visibility Mailbox" } { 'DATA' (\d+)l""", obj)
    if not match or not 800 <= int(match[1]) < 1100:
        continue

    def field(name):
        return np.array(
            [
                float(v)
                for v in re.findall(
                    r"([-+\d.]+)\(1\.15\.16\)",
                    obj.split('"' + name + '"')[1].splitlines()[0],
                )
            ]
        )

    assert not field("Orientation").any()
    bounds = field("Global Bounding Box").reshape(2, 3) + field("Position")
    assert (bounds[0] <= bounds[1]).all()
    boxes[int(match[1])] = bounds
assert len(boxes) == 300
groups = np.array([boxes[k] for k in sorted(boxes)]).reshape(3, 100, 2, 3)
lo = groups[:, :, 0].min(axis=0)
hi = groups[:, :, 1].max(axis=0)
mid = (hi + lo) / 2
radius = (hi - lo) / 2 + 0.01


def unit(v):
    return v / np.linalg.norm(v)


def outside(camera):
    eye = np.array(camera[:3])
    f = unit(np.array(camera[3:]) - eye)
    r = unit(np.cross(f, [0, 0, 1]))
    u = np.cross(r, f)
    y = np.tan(np.radians(30))
    x = y * 16 / 9
    normals = np.array([x * f + r, x * f - r, y * f + u, y * f - u])
    # Omit near and far to make the prediction conservative.
    return (((mid - eye) @ normals.T + radius @ abs(normals.T)) < 0).any(axis=1)


paths = list(shots(layout))


def sample(path, t):
    for (start, a), (end, b) in zip(path, path[1:]):
        if start <= t < end:
            q = (t - start) / (end - start)
            return np.array(a) + (np.array(b) - a) * (q * q * (3 - 2 * q))
    raise ValueError(t)


# Use the actual director easing.
def row(cam):
    mask = outside(cam)
    return {"outside": int(mask.sum()), "site1_outside": bool(mask[0])}


result = {
    "wide": row([-26, -41, 32, 0, 0, 1]),
    "clock": row(paths[0][0][1]),
    "routes": [],
}
print(result)
for path in paths:
    values = [row(sample(path, t))["outside"] for t in range(path[-1][0])]
    result["routes"].append(values)
    print(len(values), min(values), np.median(values), max(values))
Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=1) + "\n")
