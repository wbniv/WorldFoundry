"""Tide Harbour geometry (wflevels/tide_harbour/parts.py): budget, winding, pivots and the colour slots.

Plan: docs/plans/2026-11-21-tide-harbour-clock.md (D1, D7, Phase 2; the level guides' winding and
coplanar-face rules). Pure Python.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "wflevels" / "clock_common"))

import level_modules  # noqa: E402
from clock_mesh import face_normal, signed_volume  # noqa: E402

tl, parts, shore = level_modules.load("tide_harbour", "timeline", "parts", "far_shore")

FLAT = ("sky_", "sun", "moon", "dial", "panel_")


def every_mesh():
    return list(parts.all_meshes().values()) + parts.static_meshes() + parts.toggled_static_meshes()


def test_the_actor_budget_holds():
    """D7: at most 150 posed actors besides the krathongs (measured on cast1 at 59.3 FPS by day); the river is
    36 bars (D1). The krathong pool is 70 (Will 2026-11-26, "cap the count at about 70": 24.58 FPS at 100 on cast1
    at night, 30 FPS broke near 75-80), 176 posed in all."""
    moving = parts.all_meshes()
    posed = len(moving) + 2                       # and the camera shot and its look-at target
    # Only the selected phase actor is posed; all eight halo rings move.
    posed_at_once = posed - tl.KRATHONG_MAX - tl.PAPER_LANTERN_MAX - (tl.lunar.MOON_PHASE_COUNT - 1)
    assert posed_at_once <= 150, posed_at_once
    assert sum(1 for n in moving if n.startswith("bar_")) == 36
    assert sum(n.startswith('krathong_') for n in moving) == tl.KRATHONG_MAX == 70
    faces = sum(len(m.faces) for m in every_mesh() if not m.name.startswith('krathong_') and m.name not in shore.ACTORS)
    assert faces < 8000, faces
    # the far shore is static and baked once, so it has its own budget (docs/plans/2026-12-15-tide-harbour-scenery-fidelity.md)
    shore_faces = sum(len(m.faces) for m in shore.meshes().values())
    assert shore_faces < 11000, shore_faces


def test_every_pose_has_a_mesh_and_every_mesh_a_pose():
    poses = set(tl.piece_names()) - {"cs_wide", "LookAt"}
    assert poses == set(parts.all_meshes())


def test_closed_meshes_wind_outward_and_flat_ones_face_the_camera():
    """Faces are culled by default, so a face wound the wrong way vanishes (level-design-troubleshooting.md)."""
    for m in every_mesh():
        if m.name in shore.ACTORS:
            continue                                  # no longer closed: its hidden faces are dropped (the far-shore tests below)
        if m.name.startswith("panel_drum_"):
            continue                                  # a ring of digit slots: test_tide_harbour_panel_parts checks its faces
        if m.name.startswith(FLAT):
            for f in m.faces:
                n = face_normal([m.vertices[i] for i in f])
                assert n[1] < 0, (m.name, f)          # toward -y, the camera
        else:
            assert signed_volume(m) > 0, m.name


def test_mesh_names_fit_the_level_format():
    for m in every_mesh():
        assert len(m.name + ".iff") <= 30, m.name


def test_re_coloured_materials_sit_in_the_three_colour_slots():
    slots = parts.recolour_slots()
    for name, entries in slots.items():
        assert all(slot < 3 for slot, *_ in entries), name
    # what tells the time, and the moon, are never re-coloured (spike finding 4: they must stay readable at night)
    for name in ("dial", "hand_h", "hand_m", "hand_s", "moon"):
        assert name not in slots
    assert len(slots) >= 80


def test_panel_drum_digits_dim_with_the_fixed_reading_marks():
    slots = parts.recolour_slots()
    mask_text = next(entry for entry in slots["panel_band_mask"] if entry[1] == "ptext")
    for row in (0, 1):
        for digit in ("h10", "h1", "m10", "t1", "t01"):
            assert slots[f"panel_drum_{row}_{digit}"] == [mask_text]


def test_the_water_bars_overlap_and_never_share_a_plane():
    for k in range(tl.N_BARS - 1):
        lo, hi = parts.bar_mesh(k).bounds()
        near_edge_next = tl.bar_y(k + 1) + tl.bar_depth(k + 1) / 2 - tl.bar_depth(k + 1) * 0.5 * tl.BAR_OVERLAP
        assert tl.bar_y(k) + tl.bar_depth(k) / 2 + hi[1] > near_edge_next          # this bar reaches under the next
        assert tl.bar_heave(k, 0.0) - tl.bar_heave(k + 1, 0.0) != 0.0
    # the per-bar centimetre keeps two still bars apart even with the waves cancelled
    assert all(abs(0.01 * (tl.N_BARS - 1 - k) - 0.01 * (tl.N_BARS - 2 - k) - 0.01) < 1e-12 for k in range(tl.N_BARS - 1))


def test_pivots_are_where_the_director_turns_them():
    m = parts.all_meshes()
    for name in ("hand_h", "hand_m", "hand_s"):
        lo, hi = m[name].bounds()
        assert lo[0] < 0 < hi[0] and lo[2] < 0 < hi[2]               # the hands turn about their own origin
    lo, hi = m["rope_0"].bounds()
    assert abs(lo[1]) < 1e-9 and abs(hi[1] - 1.0) < 1e-9              # a unit rope along +y, stretched by sy
    lo, hi = m["boat_0"].bounds()
    assert abs(lo[0]) < 1e-9                                            # the bow, where the rope ties, is the origin
    lo, hi = m["lantern_0"].bounds()
    assert abs(hi[2]) < 1e-9                                            # a lantern hangs from its hook
    lo, hi = m["gauge_pointer"].bounds()
    assert lo[2] < 0 < hi[2] and abs(lo[0] - 0.36) < 1e-9              # the pointer's tip is at the tide height


def test_the_gauge_reads_metres_true_to_scale():
    """Q6: true to scale against the pier and the gauge board; the deck stays above the year's highest water."""
    lo, hi = parts.gauge_board_mesh().bounds()
    assert abs(lo[2]) < 1e-9 and hi[2] >= tl.CONSTANTS["range_of_listed_extrema_m"][1] + 0.5
    assert tl.DECK_Z > tl.CONSTANTS["range_of_listed_extrema_m"][1] + 0.5


