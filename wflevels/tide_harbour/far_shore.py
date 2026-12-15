"""Tide Harbour's far shore: the quay, the trees, Wat Arun's prang, the temples and the Bangkok skyline.

Plan: docs/plans/2026-12-15-tide-harbour-scenery-fidelity.md. Pure Python, no Blender, so tests can check it.
The scene is composed from the About artwork (docs/plans/2026-11-21-tide-harbour-clock/mahanakhon-concept.png):
recognisable Bangkok shapes put together for the picture, not a survey of what one can see from one place.

Three rules hold for everything here:

* A mesh has at most three colours, because the director can re-colour only slots 0 to 2. Every colour key belongs to
  one actor (ACTORS), and a shape that needs more colours is spread over several actors that share its position.
* Facades are flush panels of different colours (Frame.panel), never a panel floating in front of a wall. Android asks
  EGL for a 16-bit depth buffer; with the near plane at 1 m that resolves about 0.37 m out here, so an overlay
  closer than that flickers. MIN_GAP is the distance the tests hold parallel faces to.
* Faces that no camera position can see are dropped (visible_only): the camera stays inside CAMERA_BOX.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path
from typing import Callable, Dict, List, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "clock_common"))
from clock_mesh import BOX_FACES, Mesh, face_normal  # noqa: E402

RGB = Tuple[float, float, float]
V2 = Tuple[float, float]
V3 = Tuple[float, float, float]
NONE: RGB = (0.0, 0.0, 0.0)

# The lit colour of a window, warm and a little below the harbour houses' own, which are nearer
LAMP: RGB = (0.96, 0.74, 0.40)
CITY_HAZE, FAR_HAZE = 0.14, 0.44                # how far a colour goes towards the horizon's, near towers and far ones

# actor -> its colours: key -> (kind, day colour, lit colour, argument), as parts.MATERIALS. "haze" mixes towards the horizon by its argument.
ACTORS: Dict[str, Dict[str, Tuple[str, RGB, RGB, float]]] = {
    "far_bank": {
        "quay": ("k", (0.79, 0.76, 0.69), NONE, 0.0),
        "quay_dark": ("k", (0.45, 0.40, 0.34), NONE, 0.0),
        "land": ("k", (0.40, 0.54, 0.24), NONE, 0.0),
    },
    "far_trees": {
        "tree_light": ("k", (0.46, 0.64, 0.22), NONE, 0.0),
        "tree": ("k", (0.31, 0.51, 0.18), NONE, 0.0),
        "tree_dark": ("k", (0.18, 0.35, 0.14), NONE, 0.0),
    },
    "far_homes": {
        "home_wall": ("k", (0.90, 0.86, 0.78), NONE, 0.0),
        "home_roof": ("k", (0.74, 0.38, 0.26), NONE, 0.0),
        "far_window": ("lit", (0.40, 0.42, 0.44), LAMP, 0.0),
    },
    "prang": {
        "prang": ("k", (0.88, 0.82, 0.72), NONE, 0.0),
        "prang_band": ("k", (0.68, 0.57, 0.47), NONE, 0.0),
        "prang_gold": ("k", (0.92, 0.70, 0.22), NONE, 0.0),
    },
    "temples": {
        "temple_wall": ("k", (0.97, 0.94, 0.87), NONE, 0.0),
        "temple_roof": ("k", (0.70, 0.25, 0.15), NONE, 0.0),
        "temple_gold": ("k", (0.94, 0.70, 0.20), NONE, 0.0),
    },
    "temple_trim": {
        "roof_green": ("k", (0.16, 0.40, 0.25), NONE, 0.0),
        "temple_door": ("lit", (0.42, 0.20, 0.12), LAMP, 0.0),
        "temple_stone": ("k", (0.80, 0.77, 0.70), NONE, 0.0),
    },
    "skyline": {
        "city": ("haze", (0.40, 0.55, 0.74), NONE, CITY_HAZE),
        "city_pale": ("haze", (0.78, 0.80, 0.82), NONE, CITY_HAZE),
        "city_glass": ("haze", (0.27, 0.42, 0.62), NONE, CITY_HAZE),
    },
    "skyline_lights": {
        "city_lit": ("lit", (0.32, 0.475, 0.68), (0.86, 0.68, 0.42), 0.0),
    },
    "skyline_far": {
        "far_city": ("haze", (0.42, 0.58, 0.82), NONE, FAR_HAZE),
        "far_city_pale": ("haze", (0.62, 0.74, 0.90), NONE, FAR_HAZE),
    },
    "landmarks": {
        "glass": ("haze", (0.21, 0.41, 0.66), NONE, CITY_HAZE),
        "glass_light": ("haze", (0.31, 0.52, 0.76), NONE, CITY_HAZE),
        "dome_gold": ("haze", (0.96, 0.70, 0.18), NONE, CITY_HAZE),
    },
}
ALWAYS = ("far_bank", "far_trees", "far_homes", "prang")                                # part of the bank: no setting hides them
TOGGLED = {"temples": "temples", "temple_trim": "temples", "skyline": "skyline", "skyline_lights": "skyline",
           "skyline_far": "skyline", "landmarks": "skyline"}                           # actor -> its visibility group (timeline.VIS)
MATERIALS = {key: value for keys in ACTORS.values() for key, value in keys.items()}
ACTOR_OF = {key: actor for actor, keys in ACTORS.items() for key in keys}

GROUND = 4.6                                    # the quay's top: above the year's highest water (3.33 m), so nothing stands in the river
QUAY_Y = 84.0                                   # the quay's face
CITY_Y = 100.0                                  # the near towers' fronts
FAR_Y = 108.0                                   # the far towers' fronts: behind the clouds' plane (timeline.CLOUD_Y), and lower than the clouds
HALF_WIDTH = 320.0
MIN_GAP = 0.5                                   # parallel faces closer than this flicker in a 16-bit depth buffer out here
# every camera position (timeline.camera_poses over a day, the board on both sides and off, drift on), with two metres to spare
CAMERA_BOX = ((-32.0, -66.0, 11.0), (28.0, -41.0, 14.0))


class Frame:
    """A place to build at: local coordinates (front towards -y, z = 0 the ground) moved to (x, y, z) and turned about z."""

    def __init__(self, meshes: Dict[str, Mesh], x: float = 0.0, y: float = 0.0, z: float = 0.0, yaw: float = 0.0):
        self.meshes, self.x, self.y, self.z = meshes, x, y, z
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def face(self, points: Sequence[V3], key: str) -> None:
        pts = [(self.x + px * self.c - py * self.s, self.y + px * self.s + py * self.c, self.z + pz) for px, py, pz in points]
        self.meshes[ACTOR_OF[key]].face(pts, key)

    def box(self, lo: V3, hi: V3, key: str, skip: str = "") -> None:
        """A box. `skip` names faces to leave out for a panel to fill: f(ront), b(ack), l(eft), r(ight), t(op), u(nder)."""
        (a, b, c), (x, y, z) = lo, hi
        v = [(a, b, c), (x, b, c), (x, y, c), (a, y, c), (a, b, z), (x, b, z), (x, y, z), (a, y, z)]
        for name, f in zip("utfrbl", BOX_FACES):
            if name not in skip:
                self.face([v[i] for i in f], key)

    def panel(self, p0: V2, p1: V2, us: Sequence[float], zs: Sequence[float], key: Callable[[int, int], str]) -> None:
        """An upright wall from p0 to p1 (its outside to the right of that direction... seen from outside, p0 is at the left),
        cut at the fractions `us` and the heights `zs`; key(i, j) is the colour of column i, row j. Equal neighbours join."""
        at = lambda u: (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        for j in range(len(zs) - 1):
            i = 0
            while i < len(us) - 1:
                k, i1 = key(i, j), i + 1
                while i1 < len(us) - 1 and key(i1, j) == k:
                    i1 += 1
                (xa, ya), (xb, yb) = at(us[i]), at(us[i1])
                self.face([(xa, ya, zs[j]), (xb, yb, zs[j]), (xb, yb, zs[j + 1]), (xa, ya, zs[j + 1])], k)
                i = i1

    def lathe(self, cx: float, cy: float, profile: Sequence[V2], keys: Sequence[str | Tuple[str, ...]], sides: int, phase: float = 0.0,
              plan: Sequence[float] | None = None) -> None:
        """A turned shape about z: `profile` is (radius, height) from the bottom up, `keys` the colour of each ring between two
        of its points, or a tuple of colours that repeats round it. `plan` scales the radius corner by corner (a redented
        square); a radius of 0 closes to a point."""
        colour = lambda k, i=0: keys[k] if isinstance(keys[k], str) else keys[k][i % len(keys[k])]
        def ring(r, z):
            return [(cx + r * (plan[i % len(plan)] if plan else 1.0) * math.cos(phase + math.tau * i / sides),
                     cy + r * (plan[i % len(plan)] if plan else 1.0) * math.sin(phase + math.tau * i / sides), z) for i in range(sides)]
        rings = [ring(r, z) for r, z in profile]
        self.face(list(reversed(rings[0])), colour(0))
        if profile[-1][0] > 0.0:
            self.face(rings[-1], colour(-1))
        for k in range(len(profile) - 1):
            lo, hi, r0, r1 = rings[k], rings[k + 1], profile[k][0], profile[k + 1][0]
            for i in range(sides):
                j = (i + 1) % sides
                if r1 == 0.0:
                    self.face([lo[i], lo[j], hi[i]], colour(k, i))
                elif r0 == 0.0:
                    self.face([lo[i], hi[j], hi[i]], colour(k, i))
                else:
                    self.face([lo[i], lo[j], hi[j], hi[i]], colour(k, i))

    def spike(self, base: V3, half: float, apex: V3, key: str) -> None:
        """A four-sided point: a roof finial (chofa), leaning from its base to its apex."""
        x, y, z = base
        b = [(x - half, y - half, z), (x + half, y - half, z), (x + half, y + half, z), (x - half, y + half, z)]
        self.face(list(reversed(b)), key)
        for i in range(4):
            self.face([b[i], b[(i + 1) % 4], apex], key)


# ---------------------------------------------------------------------------------------------
# Temples
def thai_roof(f: Frame, w: float, ridge: float, eave: float, y0: float, y1: float, ends: str = "fb", skirt: bool = True) -> None:
    """One section of a Thai roof along y, half width `w` at the eaves: a steep upper slope, a step and a flatter skirt, tiled,
    with a green border and gold edges. `ends` says which gables show (f, b): each gets its pediment and finials."""
    h = ridge - eave
    if skirt:
        outline = [(0.0, ridge), (0.56 * w, eave + 0.42 * h), (0.56 * w, eave + 0.36 * h), (w, eave)]
    else:
        outline = [(0.0, ridge), (w, eave)]
    gold, green = 0.45, 0.70
    cuts = [(y0, y0 + gold, "temple_gold")] if "f" in ends else []
    a = cuts[-1][1] if cuts else y0
    if "f" in ends:
        cuts.append((a, a + green, "roof_green"))
        a += green
    tail = [(y1 - gold - green, y1 - gold, "roof_green"), (y1 - gold, y1, "temple_gold")] if "b" in ends else []
    z = tail[0][0] if tail else y1
    if z > a + 0.2:
        cuts.append((a, z, "tile"))
    cuts += tail
    for (a0, z0), (a1, z1) in zip(outline, outline[1:]):
        upright = a0 == a1
        for ya, yb, kind in cuts:
            rows = [(0.0, 1.0, "temple_gold" if upright and kind == "tile" else kind)]
            if kind == "tile" and not upright:
                rows = [(0.0, 0.82, "temple_roof"), (0.82, 1.0, "roof_green")]          # the green eaves
            for t0, t1, key in rows:
                xt, zt, xb, zb = a0 + (a1 - a0) * t0, z0 + (z1 - z0) * t0, a0 + (a1 - a0) * t1, z0 + (z1 - z0) * t1
                right = [(xb, ya, zb), (xb, yb, zb), (xt, yb, zt), (xt, ya, zt)]
                f.face(right, key)
                f.face([(-px, py, pz) for px, py, pz in reversed(right)], key)
    f.face([(-w, y0, eave), (-w, y1, eave), (w, y1, eave), (w, y0, eave)], "roof_green")          # the underside
    inner = [(0.70 * px, eave + 0.70 * (pz - eave)) for px, pz in outline]                        # the pediment inside its gold bargeboards
    for end, y, turn in (("f", y0, 1), ("b", y1, -1)):
        put = lambda pts, key: f.face([(px, y, pz) for px, pz in (pts if turn == 1 else reversed(pts))], key)
        for k in range(len(outline) - 1):
            (a0, z0), (a1, z1), (b0, q0), (b1, q1) = outline[k], outline[k + 1], inner[k], inner[k + 1]
            put([(b1, q1), (a1, z1), (a0, z0), (b0, q0)], "temple_gold")
            put([(-b0, q0), (-a0, z0), (-a1, z1), (-b1, q1)], "temple_gold")
            put([(-b1, q1), (b1, q1), (b0, q0), (-b0, q0)] if b0 else [(-b1, q1), (b1, q1), (0.0, q0)], "roof_green" if k else "temple_roof")
        if end in ends:
            s = -turn
            f.spike((0.0, y + 0.25 * turn, ridge - 0.25), 0.20, (0.0, y + 0.95 * s, ridge + 0.17 * h + 0.9), "temple_gold")
            for sx in (-1.0, 1.0):
                f.spike((sx * (w - 0.35), y + 0.25 * turn, eave), 0.22, (sx * (w + 0.75), y + 0.4 * s, eave + 1.25), "temple_gold")


def hall(f: Frame, w: float, length: float, wall: float, rise: float, sections: int = 3, windows: int = 5) -> None:
    """An ubosot or wihan: white walls with tall windows on a plinth, a columned porch, and a roof of telescoping sections.
    Local front (the gable) faces -y; w is the full width at the eaves, wall the eaves' height, rise the ridge above them."""
    hw, hl = w / 2, length / 2
    body, porch = hw * 0.74, hl * 0.16 + 1.0
    f.box((-hw - 0.6, -hl - 1.2, 0.0), (hw + 0.6, hl + 0.8, 1.1), "temple_stone")
    y0, y1, z0 = -hl + porch, hl - 0.8, 1.1
    us = [0.0] + [v for k in range(windows) for v in ((k + 0.32) / windows, (k + 0.68) / windows)] + [1.0]
    zs = [z0, z0 + 0.22 * (wall - z0), z0 + 0.74 * (wall - z0), wall]
    side = lambda i, j: "temple_door" if j == 1 and i % 2 else "temple_wall"
    f.panel((body, y0), (body, y1), us, zs, side)
    f.panel((-body, y1), (-body, y0), us, zs, side)
    f.panel((body, y1), (-body, y1), [0.0, 1.0], [z0, wall], lambda i, j: "temple_wall")
    f.panel((-body, y0), (body, y0), [0.0, 0.16, 0.30, 0.40, 0.60, 0.70, 0.84, 1.0], [z0, z0 + 0.72 * (wall - z0), wall],
            lambda i, j: "temple_door" if j == 0 and i in (1, 3, 5) else "temple_stone")
    for k in range(4):                                                      # the porch's columns
        cx = -hw * 0.84 + k * hw * 0.56
        f.box((cx - 0.34, -hl + 0.5, z0), (cx + 0.34, -hl + 1.18, wall), "temple_wall")
    # the roof: the middle section is the highest, each section towards the ends a step lower
    step = 0.17 * rise
    reach = [(0.30 + 0.80 * (k + 1) / sections * 0.94) * hl for k in range(sections)] if sections > 1 else [hl * 1.08]
    reach[-1] = hl + 0.9
    for k, r in enumerate(reach):
        drop = k * step
        width = hw * (0.90 + 0.05 * k)
        if k == 0:
            thai_roof(f, width, wall + rise, wall + 0.10, -r, r)
        else:
            inside = reach[k - 1]                                            # it starts where the higher one ends: run under it, the two slopes would flicker
            thai_roof(f, width, wall + rise - drop, wall - 0.22 * k, -r, -inside, "f")
            thai_roof(f, width, wall + rise - drop, wall - 0.22 * k, inside, r, "b")


