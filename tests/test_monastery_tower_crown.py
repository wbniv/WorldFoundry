"""Cloudgate Gompa: the gate tower's crown is a dome, as in the concept art.

Will, 2026-12-03: "the top of the clock should be more like a dome, like the concept art, not a stack of 2 blocks".
town.tower_crown() builds a sloped eave with turned-up corners, a short drum, a squat onion dome (a lathe of rings) and a
spire with a ball. These checks keep it rounded, within the tower's footprint plus its eave, no more than about 1 m
taller than the old top (two gold boxes and a ball at base + 12.2, 1.1 m tall: z 38.9), and cheap.
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "wflevels" / "clock_common"))
import level_modules  # noqa: E402
from clock_mesh import Mesh  # noqa: E402

L, town = level_modules.load("monastery_village", "layout", "town")
BASE = L.COURT_Z + 7.6                       # the tower's foot (town.py)
OLD_TOP = BASE + 12.2 + 1.1                  # the old finial's tip


def _crown():
    m = Mesh("crown")
    prof, top = town.tower_crown(m, *L.TOWER, BASE + 9.6)
    return m, prof, top


def test_the_crown_is_a_rounded_dome():
    m, prof, top = _crown()
    dome = prof[2:]                                                  # the rings above the drum
    assert len(dome) >= 6, len(dome)
    heights = [h for f, h in dome]
    assert heights == sorted(heights)
    peak = max(range(len(dome)), key=lambda k: dome[k][0])
    assert dome[peak][0] > 1.0, "an onion swells past its drum"
    assert all(dome[k][0] > dome[k + 1][0] for k in range(peak, len(dome) - 1)), "then closes smoothly"
    assert dome[-1][0] < .1, "to a point under the spire"
    # the steps in slope stay small: a curve, not a box on a box
    angles = [math.atan2(b[1] - a[1], (a[0] - b[0]) * 2.2) for a, b in zip(dome[peak:], dome[peak + 1:])]
    assert all(abs(b - a) < .6 for a, b in zip(angles, angles[1:])), angles


def test_the_crown_keeps_the_towers_footprint_and_height():
    m, prof, top = _crown()
    tx0, ty0, tx1, ty1 = L.TOWER
    xs, ys, zs = zip(*m.vertices)
    assert tx0 - .75 <= min(xs) and max(xs) <= tx1 + .75 and ty0 - .75 <= min(ys) and max(ys) <= ty1 + .75
    assert min(zs) >= BASE + 9.6 - .3 - 1e-6                           # only the eave's fascia hangs below the tower top
    assert OLD_TOP - .5 <= top == max(zs) <= OLD_TOP + 1.0, (top, OLD_TOP)
    assert L.DIAL["z"] + L.DIAL["r"] + .2 < BASE + 9.6                    # the dial's gold rim stays below the eave


def test_the_crown_is_cheap():
    m, prof, top = _crown()
    tris = sum(len(f) - 2 for f in m.faces)
    assert 150 <= tris <= 450, tris


def test_the_crown_stays_inside_the_still_view():
    """The Still view is fitted to the painting with the tower's top near the frame's upper edge: the spire's tip must
    stay in the picture (the old finial was 9 px inside at 720 px; the dome's is 2.5 px)."""
    m, prof, top = _crown()
    eye, look = L.STILL[:3], L.STILL[3:]
    f = [look[i] - eye[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in f))
    f = [c / n for c in f]
    r = [f[1], -f[0], 0.0]
    rn = math.hypot(r[0], r[1])
    r = [c / rn for c in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    tx0, ty0, tx1, ty1 = L.TOWER
    d = [(tx0 + tx1) / 2 - eye[0], (ty0 + ty1) / 2 - eye[1], top - eye[2]]
    y = sum(d[i] * u[i] for i in range(3)) / sum(d[i] * f[i] for i in range(3)) / math.tan(math.radians(30))
    assert y < .995, y