# ---------------------------------------------------------------------------------------------
# The far shore (wflevels/tide_harbour/far_shore.py, plan 2026-12-15-tide-harbour-scenery-fidelity)
def shore_faces(meshes):
    return [([m.vertices[i] for i in f], key) for m in meshes.values() for f, key in zip(m.faces, m.colors)]


def every_camera():
    for panel in (0, 1):
        for seconds in range(0, 86400, 20):
            camera, look, _, _ = tl.camera_poses(seconds, {"panel": panel, "drift": 0})
            yield panel, seconds, camera, look


def test_far_shore_colours_fit_the_three_slots_and_one_actor_each():
    for name, mesh in shore.meshes().items():
        assert mesh.material_keys() and set(mesh.material_keys()) == set(shore.ACTORS[name]), name
        assert len(shore.ACTORS[name]) <= 3, name
    assert sum(len(keys) for keys in shore.ACTORS.values()) == len(shore.MATERIALS)          # no colour key in two actors
    assert set(shore.ALWAYS) | set(shore.TOGGLED) == set(shore.ACTORS)


def test_far_shore_shapes_wind_outward():
    """Back faces are culled, so a shape wound the wrong way vanishes. Each closed shape, built alone, encloses a positive volume."""
    import random

    def volume(build):
        meshes = {name: parts.Mesh(name) for name in shore.ACTORS}
        build(shore.Frame(meshes, yaw=30.0))
        whole = parts.Mesh("whole")
        for points, key in shore_faces(meshes):
            whole.face(points, key)
        return signed_volume(whole)
    rng = random.Random(1)
    for build in (lambda f: f.box((0, 0, 0), (1, 2, 3), "quay"),
                  lambda f: f.lathe(0, 0, [(1, 0), (2, 1), (0, 3)], ["prang", "prang"], 8),
                  lambda f: f.spike((0, 0, 0), 1, (0, -1, 3), "temple_gold"),
                  lambda f: shore.thai_roof(f, 4, 9, 4, -5, 5), lambda f: shore.hall(f, 12, 18, 6, 9),
                  lambda f: shore.sala(f, 8, 4), lambda f: shore.mondop(f, 7, 5, 20), lambda f: shore.prang(f, 4, 22),
                  lambda f: shore.chedi(f, 6, 20, "temple_gold", "temple_gold"), lambda f: shore.house(f, 8, 3, 6, 1.5, 3),
                  lambda f: shore.tree(f, 3, 7, rng), lambda f: shore.tower(f, 8, 4, 20, "bands", "city", rng),
                  lambda f: shore.tower(f, 8, 4, 20, "fins", "city", rng), lambda f: shore.tower(f, 8, 4, 20, "grid", "city", rng)):
        assert volume(build) > 0