def sala(f: Frame, w: float, d: float, wall: float = 3.0, rise: float = 2.9) -> None:
    """A riverside pavilion, its long side to the water: posts with shade between them under a tiled roof."""
    us = [0.0, 0.09, 0.30, 0.38, 0.62, 0.70, 0.91, 1.0]
    f.box((-w / 2 - 0.3, -d / 2 - 0.3, 0.0), (w / 2 + 0.3, d / 2 + 0.3, 0.6), "temple_stone")
    key = lambda i, j: "temple_wall" if i % 2 == 0 or j != 1 else "temple_door"
    zs = [0.6, 1.2, wall - 0.5, wall]
    x, y = w / 2, d / 2
    f.panel((-x, -y), (x, -y), us, zs, key)
    f.panel((x, -y), (x, y), [0.0, 0.2, 0.8, 1.0], zs, lambda i, j: "temple_door" if i == 1 and j == 1 else "temple_wall")
    f.panel((x, y), (-x, y), [0.0, 1.0], [0.6, wall], lambda i, j: "temple_wall")
    f.panel((-x, y), (-x, -y), [0.0, 0.2, 0.8, 1.0], zs, lambda i, j: "temple_door" if i == 1 and j == 1 else "temple_wall")
    side = Frame(f.meshes, f.x, f.y, f.z)
    side.c, side.s = -f.s, f.c                                               # a quarter turn: the ridge along the river
    thai_roof(side, d / 2 + 0.9, wall + rise, wall, -w / 2 - 0.8, w / 2 + 0.8)


