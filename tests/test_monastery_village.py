"""Cloudgate Gompa: the reference model's own checks, the director in the real zForth VM, and the settings type.

Plan docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md (Acceptance; HOWTO T1 to T4 and the six settings
pieces). The VM comparison is tests/verify_monastery_village_forth.py; the scenery and Journey clearance run at
build time (wflevels/monastery_village/clearance.py, inside Blender).
"""
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402

OAS = ROOT / "wfsource/source/oas"
GAME = ROOT / "wfsource/source/game"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
OAS2OAD = ROOT / "wftools/oas2oad-rs/target/release/oas2oad"
PREP = ROOT / "wftools/prep/prep"
TYPE = "MonasterySettings"
FIELDS = {"Camera motion": (0, 1, 0), "Window lights": (0, 1, 1), "Snowfall": (0, 2, 0), "Yak coat": (0, 4, 0),
          "Flag colours": (0, 4, 0), "Houses": (0, 24, 14), "Prayer wheels": (0, 1, 1), "Cloud sea": (0, 1, 0),
          "Flag flapping speed": (0, 200, 100), "Chimney smoke": (0, 1, 1), "Cliffs and court": (0, 1, 1),
          "Terraces": (0, 1, 1), "Retaining walls": (0, 1, 1), "Waterfall": (0, 1, 1), "Prayer flags": (0, 1, 1),
          "Smaller terrace stone": (0, 1, 0), "Smaller terrace earth": (0, 1, 0),
          "Waterfall streaks": (0, 1, 1), "Simplified waterfall": (0, 1, 1), "Dancer models": (0, 1, 1), "Clockface": (0, 1, 1), "Time of day": (0, 4, 0)}


def test_the_reference_model_checks_itself():
    tl = level_modules.load("monastery_village", "layout", "timeline")[1]
    tl.selftest()


def test_flags_clear_village_houses():
    layout, flags = level_modules.load("monastery_village", "layout", "flags")
    for strand in flags.strands():
        for face in strand.faces:
            for a, b in zip(face, face[1:] + face[:1]):
                start, end = strand.vertices[a], strand.vertices[b]
                for step in range(5):
                    point = tuple(start[i] + (end[i] - start[i]) * step / 4 for i in range(3))
                    for name, _, x, y, yaw, width, depth, height, floor in layout.HOUSES:
                        if floor is None:
                            continue
                        roof = floor + height + .35
                        assert not (floor < point[2] < roof and layout.pip(
                            layout.rect_poly(x, y, width, depth, yaw, .1), *point[:2])), (strand.name, name, point)


