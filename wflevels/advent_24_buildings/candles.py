"""The Advent village's trees, its forest and the candles on them (plan docs/plans/2026-12-04-advent-candles-and-time-of-day.md).

Pure Python, so it is tested without Blender (tests/test_advent_candles.py). blender_create_advent_24_buildings.py draws every
tree from the tables here, so a candle always stands on the branch it was computed for:

* HERO_FIRS: the small firs at the ends of the three terraces and on the near bank (three stacked cones each), and the finale tree;
* forest(): about FOREST_COUNT firs planted on the back shelf, behind the back row of buildings (a seeded Poisson-disc fill);
* candles(): where the candles stand, 6 on each hero tree and CANDLES_PER_FOREST_TREE on the forest trees chosen to carry them;
* stick_faces(), flame_faces(): the geometry. Every stick of the level is one mesh; the flames are FLAME_CLASSES + 1 classes of
  two poses each (layout.FLAME0), and the director shows one pose of each class at a time, so the flames flicker.
"""
from __future__ import annotations

import functools
import math
import random
from typing import List, Tuple

import layout as L

Vec = Tuple[float, float, float]
Face = Tuple[Vec, ...]

# ---------------------------------------------------------------- the hero trees
# (dz, radius, height) of each stacked cone, from the tree's base; the cone is widest at dz and comes to a point at dz + height.
TERRACE_TIERS = ((.55, 1.5, 1.8), (1.4, 1.15, 1.8), (2.2, .8, 1.8))
BANK_TIERS = ((.5, 1.6, 1.9), (1.4, 1.25, 1.9), (2.3, .9, 1.9))
FINALE_TIERS = ((-1.0 + 2.0, 3.8, 4.5), (2.2 + 2.0, 2.9, 4.0), (5.2 + 2.0, 1.9, 3.4))   # relative to the finale tree's base at z = -2.0
BANK_XY = ((-26, -19.0), (-22, -24.5), (-16.5, -18.5), (-10.5, -23.0), (-4.5, -18.0), (8.5, -20.5), (27.0, -19.0), (30.5, -24.0),
           (-32, -17.5), (35, -18.0))
BANK_Z = -2.0
FINALE_XY, FINALE_Z = (0.0, -6.0), -2.0
TERRACE_END_X = (-45.5, 45.5)


def hero_firs() -> List[dict]:
    """Every hero tree: kind 'terrace' or 'bank' or 'finale', its base (x, y, z) and its cone tiers."""
    out: List[dict] = []
    for y, z in L.ROWS:
        for x in TERRACE_END_X:
            out.append({'kind': 'terrace', 'base': (x, y + 1.4, z), 'tiers': TERRACE_TIERS})
    for x, y in BANK_XY:
        out.append({'kind': 'bank', 'base': (x, y, BANK_Z), 'tiers': BANK_TIERS})
    out.append({'kind': 'finale', 'base': (*FINALE_XY, FINALE_Z), 'tiers': FINALE_TIERS})
    return out


HERO_FIRS = hero_firs()
HERO_CANDLES = 6
FINALE_CANDLES = 10

# ---------------------------------------------------------------- the forest
FOREST_COUNT, FOREST_SEED = 280, 31
FOREST_X = 56.0                         # the shelf is 120 m wide; the forest keeps 4 m off its ends
FOREST_Y0 = L.ROWS[0][0] + 5.0          # starts 2 m behind the back row's deepest building (the back wall is at y + 3)
FOREST_Y1 = 78.0                        # the shelf's back edge is y = 80
FOREST_SPACING = 3.6                    # metres between trunks, at least
FOREST_NEAR = 30                        # the nearest this many are two-tier firs, the rest one cone
CANDLES_PER_FOREST_TREE = 3
FOREST_CANDLE_TREES = 24
CANDLES_PER_MANY_TREE = 2                              # Candles on every forest tree: this many flames on each of the forest's firs (flame only, no stick)
GLOW_W = 0.38                                            # a forest flame's width (m): bigger than a real one, for it is seen from 30 to 80 m
GLOW_POSES = ((0.65, 0.05), (0.48, -0.05))                # (height, lean in x) of pose 1 (tall) and pose 2 (short): a vertical diamond facing the front
BASE_Z = L.ROWS[0][1]                   # the back shelf's snow


