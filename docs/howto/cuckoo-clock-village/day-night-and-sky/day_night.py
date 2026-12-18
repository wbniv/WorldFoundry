"""Day, night and the skydome for a cuckoo clock village: the recipe as plain Python.

The standard is docs/howto/cuckoo-clock-village/day-night-and-sky.md. Nothing here needs bpy; the Blender side
stays in the shared sky builder, wflevels/clock_common/sky_dome.py, whose pixel steps and dome geometry are copied
here so a timeline, a test or a mockup can use them without Blender (a Blender-container check proves the copies).

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/day-night-and-sky')
    import day_night as DNS
    day = DNS.daylight(sod)                    # 0 at night, 1 by day, smooth over 05:30-06:30 and 17:30-18:30
    warm = DNS.warmth(day)                     # peaks half way through dawn and dusk
    DNS.light_writes(DNS.LIGHTS_DUTCH, day, warm)   # {(actor, mailbox): value} for the Sun and Ambient lights

    python3 day_night.py      prints the recipe at the HOWTO's check times
"""
from __future__ import annotations

import math

# --- the clock -------------------------------------------------------------------------------------------------

DAWN, DUSK, FADE = 19800.0, 63000.0, 3600.0     # 05:30 and 17:30, each fading over an hour (HOWTO standard)

RGB = (3048, 3049, 3050)     # a light actor's colour mailboxes (red, green, blue)
OPACITY = 3051               # an actor's material opacity mailbox (the day and twilight domes)


def sm(u):
    """Smooth step on [0, 1], clamped."""
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def daylight(sod, dawn=DAWN, dusk=DUSK, fade=FADE, smooth=sm):
    """0 at night, 1 by day: rises over [dawn, dawn + fade], falls over [dusk, dusk + fade]. sod: local seconds of
    the day (WALL_HOUR × 3600 + WALL_MINUTE × 60 + WALL_SECOND). `smooth` is the smooth step: a level whose clock
    programme is a clockexpr expression (Cloudgate Gompa) passes clockexpr's `sm` and a symbolic `sod`, and gets the
    same formula back as an expression."""
    return smooth((sod - dawn) / fade) * (1 - smooth((sod - dusk) / fade))


def warmth(day):
    """4 d (1 - d): 0 by day and by night, 1 half way through dawn and dusk. Dawn and dusk give the same pair, so
    this recipe alone cannot tell them apart."""
    return 4 * day * (1 - day)


# --- lights ----------------------------------------------------------------------------------------------------

# (actor, night RGB, full-day RGB, warmth adds RGB). Day blends night -> full; warmth adds on top.
LIGHTS_DUTCH = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .04, 0)),
                ('Ambient', (.28, .31, .42), (.64, .63, .62), (.04, .01, 0)))      # also Yule Lads' Cove
LIGHTS_GOMPA = (('Sun', (.20, .24, .36), (.78, .76, .69), (.14, .05, 0.)),
                ('Ambient', (.30, .32, .42), (.62, .62, .60), (.05, .02, 0.)))     # also Lantern Bridge
LIGHTS_GERMAN = (('SunLight', (.20, .22, .30), (.80, .78, .72), (.12, .035, 0)),
                 ('AmbientLight', (.23, .25, .32), (.42, .42, .42), (.035, .008, 0)))   # the German village (its own Forth)


def light_writes(lights, day, warm):
    """{(actor, mailbox): value}: night + day × (full - night) + warm × glow, per channel."""
    out = {}
    for actor, night, full, glow in lights:
        for cell, a, b, g in zip(RGB, night, full, glow):
            out[actor, cell] = a + day * (b - a) + warm * g
    return out


# --- the three domes -------------------------------------------------------------------------------------------

# Draw only the layers a moment needs: night alone, day alone, all three only while dawn or dusk crossfades.
THRESHOLDS = (.999, .001, .005)          # night shows while day < .999, day while day > .001, warm while warm > .005
THRESHOLDS_GOMPA = (.97, .01, .01)