def test_time_of_day_changes_the_look_and_nothing_that_keeps_time():
    """Each choice is its own moment's sky, lights, windows and lamps; the hands, the show, the herd and the Still camera
    keep the real time; Local is the frame without the setting. The VM runs the same cases (verify_monastery_village_forth)."""
    L, tl = level_modules.load("monastery_village", "layout", "timeline")
    tod = tl.TOD
    sky = {"GompaSkyDay", "GompaSkyWarm"} | {row[0] for row in L.LIGHTS}
    windows = [L.DIALLIT_CELL, *L.SKY_CELLS, *(L.LIT_CELL0 + i for i in range(L.HOUSES_MAX))]
    for hour, minute, second in ((10, 8, 30), (22, 8, 30), (12, 0, 9)):
        real = tl.frame(hour, minute, second, still=1)
        assert tl.frame(hour, minute, second, still=1, effects={tod.FIELD: tod.LOCAL}) == real
        for choice in range(1, 5):
            writes, cells = tl.frame(hour, minute, second, still=1, effects={tod.FIELD: choice})
            moment = int(tod.SECONDS[choice])
            then_writes, then_cells = tl.frame(moment // 3600, moment // 60 % 60, moment % 60, still=1)
            for key, value in writes.items():
                if key[0] in sky:
                    assert value == pytest.approx(then_writes[key]), (choice, key)
                elif not key[0].startswith(("Vulture", "Smoke")):
                    assert value == real[0][key], (choice, key)
            assert [cells[c] for c in windows] == [then_cells[c] for c in windows], choice
            assert all(cells[c] == real[1][c] for c in (L.SPLIT_DANCER_CELL, L.SPLIT_SOLO_CELL, L.DRUM_CELL)), choice


def test_chimney_smoke_setting_hides_and_stops_its_animation():
    layout, timeline = level_modules.load("monastery_village", "layout", "timeline")
    on_writes, on_cells = timeline.frame(18, 5, 0, smoke=1)
    off_writes, off_cells = timeline.frame(18, 5, 0, smoke=0)
    assert all(on_cells[cell] == 1 and off_cells[cell] == 0 for cell in layout.SMOKE_CELLS)
    assert any(name.startswith("Smoke") for name, _ in on_writes)
    assert not any(name.startswith("Smoke") for name, _ in off_writes)


def test_performance_settings_isolate_scene_groups():
    layout, timeline = level_modules.load("monastery_village", "layout", "timeline")
    for setting, (cell, names) in layout.PERFORMANCE_VISIBILITY.items():
        writes, cells = timeline.frame(18, 5, 0, effects={setting: 0})
        assert cells[cell] == 0
        assert all(cells[other_cell] == 1 for other, (other_cell, _) in layout.PERFORMANCE_VISIBILITY.items()
                   if other != setting and not (setting == "Waterfall" and other == "Waterfall streaks"))
        if setting == "Waterfall":
            assert cells[layout.PERFORMANCE_VISIBILITY["Waterfall streaks"][0]] == 0
        if setting == "Waterfall":
            assert not any(name in names for name, _ in writes)
        if setting == "Prayer flags":
            assert not any(name in names for name, _ in writes)
    _, cells = timeline.frame(18, 5, 0, effects={"Smaller terrace earth": 1})
    assert cells[layout.PERFORMANCE_VISIBILITY["Terraces"][0]] == 0 and cells[layout.TERRACE_OPT_CELL] == 1
    _, cells = timeline.frame(18, 5, 0, effects={"Smaller terrace earth": 1, "Terraces": 0})
    assert cells[layout.PERFORMANCE_VISIBILITY["Terraces"][0]] == cells[layout.TERRACE_OPT_CELL] == 0
    writes, cells = timeline.frame(18, 5, 0, effects={"Waterfall streaks": 0})
    assert cells[layout.PERFORMANCE_VISIBILITY["Waterfall"][0]] == 1
    assert not any(name in layout.PERFORMANCE_VISIBILITY["Waterfall streaks"][1] for name, _ in writes)
    assert cells[layout.FALL_ORIGINAL_CELL] == cells[layout.FALL_SIMPLIFIED_CELL] == 0
    writes, cells = timeline.frame(18, 5, 0, effects={"Simplified waterfall": 1})
    assert cells[layout.FALL_ORIGINAL_CELL] == 0 and cells[layout.FALL_SIMPLIFIED_CELL] == 1
    assert any(name == "FallFast0" for name, _ in writes)
    assert not any(name == "Fall0" for name, _ in writes)


def test_optimized_terraces_preserve_tops_and_visible_faces():
    layout, town = level_modules.load("monastery_village", "layout", "town")
    scene = town.Town()
    town.rock(scene)
    original = scene.models["Terraces"][0]
    optimized = scene.models["TerracesOptimized"][0]
    def faces(mesh):
        return [(tuple(mesh.vertices[i] for i in face), color) for face, color in zip(mesh.faces, mesh.colors)]
    old, new = faces(original), faces(optimized)
    # The smaller-texture experiment must compare identical geometry.
    assert new == old


def test_there_are_128_prayer_wheels():
    """108 along the climb (a full round of a prayer string) and 20 at the hall."""
    layout = level_modules.load("monastery_village", "layout")
    assert len(layout.WHEELS) == layout.PRAYER_WHEELS_MAX == 128
    assert sum(w[5] == layout.CLIMB_RUN for w in layout.WHEELS) == 108


def test_prayer_flags_hang_clear_of_the_hillside():
    """A string ran from the upper turn down through the bulge of the hill (layout 3, 2026-12-15)."""
    layout, flags = level_modules.load("monastery_village", "layout", "flags")
    for strand in flags.strands():
        for x, y, z in strand.vertices:
            ground = layout.ground(x, y)
            if ground is not None:
                assert z - ground > (1.9 if strand.kind == "prayer" else 1.0), (strand.name, x, y, z, ground)


def test_washing_lines_span_between_houses_and_keep_off_the_lane():
    """Layout 3 first joined houses 35 cm apart, so the lines hung straight down."""
    layout, climb = level_modules.load("monastery_village", "layout", "climb")
    for x0, y0, _, x1, y1, *_ in layout.LINES:
        assert 2.5 < math.hypot(x1 - x0, y1 - y0) < 8
        for t in range(21):
            p = (x0 + (x1 - x0) * t / 20, y0 + (y1 - y0) * t / 20)
            for a, b in zip(climb.LANE, climb.LANE[1:]):
                assert layout.seg_dist(p, a[:2], b[:2]) > 1.6, (x0, y0, p)


def test_the_dial_has_no_discs_over_its_painted_numerals():
    """Twelve dark discs from before the painted face sat on the digits (Will, 2026-12-15)."""
    town = level_modules.load("monastery_village", "layout", "town")[1]
    dial = town.build().models["Dial"][0]
    assert "dark" not in dial.colors
    assert "cream" in dial.colors


def test_images_on_the_large_surfaces_have_mip_levels():
    """A surface that changes image loses its mips silently; layout 3 did (Will, 2026-12-15)."""
    flags = (ROOT / "wflevels/monastery_village/textile.flags").read_text()
    named = re.search(r"^MIPMAP_TEXTURES=(.*)$", flags, re.M).group(1).split(",")
    for key in ("drystone", "earth-grass", "flagstones", "granite-cliff", "granite-dark", "house-wall",
                "hall-whitewash", "roof-top", "clock-face"):
        assert f"gompa-{key}.tga" in named, key


def test_bridge_meets_the_ledges_and_flags_clear_the_dancers():
    layout = level_modules.load("monastery_village", "layout")
    east_ledge = next(r for r in layout.PILLAR if r[4] < 0 and r[5] == layout.BRIDGE['z'] and r[2] > layout.STABLE[2])
    far_ledge = layout.FAR[2]
    assert east_ledge[0] < layout.BRIDGE['x0'] <= east_ledge[2]
    pole_w, pole_e = next((q[0], q[3]) for q in layout.STRINGS if abs(q[1] + .3) < .01 and q[0] > 26)
    assert pole_w + .045 < east_ledge[2] and pole_e - .045 > far_ledge[0]   # the flag poles stand on the stone
    assert layout.BRIDGE['x1'] == far_ledge[0] and far_ledge[5] == layout.BRIDGE['z']
    assert layout.BRIDGE['x0'] == east_ledge[2]              # the deck starts where the stone ends: the first planks were
    town = level_modules.load("monastery_village", "town")   # sunk in a ledge 1 m too long (Will, 2026-12-15)
    models = town.build().models
    deck, at, _ = models['Bridge']
    for x, y, z in deck.vertices:
        p = (x + at[0], y + at[1], z + at[2])
        assert not any(r[0] + .001 < p[0] < r[2] - .001 and r[1] < p[1] < r[3] and r[4] < p[2] < r[5]
                       for r in layout.PILLAR + layout.FAR), p
    stage = len(layout.STRINGS) - 1                          # the bunting across the courtyard
    stage_flags = layout.STRINGS[stage]
    lowest_flag = min(stage_flags[2], stage_flags[5]) - stage_flags[6] - layout.FLAG_H
    assert lowest_flag > layout.COURT_Z + 2.2
    assert min(stage_flags[1], stage_flags[4]) > layout.DANCE_C[1] + 2.4
    # ... and still with the jittered, taller-or-shorter flags as built
    flags = level_modules.load("monastery_village", "flags")
    built = next(s for s in flags.strands() if s.name == f'String{stage}')
    assert min(v[2] for v in built.vertices) > layout.COURT_Z + 2.2



def test_waterfall_has_a_stable_lip_and_separate_depth_layers():
    layout, town = level_modules.load("monastery_village", "layout", "town")
    scene = town.Town()
    town.waterfall(scene)
    lip = scene.models['WaterfallLip'][0]
    assert min(v[2] for v in lip.vertices) <= layout.FALL['z0'] - 2.4
    assert max(v[2] for v in lip.vertices) == layout.FALL['z0']
    depths = [scene.models[f'Fall{i}'][0].vertices[0][1] for i in range(layout.FALL_GROUPS)]
    assert len(set(depths)) == layout.FALL_GROUPS
    assert max(depths) < min(v[1] for v in lip.vertices)
    ledge = scene.models['WaterfallLedge'][0]       # the foam lip over the ledge stands in front of the streaks and hides their top edge
    assert min(v[1] for v in ledge.vertices) < min(depths)
    assert max(v[2] for v in ledge.vertices) > layout.FALL['z0']
    assert 'FallSheet0' in scene.models and 'FallSheet1' in scene.models


def test_no_flat_face_lies_flush_with_the_ground_it_covers():
    """Will, 2026-12-04: "flickering at base of stairs": two tops at one height z-fight on the device. The gate's sill
    covers the join between the lane and the court, so it must stand clear of both."""
    layout, town = level_modules.load("monastery_village", "layout", "town")
    scene = town.Town()
    town.gate(scene)
    sill = max(v[2] for v in scene.models["GateSill"][0].vertices)
    assert .005 <= sill - (layout.COURT_Z + .01) <= .03 or .005 <= sill - layout.COURT_Z <= .03
    xs = [v[0] for v in scene.models["GateSill"][0].vertices]
    for k in range(20):
        x = min(xs) + (max(xs) - min(xs)) * (k + .5) / 20
        assert sill - layout.top_z(x, layout.GATE["y"]) >= .005, x


def test_the_director_matches_the_reference_model_in_the_real_vm():
    # Minute Machine and Gompa both have modules named timeline; use a fresh
    # interpreter so other level tests cannot contaminate the VM verifier.
    result = subprocess.run([sys.executable, str(ROOT / 'tests/verify_monastery_village_forth.py')],
                            text=True, capture_output=True, check=True)
    match = re.search(r'(\d+) frames;', result.stdout)
    assert match and int(match.group(1)) > 3000, result.stdout


def test_the_exported_actor_map_names_every_actor_the_director_writes():
    L, tl, D = level_modules.load("monastery_village", "layout", "timeline", "director")
    data = json.loads((ROOT / "wflevels/monastery_village/actor-map.json").read_text())
    missing = [n for n in D.ACTORS if n not in data["indices"]]
    assert not missing
    assert data["indices"][TYPE] > 0, "the shipped level carries its settings holder"
    assert set(data["fields"]) >= set(FIELDS)


def catalog():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(OAS / "monasterysettings.oad")], check=True, capture_output=True,
                         text=True).stdout
    return json.loads(out)