BELL = [(1.00, 0.00), (1.00, 0.06), (0.84, 0.06), (0.84, 0.13), (0.70, 0.13), (0.70, 0.19), (0.60, 0.21), (0.56, 0.30), (0.49, 0.38), (0.36, 0.45),
        (0.22, 0.49), (0.22, 0.54), (0.15, 0.55), (0.11, 0.66), (0.065, 0.79), (0.03, 0.90), (0.0, 1.00)]


def chedi(f: Frame, r: float, h: float, body: str, spire: str, sides: int = 12) -> None:
    """A bell chedi: round terraces, the bell, its square seat and a ringed spire."""
    profile = [(r * a, h * b) for a, b in BELL]
    keys = [body if b < 0.45 else spire for _a, b in BELL[:-1]]
    f.lathe(0.0, 0.0, profile, keys, sides, phase=math.pi / sides)


def small_chedi(f: Frame, r: float, h: float, body: str, spire: str) -> None:
    profile = [(r, 0.0), (r, 0.14 * h), (0.74 * r, 0.16 * h), (0.66 * r, 0.34 * h), (0.34 * r, 0.47 * h), (0.15 * r, 0.56 * h), (0.0, h)]
    f.lathe(0.0, 0.0, profile, [body, body, body, body, spire, spire], 8, phase=math.pi / 8)