def sky(day, warm, prefix, cells, warm_opacity=.45, thresholds=THRESHOLDS, drawn=True, ite=None):
    """(writes, cells): the day and twilight domes' opacity (mailbox 3051) and the three domes' visibility cells
    (night, day, twilight). The night dome is opaque and never takes an opacity.
    With `drawn` false no layer is drawn, though the opacities still follow the clock. A level with a Sky On/Off or a
    Sky detail setting (Yule Lads' Cove: the original domes and a set with fewer triangles, each on its own three
    cells) calls this once for each set and passes whether the settings choose it.
    `ite`: a level whose `day` and `warm` are clockexpr expressions (Cloudgate Gompa) passes clockexpr's `ite`, and
    the cells come back as `ite(condition, 1, 0)` expressions; such a level is always drawn (`drawn` is ignored)."""
    night_cell, day_cell, warm_cell = cells
    tn, td, tw = thresholds
    writes = {(prefix + 'Day', OPACITY): day, (prefix + 'Warm', OPACITY): warm_opacity * warm}
    if ite is not None:
        return writes, {night_cell: ite(day < tn, 1, 0), day_cell: ite(day > td, 1, 0), warm_cell: ite(warm > tw, 1, 0)}
    vis = {night_cell: 1 if drawn and day < tn else 0, day_cell: 1 if drawn and day > td else 0,
           warm_cell: 1 if drawn and warm > tw else 0}
    return writes, vis


# --- windows and lamps -----------------------------------------------------------------------------------------

def window_lit(i, hour, minute, shown=1, lights=1, on=1050, off=330, step=7.5):
    """Yule Lads' Cove's fixed stagger: window i comes on at 17:30 plus (5 i mod 8) × 7.5 min and goes off at
    05:30 plus the same, while its house is shown and Window lights is on. Never random, never per frame."""
    mod = hour * 60 + minute
    stagger = (i * 5 % 8) * step
    return 1 if shown and lights and (mod >= on + stagger or mod < off + stagger) else 0


# --- the panorama and the dome (copies of sky_dome.py's steps, without bpy) -----------------------------------

SEGMENTS, RINGS, SEAM = 64, 24, 48
NIGHT_TINT = (.14, .20, .36)
WARM_MUL, WARM_ADD = (.95, .60, .38), (.06, .015, 0)
# (layer, texture size, scale about the dome centre, wf_opacity): night is opaque and outermost
LAYERS = (('Night', (1024, 256), 1.0, None), ('Day', (1024, 256), .997, .999), ('Warm', (512, 256), .994, .999))


def seamless(pixels, seam=SEAM):
    """pixels: numpy (rows, cols, 4). Fade the last `seam` columns into a mirror of the first, so the panorama's
    two edges meet."""
    import numpy as np
    out = pixels.copy()
    ramp = np.linspace(0, 1, seam, dtype=np.float32)[None, :, None]
    mirrored = pixels[:, :seam][:, ::-1]
    out[:, -seam:] = pixels[:, -seam:] * (1 - ramp) + mirrored * ramp
    return out


def flat_nadir(pixels):
    """Fade the bottom rows (Blender's row 0 is the bottom) to the mean of the lowest 20, so the dome's nadir shows
    one ground colour instead of radial streaks."""
    import numpy as np
    out = pixels.copy()
    ground = pixels[:20].mean(axis=(0, 1))
    weight = np.clip((40 - np.arange(pixels.shape[0], dtype=np.float32)) / 24, 0, 1)[:, None, None]
    return out * (1 - weight) + ground * weight


def night_tint(day_pixels):
    import numpy as np
    out = day_pixels.copy()
    out[..., :3] *= np.array(NIGHT_TINT, dtype=np.float32)
    return out


def warm_tint(day_pixels):
    import numpy as np
    out = day_pixels.copy()
    out[..., :3] = np.clip(out[..., :3] * np.array(WARM_MUL, dtype=np.float32) + np.array(WARM_ADD, dtype=np.float32), 0, 1)
    return out