FOREST_HIDDEN = (1,)     # of a forest tree's six sides, the one that faces straight back: no camera of the level gets behind the houses, let alone the trees


@functools.lru_cache(maxsize=None)
def forest(count: int = FOREST_COUNT, seed: int = FOREST_SEED) -> List[dict]:
    """Planted firs on the back shelf: dicts with base (x, y, z), scale s, two_tier (the nearest ones) and index. Seeded dart
    throwing, so a level always grows the same forest; a fir never stands within FOREST_SPACING of another or inside the
    hero firs at the shelf's ends."""
    rng = random.Random(seed)
    placed: List[Tuple[float, float]] = [(x, L.ROWS[0][0] + 1.4) for x in TERRACE_END_X]
    trees: List[Tuple[float, float]] = []
    tries = 0
    while len(trees) < count and tries < 200000:
        tries += 1
        x, y = rng.uniform(-FOREST_X, FOREST_X), rng.uniform(FOREST_Y0, FOREST_Y1)
        if all((x - px) ** 2 + (y - py) ** 2 >= FOREST_SPACING ** 2 for px, py in placed):
            placed.append((x, y))
            trees.append((x, y))
    trees.sort(key=lambda p: (p[1], p[0]))
    out = []
    for i, (x, y) in enumerate(trees):
        depth = (y - FOREST_Y0) / (FOREST_Y1 - FOREST_Y0)
        s = (0.9 + 0.9 * depth) * rng.uniform(0.85, 1.15)           # the far trees are drawn larger so they still read
        out.append({'index': i, 'base': (x, y, BASE_Z), 'scale': s, 'two_tier': i < FOREST_NEAR,
                    'tiers': ((0.0, 1.5 * s, 2.4 * s), (1.5 * s, 1.05 * s, 2.0 * s)) if i < FOREST_NEAR else ((0.0, 1.4 * s, 3.6 * s),)})
    return out


