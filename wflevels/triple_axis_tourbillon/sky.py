"""The Triple-axis Tourbillon's starry sky: where the stars are, how they twinkle and when one shoots.

Pure Python, no Blender, so tests/test_tourbillon_sky.py can check it; numpy is used only to paint the textures.
Plan: docs/plans/2026-12-24-tourbillon-starry-sky.md.

A direction is (azimuth, elevation) in degrees as seen from the camera's eye: azimuth 0 is +Y (into the picture),
positive to the left (towards -X), elevation positive upwards. Every piece is a Mesh matte, so it is centred on the
eye and only its direction matters.
"""
from __future__ import annotations

import functools
import math
import random

SEED = 24122026
BANDS = ((0, 10), (10, 20), (20, 30), (30, 90))      # degrees from eye level, above or below it
GROUPS_PER_BAND, STARS_PER_GROUP = 6, 10
GROUPS = len(BANDS) * GROUPS_PER_BAND
FAINT_EVERYWHERE, FAINT_MILKY = 700, 900
# How much a band twinkles: the on-screen (opacity) rms of docs/plans/2026-12-13-advent-night-sky.md at 20 degrees
# and lower, 30 and 45.
BAND_RMS = (.209, .209, .126, .078)
MEAN = .70                                          # a bright star's average opacity, whatever the twinkle strength
STRENGTH = (0.0, 1.0, 2.0)                          # the Twinkle setting: Off, Real, Lively
CYCLES = (720, 1800)                                # sine cycles an hour: periods of 2 s to 5 s, whole so the hour wraps
STAR_COLOURS = ((1.0, .953, .812), (1.0, 1.0, 1.0), (.812, .878, 1.0))

R_NIGHT, R_DAY, R_WARM, R_FAINT, R_TWINKLE, R_SHOOT = 100.0, 99.7, 99.4, 99.0, 98.0, 97.0
MILKY_POLE = (.45, .2, .87)                         # the Milky Way is the great circle square to this
MILKY_WIDTH = .02                                   # exp(-k*k/width), k the sine of the angle off that circle
WARM_OPACITY = .85                                  # the dawn and dusk layer's opacity at its strongest

SHOOT_SECONDS, SHOOT_TRAVEL, SHOOT_LENGTH, SHOOT_WIDTH = .8, 14.0, 7.0, .16


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def direction(azimuth, elevation):
    a, e = math.radians(azimuth), math.radians(elevation)
    return (-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))


def angles(d):
    return math.degrees(math.atan2(-d[0], d[1])), math.degrees(math.asin(max(-1.0, min(1.0, d[2]))))


def _any_direction(rng):
    z, a = 2 * rng.random() - 1, math.tau * rng.random()
    s = math.sqrt(1 - z * z)
    return (s * math.cos(a), s * math.sin(a), z)


def milky_distance(d):
    """The sine of the angle between a direction and the Milky Way's circle."""
    p = unit(MILKY_POLE)
    return sum(a * b for a, b in zip(d, p))


def faint_stars():
    """Small stars that never change: {'az','el','side' (degrees),'tone' (0 dim, 1 brighter)}."""
    rng = random.Random(SEED)
    out = []
    for i in range(FAINT_EVERYWHERE + FAINT_MILKY):
        d = _any_direction(rng)
        if i >= FAINT_EVERYWHERE:
            while rng.random() >= math.exp(-milky_distance(d) ** 2 / MILKY_WIDTH):
                d = _any_direction(rng)
        az, el = angles(d)
        tone = 1 if rng.random() < (.3 if i < FAINT_EVERYWHERE else .18) else 0
        out.append({'az': az, 'el': el, 'side': rng.uniform(.12, .17) + .04 * tone, 'tone': tone})
    return out


