"""Periodic oil currents and separate celestial paint. Rows run from zenith down."""

import numpy as np

# Dome UVs. The held camera looks at u=.75. Leave room around the tip at .787.
CURLS = (
    (0.708, 0.523, 0.080, 1),
    (0.827, 0.57, 0.043, -1),
    (0.945, 0.48, 0.061, 1),
    (0.113, 0.58, 0.075, -1),
    (0.315, 0.515, 0.082, 1),
    (0.46, 0.57, 0.055, -1),
    (0.57, 0.44, 0.06, 1),
)
STARS = (
    (0.619, 0.51, 13),
    (0.647, 0.678, 20),
    (0.676, 0.36, 17),
    (0.731, 0.285, 12),
    (0.756, 0.575, 18),
    (0.765, 0.716, 9),
    (0.813, 0.398, 15),
    (0.856, 0.63, 23),
    (0.885, 0.305, 17),
    (0.924, 0.733, 12),
    (0.981, 0.56, 18),
    (0.045, 0.368, 21),
    (0.066, 0.653, 12),
    (0.149, 0.415, 16),
    (0.211, 0.611, 22),
    (0.26, 0.315, 12),
    (0.363, 0.674, 18),
    (0.391, 0.376, 21),
    (0.449, 0.244, 16),
    (0.497, 0.5, 19),
    (0.55, 0.697, 15),
    (0.587, 0.302, 22),
)


def noise(rng, x, y, columns, rows):
    """Periodic value noise. Stretch the lattice along the direction of paint."""
    grid = rng.uniform(-1, 1, (rows, columns)).astype("f")
    u, v = x * columns, y * rows
    a, b = np.floor(u).astype("i"), np.floor(v).astype("i")
    u, v = u - a, v - b

    def row(i):
        return (
            grid[i % rows, a % columns] * (1 - u)
            + grid[i % rows, (a + 1) % columns] * u
        )

    return (row(b) * (1 - v) + row(b + 1) * v).astype("f")


def bristles(rng, paint):
    """Follow local contours with short, overlapping, split-ended strokes."""
    from relief import smooth

    dy, dx = np.gradient(smooth(paint, 2))
    angle = 0.5 * np.arctan2(smooth(2 * dx * dy, 12), smooth(dx * dx - dy * dy, 12))
    h, w = paint.shape
    result = paint.copy()
    # Deposit random dashes in batches. Wrap horizontally across the seam.
    for _ in range(24):
        n = w * h // 320
        x = rng.integers(0, w, n)
        y = rng.integers(0, h, n)
        a = angle[y, x] + rng.normal(0, 0.105, n)
        sn, cs = np.sin(a), np.cos(a)
        length = rng.uniform(3, 11, n)
        thick = rng.uniform(0.75, 2.5, n)
        curve = rng.uniform(-1.6, 1.6, n)
        value = paint[y, x] + rng.normal(0, 0.117, n)
        for i in range(-10, 11):
            along = i / length
            for j in (-1, 0, 1):
                offset = j * thick * 0.58 + curve * along**2
                u = (x + np.rint(cs * offset - sn * i).astype(int)) % w
                v = np.clip(y + np.rint(sn * offset + cs * i).astype(int), 0, h - 1)
                alpha = 0.78 * np.clip(3 * (1 - along**2) - abs(j) * 0.4, 0, 1)
                result[v, u] += alpha * (value + j * 0.048 - result[v, u])
    return result


