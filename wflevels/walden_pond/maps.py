"""Deterministic colour textures for Mirror Cove. Rows run bottom to top."""

import struct
import numpy as np
import shore_ice


def noise(rng, u, v, nx, ny):
    field = rng.normal(size=(ny, nx))
    x, y = u * nx, v * ny
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a, b = x - i, y - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

    def row(k):
        return (1 - a) * field[k % ny, i % nx] + a * field[k % ny, (i + 1) % nx]

    return row(j) * (1 - b) + row(j + 1) * b


def grid(width, height):
    v, u = np.indices((height, width))
    return (u + 0.5) / width, (v + 0.5) / height


def mix(a, b, factor):
    f = np.clip(factor, 0, 1)[..., None]
    return (1 - f) * np.asarray(a) + f * np.asarray(b)


def grain(rng):
    # X follows the arch. The hidden UV seam is on the rear of the sapling.
    x, y = grid(1024, 256)
    warp = y + 0.038 * noise(rng, x, y, 6, 5) + 0.009 * noise(rng, x, y, 23, 14)
    for u, v in ((0.14, 0.53), (0.54, 0.42), (0.85, 0.6)):
        r = np.hypot((x - u) * 5, y - v)
        warp += (y - v) * np.exp(-r * r * 67) * 2.3
    furrow = np.maximum(
        0, np.cos(2 * np.pi * (warp * 17 + 0.18 * noise(rng, x, y, 16, 13)))
    )
    value = (
        15 * noise(rng, x, warp, 22, 37)
        + 10 * noise(rng, x, warp, 70, 105)
        + 8 * noise(rng, x, y, 340, 160)
        - 47 * furrow**5
        + 23 * np.roll(furrow**6, 3, axis=0)
    )
    bark = mix((45, 28, 26), (213, 152, 93), 0.49 + value / 155)
    # Pale lenticels and flecks of lichen interrupt long continuous grooves.
    lichen = noise(rng, x, y, 40, 12) + 0.55 * noise(rng, x, y, 180, 95)
    return mix(bark, (172, 173, 120), (lichen - 1.5) * 0.85)


def sky(rng):
    x, y = grid(1024, 512)
    cloud = sum(noise(rng, x, y, 5 * n, 8 * n) / n**0.68 for n in (1, 2, 4, 8, 16, 32))
    mist = np.exp(-(((x - 0.70) / 0.25) ** 2))
    light = np.exp(-np.hypot((x - 0.70) * 2, y - 0.14) * 10)
    rgb = mix((248, 178, 127), (63, 91, 123), y**0.76)
    rgb = mix(rgb, (104, 91, 109), (cloud - 0.08) * 0.52 * np.minimum(y * 6, 1))
    rgb += (12 * mist + 97 * light + 16 * np.exp(-abs(cloud - 0.12) * 6))[..., None] * [
        1,
        0.92,
        0.67,
    ]
    return cloud, mix(
        rgb, (255, 246, 189), (0.045 - np.hypot((x - 0.70) * 4, y - 0.14)) * 700
    )


def pond(rng):
    x, y = grid(1024, 512)
    # y=1 meets the far bank. Refine the wave spacing toward the horizon.
    v = y * y * 0.55 + y * 0.45
    ripple = sum(noise(rng, x, v, 12 * n, 50 * n) / n**0.55 for n in (1, 2, 4, 8))
    dusk = mix((29, 57, 65), (196, 151, 126), v**1.7)

    dusk += (ripple * (6 + 9 * v))[..., None] * [1, 0.85, 0.74]

    # A faint skylight under the pivot survives the cool night veil.
    open_sky = np.exp(-(((x - 0.393) / 0.15) ** 2) - ((y - 0.79) / 0.075) ** 2)
    dusk = mix(dusk, (169, 193, 211), 0.22 * open_sky)
    # Keep the dusk path separate from the seasonal water. Crop it to
    # the opening beneath the sun, with room for broken edges.
    band = np.exp(-(((x - 0.70 + 0.012 * ripple) / (0.02 + 0.10 * (1 - y))) ** 2))
    reflection = mix(dusk, (255, 204, 138), band * (0.55 + 0.58 * ripple) * (0.3 + v))
    return dusk, reflection[::2, 512:1024:2]


def plumage():
    # Side elevation in the same drawing coordinates as the mesh.
    u, v = grid(128, 64)
    x, y = 192 * u - 102, 26 - 88 * v
    light = np.exp(-(((x + 44) / 33) ** 2) - ((y + 9) / 15) ** 2)
    coat = mix((14, 26, 32), (65, 88, 92), light)
    curve = ((x - 4) / 25) ** 2
    bib = (
        (y > -12 - 0.011 * (x - 6) ** 2)
        & (x > -7 - 0.04 * (y + 12) ** 2)
        & (x < 22 + 0.04 * (y + 12) ** 2)
    )
    breast = mix((241, 235, 208), (94, 126, 134), (y + 6) / 25 + 0.22 * curve)
    coat = mix(coat, breast, bib)
    for dx in range(-17, 10, 6):
        collar = ((x - dx + 0.15 * (y + 20)) / 1.7) ** 2 + (
            (y + 20 + 0.01 * dx**2) / 5
        ) ** 2
        coat = mix(coat, (238, 228, 202), 2 - collar)
    for dx, dy in [(-53, -7), (-42, -10), (-31, -11), (-47, 0), (-36, -2), (-25, -3)]:
        mark = ((x - dx) / 4) ** 2 + ((y - dy + 0.2 * (x - dx)) / 1.8) ** 2
        coat = mix(coat, (209, 209, 190), 1.5 - mark)
    return mix(coat, (158, 185, 180), (-y - 50 + 0.012 * (x - 4) ** 2) / 5 * (y < -40))