def test_the_settings_have_the_plan_ranges_and_defaults_and_are_live():
    fields = {f["key"]: f for f in catalog()["fields"]}
    for label, (low, high, default) in FIELDS.items():
        f = fields[label]
        assert (f["min"], f["max"], f["default"]) == (low, high, default), label
        assert f["live"], label
    assert "Show framerate" in fields, "the holder ends with @include global_settings.inc"


def test_help_text_has_no_commas_the_preprocessor_would_split_on():
    for line in (OAS / "monasterysettings.oas").read_text().splitlines():
        m = re.search(r',"([^"]*)"\)$', line)
        if m:
            assert "," not in m.group(1), m.group(1)


def test_the_type_is_registered_once_and_appended_after_balcony_settings():
    """objects.mac appends, never inserts: the position is the type id compiled into every level."""
    mac = re.findall(r"^\s*OBJECTENTRY\((\w+),", (OAS / "objects.mac").read_text(), re.M)
    assert mac.count(TYPE) == 1 and mac.index(TYPE) == mac.index("LanternBridgeSettings") + 1
    for path, pattern in (("objects.h", r"^\s*(\w+)_KIND,"), ("objects.e", r"^\s*(\w+)_KIND,"),
                          ("objects.names", r'^\s*"(\w+)",'), ("objects.col", r"//\s*(\w+)\s*$")):
        found = re.findall(pattern, (OAS / path).read_text(), re.M)
        assert found.index(TYPE) == found.index("LanternBridgeSettings") + 1, path
    lc = (OAS / "objects.lc").read_text().split()
    assert lc.index("monasterysettings") == lc.index("lanternbridgesettings") + 1
    assert '#include "monasterysettings.hp"' in (OAS / "objects.inc").read_text()
    objects_c = (OAS / "objects.c").read_text()
    assert objects_c.count(f"case Actor::{TYPE}_KIND:") == 2
    assert objects_c.count(f"Oad{TYPE}(startData)") == 2


