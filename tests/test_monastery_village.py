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
          "Flag colours": (0, 4, 0), "Houses": (0, 24, 14), "Prayer wheels": (0, 500, 108), "Cloud sea": (0, 1, 0)}


def test_the_reference_model_checks_itself():
    tl = level_modules.load("monastery_village", "layout", "timeline")[1]
    tl.selftest()


def test_prayer_wheels_stand_on_the_courtyard_or_a_terrace():
    """Layout 2 (docs/plans/2026-12-03-gompa-layout-and-paths.md): 500 slots, each on the ground it stands on."""
    layout = level_modules.load("monastery_village", "layout")
    assert len(layout.WHEELS) == layout.PRAYER_WHEELS_MAX == 500
    for w in layout.WHEELS:
        assert layout.wheel_ground(w) == w[2], w             # the stair's on their treads, the rest on the ground


def test_bridge_meets_the_ledges_and_flags_clear_the_dancers():
    layout = level_modules.load("monastery_village", "layout")
    east_ledge = next(r for r in layout.PILLAR if r[4] < 0 and r[5] == layout.BRIDGE['z'] and r[2] > layout.STABLE[2])
    far_ledge = layout.FAR[2]
    assert east_ledge[0] < layout.BRIDGE['x0'] <= east_ledge[2]
    assert layout.BRIDGE['x1'] == far_ledge[0] and far_ledge[5] == layout.BRIDGE['z']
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


