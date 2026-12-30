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
    # The balance swings about y, so it can never reach what stays behind it: the bar and arms behind the small wheels,
    # and the small wheels behind the balance wheel. Its jewel is thicker, but only near the axle.
    y = lambda mesh: np.array(mesh.vertices)[:, 1]
    assert y(bodies["Balance"]).max() + .1 <= joints.PLATE_Y - .03
    for n in range(len(joints.GEARS)):
        assert radii(joints.gear(n)).max() + math.hypot(*joints.gear_offset(n)) + .1 <= radii(bodies["InnerCage"]).min()
        assert .03 + .1 <= joints.gear_offset(n)[1] + y(joints.gear(n)).min()
        assert joints.gear_offset(n)[1] + y(joints.gear(n)).max() + .05 <= joints.PLATE_Y - .03
    # and close: until 2026-12-31 they stood .41 off and seemed to float
    assert joints.TRAIN_Y - .025 - .03 <= .15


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
    whole["Movement"] = joints.merge("movement", joints.movement(),
                                     *(shifted(joints.gear(n), joints.gear_offset(n)) for n in range(len(joints.GEARS))))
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


# --- Faces that share a plane --------------------------------------------------------------------------------------

APART = .012       # what a 16-bit depth buffer can still tell apart at the clock's distance, several times over


def clip(subject, window):
    """The part of one convex polygon inside another, both counter-clockwise in 2D."""
    for (ax, ay), (bx, by) in zip(window, window[1:] + window[:1]):
        side = [(bx - ax) * (y - ay) - (by - ay) * (x - ax) for x, y in subject]
        out = []
        for i, (p, d) in enumerate(zip(subject, side)):
            q, e = subject[i - 1], side[i - 1]
            if (d >= 0) != (e >= 0):
                k = e / (e - d)
                out.append((q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k))
            if d >= 0:
                out.append(p)
        subject = out
        if len(subject) < 3:
            return []
    return subject


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def solid_at(points, flat, uv, alpha):
    """Whether the picture on a face is solid at each point (flat and uv are the face's corners, in its plane and picture)."""
    if uv is None or alpha is None:
        return np.ones(len(points), bool)
    fit = np.linalg.lstsq(np.c_[np.array(flat), np.ones(len(flat))], np.array(uv), rcond=None)[0]
    u, v = (np.c_[points, np.ones(len(points))] @ fit).T
    h, w = alpha.shape
    return alpha[np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)] == 255


def fights(mesh, alphas):
    """Pairs of faces that would flicker: different surfaces, one plane, both solid at the same place."""
    planes = {}
    for face, key, uv in zip(mesh.faces, mesh.colors, mesh.uvs):
        p = np.array([mesh.vertices[i] for i in face], float)
        n = np.array(joints.face_normal([tuple(v) for v in p]), float)
        if np.linalg.norm(n) < 1e-9:
            continue
        n /= np.linalg.norm(n)
        n *= np.sign(n[np.argmax(np.abs(n) > 1e-6)])
        planes.setdefault(tuple(np.round(n, 3) + 0.0), []).append((float(p[0] @ n), p, key, uv))
    found = set()
    for n, faces in planes.items():
        n = np.array(n)
        u = np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0))
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        faces.sort(key=lambda f: f[0])
        for i, (d, p, key, uv) in enumerate(faces):
            for e, q, other, uv2 in faces[i + 1:]:
                if e - d >= APART:
                    break
                if key == other and uv is None and uv2 is None:
                    continue                                       # one flat colour: nothing to see
                flats = []
                for points in (p, q):
                    flat = [(float(w @ u), float(w @ v)) for w in points]
                    flats.append(flat)
                a, b = (f if area(f) > 0 else f[::-1] for f in flats)
                both = clip(a, b)
                if not both or area(both) < 2e-5:
                    continue
                lo, hi = np.min(both, 0), np.max(both, 0)
                x, y = np.meshgrid(*(np.linspace(l, h, max(3, int((h - l) / .004))) for l, h in zip(lo, hi)))
                grid = np.c_[x.ravel(), y.ravel()]
                for (ax, ay), (bx, by) in zip(both, both[1:] + both[:1]):
                    grid = grid[(bx - ax) * (grid[:, 1] - ay) - (by - ay) * (grid[:, 0] - ax) > 0]
                if (solid_at(grid, flats[0], uv, alphas.get(key)) & solid_at(grid, flats[1], uv2, alphas.get(other))).any():
                    found.add((key, other, round(d, 3), round(e, 3)))
    return found