def test_the_actor_class_holds_settings_and_selects_the_yak_coat_table():
    """It renders nothing; it updates only to select the palette table for the Yak coat (2026-12-03-gompa-yak-coats)."""
    source = (GAME / "monasterysettings.cc").read_text()
    assert f"Actor* Oad{TYPE}(const SObjectStartupData* startupData);" in (GAME / "monasterysettings.hp").read_text()
    assert f"bool {TYPE}::CanRender() const {{ return false; }}" in source
    assert f"bool {TYPE}::CanUpdate() const {{ return true; }}" in source
    assert "settings->Yakcoat" in source and "wfpalette::active()" in source


def test_the_oad_is_what_the_tool_makes_from_the_oas():
    if not (OAS2OAD.exists() and PREP.exists()):
        pytest.skip("build oas2oad and prep first")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "monasterysettings.oad"
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", f"--types={OAS / 'types3ds.s'}",
                        f"--objects-lc={OAS / 'objects.lc'}", "-o", str(out), str(OAS / "monasterysettings.oas")],
                       check=True, capture_output=True, cwd=str(OAS))
        assert out.read_bytes() == (OAS / "monasterysettings.oad").read_bytes(), "regenerate it with oas2oad"

# ---- prayer flags off the grid, then printed (docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md) -------------

