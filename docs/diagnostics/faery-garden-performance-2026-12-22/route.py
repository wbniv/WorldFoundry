"""Estimate conservative offscreen work over one Cottage Walk, with the bench cutaway inactive."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from batch import layout, plants, src, level_modules

timeline = level_modules.load("faery_garden", "timeline")
with TemporaryDirectory() as tmp:
    items = list(plants(Path(tmp), (src / "faery_garden.lev").read_text()))
low = np.array([v[:, 3:].min(axis=0) for _, _, _, v, _, _ in items]) / 65536
high = np.array([v[:, 3:].max(axis=0) for _, _, _, v, _, _ in items]) / 65536
center = (low + high) / 2
radius = (high - low) / 2
faces = np.array([len(f) for _, _, _, _, f, _ in items])


def outside(camera):
    eye = np.array(camera[:3])
    forward = np.array(camera[3:]) - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    y = np.tan(np.radians(layout.FOV_V / 2))
    x = y * 16 / 9
    planes = np.array(
        [x * forward + right, x * forward - right, y * forward + up, y * forward - up]
    ).T
    return (((center - eye) @ planes + radius @ np.abs(planes)) < -0.5).any(axis=1)


def estimate(camera):
    excluded = outside(camera)
    return [int(excluded.sum()), int(faces[excluded].sum())]


if __name__ == "__main__":
    # One of the three laps after the eight-second hold in a non-hour quarter.
    samples = [
        estimate(timeline.camera(15, 8 + t, False, layout.WALK)) for t in range(298)
    ]
    print("Still bounds", estimate(layout.FRONT))
    print("Walk min/median/max", np.percentile(samples, [0, 50, 100], axis=0))
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(
            dict(labels=["plants", "faces"], front=estimate(layout.FRONT), walk=samples)
        )
        + "\n"
    )
