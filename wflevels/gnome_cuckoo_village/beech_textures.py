"""Deterministic opaque colour maps for the Beech filtering experiment."""

import math
import struct

import numpy as np

SIZE = 256


def surface(layer, color):
    if layer == "woods":
        return "bark" if color == 0x704832 else "farbark"
    if layer.startswith("home"):
        return {0x704832: "timber", 0x365542: "door"}.get(color)
    if layer in ("winter", "snowFront") and color == 0xD5DCE1:
        return "snow"
    if layer.startswith("cap") and color == 0xF1EDE4:
        return "frost"
    return None


def write_maps(directory):
    rng = np.random.default_rng(2212)
    y, x = (np.indices((SIZE, SIZE)) + 0.5) / SIZE

    def noise(cols, rows):
        # Periodic, smoothly interpolated value noise.
        grid = rng.normal(size=(rows, cols))
        u, v = x * cols, y * rows
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

        def row(q):
            return (1 - a) * grid[q % rows, i] + a * grid[q % rows, (i + 1) % cols]

        return (1 - b) * row(j) + b * row(j + 1)

    paths = {}

    def save(name, rgb, shade):
        pixels = np.clip(np.array(rgb) + (shade - shade.mean())[:, :, None], 12, 255)
        path = directory / f"beech-{name}.tga"
        header = struct.pack("<BBB9xHHBB", 0, 0, 2, SIZE, SIZE, 24, 0)
        path.write_bytes(header + pixels.astype("uint8")[:, :, ::-1].tobytes())
        paths[name] = path

    grain = noise(128, 45)
    tau = 2 * math.pi
    warp = x + 0.011 * noise(5, 5) + 0.004 * noise(11, 19)
    grooves = np.cos(tau * 18 * warp)
    bark = 8 * noise(26, 7) + 5 * grain - 22 * np.maximum(0, grooves) ** 6
    # Short horizontal lenticels across warmer vertical grain.
    marks = np.maximum(0, noise(12, 94) - 1.15)
    bark += 19 * marks - 14 * np.roll(marks, 1, axis=0)
    save("bark", (112, 72, 50), bark)
    save("farbark", (99, 83, 70), 0.8 * bark)
    knots = np.hypot((x - 0.36) * 1.9, y - 0.68)
    rings = np.sin(tau * (47 * x + noise(6, 2) + 3 * np.exp(-knots * 12)))
    boards = 5 * grain + 4 * rings + 7 * noise(13, 3)
    seams = (x * 6) % 1
    boards += np.where(seams < 0.04, -31, np.where(seams < 0.075, 14, 0))
    save("timber", (112, 72, 50), boards)
    save("door", (54, 85, 66), boards * 0.85)
    crust = 3 * noise(10, 12) + 2 * noise(48, 45) + 4 * noise(128, 128)
    save("snow", (213, 220, 225), crust + 2 * noise(5, 25))
    save("frost", (241, 237, 228), crust)
    return paths


def texcoords(name, points):
    """Use the primitive's local axes before its placement and rotation."""
    a, b, c = points
    normal = (b - a).cross(c - a)
    if name in ("bark", "farbark") and abs(normal.y) < 0.9 * normal.length:
        u = [math.atan2(p.z, p.x) / (2 * math.pi) + 0.5 for p in points]
        if max(u) - min(u) > 0.5:
            u = [v + 1 if v < 0.5 else v for v in u]
        # Cylinders can meet the seam at either signed zero.
        return [(min(1, max(0, v)), p.y + 0.5) for v, p in zip(u, points)]
    axis = max(range(3), key=lambda i: abs(normal[i]))
    i, j = [(2, 1), (0, 2), (0, 1)][axis]
    scale = (
        0.5
        if name == "frost"
        or name.endswith("bark")
        or max(abs(v) for p in points for v in p) > 0.51
        else 1
    )
    return [(p[i] * scale + 0.5, p[j] * scale + 0.5) for p in points]