@pytest.fixture(scope="module")
def alphas():
    import textures
    painted = textures.build(radii=(joints.R_OUTER, joints.R_MIDDLE, joints.R_INNER), top=joints.TOP, arm_length=joints.ARM_LENGTH)
    return {key: painted[key][..., 3] for key in textures.CUTOUT}


def test_flicker_the_check_sees_two_wheels_in_one_plane(alphas):
    mesh = joints.Mesh("stand")            # as the stand's wheels were until 2026-12-27
    joints.wheel(mesh, (0, 0, .65), 1.25, "z", "geara", .08, sides=24)
    joints.wheel(mesh, (0, 0, .73), .86, "z", "gearb", .08, sides=24)
    assert ("geara", "gearb", .69, .69) in fights(mesh, alphas) or ("gearb", "geara", .69, .69) in fights(mesh, alphas)


@pytest.mark.parametrize("name", ["OuterCage", "MiddleCage", "InnerCage", "Balance", "Movement", "Pedestal, lamps and dial"])
def test_flicker_no_two_surfaces_share_a_plane(name, alphas):
    assert fights(assemblies()[name], alphas) == set()


# --- The small wheels ----------------------------------------------------------------------------------------------

def test_train_one_plane_and_one_wheel_on_the_balance_axle():
    wheels = joints.train()
    assert len(wheels) == 7
    assert [(x, z) for x, z, *_ in wheels if math.hypot(x, z) < 1e-9] == [(0, 0)]
    faces = {round(joints.TRAIN_Y + s * .025, 6) for s in (-1, 1)}
    whole = joints.merge("train", joints.balance(), assemblies()["Movement"])
    found = [key for key in whole.colors if key in joints.TEETH]
    assert sorted(found) == sorted(2 * [key for *_, key in wheels])
    for face, key in zip(whole.faces, whole.colors):
        if key in joints.TEETH:
            assert {round(whole.vertices[i][1], 6) for i in face} <= faces
    assert "geara" in joints.balance().colors and not set(joints.TEETH) & set(joints.movement().colors)
    # nothing but the middle wheel is anywhere near the balance's axle
    assert all(math.hypot(x, z) - r > .1 for x, z, r, *_ in wheels[1:])


def test_train_the_teeth_mesh_without_touching(alphas):
    """In the pictures themselves: at each meeting point teeth from both wheels reach past each other, none overlap,
    at rest and wherever the balance has swung to (a tooth's turn covers every case)."""
    def solid(wheel, x, z, more=0.0):
        cx, cz, r, turn, key = wheel
        rho, a = np.hypot(x - cx, z - cz) / r, np.arctan2(z - cz, x - cx) - turn - more
        h, w = alphas[key].shape
        u, v = .5 + .5 * rho * np.cos(a), .5 - .5 * rho * np.sin(a)
        inside = rho < 1
        return inside & (alphas[key][np.clip((v * h).astype(int), 0, h - 1), np.clip((u * w).astype(int), 0, w - 1)] == 255)
    wheels = joints.train()
    x, z = np.meshgrid(np.arange(-1.1, 1.1, .002), np.arange(-1.1, 1.1, .002))
    cover = [solid(w, x, z) for w in wheels]
    for i, a in enumerate(cover):
        for j in range(i + 1, len(cover)):
            assert not (a & cover[j]).any(), (i, j)
    hub = wheels[0]
    for step in range(1, 12):
        swung = math.tau / joints.TEETH[joints.HUB] * step / 12
        middle = solid(hub, x, z, swung)
        for wheel in wheels[1:]:
            assert not (middle & solid(wheel, x, z, swung * joints.RATIO[wheel[4]])).any(), (step, wheel[4])
    for wheel in wheels[1:]:
        d = math.hypot(wheel[0], wheel[1])
        assert d < joints.TIP * (hub[2] + wheel[2]) - .02           # the tips pass each other
        for w in (hub, wheel):                                      # same tooth size, so they turn together
            assert math.isclose(w[2] / joints.TEETH[w[4]], joints.MODULE)
    for n, a in enumerate(wheels[1:], 1):                           # and neighbours in the circle stay apart
        for b in wheels[n + 1:]:
            assert math.hypot(a[0] - b[0], a[1] - b[1]) > joints.TIP * (a[2] + b[2]) + .02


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