def bright_stars():
    """240 stars that twinkle, ten to a group, six groups to a band of elevation; each group round the whole sky."""
    rng = random.Random(SEED + 1)
    out = []
    for band, (low, high) in enumerate(BANDS):
        count = GROUPS_PER_BAND * STARS_PER_GROUP
        stars = []
        for i in range(count):
            # One star in each slot of azimuth, so no band has a bare side; uniform on the sphere within the band.
            az = -180 + 360 * (i + rng.random()) / count
            s = rng.uniform(math.sin(math.radians(low)), math.sin(math.radians(min(high, 90))))
            el = math.degrees(math.asin(s)) * (1 if rng.random() < .5 else -1)
            stars.append({'az': az, 'el': el, 'band': band})
        for start in range(0, count, GROUPS_PER_BAND):   # neighbours in azimuth go to different groups
            order = list(range(GROUPS_PER_BAND))
            rng.shuffle(order)
            for star, k in zip(stars[start:start + GROUPS_PER_BAND], order):
                star['group'] = band * GROUPS_PER_BAND + k
        out.extend(stars)
    for i, star in enumerate(out):
        star['four'] = i % 8 == 3                        # thirty of the 240
        star['radius'] = rng.uniform(.45, .70) if star['four'] else rng.uniform(.13, .21)   # degrees
    return out


def group_colour(group):
    return STAR_COLOURS[group % len(STAR_COLOURS)]


@functools.lru_cache(maxsize=None)
def group_waves():
    """Three (cycles an hour, phase in revolutions) for each group, no two cycle counts alike."""
    rng = random.Random(SEED + 2)
    cycles = rng.sample(range(*CYCLES), GROUPS * 3)
    return tuple(tuple((cycles[3 * g + k], round(rng.random(), 4)) for k in range(3)) for g in range(GROUPS))


def group_band(group):
    return group // GROUPS_PER_BAND


def group_amplitude(group):
    """What each of the three sines adds at Real: together their rms is MEAN x the band's rms."""
    return MEAN * BAND_RMS[group_band(group)] / math.sqrt(1.5)


def group_opacity(group, second_of_hour, strength):
    """A group's opacity on a full night: a pure function of the clock."""
    total = sum(math.sin(math.tau * (second_of_hour / 3600 * n + p)) for n, p in group_waves()[group])
    return max(0.0, min(1.0, MEAN + total * group_amplitude(group) * STRENGTH[strength]))


# --- Shooting stars ----------------------------------------------------------------------------------------------
# At most one a minute, at second 5 to 25, so two are 40 s to 80 s apart. Everything about it follows from the hour
# and the minute.

def shooting_event(hour, minute):
    k, h = minute, hour
    return {'start': 5 + (k * k * 7 + k * 11) % 21,
            'side': 1 if (k * 5 + h) % 2 else -1,           # +1: right of the clock, moving right
            'away': 18 + (k * 3 + h * 5) % 17,              # degrees from the camera's heading
            'el': 2 + (k * 7 + h * 3) % 11,
            'roll': 25 + (k * 11 + h) % 16}                 # degrees below level that it falls


def shooting_state(hour, minute, second, camera_yaw):
    """None, or where the streak's head is, how it is turned and how bright. camera_yaw: the camera's heading in
    degrees (azimuth convention) at the event's start second."""
    e = shooting_event(hour, minute)
    u = (second - e['start']) / SHOOT_SECONDS
    if not 0 <= u < 1:
        return None
    roll = math.radians(e['roll'])
    travel = SHOOT_TRAVEL * (u - .5)
    return {'az': camera_yaw - e['side'] * (e['away'] + math.cos(roll) * travel),
            'el': e['el'] - math.sin(roll) * travel,
            'turn': e['roll'] if e['side'] > 0 else 180 - e['roll'],    # the tail, up and behind
            'opacity': math.sin(math.pi * u)}


# --- Meshes ------------------------------------------------------------------------------------------------------
# Plain lists of triangles/quads, each facing the eye at the origin.

def _frame(az, el):
    d = direction(az, el)
    right = unit((d[1], -d[0], 0.0))                  # d x up
    up = (right[1] * d[2] - right[2] * d[1], right[2] * d[0] - right[0] * d[2], right[0] * d[1] - right[1] * d[0])
    return d, right, up


def _at(radius, d, right, up, x, y):
    """x, y in degrees to the right of and above the direction d."""
    tx, ty = math.tan(math.radians(x)), math.tan(math.radians(y))
    return tuple(radius * (d[i] + right[i] * tx + up[i] * ty) for i in range(3))


