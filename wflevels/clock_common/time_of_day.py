"""The clocks' Time of day setting (wfsource/source/oas/clocktime.inc) for a level's generator and director.

The setting changes the look only. Local, the default, must be the look the level has without it, and no word here
touches a hand, a digit, a chime or a scheduled show. A level uses the pieces it needs:

    import time_of_day as tod
    lines += tod.choice_word('tl', settings_actor, field_index)   # : tl-tod   0 Local 1 Dawn 2 Day 3 Dusk 4 Night
    lines += tod.dark_word('tl')                                  # : tl-dark  lamps on: Dusk, Night, or Local at night
    lines += tod.light_words('tl', {actor: LOOKS, ...})           # : tl-lights  each light's colour and direction
    lines += tod.seconds_word('tl', 'REAL')                       # : tl-look-sod  the second of the day the sky shows
    lines += tod.tint_words('tl', {actor: rgb, ...}, TINTS)       # : tl-tints  the colour of parts no light reaches
    ... and call `tl-lights` from the tick

The other words need `choice_word` first. Tests: tests/test_clock_time_of_day.py
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
FIELD = 'Time of day'
CHOICES = ('Local', 'Dawn', 'Day', 'Dusk', 'Night')
LOCAL, DAWN, DAY, DUSK, NIGHT = range(5)
# What the sky shows for each choice in a level whose sky follows the hour. Dawn and dusk are not the two middles of
# the villages' one-hour fades (06:00 and 18:00): those moments are the same picture. Dawn is a little later, pale with
# most windows already dark, and dusk a little later too, deeper and with most windows lit.
SECONDS = (None, 6 * 3600 + 15 * 60, 12 * 3600, 18 * 3600 + 6 * 60, 23 * 3600)
# The lamps of a level with a lamp for the night follow the hour in Local (on from 18:00 to 06:00).
DARK = (None, False, False, True, True)
LIGHT_RED, LIGHT_GREEN, LIGHT_BLUE = 3048, 3049, 3050
FACE_COLOR = 3037                                       # an actor's first material colour, 0xRRGGBB

# The looks of a level whose artwork was drawn unlit (wf_prelit). The level leaves only what shines unlit and lights the
# rest with these two. Local is a white ambient light and no sun: material colour times 1, the picture without a light.
# (r, g, b) for the ambient light, and (r, g, b, altitude, bearing) for the sun; see light_words.
AMBIENT = ((1, 1, 1), (.80, .58, .60), (.86, .88, .92), (.62, .36, .34), (.22, .29, .50))
SUN = ((0, 0, 0, 45, 90), (.38, .24, .14, 20, 45), (.50, .48, .40, 60, 90), (.62, .28, .05, 15, 135), (.10, .15, .28, 50, 90))

# Night for a level whose reading is drawn by the light (stones, leaves, ticks) rather than by lamps or lit digits: a
# brighter moon, so that the reading keeps a contrast of about 3:1. Every look has to be readable.
BRIGHT_NIGHT = ((.38, .46, .74), (.30, .38, .54, 45, 90))


def bright_night(ambient: tuple = AMBIENT, sun: tuple = SUN) -> tuple[tuple, tuple]:
    """The two light tables with BRIGHT_NIGHT in place of their Night."""
    return (*ambient[:NIGHT], BRIGHT_NIGHT[0]), (*sun[:NIGHT], BRIGHT_NIGHT[1])


def authored(ambient: tuple, sun: tuple) -> tuple[tuple, tuple]:
    """(ambient looks, sun looks) for a level whose artwork is already lit: its own two lights in Local."""
    return ((ambient, (.46, .34, .38), (.76, .78, .82), (.34, .20, .20), (.15, .19, .36)),
            (sun, (.95, .62, .48, 18, 45), (1, 1, .95, 60, 90), (1, .48, .14, 14, 135), (.22, .30, .52, 50, 90)))


def n(x: float) -> str:
    """A literal zForth parses: fixed point, no exponent."""
    s = f'{x:.8f}'.rstrip('0').rstrip('.')
    return '0' if s in ('', '-0') else s


def field_index(oad: Path) -> int:
    """The field's index in a settings type, from the catalog tool."""
    catalog = json.loads(subprocess.check_output([str(ROOT / 'wftools/wf_attr_edit/target/release/catalog'), str(oad)], text=True))
    return next(f['index'] for f in catalog['fields'] if f['key'] == FIELD)