def mondop(f: Frame, w: float, wall: float, h: float) -> None:
    """A square shrine under a stepped pyramid of small roofs and a tall gold spire."""
    q = w / 2
    f.box((-q - 0.7, -q - 0.7, 0.0), (q + 0.7, q + 0.7, 1.2), "temple_stone")
    us, zs = [0.0, 0.12, 0.34, 0.66, 0.88, 1.0], [1.2, 1.2 + 0.70 * (wall - 1.2), wall]
    for p0, p1 in (((-q, -q), (q, -q)), ((q, -q), (q, q)), ((q, q), (-q, q)), ((-q, q), (-q, -q))):
        f.panel(p0, p1, us, zs, lambda i, j: "temple_door" if i == 2 and j == 0 else "temple_gold" if i in (1, 3) and j == 0 else "temple_wall")
    r = (q + 1.0) * math.sqrt(2)
    profile: List[V2] = []
    keys: List[str] = []
    z, tiers = wall, 4
    for k in range(tiers):
        a, b = r * (1 - 0.21 * k), r * (1 - 0.21 * (k + 1)) * 0.94
        dz = (h - wall) * 0.115
        profile += [(a, z), (a - (a - b) * 0.30, z + dz * 0.30), (b, z + dz)]
        keys += ["roof_green", "temple_roof", "temple_gold"]
        z += dz * 1.25
    profile += [(r * 0.15, z), (r * 0.085, z + (h - z) * 0.45), (0.0, h)]
    keys += ["temple_gold", "temple_gold"]
    f.lathe(0.0, 0.0, profile, keys, 4, phase=math.pi / 4)


REDENT = (1.0, 0.94, 1.0, 1.12)                    # a square with its corners stepped back, at 16 sides: the prang's plan


def prang(f: Frame, r: float, h: float, sides: int = 16) -> None:
    """A Khmer-style tower, the corn cob of Wat Arun: rows of niches as bands, a rounded head and a gold finial. r is its foot's radius."""
    shape = [(1.00, 0.00), (1.00, 0.05), (0.90, 0.05), (0.90, 0.13), (0.96, 0.13), (0.96, 0.16), (0.80, 0.16), (0.79, 0.26), (0.86, 0.26), (0.86, 0.29),
             (0.73, 0.29), (0.71, 0.38), (0.76, 0.38), (0.76, 0.41), (0.65, 0.41), (0.63, 0.51), (0.67, 0.51), (0.67, 0.54), (0.56, 0.54), (0.53, 0.64),
             (0.56, 0.64), (0.56, 0.67), (0.45, 0.67), (0.38, 0.77), (0.24, 0.85), (0.08, 0.89), (0.07, 0.94), (0.0, 1.00)]
    niches = ("prang", "prang", "prang_band", "prang") if sides == 16 else ("prang", "prang_band")      # a darker niche in the middle of each side
    keys = []
    for (a, za), (b, zb) in zip(shape, shape[1:]):
        keys.append("prang_gold" if zb > 0.87 else "prang_band" if zb - za < 0.04 else niches if zb - za > 0.06 else "prang")
    plan = [REDENT[i % 4] for i in range(sides)] if sides == 16 else None
    f.lathe(0.0, 0.0, [(r * a, h * b) for a, b in shape], keys, sides, phase=math.pi / 4 - 3 * math.tau / 16 if plan else math.pi / sides, plan=plan)


def wat_arun(f: Frame) -> None:
    """The central prang on its steep terraces, four smaller ones at the corners and the stair up the front."""
    z = 0.0
    for k, (half, dz) in enumerate(((10.2, 2.6), (8.4, 3.2), (6.6, 3.2), (5.2, 2.6))):
        q = half * math.sqrt(2)
        f.lathe(0.0, 0.0, [(q, z), (q * 0.965, z + dz * 0.78), (q, z + dz * 0.78), (q, z + dz)], ["prang", "prang_band", "prang_band"], 4, phase=math.pi / 4)
        z += dz
    for k in range(4):                                                      # the stair, standing clear of the terraces
        f.box((-1.0, -11.6 + 1.85 * k, 2.9 * k), (1.0, -9.0 + 1.85 * k, 2.9 * (k + 1)), "prang_band")
    prang(Frame(f.meshes, f.x, f.y, f.z + z), 4.6, 22.6)
    for dx, dy, h in ((-14.2, 1.6, 17.6), (14.2, 1.6, 17.6), (-18.6, 4.4, 10.5), (18.6, 4.4, 10.5)):
        g = Frame(f.meshes, f.x + dx, f.y + dy, f.z)
        half = 3.0 * h / 17.6
        g.box((-half, -half, 0.0), (half, half, half), "prang")
        prang(Frame(f.meshes, g.x, g.y, f.z + half), 0.9 * half, h, sides=8)


# ---------------------------------------------------------------------------------------------
# The bank
def crown_of(f: Frame, x: float, y: float, foot: float, r: float, h: float, rng: random.Random, sides: int) -> None:
    c = h - foot
    if r < 2.0:                                                             # a bush: fewer rings
        f.lathe(x, y, [(0.8 * r, foot), (1.0 * r, foot + 0.34 * c), (0.0, h)], ["tree_dark", ("tree_light", "tree")], sides, phase=rng.uniform(0.0, math.tau))
        return
    f.lathe(x, y, [(0.62 * r, foot), (1.0 * r, foot + 0.30 * c), (0.86 * r, foot + 0.64 * c), (0.45 * r, foot + 0.92 * c), (0.0, h)],
            ["tree_dark", "tree", ("tree_light", "tree_light", "tree"), "tree_light"], sides, phase=rng.uniform(0.0, math.tau),
            plan=[rng.uniform(0.84, 1.14) for _ in range(sides)])


def tree(f: Frame, r: float, h: float, rng: random.Random, sides: int = 7) -> None:
    """A round crown, light above and dark beneath, on a short trunk; a larger tree has a second, lower lobe."""
    foot = (0.10 if r < 2.0 else 0.22) * h
    if r >= 2.0:
        f.box((-0.25, -0.25, 0.0), (0.25, 0.25, foot + 0.3), "tree_dark")
        s = rng.choice((-1.0, 1.0))
        crown_of(f, 0.72 * r * s, -0.25 * r, 0.8 * foot, 0.68 * r, 0.74 * h, rng, 6)
    crown_of(f, 0.0, 0.0, foot, r, h, rng, sides)


