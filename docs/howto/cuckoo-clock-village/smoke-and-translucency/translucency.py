"""Smoke, steam, cloud and snow for a cuckoo clock village, and the arithmetic of stacked translucent layers.

The standard is docs/howto/cuckoo-clock-village/smoke-and-translucency.md. Plain Python on the clocks' shared mesh
builder (wflevels/clock_common/clock_mesh.py): no Blender.

    import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/smoke-and-translucency')
    import translucency as TR
    TR.crossed_cards(t.mesh('Smoke0', chimney_top))                   # two crossed cards: Gompa, Yule Lads' Cove
    TR.puff_column(t.mesh('Smoke01', chimney_top))                   # or three spheres

test_translucency.py proves what reproduces a shipped village exactly: the crossed cards and the smoke pose are
Cloudgate Gompa's and, with a wind, Yule Lads' Cove's; the cloud discs and the snow are Gompa's. The puff column is
Yule Lads' Cove's first smoke, replaced by the cards on 2026-12-13.
Cloudgate Gompa builds and moves its smoke, cloud sea and snow by calling it (2026-12-12).
"""
from __future__ import annotations

import math
import random
from typing import Dict, Optional, Tuple

TAU = 2 * math.pi


def sin_rev(x: float) -> float:
    return math.sin(TAU * x)


def cos_rev(x: float) -> float:
    return math.cos(TAU * x)


def frac(x: float) -> float:
    return x - math.floor(x)


def sm(a: float) -> float:
    """The directors' smoothstep (clockexpr `sm`): 0 below 0, 1 above 1, 3u² − 2u³ between."""
    u = min(1.0, max(0.0, a))
    return u * u * (3 - 2 * u)


# ---- opacity arithmetic ---------------------------------------------------------------------------------------------
def effective_opacity(alpha: float, layers: int = 2) -> float:
    """How opaque `layers` overlapping sheets of opacity `alpha` look together (source-over blending): 1 − (1 − α)^n.
    The condo plan's example: one shade sheet drawn twice at 0.32 reads as about 0.54. A double surface on one sheet
    darkens it the same way, which is why a translucent part has exactly one face where it should have one."""
    return 1 - (1 - alpha) ** layers


# ---- chimney smoke --------------------------------------------------------------------------------------------------
PUFFS = ((0.24, 0.24), (0.95, 0.36), (1.7, 0.46))     # example (height, radius); the first meets the chimney top


def puff_column(mesh, puffs=PUFFS, lean: float = 0.12, color: str = 'smoke', segments: int = 7, rings: int = 5):
    """Smoke as a few spheres rising from the chimney top (the actor's origin), leaning downwind by `lean` × height.
    Three spheres on a lit translucent material are one option for a simple smoke column."""
    for z, r in puffs:
        mesh.sphere((lean * z, 0.0, z), r, color, segments=segments, rings=rings)


def crossed_cards(mesh, half_width: float = .8, height: float = 2.2, color: str = 'cloud'):
    """Smoke as two crossed vertical cards from the chimney top (the actor's origin), for a textured wisp that reads
    from any side: 4 triangles instead of a sphere's dozens. Gompa and Yule Lads' Cove: 1.6 × 2.2 m, double-sided, a 128-pixel
    smoke texture with alpha cutout, material opacity 0.82."""
    mesh.face([(-half_width, 0, 0), (half_width, 0, 0), (half_width, 0, height), (-half_width, 0, height)], color)
    mesh.face([(0, -half_width, 0), (0, half_width, 0), (0, half_width, height), (0, -half_width, height)], color)