def choice_word(p: str, settings: int, field: int) -> list[str]:
    return [f': {p}-tod {settings} {field} property@ if else drop 0 then ;']


def dark_word(p: str, since: int = DUSK) -> list[str]:
    """: p-dark, 1 when the level's night parts show: 18:00 to 06:00 in Local, and from `since` (Dusk or Night) on."""
    return [f': {p}-dark {p}-tod dup 0 = if drop INDEXOF_WALL_HOUR read-mailbox dup 6 < swap 18 >= | else {since} >= then if 1 else 0 then ;']


def seconds_word(p: str, real: str) -> list[str]:
    """: p-look-sod, the second of the day the sky, the lights and the windows show. `real` leaves the real one."""
    return [f': {p}-look-sod {p}-tod dup 0 = if drop {real} else dup {DAWN} = if drop {SECONDS[DAWN]} else dup {DAY} = if drop '
            f'{SECONDS[DAY]} else {DUSK} = if {SECONDS[DUSK]} else {SECONDS[NIGHT]} then then then then ;']


def look_seconds(choice: int, real: float) -> float:
    """What : p-look-sod leaves."""
    return real if choice == LOCAL else float(SECONDS[choice])


def dark(choice: int, hour: int) -> bool:
    """What : p-dark leaves."""
    return hour < 6 or hour >= 18 if choice == LOCAL else DARK[choice]


def light_words(p: str, lights: dict) -> list[str]:
    """lights: light actor -> its five looks, each (r, g, b) or (r, g, b, altitude, bearing) in degrees: the light comes
    down from `altitude` above the horizon and travels toward `bearing` (90 is away from a camera at -y, so 45 lights
    a scene from its left and 135 from its right)."""
    out = [f': {p}-light ( r g b actor -- ) >r {LIGHT_BLUE} r> dup >r write-actor-mailbox {LIGHT_GREEN} r> dup >r write-actor-mailbox '
           f'{LIGHT_RED} r> write-actor-mailbox ;']
    for choice in range(5):
        body = []
        for actor, looks in lights.items():
            assert len(looks) == 5, (actor, looks)
            look = looks[choice]
            assert all(0 <= v <= 1 for v in look[:3]), (actor, CHOICES[choice], look)
            body.append(' '.join(n(v) for v in look[:3]) + f' {actor} {p}-light')
            if len(look) == 5:
                body.append(f'{n(look[3] / 360)} INDEXOF_ROTATION_B {actor} write-actor-mailbox '
                            f'{n(look[4] / 360)} INDEXOF_ROTATION_C {actor} write-actor-mailbox')
        out.append(f': {p}-look-{choice} ' + ' '.join(body) + ' ;')
    return out + [_choose(p, 'lights', 'look')]


def _choose(p: str, name: str, part: str) -> str:
    return (f': {p}-{name} {p}-tod dup 0 = if drop {p}-{part}-0 else dup 1 = if drop {p}-{part}-1 else dup 2 = if drop {p}-{part}-2 '
            f'else 3 = if {p}-{part}-3 else {p}-{part}-4 then then then then ;')


def packed(rgb: tuple) -> int:
    """0xRRGGBB, rounded as the Blender exporter rounds a material's colour, so Local writes the colour the mesh has."""
    r, g, b = (int(min(1.0, v) * 255) for v in rgb)
    return r << 16 | g << 8 | b


def tint_words(p: str, parts: dict, tints: tuple) -> list[str]:
    """For a level whose lights are part of its reading. parts: actor -> the colour of its one material, which must be
    unlit; tints: five (r, g, b) factors, Local (1, 1, 1)."""
    assert tuple(tints[LOCAL]) == (1, 1, 1) and len(tints) == 5
    out = [f': {p}-tint-{k} ' + ' '.join(f'{packed(tuple(c * t for c, t in zip(rgb, tint)))} {FACE_COLOR} {actor} write-actor-mailbox'
                                         for actor, rgb in parts.items()) + ' ;' for k, tint in enumerate(tints)]
    return out + [_choose(p, 'tints', 'tint')]