def test_the_small_wheels_rock_against_the_balance():
    """Seen from the inner ring: the middle wheel goes with the balance, the six the other way, tooth for tooth."""
    pose = joints.pose(100, .5)                    # the balance at the end of its swing
    back = np.array(pose["InnerCage"]).T
    def turned(name):
        m = back @ np.array(pose[name])
        assert np.allclose(m[1], (0, 1, 0), atol=1e-9) and np.allclose(m[:, 1], (0, 1, 0), atol=1e-9)
        return math.atan2(m[0, 2], m[0, 0]) / math.tau
    assert math.isclose(turned("Balance"), joints.SWING)
    for name, key in zip(joints.GEARS, joints.AROUND):
        assert math.isclose(turned(name) * joints.TEETH[key], -joints.SWING * joints.TEETH[joints.HUB])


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
        for n, name in enumerate(joints.GEARS):
            for axis, angle in zip("ABC", joints.euler(pose[name])):
                got = writes.get((indices[name], ids["ROTATION_" + axis]), 0.0)
                assert abs((got - angle + .5) % 1 - .5) < .0005, (second_of_day, name, axis, got, angle)
            for axis, value in zip("XYZ", joints.gear_position(t, n)):
                assert abs(writes[(indices[name], ids[axis + "_POS"])] - value) < .002, (second_of_day, name, axis)
        for axis, value in zip("YZ", joints.bead_position(t)[1:]):
            assert abs(writes[(indices["SecondBead"], ids[axis + "_POS"])] - value) < .002, (second_of_day, axis)


@pytest.mark.parametrize("hour, minute", [(3, 0), (9, 0), (11, 11), (15, 20), (20, 47)])
def test_director_the_hands_point_at_the_time_as_you_see_it(director, hour, minute):
    """Where each hand's tip lands on the dial, not whether an angle matches a model: until 2026-12-27 both had the
    same wrong sign, so 3 o'clock read as 9 and every check passed."""
    import model
    host, indices, ids = director
    assert all(key[1] < joints.DIAL_POS[1] for key in model.CAMERA_KEYS)      # always in front: +x is to the right
    host.clear()
    *_, writes = host.frame(hour * 3600 + minute * 60)
    for name, length, clock in (("HourHand", .51, (hour % 12 + minute / 60) / 12), ("MinuteHand", .78, minute / 60)):
        tip = max(joints.hand(name, length, .05).vertices, key=lambda v: v[2])
        x, _, z = joints.apply(joints.ry(writes[(indices[name], ids["ROTATION_B"])]), (0, 0, tip[2]))
        assert abs((math.atan2(x, z) / math.tau - clock + .5) % 1 - .5) < .002, (name, hour, minute)


def test_no_object_in_the_built_level_lost_its_class():
    # A settings schema compiled without the class list leaves its object with MovementClass 0 (2026-12-24).
    level = (LEVEL / "triple_axis_tourbillon.lev").read_text()
    classes = re.findall(r"""'NAME' "MovementClass" \} \{ 'DATA' (\d+)l""", level)
    assert classes and "0" not in classes