def house(f: Frame, w: float, d: float, wall: float, rise: float, windows: int) -> None:
    """A low town building behind the trees, its ridge along the river."""
    x, y = w / 2, d / 2
    us = [0.0] + [v for k in range(windows) for v in ((k + 0.28) / windows, (k + 0.72) / windows)] + [1.0]
    rows = max(1, int(wall / 3.0))
    zs = [0.0] + [v for k in range(rows) for v in ((k + 0.35) * wall / rows, (k + 0.78) * wall / rows)] + [wall]
    f.panel((-x, -y), (x, -y), us, zs, lambda i, j: "far_window" if i % 2 and j % 2 else "home_wall")
    f.box((-x, -y, 0.0), (x, y, wall), "home_wall", skip="ft")
    e = 0.5
    f.face([(-x - e, -y - e, wall), (x + e, -y - e, wall), (x + e, 0.0, wall + rise), (-x - e, 0.0, wall + rise)], "home_roof")
    f.face([(x + e, y + e, wall), (-x - e, y + e, wall), (-x - e, 0.0, wall + rise), (x + e, 0.0, wall + rise)], "home_roof")
    f.face([(x + e, -y - e, wall), (x + e, y + e, wall), (x + e, 0.0, wall + rise)], "home_wall")
    f.face([(-x - e, y + e, wall), (-x - e, -y - e, wall), (-x - e, 0.0, wall + rise)], "home_wall")
    f.face([(-x - e, y + e, wall), (x + e, y + e, wall), (x + e, -y - e, wall), (-x - e, -y - e, wall)], "home_roof")


def jetty(f: Frame, w: float, reach: float) -> None:
    """A landing in front of the quay: a deck on posts that go down into the river. Local origin: the quay's top edge."""
    f.box((-w / 2, -reach, -0.75), (w / 2, 0.0, -0.35), "quay_dark")
    n = max(2, int(w / 3.2))
    for k in range(n + 1):
        x = -w / 2 + 0.2 + k * (w - 0.4) / n
        f.box((x - 0.2, -reach - 0.6, -GROUND - 1.5), (x + 0.2, -reach - 0.2, 0.7), "quay_dark")


def bank(meshes: Dict[str, Mesh]) -> None:
    f = Frame(meshes)
    w = HALF_WIDTH
    f.panel((-w, QUAY_Y), (w, QUAY_Y), [0.0, 1.0], [-1.5, 3.1, GROUND - 0.35, GROUND], lambda i, j: ("quay_dark", "quay", "quay")[j])
    f.face([(-w, QUAY_Y, GROUND), (w, QUAY_Y, GROUND), (w, QUAY_Y + 1.6, GROUND), (-w, QUAY_Y + 1.6, GROUND)], "quay")
    f.face([(-w, QUAY_Y + 1.6, GROUND), (w, QUAY_Y + 1.6, GROUND), (w, 116.0, GROUND), (-w, 116.0, GROUND)], "land")
    n = int(2 * w / 8.0)                                                  # the balustrade: white, with a stone pier every eight metres
    us = [v for k in range(n) for v in (k / n, (k + 0.82) / n)] + [1.0]
    f.panel((-w, QUAY_Y + 0.7), (w, QUAY_Y + 0.7), us, [GROUND, GROUND + 0.95], lambda i, j: "quay" if i % 2 else "home_wall")
    f.box((-w, QUAY_Y + 0.7, GROUND), (w, QUAY_Y + 1.3, GROUND + 0.95), "home_wall", skip="f")


# ---------------------------------------------------------------------------------------------
# The city
def tower(f: Frame, w: float, d: float, h: float, style: str, wall: str, rng: random.Random, floors: int = 0) -> None:
    """One high-rise. `bands`: ribbon windows; `fins`: upright strips; `grid`: separate windows. A few windows are lit at night."""
    x, floors = w / 2, floors or max(4, int(h / 3.4))
    glass = lambda: "city_lit" if rng.random() < 0.20 else "city_glass"
    if style == "fins":
        n = max(3, int(w / 2.4))
        us = [v for k in range(n) for v in (k / n, (k + 0.55) / n)] + [1.0]
        zs = [0.0, 0.10 * h] + [0.10 * h + (0.84 * h) * k / 5 for k in range(1, 6)] + [h]
        cells = {(i, j): glass() for i in range(len(us)) for j in range(len(zs))}
        front = lambda i, j: wall if i % 2 == 0 or j in (0, len(zs) - 2) else cells[(i, j)]
    else:
        zs = [0.0] + [v for k in range(floors) for v in ((k + 0.42) * h / (floors + 0.4), (k + 1.0) * h / (floors + 0.4))] + [h]
        n = max(3, int(w / 2.2)) if style == "grid" else 4
        us = [0.0] + [v for k in range(n) for v in ((k + 0.22) / n, (k + 0.82) / n)] + [1.0] if style == "grid" else [k / n for k in range(n + 1)]
        cells = {(i, j): glass() for i in range(len(us)) for j in range(len(zs))}
        front = lambda i, j: wall if j % 2 == 0 or (style == "grid" and i % 2 == 0) else cells[(i, j)]
    f.panel((-x, 0.0), (x, 0.0), us, zs, front)
    sides = lambda i, j: wall if j % 2 == 0 else "city_glass"
    coarse = [0.0] + [v for k in range(5) for v in ((k + 0.45) * h / 5.2, (k + 1.0) * h / 5.2)] + [h]
    f.panel((x, 0.0), (x, d), [0.0, 1.0], coarse, sides)
    f.panel((-x, d), (-x, 0.0), [0.0, 1.0], coarse, sides)
    f.box((-x, 0.0, 0.0), (x, d, h), wall, skip="flr")


def crown(f: Frame, w: float, d: float, z: float, kind: int, wall: str) -> None:
    """What stands on a tower's roof: a plant room, a stepped top with a mast, or nothing."""
    if kind == 1:
        f.box((-w * 0.30, 0.8, z), (w * 0.22, d - 0.8, z + 1.9), wall)
    elif kind == 2:
        f.box((-w * 0.34, 0.7, z), (w * 0.34, d - 0.7, z + 2.2), wall)
        f.box((-w * 0.20, 1.2, z + 2.2), (w * 0.20, d - 1.2, z + 4.0), wall)
        f.spike((0.0, d / 2, z + 4.0), 0.35, (0.0, d / 2, z + 10.0), wall)