def square(radius, star):
    """A faint star's four corners, anticlockwise from the eye."""
    d, r, u = _frame(star['az'], star['el'])
    h = star['side'] / 2
    return [_at(radius, d, r, u, x, y) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]


def diamond(radius, star):
    """A bright star's polygons: one diamond, or four points round a small square."""
    d, r, u = _frame(star['az'], star['el'])
    a = star['radius']
    if not star['four']:
        return [[_at(radius, d, r, u, x, y) for x, y in ((a, 0), (0, a), (-a, 0), (0, -a))]]
    w = a * .16
    ring = [(a, 0), (w, w), (0, a), (-w, w), (-a, 0), (-w, -w), (0, -a), (w, -w)]
    points = [_at(radius, d, r, u, x, y) for x, y in ring]
    centre = _at(radius, d, r, u, 0, 0)
    return [[centre, points[i], points[(i + 1) % 8]] for i in range(8)]


def streak(radius=R_SHOOT):
    """The shooting star, centred on +X with its head there and its tail along +Y (left as the eye sees it), so the
    director can turn it: A rolls it, B lifts it, C sets its azimuth."""
    length = radius * math.tan(math.radians(SHOOT_LENGTH))
    half = radius * math.tan(math.radians(SHOOT_WIDTH / 2))
    # Seen from the eye along +X: +Y is left, +Z up. Anticlockwise: tail, below the head, ahead of it, above it.
    return [[(radius, length, 0.0), (radius, 0.0, -half), (radius, -half, 0.0), (radius, 0.0, half)]]


def streak_turn(azimuth, elevation, turn):
    """Degrees of the streak's state -> the actor's ROTATION_A, B and C in revolutions."""
    return turn / 360, -elevation / 360, .25 + azimuth / 360


# --- Textures ----------------------------------------------------------------------------------------------------
# Rows run from the top of the picture (the zenith) down. v follows wflevels/clock_common/sky_dome._dome with
# horizon_v = .5.

HORIZON_V = .5


def elevation_of_row(v):
    import numpy as np
    return np.clip((HORIZON_V - v) / (HORIZON_V - .02) * 90.0, -90.0, 90.0)


def _gradient(elevation, stops):
    import numpy as np
    xs = [s[0] for s in stops]
    return np.stack([np.interp(elevation, xs, [int(s[1][i:i + 2], 16) for s in stops]) for i in (0, 2, 4)], axis=-1)


NIGHT_STOPS = ((-90, '04050c'), (-35, '070b1f'), (0, '18244a'), (30, '0e1734'), (90, '070b1f'))
DAY_STOPS = ((-90, '46607c'), (-25, '6c8cae'), (0, 'a9c8e2'), (30, '6f9cc9'), (90, '4f7fb8'))
WARM_STOPS = ((-90, '17132a'), (-20, '4a2c42'), (0, 'c4704a'), (10, '8a4f5c'), (35, '2c2c58'), (90, '1d2350'))


def gradient_texture(stops, width=16, height=64):
    """(height, width, 3) uint8, for the day and dusk domes."""
    import numpy as np
    v = (np.arange(height) + .5) / height
    column = _gradient(elevation_of_row(v), stops)
    return np.clip(np.repeat(column[:, None, :], width, axis=1), 0, 255).astype(np.uint8)


def _noise(points, scale, seed):
    """Smooth value noise in 0..1 on a 3D lattice, so it has no seam on the sphere."""
    import numpy as np
    table = np.random.default_rng(seed).random((64, 64, 64))
    p = points * scale
    base = np.floor(p).astype(int)
    f = p - base
    f = f * f * (3 - 2 * f)
    total = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                corner = table[(base[..., 0] + dx) % 64, (base[..., 1] + dy) % 64, (base[..., 2] + dz) % 64]
                weight = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                total = total + corner * weight
    return total


