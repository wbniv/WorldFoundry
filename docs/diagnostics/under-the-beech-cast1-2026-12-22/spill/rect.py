"""Project the desktop trace's two active light spheres for a scissor replay."""

import itertools
import re

import numpy as np
from probe import D


def matrix(values):
    return values.reshape((4, 4), order="F")


def project(line):
    row = np.fromstring(line, sep=" ")
    assert len(row) == 65 and row[32] == 1
    view = matrix(row[:16])
    projection = matrix(row[49:]) @ np.linalg.inv(matrix(row[33:49]))
    # Invert the exact shader reconstruction of world-space position.
    to_eye = np.linalg.inv(view[:3, :3].T)
    assert np.allclose(projection[3], [0, 0, -1, 0], atol=0.0001)
    near = projection[2, 3] / (projection[2, 2] - 1)
    for light in (row[16:24], row[24:32]):
        assert light[3] > 0 and light[7] == 9
        centre = to_eye @ light[:3] + view[:3, 3]
        radius = np.linalg.norm(to_eye, axis=1) * np.sqrt(light[7]) + 0.01
        if centre[2] - radius[2] >= 0:
            continue
        # A near-plane crossing needs the full viewport for this simple test.
        assert centre[2] + radius[2] < -near
        for signs in itertools.product([-1, 1], repeat=3):
            p = projection @ np.r_[centre + signs * radius, 1]
            yield (1 + p[:2] / p[3]) * [960, 540]


def box():
    trace = (D / "full.log").read_text()
    rows = re.findall(r"^MARK (\d+) *\nLAMPS (.*)", trace, re.M)
    assert {11, 94} <= {int(i) for i, _ in rows}
    pts = [p for i, row in rows if int(i) <= 94 for p in project(row)]
    assert len(pts) == 8 * sum(int(i) <= 94 for i, _ in rows)
    x, y = np.floor(np.min(pts, axis=0)).astype(int) - 2
    r, t = np.ceil(np.max(pts, axis=0)).astype(int) + 2
    assert 0 < x < r < 1920 and 0 < y < t < 1080
    return list(map(int, [x, y, r - x, t - y]))


if __name__ == "__main__":
    print(*box(), sep=",")
