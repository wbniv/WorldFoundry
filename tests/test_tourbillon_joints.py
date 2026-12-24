"""The Triple-axis Tourbillon's joints: every ring hangs from the one outside it, and nothing collides.

Plan docs/plans/2026-12-24-tourbillon-ring-joints.md, verification steps 1 to 4. The meshes measured are the ones
generate.py exports (wflevels/triple_axis_tourbillon/joints.py builds both).
"""
import json
import math
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
LEVEL = ROOT / "wflevels/triple_axis_tourbillon"
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "wflevels/clock_common"), str(LEVEL)]
import joints  # noqa: E402

CENTRE = np.array(joints.CENTRE)
TIMES = [n * .1 for n in range(3600)]          # the whole six-minute cycle


def rebuilt(matrix):
    """The rotation the engine will draw from the three angles the matrix is turned into."""
    a, b, c = joints.euler(matrix)
    return np.array(joints.mul(joints.rz(c), joints.mul(joints.ry(b), joints.rx(a))))


def test_joints_each_bearing_stays_on_its_pin_for_six_minutes():
    for t in TIMES:
        pose = joints.pose(t, t % 60)
        for child, parent, axis, radius in joints.JOINTS:
            outer = np.eye(3) if parent == "Pedestal" else rebuilt(pose[parent])
            for side in (-1, 1):
                point = side * radius * np.array(axis, float)
                assert np.linalg.norm(rebuilt(pose[child]) @ point - outer @ point) < .001, (t, child, side)


def test_joints_each_axis_lies_in_both_rings_and_across_the_one_before():
    normal = {"OuterCage": (0, 1, 0), "MiddleCage": (0, 1, 0), "InnerCage": (0, 0, 1)}
    axes = [np.array(j[2]) for j in joints.JOINTS]
    for child, parent, axis, _ in joints.JOINTS:
        for ring in (child, parent):
            if ring in normal:
                assert np.dot(axis, normal[ring]) == 0, (child, ring)
    assert np.cross(joints.JOINTS[3][2], (0, 1, 0)).tolist() == [0, 0, 0]    # the balance turns about its own centre
    assert all(np.dot(a, b) == 0 for a, b in zip(axes, axes[1:]))


def test_joints_pins_reach_a_bearing_on_the_outer_part():
    parts = joints.parts()
    bodies = {name: body for name, (body, _) in parts.items()}
    bodies["Pedestal"] = joints.pedestal()
    for child, parent, axis, radius in joints.JOINTS:
        pins = np.array(parts[child][1].vertices) - (CENTRE * 0)
        along = pins @ np.array(axis, float)
        assert math.isclose(along.max(), radius, abs_tol=1e-6) and math.isclose(along.min(), -radius, abs_tol=1e-6), child
        body = np.array(bodies[parent].vertices) - (CENTRE if parent == "Pedestal" else 0)
        for side in (-1, 1):
            assert np.linalg.norm(body - side * radius * np.array(axis), axis=1).min() < .2, (child, parent, side)


def radii(mesh, offset=0):
    return np.linalg.norm(np.array(mesh.vertices) - offset, axis=1)


def test_clearance_each_ring_turns_inside_the_one_outside_it():
    bodies = {name: body for name, (body, _) in joints.parts().items()}
    movement = joints.movement()
    for child, parent in (("MiddleCage", "OuterCage"), ("InnerCage", "MiddleCage"), ("Balance", "InnerCage")):
        assert radii(bodies[child]).max() + .1 <= radii(bodies[parent]).min(), (child, parent)
    assert radii(movement).max() + .1 <= radii(bodies["MiddleCage"]).min()
    # the balance swings about y, so it can never reach a bar that stays behind it
    assert np.array(bodies["Balance"].vertices)[:, 1].max() + .1 <= np.array(movement.vertices)[:, 1].min()


def test_clearance_nothing_fixed_is_inside_the_sweep():
    outer = np.array(joints.parts()["OuterCage"][0].vertices)
    reach = max(np.linalg.norm(outer, axis=1).max(), joints.R_OUTER + joints.BEAD_R)   # any direction
    wide = np.abs(outer[:, 0]).max()                                                   # along the axis it turns about
    fixed = {"pedestal": (joints.pedestal(), 0), "lamps": (joints.night_lamps(), 0),
             "dial": (joints.dial(), joints.DIAL_POS), "hands": (joints.hand("h", .78, .07), (0, -3.10, 1.25))}
    for name, (mesh, pos) in fixed.items():
        points = np.array(mesh.vertices) + pos - CENTRE
        clear = (np.linalg.norm(points, axis=1) >= reach + .0999) | (np.abs(points[:, 0]) >= wide + .0999)
        assert clear.all(), (name, points[~clear][:3])


# --- One connected piece -------------------------------------------------------------------------------------------

TOUCH = .025


def pieces(mesh):
    """Triangle arrays of the parts of a mesh whose faces share corners."""
    parent = {}

    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    keys = [[tuple(round(v, 6) for v in mesh.vertices[i]) for i in face] for face in mesh.faces]
    for face in keys:
        for key in face[1:]:
            parent[find(key)] = find(face[0])
    groups = {}
    for face in keys:
        groups.setdefault(find(face[0]), []).extend((face[0], face[i], face[i + 1]) for i in range(1, len(face) - 1))
    return [np.array(g, float) for g in groups.values()]