def _old_strands(layout):
    """The flag strings exactly as generate.py built them before 2026-12-03: one fixed pitch, one size."""
    out = {}
    for si, (x0, y0, z0, x1, y1, z1, sag) in enumerate(layout.STRINGS):
        length = math.dist((x0, y0, z0), (x1, y1, z1))
        count = max(3, int(length / layout.FLAG_PITCH))
        verts, uvs, faces, colours = [], [], [], []
        for f in range(count):
            base = len(verts)
            for r in range(3):
                v = r / 2
                for ci in range(2):
                    u0 = (f + .08 + ci * .84) / count
                    px, py, pz = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0, z0 + (z1 - z0) * u0 - sag * 4 * u0 * (1 - u0)
                    verts.append((px, py, pz - layout.FLAG_H * v))
                    uvs.append((u0, v))
            for r in range(2):
                a = base + r * 2
                faces.append((a, a + 1, a + 3, a + 2))
                colours.append((f + si) % 5)
        out[f'String{si}'] = verts, uvs, faces, colours
    for li, (x0, y0, z0, x1, y1, z1, sag, kind) in enumerate(layout.LINES):
        length = math.dist((x0, y0, z0), (x1, y1, z1))
        count = max(3, int(length / (.85 if kind == 'cloth' else .55)))
        verts, uvs, faces, colours = [], [], [], []
        for f in range(count):
            base = len(verts)
            ua, ub = (f + .1) / count, (f + .9) / count

            def at(u, drop, v):
                verts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u - sag * 4 * u * (1 - u) - drop))
                uvs.append((u, v))
            if kind == 'cloth':
                for r in range(3):
                    at(ua, .9 * r / 2, r / 2)
                    at(ub, .9 * r / 2, r / 2)
                for r in range(2):
                    a = base + r * 2
                    faces.append((a, a + 1, a + 3, a + 2))
                    colours.append(0 if (f + li) % 3 else 2)
            else:
                at(ua, 0, 0)
                at(ub, 0, 0)
                at((ua + ub) / 2, .45, 1)
                faces.append((base, base + 1, base + 2))
                colours.append(f % 5)
        out[f'Line{li}'] = verts, uvs, faces, colours
    return out


def test_the_grid_variant_is_the_old_fixed_pitch_layout_exactly():
    layout, flags = level_modules.load("monastery_village", "layout", "flags")
    old = _old_strands(layout)
    for s in flags.strands('grid'):
        assert (s.vertices, s.uvs, s.faces, s.materials) == old[s.name], s.name


def _cord_gaps(flags, s, spec):
    """Horizontal clear gaps between neighbours along the cord, at the cord and at the tip, from the vertices."""
    x0, y0, _, x1, y1, *_ = spec
    horiz = math.hypot(x1 - x0, y1 - y0)
    along = lambda p: ((p[0] - x0) * (x1 - x0) + (p[1] - y0) * (y1 - y0)) / horiz
    per = 3 if s.kind == 'pennant' else 6
    rows = []
    for k in range(len(s.pieces)):
        vs = s.vertices[k * per:(k + 1) * per]
        if s.kind == 'pennant':
            rows.append(((along(vs[0]), along(vs[1])), (along(vs[2]), along(vs[2]))))
        else:
            rows.append(((along(vs[0]), along(vs[1])), (along(vs[4]), along(vs[5]))))
    top = [b[0][0] - a[0][1] for a, b in zip(rows, rows[1:])]
    tip = [b[1][0] - a[1][1] for a, b in zip(rows, rows[1:])]
    ends = (min(min(r[0][0], r[1][0]) for r in rows), max(max(r[0][1], r[1][1]) for r in rows), horiz)
    return top, tip, ends


