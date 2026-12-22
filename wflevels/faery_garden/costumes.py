"""Paint the five residents on a single RGB atlas. All coordinates start at the top left."""

from math import cos, sin, tau, pi

SIZE = 1024
PAD = 16
# Per-resident rows, then shared skin tones, gold and pearl.
PANELS = dict(
    wing=(0, 384), skirt=(384, 256), silk=(640, 160), hair=(800, 144), flower=(944, 80)
)
SHARED = dict(
    face=(0, 320),
    tan_face=(320, 320),
    skin=(640, 96),
    tan=(736, 96),
    gold=(832, 96),
    pearl=(928, 96),
)


def bounds(name, resident):
    if name in SHARED:
        x, w = SHARED[name]
        return x, 800, w, 224
    x, w = PANELS[name]
    return x, resident * 160, w, 160


def uv(name, resident):
    x, y, w, h = bounds(name, resident)

    def point(u, v):
        return (
            (x + PAD + u * (w - 2 * PAD)) / SIZE,
            (y + PAD + v * (h - 2 * PAD)) / SIZE,
        )

    return point


def mix(a, b, t):
    t = min(1, max(0, t))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def make(residents, palette):
    from PIL import Image, ImageDraw

    atlas = Image.new("RGB", (SIZE, SIZE))
    honey = (255, 198, 80)
    light = (255, 249, 203)
    white = (255, 255, 255)

    def panel(name, shade):
        x, y, w, h = bounds(name, i)
        tile = Image.new("RGB", (w, h))
        # Extend the edge colors into the gutters for the three mip levels.
        tile.putdata(
            [
                shade(
                    max(0, min(1, (a - PAD) / (w - 2 * PAD))),
                    max(0, min(1, (b - PAD) / (h - 2 * PAD))),
                )
                for b in range(h)
                for a in range(w)
            ]
        )
        atlas.paste(tile, (x, y))
        return ImageDraw.Draw(atlas), (x + PAD, y + PAD, w - 2 * PAD, h - 2 * PAD)

    def pt(u, v):
        x, y, w, h = rect
        return round(x + u * w), round(y + v * h)

    def line(color, width, fn):
        draw.line([pt(*fn(t / 80)) for t in range(81)], color, width, joint="curve")

    def bead(u, v, r, color, aspect=1):
        x, y = pt(u, v)
        draw.ellipse((x - r, y - r * aspect, x + r, y + r * aspect), color)

    def star(u, v, r):
        x, y = pt(u, v)
        draw.polygon(
            [
                (x + sin(k * pi / 4) * a, y + cos(k * pi / 4) * a * 1.4)
                for k, a in enumerate([r, r * 0.25] * 4)
            ],
            white,
        )

    for i, (dress, wing, hair, style) in enumerate(residents):
        base = palette[dress]
        deep = mix(base, (30, 8, 69), 0.55)
        glow = palette[wing]

        # Stained glass. The contours follow the same ellipse as the moving wing.
        def glass(u, v):
            radius = ((2 * u - 1) ** 2 + (2 * v - 1) ** 2) ** 0.5
            color = mix(
                glow, base, 0.64 * radius**2 + 0.24 * sin(18 * u + 12 * v + style)
            )
            color = mix(color, white, 0.58 * (1 - radius) + 0.26 * cos(14 * u - 7 * v))
            if radius > 0.905:
                return mix(deep, base, 0.4) if radius < 0.965 else light
            return color

        draw, rect = panel("wing", glass)

        def vein(path):
            line(mix(base, deep, 0.45), 7, path)
            line(light, 3, path)

        for sign in (-1, 1):
            vein(lambda t: (0.02 + 0.95 * t, 0.5 + sign * 0.15 * sin(pi * t)))
            branches = 3 + style % 3
            for k in range(branches):
                a = 0.12 + k * 0.54 / (branches - 1)
                end = a + 0.19
                v0 = 0.15 * sin(pi * a)
                v1 = 0.94 * (end * (1 - end)) ** 0.5
                vein(
                    lambda t: (
                        a + (end - a) * sin(t * pi / 2),
                        0.5 + sign * (v0 + (v1 - v0) * t),
                    )
                )
            for k in range(13):
                angle = (k + 0.5) * pi / 13
                bead(
                    0.5 + 0.465 * cos(angle), 0.5 + sign * 0.465 * sin(angle), 3, light
                )
        for k in range(3):
            bead(0.73, 0.5, (17, 13, 8)[k], (light, deep, glow)[k])
        star(0.73, 0.5, 6)
        for k in range(5):
            star(0.19 + 0.101 * k, 0.5 + 0.045 * sin(k * 4 + style), 3 + k % 3)

        def cloth(u, v):
            fold = cos(4 * tau * u)
            return mix(
                mix(base, deep, 0.32 - 0.25 * fold + 0.22 * v),
                glow,
                0.29 * (1 - v) + 0.19 * fold,
            )

        draw, rect = panel("skirt", cloth)
        for k in range(4):
            u = (k + 0.5) / 4
            # Two tiers of overlapping petals with fine gold piping.
            for side in (-1, 1):
                line(
                    honey, 4, lambda t: (u + side * 0.125 * (1 - t**2), 0.08 + 0.72 * t)
                )
                line(
                    glow, 3, lambda t: (u + side * 0.072 * sin(pi * t), 0.14 + 0.48 * t)
                )
            bead(u, 0.56, 5, light, 1.6)
            star(u, 0.78, 6)
        for v, c, w in [(0.97, deep, 8), (0.93, honey, 4), (0.9, light, 2)]:
            line(c, w, lambda t: (t, v + 0.025 * cos(4 * tau * t)))
        draw, rect = panel("silk", cloth)
        for k in range(8):
            u = (k + 0.5) / 8
            bead(u, 0.015, 9, glow, 2)
            bead(u, 0.18, 2, light)
            line(honey, 2, lambda t: (u + 0.034 * sin(t * tau), 0.25 + t * 0.7))
        for v in (0.02, 0.94):
            line(honey, 5, lambda t: (t, v))
        draw, rect = panel(
            "hair",
            lambda u, v: mix(
                mix(palette[hair], (32, 12, 30), 0.33 + 0.27 * cos(tau * (12 * u + v))),
                honey,
                0.11 + 0.25 * cos(tau * (8 * u - v)) ** 10 + 0.2 * cos(5 * v - 1),
            ),
        )
        draw, rect = panel(
            "flower", lambda u, v: mix(glow, base, 0.5 + 0.5 * cos(6 * tau * u))
        )
        for u in (0.25, 0.75):
            for k in range(5):
                a = k * tau / 5
                bead(u + 0.13 * sin(a), 0.5 + 0.19 * cos(a), 5, light, 2)
            bead(u, 0.5, 5, honey, 2)
            star(u, 0.5, 4)

    for name in ("gold", "pearl", "tan", "skin"):
        color = palette[name]

        def satin(u, v):
            shade = 0.13 * cos(tau * u) + 0.18 * v
            return mix(mix(color, (75, 16, 28), shade), light, 0.22 - shade)

        draw, rect = panel(name, satin)
        if name in ("gold", "pearl"):
            for k in range(5):
                star((k + 0.5) / 5, 0.5, 5)
            continue
        draw, rect = panel("face" if name == "skin" else "tan_face", satin)
        ink = (49, 21, 36)
        for sign in (-1, 1):
            u = 0.5 + sign * 0.098
            for r in range(20, 0, -1):
                bead(
                    u + sign * 0.031,
                    0.59,
                    r,
                    mix(
                        satin(u + sign * 0.031, 0.59),
                        (239, 82, 96),
                        0.78 * (1 - r / 20),
                    ),
                    0.67,
                )
            for k in range(3):
                bead(u + sign * (0.017 + 0.024 * k), 0.59 - 0.015 * (k % 2), 1, light)
            line(
                ink,
                3,
                lambda t: (
                    u + sign * (0.05 * t - 0.042),
                    0.372 - 0.027 * sin(t * pi) + 0.032 * t,
                ),
            )
            bead(u, 0.48, 12, ink, 1.36)
            bead(u, 0.485, 10, white, 1.29)
            bead(u, 0.48, 8, ink, 1.55)
            bead(u, 0.51, 5, (150, 83, 45))
            bead(u - 0.01, 0.45, 4, white)
            line(ink, 4, lambda t: (u + sign * (t * 0.035 + 0.023), 0.44 - 0.028 * t))
        line(
            (133, 38, 48), 4, lambda t: (0.441 + t * 0.118, 0.633 + 0.033 * sin(pi * t))
        )
        bead(0.5, 0.563, 3, light, 0.56)
    # The garden and sky leave room for a 512-wide tile on the 2048² mip page.
    return atlas.resize((SIZE // 2, SIZE), Image.Resampling.LANCZOS)