def currents(width=2048):
    rng = np.random.default_rng(612)
    v, u = np.mgrid[: width // 4, :width].astype("f")
    u /= width
    v /= width // 4
    tau = 2 * np.pi
    # Inverse mapping of a ribbon of broken strokes. Each eddy has compact
    # support, so strokes and their tangents join the wider current smoothly.
    x, y = u.copy(), v.copy()
    for cx, cy, r, turn in CURLS:
        dx, dy = (x - cx + 0.5) % 1 - 0.5, (y - cy) * 0.212
        t = np.maximum(0, 1 - np.hypot(dx, dy) / r)
        angle = turn * 8.8 * t * t * (3 - 2 * t)
        sn, cs = np.sin(angle), np.cos(angle)
        x, y = x + (cs - 1) * dx - sn * dy, y + ((cs - 1) * dy + sn * dx) / 0.212
    y += 0.079 * np.sin(tau * (5 * x + 0.15)) + 0.034 * np.sin(tau * (11 * x - 0.1))
    y += 0.021 * noise(rng, x, y, 36, 11) + 0.005 * noise(rng, x, y, 135, 45)
    band = np.exp(-(((y - 0.547) / 0.056) ** 2)) + 0.63 * np.exp(
        -(((y - 0.706) / 0.038) ** 2)
    )
    paint = 0.31 + 0.36 * band + 0.075 * np.cos(tau * (y * 9 + x * 2))
    for cols, rows, amount in [
        (42, 32, 0.19),
        (92, 86, 0.31),
        (145, 152, 0.20),
        (240, 310, 0.14),
    ]:
        paint += amount * noise(rng, x, y, cols, rows)
    paint = np.clip(paint, 0, 1)
    # Pin both poles and keep a low pale band above the horizon.
    weight = np.clip(np.minimum((v - 0.04) * 7, (0.945 - v) * 9), 0, 1)
    paint = (
        0.31
        + (bristles(rng, paint) - 0.31) * weight
        + 0.16 * np.exp(-(((v - 0.785) / 0.046) ** 2))
    )
    pigment = np.stack((paint, paint, paint + 0.22 * weight), axis=-1)
    return np.clip(pigment, 0, 1)


def companion(pigment):
    size = pigment.shape[0] // 2
    height = pigment[:, :, 0].reshape(size, 2, 4 * size, 2).mean(axis=(1, 3))
    dy = np.gradient(height, axis=0)
    dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5
    # Packed linear RGB555. Only blue contains stars and their brush rings.
    mask = np.zeros_like(height)
    for i, (u, v, r) in enumerate(STARS):
        cx, cy = round(u * 4 * size), round(v * size)
        radius = round(r * size / 256)
        y, x = np.mgrid[-radius : radius + 1, -radius : radius + 1]
        a = np.arctan2(y, x)
        d = np.hypot(x, y * (1.06 - 0.17 * np.sin(i))) / radius
        d *= 1 + 0.052 * np.sin(3 * a + i) + 0.027 * np.sin(7 * a - i)
        ring = 0.5 + 0.5 * np.cos(
            (28 + 6 * np.cos(i)) * d + 1.4 * np.sin(a * 4 + i) + a
        )
        brush = 0.74 + 0.26 * np.sin(15 * a + 7 * d + i)
        glow = np.clip(1 - d, 0, 1) ** 0.67 * (0.38 + 0.85 * ring * brush)
        intensity = np.maximum(glow, np.clip(1.65 - 5 * d, 0, 1))
        region = np.ix_((cy + y[:, 0]) % size, (cx + x[0]) % (size * 4))
        mask[region] = np.maximum(mask[region], intensity)
    return (
        np.clip(np.stack((132 - 540 * dx, 132 - 540 * dy, 255 * mask), axis=-1), 0, 255)
        / 255
    )


def build(root, here, cells):
    import bpy
    import sky_dome

    def texture(name, rgb):
        h, w = rgb.shape[:2]
        image = bpy.data.images.new(name, width=w, height=h, alpha=False)
        image.colorspace_settings.name = "Non-Color"
        rgba = np.ones((h, w, 4), dtype="f")
        rgba[:, :, :3] = rgb[::-1]
        image.pixels.foreach_set(rgba.ravel())
        image.filepath_raw = str(here / (name.lower() + ".tga"))
        image.file_format = "TARGA_RAW"
        image.save()
        return image

    pigment = currents()
    maps = companion(pigment)
    texture("SkyMarks", maps)
    # Registered prelit fallback. The star matte is visible only over full night.
    h, w = maps.shape[:2]
    v = pigment[:, :, 0].reshape(h, 2, w, 2).mean(axis=(1, 3))[:, :, None]

    def shade(rgb):
        t = np.clip((v - 0.46) / 0.54, 0, 1)
        return np.clip(
            np.array(rgb) / 255 * (0.42 + 1.25 * v)
            + t * t * (3 - 2 * t) * [0.63, 0.65, 0.56],
            0,
            1,
        )

    night = shade([20, 38, 91])
    day = shade([67, 143, 202])
    star = maps[:, :, 2:3]
    stars = night * (1 - star) + np.array([1, 0.88, 0.47]) * star
    mesh = sky_dome._dome("paintsky", 80, 0, 42, 0.80)
    for name, data, distance, cell in (
        ("PaintSkyNight", night, 80, cells[0]),
        ("PaintSkyDay", day, 79.76, cells[1]),
        ("PaintSkyStars", stars, 79.52, cells[2]),
        ("PaintSkyOil", pigment, 80, cells[3]),
    ):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat["wf_prelit"] = True
        if distance < 80:
            mat["wf_opacity"] = 0.999
        if name == "PaintSkyOil":
            mat.wf_shader_picker = "SKYI"
            mat.wf_relief = "skymarks.tga"
            mat.wf_STRN = 1.0
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = texture(name, data)
        mat.node_tree.links.new(
            tex.outputs["Color"],
            mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"],
        )
        part = mesh.copy()
        part.materials.append(mat)
        obj = bpy.data.objects.new(name, part)
        bpy.context.scene.collection.objects.link(obj)
        obj.scale = (distance / 80,) * 3
        obj["wf_schema_path"] = str(root / "wfsource/source/oas/matte.oad")
        obj["wf_Mobility"] = "Anchored"
        obj["wf_Model Type"] = "Matte"
        obj["wf_Matte Type"] = "Mesh"
        obj["wf_Distance"] = distance
        obj["wf_Mass"] = 0.0
        obj["wf_Moves Between Rooms"] = "True"
        obj["wf_Visibility Mailbox"] = cell
        obj["wf_Mesh Name"] = obj["wf_original_mesh_name"] = name + ".iff"