def forest_candle_trees(trees: List[dict]) -> List[dict]:
    """The FOREST_CANDLE_TREES forest firs that carry candles: spread through the forest by a fixed stride."""
    n = len(trees)
    step = max(1, n // FOREST_CANDLE_TREES)
    return [trees[min(n - 1, 5 + k * step)] for k in range(FOREST_CANDLE_TREES)]


def many_candle_trees(trees: List[dict]) -> List[dict]:
    """Candles on every forest tree: all of them."""
    return list(trees)


# ---------------------------------------------------------------- candles
STICK_HALF, STICK_HEIGHT = 0.07, 0.24    # half the side of the square stick, its height: twice the cuckoo village's, so the wide shot shows them
FLAME_POSES = ((0.15, 0.045, 0.04), (0.10, 0.055, -0.03))   # (height, ring radius, lean in x) of pose 1 (tall) and pose 2 (short)
GOLDEN = 2.399963229728653               # radians: successive candles never line up above one another


def tier_point(tree: dict, tier: int, angle: float, frac: float = 0.3) -> Vec:
    """A point on a tree's cone tier `tier` at height fraction `frac` up the slope and heading `angle`: where a candle stands."""
    bx, by, bz = tree['base']
    dz, r, h = tree['tiers'][tier]
    rad = r * (1.0 - frac)
    return (bx + rad * math.cos(angle), by + rad * math.sin(angle), bz + dz + frac * h)


def candles() -> List[dict]:
    """Every candle: {'foot': (x, y, z), 'cls', 'tree': 'hero'|'forest'|'finale'}. The hero trees' candles are in classes 0..FLAME_CLASSES - 1
    (a candle's index in the level's order modulo FLAME_CLASSES, so one tree's candles flicker on different phases), the finale tree's in
    FLAME_CLASSES and the forest trees' in FOREST_CLASS0 and on (FOREST_FLAME_CLASSES of them), which have their own checkbox."""
    out: List[dict] = []
    k = 0
    for t, tree in enumerate(HERO_FIRS):
        finale = tree['kind'] == 'finale'
        n = FINALE_CANDLES if finale else HERO_CANDLES
        tiers = len(tree['tiers'])
        for j in range(n):
            tier = (j % (tiers - 1)) + (1 if finale else 0) if tiers > 1 else 0
            angle = t * GOLDEN + j * GOLDEN * 1.7
            foot = tier_point(tree, tier, angle, 0.28 if not finale else 0.22)
            if finale:
                out.append({'foot': foot, 'cls': L.FLAME_CLASSES, 'tree': 'finale'})
            else:
                out.append({'foot': foot, 'cls': k % L.FLAME_CLASSES, 'tree': 'hero'})
                k += 1
    for t, tree in enumerate(forest_candle_trees(forest())):
        for j in range(CANDLES_PER_FOREST_TREE):
            tier = j % len(tree['tiers'])
            angle = (t + 7) * GOLDEN + j * GOLDEN * 1.7
            out.append({'foot': tier_point(tree, tier, angle, 0.3), 'cls': L.FOREST_CLASS0 + k % L.FOREST_FLAME_CLASSES, 'tree': 'forest'})
            k += 1
    for t, tree in enumerate(many_candle_trees(forest())):
        for j in range(CANDLES_PER_MANY_TREE):
            tier = j % len(tree['tiers'])
            angle = -math.pi / 2 + 1.1 * math.sin((t * 7 + j * 3 + 1) * GOLDEN)          # the half of the tree that faces the front
            out.append({'foot': tier_point(tree, tier, angle, 0.35), 'cls': L.MANY_CLASS0 + k % L.MANY_FLAME_CLASSES, 'tree': 'many'})
            k += 1
    return out


def stick_faces(foot: Vec) -> List[Tuple[Face, Vec]]:
    """A 4-sided stick standing on `foot`: four sides and a top (10 triangles). Each face is (points, outward normal)."""
    x, y, z = foot
    h, t = STICK_HALF, STICK_HEIGHT
    c = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
    faces = []
    for i in range(4):
        (ax, ay), (bx, by) = c[i], c[(i + 1) % 4]
        out = ((ax + bx) / 2 - x, (ay + by) / 2 - y, 0.0)
        faces.append((((ax, ay, z), (bx, by, z), (bx, by, z + t), (ax, ay, z + t)), out))
    faces.append((tuple((cx, cy, z + t) for cx, cy in c), (0.0, 0.0, 1.0)))
    return faces


def flame_faces(foot: Vec, pose: int) -> List[Tuple[Face, Vec]]:
    """A flame over the stick on `foot` in pose 1 (tall, leaning +x) or 2 (short, leaning -x): a bipyramid of three equator
    points and two tips (6 triangles). Each face is (points, outward normal)."""
    height, radius, lean = FLAME_POSES[pose - 1]
    x, y, z = foot
    z0 = z + STICK_HEIGHT
    eq = [(x + radius * math.cos(a), y + radius * math.sin(a), z0 + height * 0.35) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    bottom, top = (x, y, z0), (x + lean, y, z0 + height)
    faces = []
    for i in range(3):
        a, b = eq[i], eq[(i + 1) % 3]
        mx, my = (a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - y
        faces.append(((a, b, top), (mx, my, 0.5)))
        faces.append(((b, a, bottom), (mx, my, -0.5)))
    return faces


def glow_faces(foot: Vec, pose: int) -> List[Tuple[Face, Vec]]:
    """A forest tree's flame on `foot` in pose 1 (tall, leaning +x) or 2 (short, leaning -x): one vertical diamond facing the front (2 triangles)."""
    height, lean = GLOW_POSES[pose - 1]
    x, y, z = foot
    pts = ((x, y, z), (x + GLOW_W / 2, y, z + height * 0.35), (x + lean, y, z + height), (x - GLOW_W / 2, y, z + height * 0.35))
    return [(pts, (0.0, -1.0, 0.0))]


def flame_cell(cls: int, pose: int) -> int:
    """The visibility cell of pose 1 or 2 of flame class cls."""
    return L.FLAME0 + 2 * cls + (pose - 1)


def triangle_count() -> dict:
    """Triangles added by the forest and the candles, for the budget (the level is capped at 38 000)."""
    trees = forest()
    forest_tris = sum(6 * len(t['tiers']) for t in trees)
    cs = candles()
    real = [c for c in cs if c['tree'] != 'many']
    many = [c for c in cs if c['tree'] == 'many']
    return {'forest': forest_tris, 'sticks': 10 * len(real), 'flames': 2 * 6 * len(real) + 2 * 2 * len(many), 'candles': len(cs), 'trees': len(trees)}