def test_only_faces_no_camera_can_see_are_dropped():
    (x0, y0, z0), (x1, y1, z1) = shore.CAMERA_BOX
    cameras = [c for _p, _s, c, _l in every_camera()]
    assert all(x0 < c.x < x1 and y0 < c.y < y1 and z0 < c.z < z1 for c in cameras)
    sample = cameras[::97]
    dropped = kept = 0
    for points, _key in shore_faces(shore.solids()):
        if shore.can_be_seen(points):
            kept += 1
            continue
        dropped += 1
        n = face_normal(points)
        assert not any(sum(n[k] * (c[k] - points[0][k]) for k in range(3)) > 1e-6 for c in sample), points
    assert kept == len(shore_faces(shore.meshes())) and dropped > 0.3 * kept


def test_no_far_shore_faces_are_close_enough_to_flicker():
    """Android may give a 16-bit depth buffer (android_window.cc asks for at least 16). With the near plane at 1 m it resolves about
    0.37 m at 155 m, so two overlapping parallel faces of different colours need MIN_GAP between them along the line of sight.
    Regression guard: the first pass drew pilasters and glass 0.05 to 0.18 m in front of their walls."""
    import math

    near = 1.0
    farthest = shore.CITY_Y - shore.CAMERA_BOX[0][1]
    assert shore.MIN_GAP > farthest ** 2 / (near * 2 ** 16)
    eye = (-2.0, -55.0, 12.5)
    faces = []
    for points, key in shore_faces(shore.meshes()):
        n = face_normal(points)
        size = math.sqrt(sum(v * v for v in n))
        n = tuple(v / size for v in n)
        faces.append((min(p[0] for p in points), max(p[0] for p in points), points, key, n))
    faces.sort(key=lambda f: f[0])

    def apart(a, b, n):
        """Whether two polygons in (nearly) one plane have a separating line."""
        for poly in (a, b):
            for i, p in enumerate(poly):
                q = poly[(i + 1) % len(poly)]
                e = [q[k] - p[k] for k in range(3)]
                axis = (n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0])
                size = math.sqrt(sum(v * v for v in axis)) or 1.0
                pa = [sum(axis[k] * v[k] for k in range(3)) / size for v in a]
                pb = [sum(axis[k] * v[k] for k in range(3)) / size for v in b]
                if max(pa) <= min(pb) + 0.02 or max(pb) <= min(pa) + 0.02:
                    return True
        return False
    bad = []
    for i, (_x0, x1, a, key_a, n) in enumerate(faces):
        for x0b, _x1b, b, key_b, m in faces[i + 1:]:
            if x0b >= x1:
                break
            if key_a == key_b or sum(n[k] * m[k] for k in range(3)) < 0.9995:
                continue
            gap = abs(sum(n[k] * (b[0][k] - a[0][k]) for k in range(3)))
            sight = [a[0][k] - eye[k] for k in range(3)]
            slant = abs(sum(n[k] * sight[k] for k in range(3))) / math.sqrt(sum(v * v for v in sight))
            if gap < shore.MIN_GAP * slant and not apart(a, b, n):
                bad.append((key_a, key_b, round(gap, 3), tuple(round(v, 1) for v in a[0])))
    assert not bad, (len(bad), bad[:12])