def greedy(cells: Dict[Tuple[int, int], str]) -> List[Tuple[int, int, int, int, str]]:
    """Rectangles (i0, j0, i1, j1, colour) covering same-coloured cells."""
    left, out = dict(cells), []
    for i, j in sorted(cells, key=lambda c: (c[1], c[0])):
        if (i, j) not in left:
            continue
        key, i1, j1 = left[(i, j)], i + 1, j + 1
        while left.get((i1, j)) == key:
            i1 += 1
        while all(left.get((k, j1)) == key for k in range(i, i1)):
            j1 += 1
        for a in range(i, i1):
            for b in range(j, j1):
                del left[(a, b)]
        out.append((i, j, i1, j1, key))
    return out


MAHANAKHON = (-50.0, CITY_Y - 2.4)
MAHANAKHON_TOP = 51.0                             # metres above the ground: the tallest thing on the shore, as in the artwork


def mahanakhon(f: Frame) -> None:
    """King Power Mahanakhon: a square glass tower with a band of cut-away pixels winding down round it."""
    nx, ny, nz = 8, 4, 30
    ux, uy, uz = 11.6 / nx, 7.0 / ny, MAHANAKHON_TOP / nz
    rng = random.Random(77)
    solid = {(i, j, k) for i in range(nx) for j in range(ny) for k in range(nz)}
    for top, bottom in ((0.87, 0.56), (0.37, 0.07)):                          # the two passes over the front: high at the right, low at the left
        for i in range(nx):
            mid = (bottom + (top - bottom) * i / (nx - 1)) * nz
            up, down = mid + rng.choice((0.6, 1.4, 2.2)), mid - rng.choice((0.8, 1.6, 2.6))
            for k in range(nz):
                if down <= k <= up:
                    solid.discard((i, 0, k))
                    if down + 1 <= k <= up - 1 or i in (0, nx - 1):
                        solid.discard((i, 1, k))
    for k in range(nz):                                                      # where the band turns the corners, both edges are bitten
        if 0.80 * nz <= k <= 0.92 * nz or 0.30 * nz <= k <= 0.42 * nz:
            for j in range(ny):
                if rng.random() < 0.62:
                    solid.discard((nx - 1, j, k))
        if 0.50 * nz <= k <= 0.60 * nz or 0.03 * nz <= k <= 0.10 * nz:
            for j in range(ny):
                if rng.random() < 0.55:
                    solid.discard((0, j, k))
    for i in range(nx):                                                      # the stepped top
        if i < 3:
            for j in range(ny):
                solid.discard((i, j, nz - 1))
    x0 = -nx * ux / 2
    tone = lambda i, k: "glass_light" if k % 3 == 2 else "glass"                 # the curtain wall's floors
    lit = {(i, k) for i in range(nx) for k in range(nz) if rng.random() < 0.10}
    for j in range(ny):
        front = {(i, k): ("city_lit" if (i, k) in lit else tone(i, k)) if j == 0 else "glass_light" for (i, jj, k) in solid if jj == j and (i, j - 1, k) not in solid}
        for i0, k0, i1, k1, key in greedy(front):
            f.face([(x0 + i0 * ux, j * uy, k0 * uz), (x0 + i1 * ux, j * uy, k0 * uz), (x0 + i1 * ux, j * uy, k1 * uz), (x0 + i0 * ux, j * uy, k1 * uz)], key)
    for i in range(nx):
        for s in (-1, 1):
            wall = {(j, k): "glass" for (ii, j, k) in solid if ii == i and (i + s, j, k) not in solid}
            x = x0 + (i + (s > 0)) * ux
            for j0, k0, j1, k1, key in greedy(wall):
                pts = [(x, j0 * uy, k0 * uz), (x, j1 * uy, k0 * uz), (x, j1 * uy, k1 * uz), (x, j0 * uy, k1 * uz)]
                f.face(pts if s > 0 else pts[::-1], key)
    for k in range(nz):
        for s in (-1, 1):
            flat = {(i, j): "glass_light" for (i, j, kk) in solid if kk == k and (i, j, k + s) not in solid}
            z = (k + (s > 0)) * uz
            for i0, j0, i1, j1, key in greedy(flat):
                pts = [(x0 + i0 * ux, j0 * uy, z), (x0 + i1 * ux, j0 * uy, z), (x0 + i1 * ux, j1 * uy, z), (x0 + i0 * ux, j1 * uy, z)]
                f.face(pts if s > 0 else pts[::-1], key)
    f.face([(x0, ny * uy, 0.0), (x0, ny * uy, 0.1), (x0 + 0.1, ny * uy, 0.0)], "glass")


def state_tower(f: Frame, rng: random.Random) -> None:
    """Broad shoulders, upright piers and the gold dome."""
    tower(Frame(f.meshes, f.x - 5.6, f.y + 0.9, f.z), 5.6, 3.6, 20.5, "bands", "city", rng)
    tower(Frame(f.meshes, f.x + 5.6, f.y + 0.9, f.z), 5.6, 3.6, 22.5, "bands", "city", rng)
    tower(f, 9.0, 4.6, 26.5, "fins", "city_pale", rng)
    f.box((-3.2, 0.8, 26.5), (3.2, 4.2, 28.3), "city_pale")
    f.lathe(0.0, 2.5, [(2.5, 28.3), (2.5, 29.0), (2.75, 29.6), (2.5, 30.9), (1.7, 32.0), (0.5, 32.7), (0.18, 33.2), (0.0, 34.6)],
            ["city_pale"] + ["dome_gold"] * 6, 12)


