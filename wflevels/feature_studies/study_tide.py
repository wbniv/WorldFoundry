"""Long curving strokes of paint break into foam at the crest of a wave."""

import numpy as np
from scene import start, actor, setting, pi
from fabric import panel
from surface import switch


def build():
    start(
        eye=(0, -4.05, 0),
        settings="midnightpainterssettings",
        **{"Surface relief": 100},
    )
    y, x = np.mgrid[0:512, 0:1024]
    cx = x - 604
    cy = y - 261
    radius = np.hypot(cx, cy)
    a = np.arctan2(cy, cx)
    bend = y + 48 * np.sin(x / 154) + 130 * np.exp(-(((x - 407) / 205) ** 2))
    spiral = radius + 19 * a
    curl = (radius < 195) & (a > -0.86)
    line = np.where(curl, spiral, bend)
    strokes = np.sin(line * 0.36 + 0.69 * np.sin(x * 0.035))
    ridge = (0.56 + 0.44 * strokes) ** 1.9 * (
        0.82 + 0.18 * np.sin(0.045 * x + 0.28 * line)
    )
    foam = (abs(bend - 365) < 14) | (curl & (abs(spiral - 183) < 16))
    tint = np.where(curl | (bend < 365), 0.5 + 0.45 * np.sin(line * 0.084), -1)
    paint = np.stack(
        (0.048 + 0.07 * tint, 0.51 + 0.3 * tint, 0.65 + 0.21 * tint), axis=-1
    )
    paint[foam] = (0.97, 0.91, 0.7)
    paint[(x - 847) ** 2 + (y - 388) ** 2 < 67**2] = (1, 0.44, 0.105)
    dy, dx = np.gradient(ridge)
    slope = np.stack((0.51 - 1.82 * dx, 0.51 + 1.82 * dy, 0.54 + 0.42 * ridge), axis=-1)
    actor(
        "Breaker",
        "platform",
        mesh=panel(
            "Wave", paint * (0.73 + 0.27 * ridge[:, :, None]), 4.1, 2.306, slope
        ),
    ).rotation_euler.x = pi / 2
    read, _ = setting("Surface relief", 100)
    return (
        switch("Surface relief", 100, 0)
        + f"{read} 100 / 578 write-mailbox wave .17 * .25 + INDEXOF_ROTATION_C {{Key}} write-actor-mailbox"
    )