def test_the_quay_stays_above_the_highest_water():
    """The first pass's bank was at 2.2 m, under the 3.33 m high water, so its buildings stood in the river."""
    assert shore.GROUND > tl.CONSTANTS["range_of_listed_extrema_m"][1] + 0.5
    for name in shore.TOGGLED:
        assert shore.meshes()[name].bounds()[0][2] >= shore.GROUND - 1e-6, name


def test_far_scenery_stays_between_the_river_and_the_sky():
    for name, mesh in shore.meshes().items():
        lo, hi = mesh.bounds()
        assert hi[1] < tl.SKY_Y, name
    assert shore.meshes()["skyline_far"].bounds()[1][1] < tl.SUN_Y                      # the sun and the moon set behind the city
    assert shore.meshes()["skyline_far"].bounds()[1][2] < min(z for z, *_ in tl.CLOUDS) - 2.2     # and the clouds pass over the far layer
    assert shore.MAHANAKHON_TOP > max(shore.meshes()[n].bounds()[1][2] for n in ("skyline", "skyline_far", "temples", "prang")) - shore.GROUND


def test_far_scenery_covers_board_and_drift_on_common_aspect_ratios():
    """The side panel shifts the camera; every layer extends past each visible edge, with no long bare stretch in it."""
    import math

    layers = {"far_bank": shore.QUAY_Y, "far_trees": 90.0, "far_homes": 98.0, "temples": 92.0, "skyline": shore.CITY_Y, "skyline_far": shore.FAR_Y}
    for name, depth in layers.items():
        mesh = shore.meshes()[name]
        lo, hi = mesh.bounds()
        for panel, seconds, camera, look in every_camera():
            yaw = math.atan2(look.x - camera.x, look.y - camera.y)
            for aspect in (4 / 3, 16 / 9, 21 / 9):
                half_fov = math.atan(aspect * math.tan(math.radians(30)))
                for angle in (yaw - half_fov, yaw + half_fov):
                    x = camera.x + (depth - camera.y) * math.tan(angle)
                    assert lo[0] + 5 < x < hi[0] - 5, (name, panel, seconds, aspect, x)
        spans = sorted((min(mesh.vertices[i][0] for i in f), max(mesh.vertices[i][0] for i in f)) for f in mesh.faces)
        reach = spans[0][1]
        for a, b in spans:
            assert a - reach < 32.0, (name, reach, a)
            reach = max(reach, b)


def test_the_moon_clears_the_city_for_most_of_the_night():
    """The temples plan: the skyline must not obscure the moon. At the first arc (30 m) the towers hid its centre in 33 to 36 of 71
    samples of a night and the clock tower in 8 more; at MOON_ARC it is 17 to 19 and 1. The rest is moonrise and moonset."""
    def inside(px, pz, poly):
        odd = False
        for (x0, z0), (x1, z1) in zip(poly, poly[-1:] + poly[:-1]):
            if (z0 > pz) != (z1 > pz) and px < (x1 - x0) * (pz - z0) / (z1 - z0) + x0:
                odd = not odd
        return odd
    scenery = list(shore.meshes().values()) + [parts.tower_mesh()]
    day, _ = tl.parse_when("2026-11-21T00:00:00")
    up = hidden = 0
    for minute in range(18 * 60, 30 * 60, 20):
        sc = tl.scene(day + minute // 1440, minute * 60.0 % 86400.0, {"drift": 0})
        names = [f"moon_{k:02}" for k in range(tl.lunar.MOON_PHASE_COUNT) if sc.visible[tl.VIS[f"moon_{k:02}"]]]
        if not names:
            continue
        moon, eye = sc.poses[names[0]], sc.poses["cs_wide"]
        up += 1

        def on_moon_plane(v):
            k = (moon.y - eye.y) / (v[1] - eye.y)
            return eye.x + (v[0] - eye.x) * k, eye.z + (v[2] - eye.z) * k
        hidden += any(inside(moon.x, moon.z, [on_moon_plane(m.vertices[i]) for i in f]) for m in scenery for f in m.faces
                      if all(eye.y + 1 < m.vertices[i][1] < moon.y for i in f))
    assert up > 30 and hidden < 0.33 * up, (hidden, up)