def rama_viii(f: Frame) -> None:
    """The bridge's one gold pylon, its deck and the fan of stays."""
    deck, top = 6.2, 27.5
    f.box((-34.0, 1.0, deck - 0.9), (46.0, 3.0, deck), "city_pale")
    for s in (-1, 1):                                                        # two legs that meet under the mast
        a, b = (s * 3.4, 0.0), (s * 0.55, 15.5)
        lo, hi = [(a[0] - 0.62, 0.0), (a[0] + 0.62, 0.0)], [(b[0] - 0.55, b[1]), (b[0] + 0.55, b[1])]
        front = [lo[0], lo[1], hi[1], hi[0]]
        f.face([(x, 0.3, z) for x, z in front], "dome_gold")
        f.face([(x, 2.8, z) for x, z in reversed(front)], "dome_gold")
        f.face([(lo[1][0], 0.3, 0.0), (lo[1][0], 2.8, 0.0), (hi[1][0], 2.8, b[1]), (hi[1][0], 0.3, b[1])], "dome_gold")
        f.face([(lo[0][0], 2.8, 0.0), (lo[0][0], 0.3, 0.0), (hi[0][0], 0.3, b[1]), (hi[0][0], 2.8, b[1])], "dome_gold")
    f.lathe(0.0, 2.0, [(1.35, 15.0), (0.95, top - 2.0), (0.6, top - 1.0), (0.0, top)], ["dome_gold"] * 3, 4, phase=math.pi / 4)
    half = 0.12
    for k in range(8):                                                       # the stays: flat strips facing the river
        z = 17.0 + 1.05 * k
        for s in (-1, 1):
            x = s * (8.0 + 3.3 * k)
            n = math.hypot(x, z - deck)
            dx, dz = half * (z - deck) / n, half * abs(x) / n
            strip = [(x - s * dx, deck - dz), (x + s * dx, deck + dz), (0.0 + s * dx, z + dz), (0.0 - s * dx, z - dz)]
            pts = [(px, 1.8, pz) for px, pz in strip]
            f.face(pts if face_normal(pts)[1] < 0 else pts[::-1], "city_pale")


BRIDGE = (66.0, 94.8)
LANDMARK_GAPS = ((-59.0, -41.0), (18.0, 42.0), (54.0, 78.0))         # where Mahanakhon, State Tower and the bridge's pylon stand clear


def city(meshes: Dict[str, Mesh]) -> None:
    rng = random.Random(2026)
    x, i = -HALF_WIDTH + 8.0, 0
    while x < HALF_WIDTH - 8.0:                                             # the near towers
        w = rng.uniform(6.5, 10.5)
        h = rng.choice((10.0, 12.0, 14.0, 17.0, 19.0, 23.0, 27.0)) + rng.uniform(-1.0, 1.0)
        mid = x + w / 2
        if not any(a - w / 2 < mid < b + w / 2 for a, b in LANDMARK_GAPS):
            style = ("bands", "grid", "fins")[i % 3]
            wall = "city_pale" if rng.random() < 0.42 else "city"
            f = Frame(meshes, mid, CITY_Y + rng.uniform(0.0, 0.9), GROUND)
            d = rng.uniform(3.2, 3.9)
            tower(f, w, d, h, style, wall, rng)
            crown(f, w, d, h, (0, 1, 2, 1, 0)[i % 5] if h > 12 else 0, wall)
            i += 1
        x += w + rng.uniform(1.0, 6.0)
    x = -HALF_WIDTH + 2.0
    while x < HALF_WIDTH - 10.0:                                            # the far layer: plain silhouettes in the haze, nearly a wall of them
        w = rng.uniform(5.0, 11.0)
        h = rng.choice((8.0, 10.0, 12.0, 14.0, 17.0, 19.0)) + rng.uniform(-1.0, 1.0)
        key = "far_city" if rng.random() < 0.55 else "far_city_pale"
        Frame(meshes, x, FAR_Y + rng.uniform(0.0, 1.2), GROUND).box((0.0, 0.0, 0.0), (w, 2.4, h), key)
        if h > 17.0:
            Frame(meshes, x, FAR_Y + 0.8, GROUND).box((w * 0.3, 0.0, h), (w * 0.6, 1.4, h + 2.6), key)
        x += w + rng.choice((0.0, 0.8, 2.5, 4.5))
    mahanakhon(Frame(meshes, MAHANAKHON[0], MAHANAKHON[1], GROUND))
    state_tower(Frame(meshes, 30.0, CITY_Y - 0.6, GROUND), rng)
    rama_viii(Frame(meshes, *BRIDGE, GROUND))                             # in front of the town and the towers, so its stays do not flicker against them


# ---------------------------------------------------------------------------------------------
# The composition. x along the shore, y into the picture; a negative yaw turns a hall's gable to the left
HALLS = (  # (x, y, turn, width, length, wall, rise, sections, windows); turn: how far the gable faces away from the river's middle, so
    #          that gable and long side both show from either place the camera stands at
    (-69.0, 92.4, -40.0, 12.8, 19.0, 6.0, 9.4, 3, 6),                       # the left wihan of the artwork
    (-31.0, 91.2, -42.0, 12.4, 17.0, 6.2, 9.8, 3, 5),                       # the ubosot in front of the prang
    (31.5, 93.0, 40.0, 7.6, 11.0, 4.6, 5.6, 2, 3),
    (106.0, 92.2, 42.0, 12.4, 18.0, 6.0, 9.2, 3, 6),                        # the right wihan
    (-118.0, 93.0, -42.0, 10.5, 15.0, 5.2, 7.6, 3, 5),
    (-171.0, 92.4, 40.0, 12.4, 18.0, 6.0, 9.0, 3, 6),
    (-226.0, 92.8, -40.0, 10.0, 15.0, 5.2, 7.4, 2, 4),
    (-283.0, 92.6, 36.0, 12.0, 17.0, 5.8, 8.8, 3, 5),
    (160.0, 93.0, -40.0, 10.0, 14.0, 5.2, 7.4, 3, 4),
    (212.0, 92.6, 42.0, 12.4, 18.0, 6.0, 9.2, 3, 6),
    (268.0, 92.8, -38.0, 10.4, 15.0, 5.4, 7.8, 2, 4),
)
CHEDIS = (  # (x, y, radius, height, bell, spire); radius under 3: a small one
    (46.0, 93.0, 7.4, 24.0, "temple_gold", "temple_gold"),                  # the artwork's golden chedi
    (56.5, 91.0, 2.3, 11.5, "temple_wall", "temple_gold"), (25.5, 91.5, 2.0, 10.0, "temple_wall", "temple_gold"),
    (-88.0, 92.0, 2.4, 12.5, "temple_wall", "temple_gold"), (-93.5, 93.5, 2.0, 10.0, "temple_wall", "temple_gold"),
    (-136.0, 93.5, 5.6, 19.0, "temple_wall", "temple_gold"),
    (-190.0, 92.0, 2.4, 12.0, "temple_gold", "temple_gold"), (-196.0, 93.0, 2.2, 10.5, "temple_gold", "temple_gold"),
    (-252.0, 93.5, 6.2, 21.0, "temple_gold", "temple_gold"),
    (134.0, 93.0, 5.8, 20.0, "temple_wall", "temple_gold"), (143.5, 91.0, 2.2, 11.0, "temple_wall", "temple_gold"),
    (184.0, 92.0, 2.4, 12.5, "temple_gold", "temple_gold"), (240.0, 93.5, 6.0, 20.5, "temple_gold", "temple_gold"),
    (292.0, 92.5, 2.4, 12.0, "temple_wall", "temple_gold"),
)
MONDOPS = ((80.0, 92.5, 7.0, 5.6, 21.0), (-101.5, 93.0, 6.4, 5.2, 18.5), (-207.0, 93.0, 6.4, 5.2, 19.0), (192.5, 93.0, 6.6, 5.2, 19.5))
SALAS = (  # (x, width)
    (-82.5, 9.6), (-50.0, 9.0), (9.0, 8.4), (37.0, 7.4), (55.5, 9.0), (93.0, 7.6), (119.0, 9.0), (-106.0, 7.4),
    (-156.0, 7.6), (-200.0, 8.8), (-240.0, 8.4), (-266.0, 7.6), (149.0, 7.8), (174.0, 8.6), (226.0, 8.6), (283.0, 8.4),
)
JETTIES = ((-58.0, 11.0, 4.6), (2.0, 9.0, 4.2), (62.0, 12.0, 4.6), (-112.0, 10.0, 4.2), (-196.0, 11.0, 4.6), (-254.0, 9.0, 4.2), (126.0, 11.0, 4.4), (186.0, 9.0, 4.4), (244.0, 11.0, 4.4))
PRANG = (-10.0, 95.5)


