"""Fit an offline harmonic ephemeris for the level. Run in the reference kernel directory."""

from datetime import datetime, timedelta
import json
import numpy as np
import spiceypy as spice
from reference import FRAME, station

# t = days since 2030-01-01. Remove full spins before fitting daily samples.
EPOCH = datetime(2030, 1, 1)


def sample():
    for name in (
        "naif0012.tls",
        "de421.bsp",
        "moon_pa_de421_1900-2050.bpc",
        "moon_080317.tf",
        "pck00011.tpc",
    ):
        spice.furnsh(name)
    obs, enu, bearing = station()
    b = np.radians(bearing)
    c, s = np.cos(b), np.sin(b)
    axes = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ enu

    def at(t):
        et = spice.str2et((EPOCH + timedelta(days=t)).isoformat() + "Z")
        result = []
        for body, r in [("EARTH", 6371), ("SUN", 695700)]:
            state, lt = spice.spkcpo(
                body, et, FRAME, "OBSERVER", "CN+S", obs, "MOON", FRAME
            )
            x, y, z = axes @ state[:3]
            result += [
                np.arctan2(x, y),
                np.arctan2(z, np.hypot(x, y)),
                2 * np.arcsin(r / np.linalg.norm(state[:3])),
            ]
            if body == "EARTH":
                emission = et - lt
        # Model coordinates are (pole, prime meridian, 90 E), so the spin
        # is the first Euler rotation. Yaw and pitch only follow the pole.
        for src in ("IAU_EARTH", "J2000"):
            m = axes @ spice.pxfrm2(
                src, FRAME, emission if src == "IAU_EARTH" else et, et
            )
            a, b, c = spice.m2eul(m[:, [2, 0, 1]].copy(), 3, 2, 1)
            # NAIF angles rotate the coordinate basis. WF rotates vectors.
            result += [-c, -b, -a]
            # Check against transformed north and prime meridian, independent
            # of the convention used by m2eul.
            x, y, z = -c, -b, -a
            ca, cb, cc = np.cos([x, y, z])
            sa, sb, sc = np.sin([x, y, z])
            assert np.allclose([cb * cc, cb * sc, -sb], m[:, 2])
            assert np.allclose(
                [sb * sa * cc - ca * sc, sb * sa * sc + ca * cc, cb * sa], m[:, 0]
            )
        return np.array(result) / np.pi / 2

    t = np.arange(-1850, 2220, 0.25)
    data = np.array([at(v) for v in t])
    data[:, 6] -= t
    data = np.unwrap(data, period=1, axis=0)
    np.savez("samples.npz", t=t, y=data)


def fit(t, y, limit):
    # Matching pursuit on a zero-padded spectrum. Refit amplitude and phase
    # together after adding each pair. Validate on the other three quarters.
    train = t % 1 == 0
    x = t[train]
    matrix = np.array([np.ones_like(x), x]).T
    frequencies = []
    for _ in range(140):
        weights = np.linalg.lstsq(matrix, y[train], rcond=1e-10)[0]
        diff = y[train] - matrix @ weights
        if max(abs(diff)) < limit / 360:
            break
        power = abs(np.fft.rfft(diff, 65536))
        j = np.argmax(power)
        freq = j / 65536
        if freq in frequencies:
            raise RuntimeError("duplicate frequency")
        frequencies.append(freq)
        angle = 2 * np.pi * freq * x
        matrix = np.column_stack([matrix, np.sin(angle), np.cos(angle)])
    pred = weights[0] + weights[1] * t
    terms = []
    for f, a, b in zip(frequencies, weights[2::2], weights[3::2], strict=True):
        amp = np.hypot(a, b)
        phase = np.arctan2(b, a) / np.pi / 2
        terms.append([f, phase, amp])
        pred += amp * np.sin(2 * np.pi * (t * f + phase))
    err = np.max(abs(y - pred)) * 360
    print(len(terms), weights[:2], err, flush=True)
    assert err < limit * 1.2
    return [weights[0], weights[1], terms]


if __name__ == "__main__":
    import sys

    if "--reuse" not in sys.argv:
        sample()
    data = np.load("samples.npz")
    limits = [
        0.009,
        0.009,
        0.005,
        0.009,
        0.009,
        0.002,
        0.04,
        0.04,
        0.04,
        0.02,
        0.02,
        0.02,
    ]
    params = [
        fit(data["t"], y, lim) for y, lim in zip(data["y"].T, limits, strict=True)
    ]
    with open("harmonics.json", "w") as f:
        json.dump(params, f, indent=1)