def test_flags_are_shifted_off_the_grid_seeded_and_the_gaps_stay_organic_not_sloppy():
    """Will, 2026-12-03: "the opposite of fixed, snap grids", then "organic, but not sloppy ... try max of 20%":
    every gap between neighbours, at the cord and at the tip, between GAP_MIN and GAP_MAX of the narrower flag."""
    layout, flags = level_modules.load("monastery_village", "layout", "flags")
    assert flags.GAP_MAX == .20
    assert [s.vertices for s in flags.strands('jitter')] == [s.vertices for s in flags.strands('jitter')]
    assert [s.vertices for s in flags.strands('printed')] == [s.vertices for s in flags.strands('jitter')]
    specs = {f'String{i}': spec for i, spec in enumerate(layout.STRINGS)}
    specs.update({f'Line{i}': spec[:7] for i, spec in enumerate(layout.LINES)})
    for s in flags.strands('jitter'):
        n = len(s.pieces)
        top, tip, (lo, hi, horiz) = _cord_gaps(flags, s, specs[s.name])
        for k, (a, b) in enumerate(zip(s.pieces, s.pieces[1:])):
            narrow = min(a.right - a.left, b.right - b.left) * horiz
            assert flags.GAP_MIN * narrow - 1e-6 <= top[k] <= flags.GAP_MAX * narrow + 1e-6, (s.name, k, top[k] / narrow)
            if s.kind != 'pennant':
                assert flags.GAP_MIN * narrow - 1e-6 <= tip[k] <= flags.GAP_MAX * narrow + 1e-6, (s.name, k, tip[k] / narrow)
        assert lo >= 0 and hi <= horiz, s.name                                            # on the cord
        if n >= 10:                                                                       # and not a grid any more
            assert max(top) - min(top) > .04, (s.name, min(top), max(top))
            # sizes in metres (u, a fraction of the cord, is too coarse at 5 decimals on layout 2's longer strings)
            assert len({round((pc.right - pc.left) * horiz, 4) for pc in s.pieces}) > n * .8, s.name
            assert len({round(pc.height, 4) for pc in s.pieces}) > n * .8, s.name
        for pc in s.pieces:
            assert abs(pc.shift) <= pc.height * math.tan(math.radians(flags.LEAN)) + 1e-9


def test_printed_flags_show_their_own_colour_bank_of_the_one_index_texture():
    """Will, 2026-12-03: one texture with several palettes, as Discus: each flag's design is in its colour's bank."""
    layout, flags = level_modules.load("monastery_village", "layout", "flags")
    for s in flags.strands('printed'):
        assert s.printed == (s.kind in ('prayer', 'pennant'))
        if s.kind != 'prayer':
            continue  # the triangular pennants use their own UV topology
        for k, pc in enumerate(s.pieces):
            uvs = s.uvs[k * 6:(k + 1) * 6]
            left, right = sorted((uvs[0][0], uvs[1][0]))                    # every other round of designs is mirrored
            assert [v for _, v in uvs] == [0, 0, .5, .5, 1, 1]           # v: 0 on the cord, 1 at the tip (fin weights)
            assert math.floor(left) == math.floor(right)                   # one whole part of u: one design, untiled
            design = int((left - math.floor(left)) * flags.DESIGNS)
            assert design == int((right - math.floor(right)) * flags.DESIGNS)
            assert design % flags.BANKS == pc.colour, (s.name, k)            # the design is printed in the flag's colour
            assert (right - left) * 3 * math.pi < .6                         # the fin twist across one flag, radians


def test_the_palette_tables_are_whole_colour_sets_for_the_five_banks():
    layout, flags, materials = level_modules.load("monastery_village", "layout", "flags", "materials")
    tables = flags.palette_tables()
    assert [n for n, _ in tables][0] == 'Traditional' and len(tables) >= 4
    with tempfile.TemporaryDirectory() as tmp:
        data = flags.write_palettes(Path(tmp) / 'p.bin')
    assert data[:4] == b'DPLT' and len(data) == 8 + 768 * len(tables)
    cloth = round((flags.CLOTH - flags.FLOOR) / (1 - flags.FLOOR) * (flags.LEVELS - 1))
    for b, key in enumerate(layout.FLAG_COLOURS):                       # table 0's cloth is the level's flag colour
        i = flags.BASE + b * flags.LEVELS + cloth
        assert all(abs(c - d) <= 3 for c, d in zip(tables[0][1][3 * i:3 * i + 3], materials.COLORS[key]))
    assert len({t for _, t in tables}) == len(tables)                   # every set differs


def test_the_engine_facts_the_printed_flags_rely_on():
    """The fin deformer reads v as the tip weight, so the bank must come from u; the renderer drops each triangle's
    whole part of u; the indexed lookup fetches the nearest texel and keeps its alpha (the tatters' holes)."""
    fin = (ROOT / "wfsource/source/renderassets/fin_deform.h").read_text()
    assert re.search(r"delay=tip\*2\.4f\+across\*([0-9.]+)f", fin)
    material = (ROOT / "wfsource/source/gfx/material.cc").read_text()
    case = material[material.index("case GOURAUD_SHADED|TEXTURE_MAPPED:", material.index("Material::InitPrimitive")):]
    assert "offsetU = Scalar(offsetU.WholePart(),0);" in case[:2500]
    backend = (ROOT / "wfsource/source/gfx/glpipeline/backend_modern.cc").read_text()
    assert "texelFetch(u_index_palette, ivec2(hi * 8 + lo, 0), 0)" in backend
    assert "index_texel.a)" in backend                     # the torn edges: the index texel's alpha survives the lookup