def smoke_pose(t: float, i: int, base: Tuple[float, float, float], period: float = 9.0, phase_step: float = .31,
               drift: float = 1.6, rise: float = 2.4, peak: float = .75, scale0: float = .5,
               grow: float = 1.2, wind: Optional[float] = None, lean: float = .025, frac=frac, sm=sm,
               sin_rev=sin_rev, cos_rev=cos_rev) -> Dict[str, float]:
    """Cloudgate Gompa's rising puff: over each `period` seconds it drifts `drift` m along x, rises `rise` m and grows
    from `scale0` to `scale0 + grow`, while its opacity (mailbox 3051) eases in over the first fifth and out over the
    last 45 %. Returns x, y, z, opacity and scale (mailboxes 3040 to 3042).
    `wind` is the direction the smoke drifts, in revolutions from +x towards +y: the drift turns that way, and the
    result also has `a` and `b`, the rotations (revolutions) that lean the puff downwind by `lean` for each metre of
    drift. All chimneys share one wind. Yule Lads' Cove turns it once in 300 s (wind = t / 300), a period that divides
    the hour, with a peak opacity of 0.45.
    A timeline that writes its director as expressions passes its own `frac` and `sm` (clockexpr's, with t an
    expression), and with a wind its `sinr` and `cosr`: Gompa's timeline.py does, without a wind, so the director it
    emits is the one it emitted before it called this."""
    u = frac(t / period + i * phase_step)
    x, y, z = base
    pose = {'x': x + drift * u, 'y': y, 'z': z + rise * u,
            'opacity': peak * sm(u * 5) * (1 - sm((u - .55) / .45)),
            'scale': scale0 + grow * u}
    if wind is not None:
        along, across = cos_rev(wind), sin_rev(wind)
        pose.update(x=x + drift * u * along, y=y + drift * u * across,
                    a=-lean * drift * across, b=lean * drift * along)
    return pose


def smoky(second_of_day: float) -> bool:
    """Cloudgate Gompa's smoke hours: mornings 05:00 to 10:00 and evenings 16:00 to 22:00, open intervals."""
    s = second_of_day
    return 18000 < s < 36000 or 57600 < s < 79200


# ---- cloud seas -----------------------------------------------------------------------------------------------------
CLOUD_RADIUS = 140.0     # Gompa's; its 75 m until 2026-12-15 let a raised front view see past the rim


def cloud_disc(mesh, z: float, radius: float = CLOUD_RADIUS, sides: int = 20, color: str = 'cloud'):
    """One flat disc of cloud: a mist layer, the opaque floor under them, or (as an option) one opaque sea.
    Gompa: 20 sides, vertices at half-steps. The rim must lie outside every camera's view."""
    mesh.face([(radius * math.cos(TAU * (k + .5) / sides), radius * math.sin(TAU * (k + .5) / sides), z)
               for k in range(sides)], color)


def cloud_sea(layers, floor_z: float, make_mesh, radius: float = CLOUD_RADIUS):
    """The standard cloud sea: translucent mist discs at the given (z, opacity) over an opaque floor that ends the
    view. `make_mesh(name)` returns a new mesh (a Town's `mesh` with the right visibility cell). Returns the names;
    the layer opacities go on their material. Gompa: two layers at the cloud top and 2.5 m below, 0.42 each; the floor
    6 m under the top."""
    names = []
    for i, (z, _opacity) in enumerate(layers):
        cloud_disc(make_mesh(f'CloudLayer{i}'), z, radius)
        names.append(f'CloudLayer{i}')
    cloud_disc(make_mesh('CloudFloor'), floor_z, radius)
    return names + ['CloudFloor']


# ---- snow -----------------------------------------------------------------------------------------------------------
def snow_group(mesh, rng: random.Random, n: int = 70, x_range=(-47, 58), y_range=(-30, 24), z_range=(0, 4.5),
               half=(.07, .12), color: str = 'snowflake'):
    """One group of flakes, each two crossed upright triangles `half` wide and 1.6 × as tall: small bright specks
    that read from any side. The director moves the whole group (`snow_drop`). Gompa: 8 groups × 70 flakes from one
    generator seeded 41, prelit white."""
    for _ in range(n):
        x, y, z = rng.uniform(*x_range), rng.uniform(*y_range), rng.uniform(*z_range)
        w = rng.uniform(*half)
        mesh.face([(x - w, y, z), (x + w, y, z), (x, y, z + w * 1.6)], color)
        mesh.face([(x, y - w, z), (x, y + w, z), (x, y, z + w * 1.6)], color)


def snow_drop(t: float, g: int, groups: int = 8, top: float = 36.0, fall: float = 40.0, frac=frac,
              sin_rev=sin_rev) -> Tuple[float, float]:
    """Group g's (x offset, z) at time t: it falls `fall` m from `top` over 13, 15.5 or 18 s (by g mod 3), swaying
    3 m on a 17 s period and drifting 8 m downwind per fall. Gompa's numbers. A timeline writing expressions passes
    clockexpr's `frac` and `sinr` (as smoke_pose)."""
    period = 13 + (g % 3) * 2.5
    u = frac(t / period + g / groups)
    return 3.0 * sin_rev(t / 17 + g * .13) - 8.0 * u, top - u * fall