def footprints() -> List[Tuple[float, float, float]]:
    """(x, y, radius) of everything a tree must not grow through."""
    out = [(x, y, 0.5 * max(w, length) * 0.94) for x, y, _a, w, length, *_rest in HALLS]
    out += [(x, y, r + 0.4) for x, y, r, *_rest in CHEDIS] + [(x, y, w * 0.75) for x, y, w, *_rest in MONDOPS]
    out += [(x, 87.6, w * 0.56) for x, w in SALAS]
    out += [(BRIDGE[0] + dx, BRIDGE[1] + 1.5, 1.6) for dx in (-3.4, 3.4)]                             # the pylon's legs
    out += [(PRANG[0], PRANG[1] - 3.0, 12.0), (PRANG[0] - 14.2, PRANG[1], 4.0), (PRANG[0] + 14.2, PRANG[1], 4.0)]
    return out


def temples(meshes: Dict[str, Mesh]) -> None:
    for x, y, turn, w, length, wall, rise, sections, windows in HALLS:
        yaw = turn + math.degrees(math.atan2(-2.0 - x, y + 55.0))
        hall(Frame(meshes, x, y, GROUND, yaw), w, length, wall, rise, sections, windows)
    for x, y, r, h, bell, spire in CHEDIS:
        (chedi if r > 3.0 else small_chedi)(Frame(meshes, x, y, GROUND), r, h, bell, spire)
    for x, y, w, wall, h in MONDOPS:
        mondop(Frame(meshes, x, y, GROUND), w, wall, h)
    for x, w in SALAS:
        sala(Frame(meshes, x, 87.6, GROUND), w, 3.8)


def greenery(meshes: Dict[str, Mesh]) -> None:
    rng = random.Random(5)
    taken = footprints()
    clear = lambda x, y, r: all(math.hypot(x - a, (y - b) * 1.2) > r * 0.72 + c for a, b, c in taken)
    for y, step, small, large in ((87.0, 4.6, 1.3, 2.3), (90.6, 5.4, 2.4, 3.7), (95.6, 5.6, 3.6, 5.0)):      # bushes at the quay, trees between, a tall row behind
        x = -HALF_WIDTH + 4.0
        while x < HALF_WIDTH - 4.0:
            r = rng.uniform(small, large)
            if clear(x, y, r):
                tree(Frame(meshes, x, y + rng.uniform(-0.5, 0.5), GROUND), r, r * (rng.uniform(1.5, 1.9) if r < 2.0 else rng.uniform(1.9, 2.5)), rng, 7 if r > 2.4 else 6)
            x += step * rng.uniform(0.75, 1.5)


def town(meshes: Dict[str, Mesh]) -> None:
    rng = random.Random(8)
    x = -HALF_WIDTH + 4.0
    while x < HALF_WIDTH - 12.0:
        w = rng.uniform(6.0, 11.0)
        house(Frame(meshes, x + w / 2, 98.4, GROUND), w, 2.6, rng.choice((4.0, 6.2, 6.6, 8.4)), rng.uniform(1.0, 1.9), int(w / 2.4))
        x += w + rng.uniform(0.8, 6.0)


def solids() -> Dict[str, Mesh]:
    """Every far-shore actor, whole."""
    meshes = {name: Mesh(name) for name in ACTORS}
    bank(meshes)
    for x, w, reach in JETTIES:
        jetty(Frame(meshes, x, QUAY_Y, GROUND), w, reach)
    town(meshes)
    greenery(meshes)
    wat_arun(Frame(meshes, PRANG[0], PRANG[1], GROUND))
    temples(meshes)
    city(meshes)
    return meshes


def can_be_seen(points: Sequence[V3]) -> bool:
    """Whether a face turns its front to some camera position in CAMERA_BOX. The test is linear in the camera's position, so the
    box's corners decide it for every point inside."""
    n, p = face_normal(points), points[0]
    return any(n[0] * (cx - p[0]) + n[1] * (cy - p[1]) + n[2] * (cz - p[2]) > 1e-9
               for cx in (CAMERA_BOX[0][0], CAMERA_BOX[1][0]) for cy in (CAMERA_BOX[0][1], CAMERA_BOX[1][1]) for cz in (CAMERA_BOX[0][2], CAMERA_BOX[1][2]))


def visible_only(mesh: Mesh) -> Mesh:
    out = Mesh(mesh.name)
    for f, key in zip(mesh.faces, mesh.colors):
        points = [mesh.vertices[i] for i in f]
        if can_be_seen(points):
            out.face(points, key)
    return out


_BUILT: Dict[str, Mesh] = {}


def meshes() -> Dict[str, Mesh]:
    """Every far-shore actor as the level holds it: without the faces nobody can see. Built once; callers must not change them."""
    if not _BUILT:
        _BUILT.update({name: visible_only(mesh) for name, mesh in solids().items()})
    return _BUILT
