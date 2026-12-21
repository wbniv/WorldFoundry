"""Generate Connecting Ridge sky acceptance data from the NASA files in cwd."""

import csv
from datetime import datetime, timedelta, timezone
import hashlib
from math import asin, atan, atan2, cos, degrees, hypot, sin
from pathlib import Path
import sys

import numpy as np
import spiceypy as spice
import tifffile

FRAME = "MOON_ME_DE421"
DEM = Path("Site01_final_adj_5mpp_surf.tif")
R = 1737400.0  # metres
EYE = 3.4  # metres above the reference sample


def station():
    digest = hashlib.sha256(DEM.read_bytes()).hexdigest()
    if digest != "3ba7b97cb00a2bcf21189c3aeb535f65afc21207154ab9f0d43c5bdc1f7e747e":
        raise ValueError("Unexpected terrain revision or incomplete download")
    with tifffile.TiffFile(DEM) as t:
        meta = t.geotiff_metadata
        assert meta["GTRasterTypeGeoKey"] == 1  # area pixels
        assert meta["GeogSemiMajorAxisGeoKey"] == R
        x0, y0 = meta["ModelTiepoint"][3:5]
        dx, dy = meta["ModelPixelScale"][:2]
        height = float(t.asarray()[1600, 1600])
    x, y = x0 + 1600.5 * dx, y0 - 1600.5 * dy
    lon = atan2(x, y)
    lat = 2 * atan(hypot(x, y) / (2 * R)) - np.pi / 2
    up = np.array([cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)])
    east = np.array([-sin(lon), cos(lon), 0.0])
    axes = np.array([east, np.cross(up, east), up])
    assert np.allclose(axes @ axes.T, np.eye(3)) and np.linalg.det(axes) > 0
    print(x, y, degrees(lat), degrees(lon) % 360, height, file=sys.stderr)
    print(axes, file=sys.stderr)
    return up * ((R + height + EYE) / 1000), axes, (-degrees(lon)) % 360


def generate():
    for kernel in (
        "naif0012.tls",
        "de421.bsp",
        "moon_pa_de421_1900-2050.bpc",
        "moon_080317.tf",
    ):
        spice.furnsh(kernel)
    observer, axes, grid_bearing = station()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        "utc body az_deg el_deg range_km diameter_deg east north up grid_bearing_deg".split()
    )
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    for hour in range(31 * 24):
        stamp = (start + timedelta(hours=hour)).strftime("%Y-%m-%dT%H:%M:%SZ")
        et = spice.str2et(stamp)
        for body, radius in (("EARTH", 6371.0), ("SUN", 695700.0)):
            state, _ = spice.spkcpo(
                body, et, FRAME, "OBSERVER", "CN+S", observer, "MOON", FRAME
            )
            distance = np.linalg.norm(state[:3])
            e, n, u = axes @ state[:3] / distance
            az = degrees(atan2(e, n)) % 360
            el = degrees(atan2(u, hypot(e, n)))
            diameter = 2 * degrees(asin(radius / distance))
            writer.writerow(
                [
                    stamp,
                    body,
                    f"{az:.6f}",
                    f"{el:.6f}",
                    f"{distance:.3f}",
                    f"{diameter:.6f}",
                    *(f"{v:.9f}" for v in (e, n, u)),
                    f"{(az - grid_bearing + 180) % 360 - 180:.6f}",
                ]
            )


if __name__ == "__main__":
    generate()
