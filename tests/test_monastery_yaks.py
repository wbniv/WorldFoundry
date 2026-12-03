"""Cloudgate Gompa's yaks: the head keeps the proportions measured from photographs and a skull study, the levels of
detail keep their triangle budgets, and the fur sheet's alpha-cut holes stay where the cutout material samples them.

Regression guard for Will's 2026-12-03 report, "the head is a ridiculous cone": the old head was 0.8 m long, nearly as
wide at the muzzle as at the brow, and pointed straight ahead. Plan docs/plans/2026-12-03-yak-head-and-fur.md.
"""
import math
from pathlib import Path
import random
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "wflevels/clock_common"))
import level_modules  # noqa: E402

yaks = level_modules.load("monastery_village", "yaks")


def tris(m):
    return sum(len(f) - 2 for f in m.faces)


def test_head_proportions_match_the_measurements():
    poll = yaks._key_station(yaks.HORN_K)
    nose = yaks._key_station(yaks.HEAD_LAST)
    length = math.hypot(nose[1] - poll[1], nose[2] - poll[2])
    assert .44 < length < .56                                    # poll to nose about 0.5 m at scale 1 (skull TL 420-458 mm)
    down = math.degrees(math.atan2(poll[2] - nose[2], poll[1] - nose[1]))
    assert 35 < down < 50                                        # carried nose-down, not pointing ahead
    brow = 2 * yaks._key_station(yaks.EYE_K)[3]
    assert .5 < brow / length < .7                               # broad forehead (skull GBS/TL 0.46, plus hair and eyes)
    muzzle = 2 * yaks._key_station(7)[3]
    assert muzzle / brow < .7                                    # the muzzle narrows to about 0.6 of the brow
    eye = math.hypot(yaks._key_station(yaks.EYE_K)[1] - poll[1], yaks._key_station(yaks.EYE_K)[2] - poll[2])
    assert .33 < eye / length < .47                              # eyes about 0.4 of the way from poll to nose


def test_horns_spread_out_then_up():
    path = [p[1:] for p in yaks.horn_path(1, 3)]
    reach = max(x for x, _, _ in path) - path[0][0]
    rise = path[-1][2] - path[0][2]
    assert .25 < reach < .4 and .25 < rise < .45                 # out about one brow width, then up
    span = 2 * path[-1][0]
    assert 2.2 < span / (2 * yaks._key_station(yaks.EYE_K)[3]) < 3.2   # tips about 2.7 brows apart, as head-on photographs


@pytest.mark.parametrize("detail,budget", [(1, 500), (2, 1500), (3, 5000)])
def test_head_triangle_budget(detail, budget):
    m = yaks.UVMesh("h")
    yaks.build_head(m, 1.0, detail, random.Random(1), bell=detail == 3)
    assert tris(m) <= budget
    assert (yaks.FURCUT in m.slots) == (detail >= 2)              # the far herd never uses the alpha-cut material


def test_face_marks_are_on_the_face_region():
    for value in yaks.face_marks().values():
        for c in (value if isinstance(value, tuple) else (value,)):
            assert 0 <= c <= 1


def test_opaque_fur_never_samples_the_cut_tips():
    for detail in (1, 2):
        m = yaks.UVMesh("b")
        yaks.build_body(m, 1.0, detail, random.Random(2))
        u0, v0, u1, v1 = yaks.REG["skirt"]
        for uvs, slot in zip(m.uvs, m.slots):
            if slot == yaks.FUR and all(u0 <= u <= u1 for u, _ in uvs):
                assert all((v - v0) / (v1 - v0) <= yaks.V_OPAQUE + .01 for _, v in uvs)


def test_sheet_holes_only_in_the_skirt_tips():
    np = pytest.importorskip("numpy")
    yaktex = level_modules.load("monastery_village", "yaktex")
    img = yaktex.array()
    holes = img.max(axis=2) < 8                                  # textile-rs turns these into the transparent texel
    x0, y0, x1, y1 = yaktex._box("skirt")
    assert holes.sum() == holes[y0:y1, x0:x1].sum() > 0
    assert not holes[y0:y0 + int(yaktex.V_OPAQUE * (y1 - y0)), x0:x1].any()
    assert yaktex.V_OPAQUE == yaks.V_OPAQUE and np.isfinite(img).all()