def night_texture(width=512, height=256):
    """(height, width, 3) uint8: the deep blue night with the Milky Way, dithered for a 16-bit page."""
    import numpy as np
    v = (np.arange(height) + .5) / height
    el = elevation_of_row(v)
    image = np.repeat(_gradient(el, NIGHT_STOPS)[:, None, :], width, axis=1)
    # Column u is at theta = tau u on the dome, whose vertex is (cos theta, -sin theta) on the ground plane.
    theta = math.tau * (np.arange(width) + .5) / width
    ce = np.cos(np.radians(el))[:, None]
    points = np.stack([np.cos(theta)[None, :] * ce, -np.sin(theta)[None, :] * ce,
                       np.repeat(np.sin(np.radians(el))[:, None], width, axis=1)], axis=-1)
    k = points @ np.array(unit(MILKY_POLE))
    band = np.exp(-k * k / (MILKY_WIDTH * 1.4))
    clumps = .35 + .9 * _noise(points, 7, SEED) + .5 * (_noise(points, 19, SEED + 1) - .5)
    lane = 1 - .6 * np.exp(-(k - .03 * (2 * _noise(points, 5, SEED + 2) - 1)) ** 2 / .0012) * _noise(points, 9, SEED + 3)
    glow = np.clip(band * clumps * lane, 0, 1.2)
    image = image + glow[..., None] * np.array((28.0, 31.0, 42.0))
    # Grain of one 5-bit step hides the banding of the 16-bit page. (An ordered dither showed as a grid on screen.)
    image = image + np.random.default_rng(SEED + 4).uniform(-4, 4, (height, width, 1))
    image[..., 2] = np.maximum(image[..., 2], 9)        # textile makes pure black transparent
    return np.clip(image, 0, 255).astype(np.uint8)


# --- Director ----------------------------------------------------------------------------------------------------

CELLS = {'night': 781, 'day': 782, 'warm': 783, 'stars': 784, 'shoot': 785}
SCRATCH = {'turn': 4010, 'night': 4011, 'strength': 4012, 'age': 4013, 'yaw': 4014, 'vis': 4015}
GROUP_NAMES = tuple(f'StarGroup{g:02d}' for g in range(GROUPS))
FAINT_NAMES = ('FaintStars', 'FaintStarsB')
NAMES = ('SkyNight', 'SkyDay', 'SkyWarm', *FAINT_NAMES, *GROUP_NAMES, 'ShootingStar')


