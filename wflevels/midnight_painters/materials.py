"""Broken strokes in the wheat, plaster and indigo palette of the Auvers study."""

import math
import numpy as np

SIZE = 512
PAINT = dict(
    ink="151e39",
    blue="32509a",
    lake="407acf",
    sky="87bfd8",
    slate="314576",
    cream="f7dea2",
    ivory="fff3c4",
    lime="bac258",
    olive="889445",
    green="526c46",
    cypress="183939",
    teal="235857",
    straw="ebca4b",
    sun="ffe571",
    amber="e99829",
    ochre="be792a",
    earth="9d5133",
    red="cc4936",
    road="dec486",
    wood="663931",
    violet="484376",
    shadow="6b7061",
    tile="ba5d37",
    white="fff1d5",
)


def material_for(name):
    return (
        "glow"
        if name.startswith(("Dial", "Hand", "Lamp", "Owl", "Panel", "Stars"))
        else "plain"
    )


def uv_material(key, x, y, z):
    i = list(PAINT).index(key)
    if key in ("sun", "ink"):
        return ((i % 8 + 0.5) / 8, (i // 8 + 0.5) / 8)
    return (
        (i % 8 + 0.5 + 0.44 * math.sin(0.8 * x + 0.4 * y)) / 8,
        (i // 8 + 0.5 + 0.44 * math.sin(0.7 * z - 0.45 * y)) / 8,
    )


def pixels():
    rng = np.random.default_rng(789)
    image = np.ones((SIZE, SIZE, 4), np.float32)
    y, x = np.mgrid[:64, :64]
    for i, color in enumerate(PAINT.values()):
        u, v = i % 8 * 64, i // 8 * 64
        rgb = np.array(list(bytes.fromhex(color))) / 255
        t = y + 4 * np.sin(x * 0.09 + y * 0.07)
        strokes = rng.uniform(0.91, 1.09, (32, 8))[(t // 3).astype(int), x // 8]
        image[v : v + 64, u : u + 64, :3] = rgb * strokes[..., None]
    return image.clip(0, 1).ravel()


def panorama():
    """Bend short bands of pigment round offset eddies on a periodic sky."""
    y, x = np.mgrid[:256, :1024]
    u, v = x.astype(float), y.astype(float)
    for cx, cy, r in [
        (99, 109, 50),
        (294, 90, 33),
        (522, 131, 46),
        (769, 102, 41),
        (922, 137, 34),
    ]:
        dx, dy = x - cx, y - cy
        a = 5 * np.exp(-(dx * dx + dy * dy) / (r * r))
        u += dx * (np.cos(a) - 1) - dy * np.sin(a)
        v += dy * (np.cos(a) - 1) + dx * np.sin(a)
    t = v + 7 * np.sin(u * math.tau / 128) + 4 * np.cos(u * math.tau / 64 + v * 0.08)
    band = 0.5 + 0.5 * np.sin(t * 0.21)
    brush = np.random.default_rng(467).uniform(-0.08, 0.08, (128, 128))[
        (t // 2).astype(int) % 128, (u // 8).astype(int) % 128
    ]
    light = (
        0.16
        + 0.26 * band
        + 0.19 * np.sin(1.5 * t) * band
        + brush
        + 0.45 * np.exp(-(((t - 84) / 28) ** 2))
    ).clip(0, 1)
    sky = np.ones((256, 1024, 4), np.float32)
    sky[:, :, :3] = [0.05, 0.21, 0.57] + light[..., None] * [0.94, 0.84, 0.49]
    for k in range(3):
        ridge = (
            78
            - 7 * k
            + 3 * np.sin(x * math.tau / 128 + k)
            + 4 * np.sin(x * math.tau / 256 + 2 * k)
        )
        sky[y < ridge, :3] = (
            np.array([[0.31, 0.48, 0.57], [0.35, 0.53, 0.38], [0.43, 0.53, 0.28]])[k]
            + brush[y < ridge, None]
        )
    return sky.clip(0, 1).ravel()


def starlight(image):
    """Paint rings of ochre and pale sulphur into the night layer only."""
    data = np.empty(256 * 1024 * 4, np.float32)
    image.pixels.foreach_get(data)
    rgb = data.reshape(256, 1024, 4)[:, :, :3]
    rng = np.random.default_rng(1889)
    y, x = np.mgrid[:256, :1024]
    for cx in range(12, 1024, 22):
        cy = rng.uniform(86, 147)
        size = rng.uniform(1.3, 5.2)
        d = np.hypot(x - cx, 1.22 * (y - cy)) / size
        alpha = np.exp(-d * d * 0.6) * (0.69 + 0.3 * np.cos(d * 10))
        alpha[d < 0.46] = 1
        rgb += alpha[..., None] * [1, 0.84, 0.36]
    image.pixels.foreach_set(data.clip(0, 1))
    image.save()