def test_the_flag_texture_is_exact_encoded_indices_in_room0s_free_corner():
    flags, flagtex = level_modules.load("monastery_village", "flags", "flagtex")
    assert flagtex.W <= 512 and flagtex.H <= 512        # Room0 1024 x 1024 holds yak.tga 1024 x 512 and gompa.tga 512 x 512
    rgb = flagtex.encoded()
    assert rgb.shape == (flagtex.H, flagtex.W, 3)
    assert not (rgb[..., :2] % 8).any()                                 # survives RGB555
    idx = flagtex.indices()
    holes = flagtex.tatters()
    assert ((idx < 0) == holes).all() and not rgb[holes].any()        # a torn texel is black: alpha 0 after textile
    assert (rgb[~holes][:, 2] == 8).all()
    for c in range(flagtex.W):
        cloth = idx[:, c][idx[:, c] >= 0]
        assert cloth.min() >= flags.BASE                                 # 0..127 are the yak coats'
        assert set(((cloth - flags.BASE) // flags.LEVELS).tolist()) == {flagtex.bank_of_column(c)}
        torn = int(holes[:, c].sum())                                    # only the bottom edge, 2 % to 12 % deep
        assert holes[flagtex.H - torn:, c].all() and round(.02 * flagtex.H) <= torn <= round(.12 * flagtex.H)


def test_the_cooked_atlas_keeps_every_flag_index_in_place():
    """The permanent RGB555 page preserves every encoded flag index."""
    import numpy as np
    flags, flagtex = level_modules.load("monastery_village", "flags", "flagtex")
    page = ROOT / "wflevels/monastery_village/Perm.tga"
    if not page.exists() or "flags.tga" not in (page.parent / "textile.log.htm").read_text():
        pytest.skip("build the printed level first")
    tga = page.read_bytes()
    width, height = struct.unpack_from('<HH', tga, 12)
    assert tga[16] == 16
    pixels = np.frombuffer(tga, dtype='<u2', count=width * height, offset=18 + tga[0]).reshape(height, width)
    decoded = ((((pixels >> 10) & 31) << 3) | ((pixels >> 5) & 31)).astype(np.int16)
    decoded[(pixels & 31) != 1] = -2
    decoded[pixels == 0] = -1
    want = flagtex.indices()
    candidates = np.argwhere(decoded[:, :width - flagtex.W + 1] == want[0, 0])
    hits = [(int(r), int(c)) for r, c in candidates if np.array_equal(decoded[r, c:c + flagtex.W], want[0])]
    assert len(hits) == 1, f'flags.tga first row found {len(hits)} times in Perm'
    r, c = hits[0]
    np.testing.assert_array_equal(decoded[r:r + flagtex.H, c:c + flagtex.W], want)


def test_the_waterfall_flows_and_its_wraps_hide_behind_the_brink():
    """Will, 2026-12-04, after the first fix: "the waterfall has a gap at the top and the water animation looks more like
    pulsating rather than flowing". Each moving layer falls one spacing per period at a steady speed and repeats every
    spacing, so its wrap is no jump below the brink; nothing writes its opacity (no pulse); the opaque brink stands in
    front of every moving layer and covers more than a spacing below the lip, so the top never shows a gap."""
    L, tl, town = level_modules.load("monastery_village", "layout", "timeline", "town")
    scene = town.Town()
    town.waterfall(scene)
    brink = scene.models["WaterfallBrink"][0]
    by = max(v[1] for v in brink.vertices)
    bz = min(v[2] for v in brink.vertices)
    layers = [(f"Fall{g}", L.FALL_PERIODS[g], L.FALL_SPACING, g / L.FALL_GROUPS) for g in range(L.FALL_GROUPS)]
    layers.append(("FallSheet1", L.FALL_SHEET_PERIOD, L.FALL_SHEET_SPACING, .5))
    assert L.FALL["z0"] - bz >= max(sp for _, _, sp, _ in layers) + .05
    for name, period, spacing, phase in layers:
        mesh = scene.models[name][0]
        assert by < min(v[1] for v in mesh.vertices), f"the brink must stand in front of {name}"
        assert max(v[2] for v in mesh.vertices) <= L.FALL["z0"] + 1e-6
        zs = []
        for k in range(80):                                            # a steady fall, one spacing per period
            w = tl.frame(12, 3, period * k / 40, effects={"Simplified waterfall": 0})[0]
            assert (name, 3051) not in w, f"{name}'s opacity is written: it would pulse"
            zs.append(w[name, "z"])
        steps = [(b - a) % -spacing for a, b in zip(zs, zs[1:])]      # a wrap of one spacing counts as no jump
        assert max(steps) - min(steps) < 1e-6 and abs(steps[0] + spacing / 40) < 1e-6, (name, steps[:3])


def test_the_overshot_wheel_is_fed_by_its_flume_and_the_fall_is_tall():
    """Will, 2026-12-04: the wheel was "not lined up with waterfall", then "it can't be in the center of the waterflow",
    then chose an overshot wheel fed by a flume (plan docs/plans/2026-12-04-gompa-rocks-cliffs-wheel.md, D1 = A). The
    flume leaves the fall inside its width, runs downhill to a lip just past the wheel's top on the far side, 0.1-0.4 m
    above the paddle tips; the wheel's paddles stay clear of the fall; the director's turn carries that far side down;
    the wheel is solid (a rim 0.3 m deep, 16 buckets) and its trestle stands on the rock; the fall pours off the crag's
    top from within 1.5 m of the courtyard."""
    layout, town, tl = level_modules.load("monastery_village", "layout", "town", "timeline")
    f = layout.FALL
    cx, cy, cz, r = layout.WATERWHEEL
    fx0, fx1, fy, fz0, fz1 = layout.FLUME
    x0, x1 = f["x"] - f["w"] / 2, f["x"] + f["w"] / 2
    assert x0 < fx0 < x1 and fz0 > fz1, "the flume starts in the fall and runs downhill"
    side = 1 if fx1 > cx else -1
    assert .1 < side * (fx1 - cx) < .6, "the lip is just past the wheel's top, on the far side from the fall"
    assert .1 < fz1 - (cz + r + .25) < .4, "the lip is just above the paddle tips"
    assert cx - side * (r + .25) > x1 + .05 if side > 0 else cx + r + .25 < x0 - .05, "the paddles clear the fall"
    assert abs(fy - (cy - .225)) < .3, "the flume lines up with the wheel's width"
    assert f["z0"] >= layout.COURT_Z - 1.5 and layout.top_z(f["x"], f["y"] + .1) == f["z0"]
    assert layout.top_z(cx, cy) == layout.WHEEL_FOOT, "the trestle stands on the crag"
    scene = town.Town()
    town.waterfall(scene)
    wheel = scene.models["WaterWheel"][0]
    rim = [math.hypot(v[0], v[2]) for v in wheel.vertices]
    assert max(rim) >= r + .2 and sum(1 for c in wheel.colors if c == "wood") >= 16 + 16
    # The turn is +b for this east pour: Will confirmed it on cast1, seeing the flume-fed wheel up close (2026-12-04), after
    # first asking for -b ("i was wrong before and now the wheel is turning the wrong way").
    b0, b1 = (tl.frame(10, 4, s_)[0]["WaterWheel", "b"] for s_ in (40.0, 41.0))
    assert side * (b1 - b0) > 0, "the wheel turns the way Will confirmed for a pour on this side"
    assert tl.frame(10, 4, 40.0)[0]["MillWheel", "b"] == b0, "the prayer drum on the axle turns with the wheel"


def test_split_masks_and_bodies_follow_the_original_pose_and_visibility():
    layout, timeline = level_modules.load("monastery_village", "layout", "timeline")
    for minute, second in ((0, 1), (0, 9.5), (0, 19), (0, 23), (45, 4), (45, 11), (5, 0)):
        original, old = timeline.frame(12, minute, second, effects={"Dancer models": 0})
        split, new = timeline.frame(12, minute, second)
        for full, parts in ((layout.DANCER_CELL, layout.SPLIT_DANCER_CELL),
                            (layout.SOLO_CELL, layout.SPLIT_SOLO_CELL)):
            assert old[full] == new[parts]
            assert old[parts] == new[full] == 0
        for i in range(layout.DANCERS):
            for axis in "xycz":
                key = (f"Dancer{i}", axis)
                assert key not in split
                for name in (f"DancerBody{i}", f"Mask{i}"):
                    assert (name, axis) not in original
                    assert split.get((name, axis)) == original.get(key)