def forth(idx, settings, fields, drift_field):
    """The sky's Forth words, ending in ': sky-tick'. idx: actor numbers; settings: the settings actor's number;
    fields: {'Sky','Twinkle','Shooting stars'} -> field numbers; drift_field: Camera drift's. Needs tb-vday,
    tb-vwarm, tb-clamp and the camera spline words tb-cs0 to tb-cs5 ( second -- value )."""
    def read(mb):
        return f'{mb} read-mailbox'

    def prop(name, field, fallback):
        return f': {name} {settings} {field} property@ if else drop {fallback} then ;'

    opacity = 'INDEXOF_MATERIAL_OPACITY'
    lines = [prop('sk-mode', fields['Sky'], 0), prop('sk-twinkle', fields['Twinkle'], 1),
             prop('sk-shooting', fields['Shooting stars'], 1),
             # the clock as a part of the hour, and how much night the stars have
             ': sk-turn INDEXOF_WALL_MINUTE read-mailbox 60 * INDEXOF_WALL_SECOND read-mailbox + 3600 / ;',
             ': sk-night sk-mode 0 = if 1 else sk-mode 1 = if 1 tb-vday - else 0 then then ;',
             # ( cycles phase -- v )
             f': sk-s swap {read(SCRATCH["turn"])} * + sin-rev ;',
             # ( opacity actor -- )
             f': sk-put >r {read(SCRATCH["night"])} * {opacity} r> write-actor-mailbox ;']
    for g, waves in enumerate(group_waves()):
        sines = ' '.join(f'{n} {p:.4f} sk-s' + (' +' if k else '') for k, (n, p) in enumerate(waves))
        lines.append(f': sk-g{g:02d} {sines} {group_amplitude(g):.6f} * {read(SCRATCH["strength"])} * {MEAN} + '
                     f'tb-clamp {idx[GROUP_NAMES[g]]} sk-put ;')
    for start in range(0, GROUPS, 6):
        lines.append(f': sk-row{start // 6} ' + ' '.join(f'sk-g{g:02d}' for g in range(start, start + 6)) + ' ;')
    age, yaw = SCRATCH['age'], SCRATCH['yaw']
    k, h = 'INDEXOF_WALL_MINUTE read-mailbox', 'INDEXOF_WALL_HOUR read-mailbox'
    lines += [
        f': sk-start {k} dup * 7 * {k} 11 * + 21 mod 5 + ;',
        f': sk-side {k} 5 * {h} + 2 mod if 1 else -1 then ;',
        f': sk-away {k} 3 * {h} 5 * + 17 mod 18 + ;',
        f': sk-el {k} 7 * {h} 3 * + 11 mod 2 + ;',
        f': sk-roll {k} 11 * {h} + 16 mod 25 + ;',
        # ( -- rev ) the camera's heading when this minute's star starts; 0 with the camera held still
        f': sk-yaw {settings} {drift_field} property@ if else drop 0 then if 0 else '
        'sk-start tb-cs4 sk-start tb-cs1 - sk-start tb-cs3 sk-start tb-cs0 - atan2-rev .25 - then ;',
        f': sk-u {read(age)} {SHOOT_SECONDS} / ;',
        f': sk-travel sk-u .5 - {SHOOT_TRAVEL} * ;',
        ': sk-az sk-travel sk-roll 360 / cos-rev * sk-away + sk-side * 360 / ' + f'{read(yaw)} swap - ;',
        ': sk-height sk-el sk-travel sk-roll 360 / sin-rev * - 360 / ;',
        ': sk-shoot-move',
        f' sk-yaw {yaw} write-mailbox',
        f' sk-side 0 < if 180 sk-roll - else sk-roll then 360 / INDEXOF_ROTATION_A {idx["ShootingStar"]} write-actor-mailbox',
        f' sk-height negate INDEXOF_ROTATION_B {idx["ShootingStar"]} write-actor-mailbox',
        f' sk-az .25 + INDEXOF_ROTATION_C {idx["ShootingStar"]} write-actor-mailbox',
        f' sk-u .5 * sin-rev tb-clamp {idx["ShootingStar"]} sk-put',
        ' ;',
        ': sk-tick',
        f' sk-turn {SCRATCH["turn"]} write-mailbox',
        f' sk-night {SCRATCH["night"]} write-mailbox',
        f' sk-twinkle {SCRATCH["strength"]} write-mailbox',
        f' INDEXOF_WALL_SECOND read-mailbox sk-start - {age} write-mailbox',
        f' sk-mode 2 = if 0 else sk-mode 0 = if 1 else tb-vday .999 < then then {CELLS["night"]} write-mailbox',
        f' sk-mode 1 = if tb-vday .001 > else 0 then {CELLS["day"]} write-mailbox',
        f' sk-mode 1 = if tb-vwarm .005 > else 0 then {CELLS["warm"]} write-mailbox',
        f' sk-mode 2 = if 0 else {read(SCRATCH["night"])} .002 > then {SCRATCH["vis"]} write-mailbox',
        f' {read(SCRATCH["vis"])} {CELLS["stars"]} write-mailbox',
        f' tb-vday {opacity} {idx["SkyDay"]} write-actor-mailbox',
        f' tb-vwarm {WARM_OPACITY} * {opacity} {idx["SkyWarm"]} write-actor-mailbox',
    ]
    for name in FAINT_NAMES:
        lines.append(f' 1 {idx[name]} sk-put')
    lines.append(' ' + ' '.join(f'sk-row{n}' for n in range(GROUPS // 6)))
    lines += [
        # visible only during its 0.8 s, on a night sky, with the setting on
        f' {read(SCRATCH["vis"])} if sk-shooting if {read(age)} 0 < if 0 else {read(age)} {SHOOT_SECONDS} < then '
        f'else 0 then else 0 then dup {CELLS["shoot"]} write-mailbox if sk-shoot-move then',
        ' ;',
    ]
    return lines