def vapour(rng):
    """Four nested coverage masks in a single RGBA tile, finest wisp first."""
    x, y = grid(128, 128)
    r = np.hypot(x - 0.5, y - 0.5)
    eddies = sum(noise(rng, x, y, n, n) / n**0.65 for n in (4, 8, 16, 32, 64))
    density = np.clip(1 - (r / 0.44) ** 1.6 + 0.30 * eddies, 0, 1)
    density *= np.clip((0.49 - r) * 15, 0, 1)
    rgb = mix((227, 214, 201), (255, 253, 245), 0.60 + 0.36 * eddies)

    # The cooker only preserves cutouts. Composite the four contours with
    # the same animated slot opacity to recover a soft edge in the game.
    def contour(level):
        return np.dstack((rgb, 255 * (density > level)))

    return np.vstack(
        (
            np.hstack((contour(0.09), contour(0.33))),
            np.hstack((contour(0.56), contour(0.78))),
        )
    )


def write(folder):
    rng = np.random.default_rng(1845)
    x, y = grid(256, 64)

    def vane(shadow, light):
        # Backlit feathers viewed along the wing plane. Low-contrast
        # overlapping shafts give way to a single dark outer primary.
        shafts = np.mod(y * 4 - 1.6 * x, 1)
        sheen = np.exp(-(((y - 0.78) / 0.092) ** 2))
        value = 0.16 + 0.27 * shafts + 0.08 * np.sin(2 * np.pi * (37 * x - 3 * y))
        colour = mix(shadow, light, value)
        return mix(colour, (231, 169, 98), sheen * (1 - x**3) * 0.86)

    bark = grain(rng)
    (cloud, evening), (lake, sheen) = sky(rng), pond(rng)
    u, v = grid(512, 256)
    # Keep the neutral water and the daylight keys in register.
    water = lake[::2, ::2]
    frost = noise(rng, u, v, 17, 84) + 0.42 * noise(rng, u, v, 64, 180)
    ice = mix((68, 92, 118), (197, 214, 222), 0.2 + 0.37 * v + 0.10 * frost)
    ice = mix(ice, (243, 242, 230), (frost - 1.4) * 0.43)
    # The cooker addresses the top TGA row at v=0. The packed and
    # fallback surfaces use the same recessed edges and flecks of air.
    rank = shore_ice.order(u, 1 - v)
    rim = np.exp(-(((rank * shore_ice.BANDS % 1 - 0.96) / 0.045) ** 2))
    ice = mix(ice, (41, 64, 81), 0.21 * rim)
    flecks = np.random.default_rng(1817).random(u.shape)
    ice = mix(ice, (229, 236, 231), 0.65 * (flecks < 0.007))
    brightness = ice[:, :, 1]
    mask = np.stack((255 * rank, brightness, brightness), axis=2)
    ice = brightness[..., None] * np.array([0.90, 0.99, 1.05])
    # Smear small details horizontally while retaining the bark pattern.
    reflected = (2 * bark + np.roll(bark, 4, axis=1) + np.roll(bark, -4, axis=1)) / 4
    thaw = water * [0.86, 1.08, 1.10]
    neutral = mix((195, 195, 189), (58, 97, 135), (1.75 * v) ** 0.76)
    neutral = mix(neutral, (98, 115, 130), cloud[::2, ::2] * 0.42)
    result = {}
    for name, pixels in [
        ("bark", bark),
        ("wet", reflected * [0.56, 0.61, 0.64] + [6, 19, 25]),
        ("sky", evening),
        ("pond", lake),
        ("sheen", sheen),
        ("loon", plumage()[::-1]),
        ("thaw", thaw),
        ("copper", water * [1.13, 0.90, 0.78] + [4, 0, 6]),
        ("ice", ice),
        ("order", mask),
        ("winter", neutral),
        ("hour", vane((19, 13, 14), (82, 51, 30))),
        ("minute", vane((13, 17, 21), (56, 51, 44))),
        ("vapour", vapour(rng)),
    ]:
        path = folder / ("cove" + name + ".tga")
        h, w, channels = pixels.shape
        header = struct.pack(
            "<BBB9xHHBB", 0, 0, 2, w, h, 8 * channels, 8 if channels == 4 else 0
        )
        order = [2, 1, 0, 3][:channels]
        path.write_bytes(
            header + np.clip(pixels[:, :, order], 0, 255).astype("uint8").tobytes()
        )
        result[name] = path
    return result