def samples(triangles, step=.012):
    """Points covering the triangles, no further apart than step."""
    out = []
    for a, b, c in triangles:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / step) + 1
        i, j = np.mgrid[0:n + 1, 0:n + 1]
        keep = i + j <= n
        out.append(a + np.outer(i[keep] / n, b - a) + np.outer(j[keep] / n, c - a))
    return np.concatenate(out)


def islands(mesh):
    """How many separate things the mesh is, counting parts within TOUCH of each other as one."""
    cKDTree = pytest.importorskip("scipy.spatial").cKDTree
    clouds = [samples(g) for g in pieces(mesh)]
    boxes = [(c.min(0) - TOUCH, c.max(0) + TOUCH) for c in clouds]
    trees = [None] * len(clouds)
    parent = list(range(len(clouds)))

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    for i in range(len(clouds)):
        for j in range(i + 1, len(clouds)):
            lo, hi = np.maximum(boxes[i][0], boxes[j][0]), np.minimum(boxes[i][1], boxes[j][1])
            if (lo > hi).any() or find(i) == find(j):
                continue
            a, b = (i, j) if len(clouds[i]) < len(clouds[j]) else (j, i)
            near = clouds[a][((clouds[a] >= lo) & (clouds[a] <= hi)).all(1)]
            if not len(near):
                continue
            trees[b] = trees[b] or cKDTree(clouds[b])
            if np.isfinite(trees[b].query(near, distance_upper_bound=TOUCH)[0]).any():
                parent[find(i)] = find(j)
    return len({find(k) for k in range(len(clouds))})


def shifted(mesh, offset):
    out = joints.merge(mesh.name, mesh)
    out.vertices = [tuple(v + o for v, o in zip(p, offset)) for p in out.vertices]
    return out


def assemblies():
    parts = joints.parts()
    whole = {name: joints.merge(name, body, pins) for name, (body, pins) in parts.items()}
    whole["OuterCage"] = joints.merge("outer", whole["OuterCage"], shifted(joints.bead(), (0, 0, joints.R_OUTER)))
    whole["Movement"] = joints.movement()
    whole["Pedestal, lamps and dial"] = joints.merge(
        "fixed", joints.pedestal(), joints.night_lamps(), shifted(joints.dial(), joints.DIAL_POS),
        shifted(joints.hand("h", .51, .07), (0, -3.10, 1.25)))
    return whole


def test_one_piece_the_check_sees_a_gap():
    mesh = joints.Mesh("two")
    mesh.box((0, 0, 0), (1, 1, 1), "base")
    mesh.box((1.05, 0, 0), (2, 1, 1), "base")
    assert islands(mesh) == 2


@pytest.mark.parametrize("name", ["OuterCage", "MiddleCage", "InnerCage", "Balance", "Movement", "Pedestal, lamps and dial"])
def test_one_piece(name):
    assert islands(assemblies()[name]) == 1


def test_one_piece_the_small_wheels_sit_on_the_inner_ring():
    whole = joints.merge("inner", joints.parts()["InnerCage"][0], joints.movement())
    assert islands(whole) == 1


# --- The director in the shipped zForth VM -------------------------------------------------------------------------

@pytest.fixture(scope="module")
def director(tmp_path_factory):
    if shutil.which("cc") is None or shutil.which("c++") is None:
        pytest.skip("needs the zForth VM's C and C++ compilers")
    import test_clocks_settings_forth as clocks
    import test_tourbillon_sky as sky_test
    import verify_minute_machine_forth as vm
    constants = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", sky_test.director())))
    tmp = tmp_path_factory.mktemp("joints-vm")
    ids, indices = vm.build_with(tmp, clocks.host_source("tb-tick"), constants,
                                 clocks.Generator("triple_axis_tourbillon"))
    host = clocks.Clock(tmp, ids)
    yield host, indices, ids
    host.close()


def test_director_writes_the_model_angles(director):
    host, indices, ids = director
    moving = {name: [n for n in indices if re.fullmatch(name + r"\d*", n)] for name in ("MiddleCage", "InnerCage", "Balance")}
    moving["InnerCage"] += [n for n in indices if re.fullmatch(r"Movement\d*", n)]
    assert len(moving["InnerCage"]) > 1
    for second_of_day in (0, 15, 37.3, 61.5, 122.25, 200, 359.9, 36502, 86399.5):
        host.clear()
        status, dsp, rsp, writes = host.frame(second_of_day)
        assert (status, dsp, rsp) == (0, 0, 0)
        minute, second = int(second_of_day // 60) % 60, second_of_day % 60
        t = (minute % 6) * 60 + second
        pose = joints.pose(t, second)
        for part, names in {"OuterCage": ["OuterCage"], **moving}.items():
            want = joints.euler(pose[part])
            for name in names:
                for axis, angle in zip("ABC", want):
                    got = writes.get((indices[name], ids["ROTATION_" + axis]), 0.0)
                    assert abs((got - angle + .5) % 1 - .5) < .0005, (second_of_day, name, axis, got, angle)
        for axis, value in zip("YZ", joints.bead_position(t)[1:]):
            assert abs(writes[(indices["SecondBead"], ids[axis + "_POS"])] - value) < .002, (second_of_day, axis)


def test_no_object_in_the_built_level_lost_its_class():
    # A settings schema compiled without the class list leaves its object with MovementClass 0 (2026-12-24).
    level = (LEVEL / "triple_axis_tourbillon.lev").read_text()
    classes = re.findall(r"""'NAME' "MovementClass" \} \{ 'DATA' (\d+)l""", level)
    assert classes and "0" not in classes
