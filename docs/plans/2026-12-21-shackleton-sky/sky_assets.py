"""Prepare the terrain horizon and catalogue subset alongside the reference inputs."""

import json
from pathlib import Path
import numpy as np
import tifffile
from reference import DEM, R, EYE, station


def assets():
    station()
    z = tifffile.imread(DEM)
    # Distant ridge beyond the authored terrain. Map orientation matches world XY.
    distances = np.arange(210.0, 7980.0, 5.0)
    theta = np.arange(720) * np.pi / 360
    x = np.rint(1600 + np.outer(np.sin(theta), distances) / 5).astype(int)
    y = np.rint(1600 - np.outer(np.cos(theta), distances) / 5).astype(int)
    slope = (z[y, x] - z[1600, 1600] - EYE) / distances - distances / (2 * R)
    skyline = np.max(slope, axis=1)
    stars = []
    for feature in json.loads(Path("stars.6.json").read_text())["features"]:
        mag = feature["properties"]["mag"]
        if mag <= 3.5:
            stars.append([*feature["geometry"]["coordinates"], mag])
    Path("sky_assets.json").write_text(
        json.dumps(dict(stars=stars, slopes=skyline.round(7).tolist())) + "\n"
    )
    print(
        len(stars),
        np.degrees(np.arctan(skyline)).min(),
        np.degrees(np.arctan(skyline)).max(),
    )


if __name__ == "__main__":
    assets()