def dome(radius, centre_z, height, horizon_v, segments=SEGMENTS, rings=RINGS):
    """(vertices, per-vertex UVs, faces) of the sky builder's dome: a squashed sphere (`height` the half-height)
    about z = centre_z. The UV's v maps the horizon to `horizon_v` (0 is the top of the panorama) and is clamped to
    0.02 ... 0.95, so the zenith and the nadir take the panorama's top and bottom rows. Faces are as built, before
    the builder turns them to face inwards."""
    verts, uvs, faces = [], [], []
    for i in range(rings + 1):
        phi = -math.pi / 2 + math.pi * i / rings
        for j in range(segments + 1):
            theta = math.tau * j / segments
            verts.append((radius * math.cos(theta) * math.cos(phi), -radius * math.sin(theta) * math.cos(phi),
                          centre_z + height * math.sin(phi)))
            uvs.append((j / segments, max(.02, min(.95, horizon_v - (horizon_v - .02) * phi / (math.pi / 2)))))
    cols = segments + 1
    for i in range(rings):
        for j in range(segments):
            a = i * cols + j
            b, d = a + 1, (i + 1) * cols + j
            c = d + 1
            faces.append((a, d, c) if i == 0 else (a, d, b) if i == rings - 1 else (a, d, c, b))
    return verts, uvs, faces


def encloses(radius, centre_z, height, points, margin=1.0, scale=.994):
    """Problems if any camera point is not `margin` inside the innermost layer (the twilight dome, scaled .994)."""
    bad = []
    for k, (x, y, z) in enumerate(points):
        r, hh = radius * scale, height * scale
        e = math.hypot(x / (r - margin), y / (r - margin)) ** 2 + ((z - centre_z) / (hh - margin)) ** 2
        if e >= 1:
            bad.append(f'point {k} ({x:.1f}, {y:.1f}, {z:.1f}) is not {margin} m inside the dome')
    return bad


# --- the director's Forth (the Dutch village's sky_words, generalised) ----------------------------------------

def sky_forth(word, p, ix, prefix, lights, cells, warm_opacity=.45, thresholds=THRESHOLDS, sod=None,
              all_layers=False):
    """Forth lines for the sky and lights, in the Dutch village's form: `p` is the level's cell prefix (`cv`), `ix`
    actor name -> runtime index. `sod` is Forth that leaves the second of the day the sky shows: by default
    `<p>-look-sod`, the word of the standard Time of day setting (clock_common/time_of_day.py, `choice_word` and then
    `seconds_word`, both before these lines). A level without the setting passes its real second of the day."""
    out = [f': {word}',
           f' {sod or p + "-look-sod"} {p}-s {p}!',
           f' {p}-s {p}@ {DAWN:.0f} - {FADE:.0f} / {p}-sm 1 {p}-s {p}@ {DUSK:.0f} - {FADE:.0f} / {p}-sm - * {p}-f {p}!',
           f' {p}-f {p}@ 1 {p}-f {p}@ - * 4 * {p}-w {p}!',
           f' {p}-f {p}@ {OPACITY} {ix[prefix + "Day"]} write-actor-mailbox',
           f' {p}-w {p}@ {warm_opacity:g} * {OPACITY} {ix[prefix + "Warm"]} write-actor-mailbox'.replace(' 0.', ' .')]
    out += [f' {night} {p}-f {p}@ {day - night:.4f} * + {p}-w {p}@ {warm} * + {cell} {ix[actor]} write-actor-mailbox'
            for actor, night_rgb, day_rgb, warm_rgb in lights
            for cell, night, day, warm in zip(RGB, night_rgb, day_rgb, warm_rgb)]
    if all_layers:
        return out + [' ' + ' '.join(f'1 {c} {p}!' for c in cells) + ' ;']
    (n, d, w), (tn, td, tw) = cells, thresholds
    fmt = lambda v: f'{v:g}'.lstrip('0') if v < 1 else f'{v:g}'
    return out + [f' {p}-f {p}@ {fmt(tn)} < if 1 else 0 then {n} {p}!',
                  f' {p}-f {p}@ {fmt(td)} > if 1 else 0 then {d} {p}!',
                  f' {p}-w {p}@ {fmt(tw)} > if 1 else 0 then {w} {p}! ;']


if __name__ == '__main__':
    for hm in ('05:30', '06:00', '06:30', '12:00', '17:30', '18:00', '18:30', '23:00'):
        h, m = map(int, hm.split(':'))
        day = daylight(h * 3600 + m * 60)
        warm = warmth(day)
        sun = tuple(round(v, 3) for k, v in light_writes(LIGHTS_DUTCH, day, warm).items() if k[0] == 'Sun')
        print(f'{hm}  daylight {day:.3f}  warmth {warm:.3f}  sun {sun}')