def test_no_stair_face_lies_in_a_terrace_top():
    """Will, 2026-12-04: "flickering at base of stairs". The stair's foot landing was a stone top flush with terrace C's
    earth top (both z 8), so the two z-fought on the device. No upward face of the stair may lie within 5 cm of the top
    of a terrace piece or rock block it overlaps."""
    layout, town = level_modules.load("monastery_village", "layout", "town")
    scene = town.Town()
    town.stair(scene)
    stair = scene.models["Stair"][0]
    flush = []
    for face in stair.faces:
        pts = [stair.vertices[i] for i in face]
        zs = {round(p[2], 6) for p in pts}
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if len(zs) != 1 or area <= 0:
            continue                                                     # only flat faces looking up
        z = zs.pop()
        for k in range(9):                                               # sample the face, not just its centre
            u, v = (k % 3 + .5) / 3, (k // 3 + .5) / 3
            x = pts[0][0] + (pts[1][0] - pts[0][0]) * u + (pts[-1][0] - pts[0][0]) * v
            y = pts[0][1] + (pts[1][1] - pts[0][1]) * u + (pts[-1][1] - pts[0][1]) * v
            ground = layout.top_z(x, y)
            if ground is not None and abs(ground - z) < .05:
                flush.append((round(x, 2), round(y, 2), z, ground))
    assert not flush, flush[:5]


def test_the_director_matches_the_reference_model_in_the_real_vm():
    import verify_monastery_village_forth as v
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = v.run(Path(tmp))
    assert not bad, "\n".join(bad[:20])
    assert count > 3000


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
        subprocess.run([str(OAS2OAD), f"--prep={PREP}", "-o", str(out), str(OAS / "monasterysettings.oas")],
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
        assert s.printed == (s.kind == 'prayer')
        if not s.printed:
            continue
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
    """As Discus's test: textile's RGB555 page holds flags.tga's exact indices, every row, in image order (cord row first,
    the order the yak sheet's rows have too)."""
    flags, flagtex = level_modules.load("monastery_village", "flags", "flagtex")
    room = ROOT / "wflevels/monastery_village/Room0.tga"
    if not room.exists() or "flags.tga" not in (room.parent / "textile.log.htm").read_text():
        pytest.skip("build the printed level first: bash wflevels/monastery_village/build.sh")
    tga = room.read_bytes()
    width, height = struct.unpack_from('<HH', tga, 12)
    assert tga[16] == 16
    pixels = struct.unpack_from('<' + str(width * height) + 'H', tga, 18 + tga[0])
    rows = [pixels[r * width:(r + 1) * width] for r in range(height)]   # textile's stored order, as the engine loads it
    want = flagtex.indices()
    index = lambda p: ((((p >> 10) & 31) << 3) | ((p >> 5) & 31)) if (p & 31) == 1 else (-1 if p == 0 else -2)
    first = [int(v) for v in want[0]]                                     # the cord row has no holes
    hits = [(r, c) for r in range(height) for c in range(width - flagtex.W + 1)
            if index(rows[r][c]) == first[0] and [index(p) for p in rows[r][c:c + flagtex.W]] == first]
    assert len(hits) == 1, f'flags.tga first row found {len(hits)} times in Room0'
    r0, c0 = hits[0]
    for r in range(flagtex.H):
        assert [index(p) for p in rows[r0 + r][c0:c0 + flagtex.W]] == [int(v) for v in want[r]], r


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
            w = tl.frame(12, 3, period * k / 40)[0]
            assert (name, 3051) not in w, f"{name}'s opacity is written: it would pulse"
            zs.append(w[name, "z"])
        steps = [(b - a) % -spacing for a, b in zip(zs, zs[1:])]      # a wrap of one spacing counts as no jump
        assert max(steps) - min(steps) < 1e-6 and abs(steps[0] + spacing / 40) < 1e-6, (name, steps[:3])


def test_the_water_wheel_is_driven_by_the_waterfall_and_the_fall_is_tall():
    """Will, 2026-12-04, on cast1: "wheel is not lined up with waterfall", "waterfall is not tall enough", then, of the
    wheel centred in the fall: "it can't be in the center of the waterflow". The wheel stands beside the fall with the
    water pouring through the paddles on one side (its centre clear of the water, its paddle tips well inside it), its
    rim and paddles spanning the water's depth, its axle reaching back into the crag; the director turns it so that the
    side under the water moves down; the fall pours off the crag's top from within 1.5 m of the courtyard."""
    layout, town, tl = level_modules.load("monastery_village", "layout", "town", "timeline")
    f = layout.FALL
    cx, cy, cz, r = layout.WATERWHEEL
    x0, x1 = f["x"] - f["w"] / 2, f["x"] + f["w"] / 2
    assert not x0 - .3 < cx < x1 + .3, "the hub must stand clear of the water"
    side = 1 if f["x"] > cx else -1                                              # +1: the water is east of the hub
    tip = cx + side * (r + .25)                                                  # the paddles reach r + 0.25
    assert x0 + .3 < tip < x1 + .3 if side > 0 else x0 - .3 < tip < x1 - .3, (tip, x0, x1)
    assert f["z1"] + r < cz < f["z0"] - layout.FALL_BRINK - r                    # below the brink, above the mist
    assert f["z0"] >= layout.COURT_Z - 1.5, f["z0"]
    assert layout.top_z(f["x"], f["y"] + .1) == f["z0"]                         # the lip is the crag's top edge
    scene = town.Town()
    town.waterfall(scene)
    water = [v[1] for name in [*(f"Fall{g}" for g in range(layout.FALL_GROUPS)), "FallSheet0", "FallSheet1", "WaterfallBrink"]
             for v in scene.models[name][0].vertices]
    wheel, origin, _ = scene.models["WaterWheel"]
    ys = [v[1] + origin[1] for v in wheel.vertices]
    assert max(ys) >= f["y"] + .3, "the axle reaches into the crag behind the fall"
    rim = [v[1] + origin[1] for v in wheel.vertices if math.hypot(v[0], v[2]) > r - .01]
    assert min(rim) < min(water) and max(rim) > max(water) - .1, (min(rim), max(rim), min(water), max(water))
    # +b about y carries a point on the wheel's east side (+x) down: the side under the water must be the one going down
    b0, b1 = (tl.frame(10, 4, s)[0]["WaterWheel", "b"] for s in (40.0, 41.0))
    turn = (b1 - b0) * math.tau
    z_after = -side * math.sin(turn)                                             # a rim point at (side, 0) after the turn
    assert z_after < 0, "the water side of the wheel must move down"
