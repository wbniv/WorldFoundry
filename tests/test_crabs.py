"""Crabs layout and exported zForth tests. Build the level before testing its director."""

import json
import math
import struct
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/crabs/crabs"
with patch.object(sys, "path", [str(ROOT / "wflevels"), *sys.path]):
    from scatter import contains, scatter

POLY = ((0, 0), (5, 0), (5, 1), (3, 1), (3, 5), (0, 5))


def test_random_groups():
    def run(seed):
        return scatter(
            "burrows", seed, POLY, 12, 0.23, 0.12, holes=[(1, 1, 0.52)], support=lambda x, y, r: y - r > 0.3
        )

    sites, _ = run(42)
    assert len(sites) == 12
    assert sites == run(42)[0] and sites != run(43)[0]
    for i, s in enumerate(sites):
        p = s.x, s.y
        assert contains(POLY, *p, 0.23) and math.dist(p, (1, 1)) >= 0.75
        assert s.y >= 0.53
        assert all(math.dist(p, (t.x, t.y)) >= 0.58 for t in sites[:i])
    assert not contains(POLY, 2.9, 0.9, 0.2)
    assert not contains(POLY, 4, 2, 0.1)
    assert not scatter("burrows", 42, POLY, 0, 0.3)[0]
    assert not scatter("burrows", 42, POLY, 4, 5, attempts=10)[0]
    assert sites == run(42)[0]


def test_blue_crab_rigid_bindings_are_symmetric():
    """A shell spine inherited the opposite finger when building the second side."""
    if not (OUT / "blue.iff").is_file():
        pytest.skip("run wflevels/crabs/build.sh")
    bones = json.loads((OUT / "actor-map.json").read_text())["cast"]["Blue"]["bones"]
    mesh = (OUT / "blue.iff").read_bytes()
    start = mesh.index(b"POSE") + 8
    version, count, joints, _ = struct.unpack_from("<4I", mesh, start)
    assert version == 1 and joints == len(bones)
    start += 16 + 52 * joints
    weights = mesh[start:start + count * 8]
    assert set(weights[4::8]) == {255}
    owners = weights[::8]
    for bone in bones:
        if bone.startswith("l"):
            left = bones.index(bone)
            right = bones.index("r" + bone[1:])
            assert owners.count(left) == owners.count(right) > 0, bone


def test_exported_director(tmp_path):
    if not (OUT / "actor-map.json").is_file():
        pytest.skip("run wflevels/crabs/build.sh")
    # Reuse the repository zForth fixture with a recording kind-8 syscall.
    import verify_minute_machine_forth as vm

    data = json.loads((OUT / "actor-map.json").read_text())
    ix = data["indices"]
    fields = data["fields"]
    source = (OUT / "director.fth").read_text().removesuffix("shore-tick\n")
    header = (
        ": r@ ' lit , 0 , ' pickr , ; immediate "
        + ": random 48231 ; : deform-block 182 sys ; 8192 constant JOYSTICK_BUTTON_RIGHT 16384 constant JOYSTICK_BUTTON_LEFT 1 constant JOYSTICK_BUTTON_A\n"
    )
    gen = types.SimpleNamespace(default_indices=lambda: ix, definitions=lambda _: header + source)
    host = vm.HOST.replace('eval("mm-tick")', 'eval("shore-tick")').replace(
        "zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f);",
        """int f=zf_pop(c), a=zf_pop(c);
        zf_push(c,amb[{a,f}]); zf_push(c,1);
      } else if ((int)id == 182) {
        int a=zf_pop(c), kind=zf_pop(c), n=zf_pop(c), b=zf_pop(c);
        if(kind!=8 || n>104 || b!=700) abort();
        printf("POSE %d",a);
        for(int i=0;i<n;i++) printf(" %.9g",mbx[b+i]);
        printf("\\n"); zf_push(c,0);""",
    )
    host = host.replace("mbx[i] = v; }", "mbx[i] = v; if(i>=220 && i<=291 || (i>=400 && i<=498) || (i>=600 && i<=659)) writes.push_back({0, i, v}); }")
    ids, _ = vm.build_with(
        tmp_path,
        host,
        ["X_POS", "Y_POS", "Z_POS", "ROTATION_C", "TIME", "HARDWARE_JOYSTICK1_RAW", "CAMSHOT"],
        gen,
    )
    samples = [2.3 + i / 300 for i in range(231)]
    settings = {
        "View": 0,
        "Layout": 0,
        "Scatter preview": 0,
        "Walk and swim": 1,
        "Claw actions": 1,
        "Feeding morph": 1,
        "Algae wave": 1,
        "Animated reds": 8,
        "Rig updates": 1,
        "Crab meshes": 1,
        "Shore dressing": 1,
        "Water layers": 1,
        "Placement": 0, "Seed mode": 0, "Seed": 1, "Shell pairs": 14,
        "Mud residents": 2, "Forest residents": 8, "Minimum gap": 6,

    }
    commands = []
    # Check the completed fan, the advancing wash, the ebb and a second cycle.
    wash = [0.0, 23.7, 24.6, 25.5, 26.9, 27.0, 50.7, 53.9]
    for t in samples + [3.0, 3.0, 3.0] + wash:
        if len(commands) >= len(samples):
            settings.update(
                {
                    "Layout": (len(commands) - len(samples)) % 3,
                    "Scatter preview": 1,
                    "View": 4,
                    "Animated reds": 2,
                    "Claw actions": 0,
                    "Feeding morph": 0,
                    "Algae wave": 0,
                    "Walk and swim": 0,
                }
            )
        commands.append(
            "".join(f"A {ix['CrabSettings']} {fields[k]} {v}\n" for k, v in settings.items())
            + f"M 1906 {t}\nT\n"
        )
    result = subprocess.run(
        [tmp_path / "host", tmp_path / "bootstrap.fth", tmp_path / "director.fth"],
        input="".join(commands),
        text=True,
        capture_output=True,
        check=True,
    )
    frames = result.stdout.strip().split("END\n")
    assert len(frames) == len(commands)
    ghost = data["cast"]["Ghost"]
    positions = {}
    traces = []
    layouts = []
    for i, frame in enumerate(frames):
        assert "RESULT 0 dsp 0 rsp 0" in frame, frame[-600:]
        calls = {}
        writes = {}
        for line in frame.splitlines():
            row = line.split()
            if row[0] == "POSE":
                calls[int(row[1])] = list(map(float, row[2:]))
            if row[0] == "W":
                writes[int(row[1]), int(row[2])] = float(row[3])
        assert len(calls) == (18 if i < len(samples) else 12)
        for name, spec in data["cast"].items():
            if ix[name] not in calls:
                continue
            channels = calls[ix[name]]
            assert len(channels) == dict(Blue=97, Decorator=93).get(spec["kind"], 91)
            assert all(map(math.isfinite, channels))
        if i >= len(samples):
            layout = (i - len(samples)) % 3
            for j in range(3):
                assert writes[0, 220 + j] == writes[0, 223 + j] == (layout == j)
            if i >= len(samples) + 3:
                t = wash[i - len(samples) - 3] % 27
                filled = sum(writes[0, k] for k in range(230, 272))
                if t == 0 or t >= 25.5:
                    assert filled == 0
                elif t < 24:
                    assert filled == 42
                else:
                    assert 0 < filled < 42
                continue
            layouts.append(writes[ix["Fiddler"], ids["X_POS"]])
            assert calls[ix["Decorator"]][-1] == 0 and calls[ix["Fiddler"]][0] == 0
            assert writes[ix["LookAt"], ids["X_POS"]] == writes[ix["Blue"], ids["X_POS"]]
            continue
        # Reconstruct the right-front leg from the actual local Y turns.
        x = writes[ix["Ghost"], ids["X_POS"]]
        pose = calls[ix["Ghost"]]
        a, b = [pose[11 + 3 * ghost["bones"].index(k)] * math.tau for k in ("r0", "r0shin")]
        fx = x + 0.8 * (
            0.357
            + (0.76 * 1.13 - 0.357) * math.cos(a)
            + 0.19 * math.sin(a)
            + 0.24 * 1.13 * math.cos(a + b)
            - 0.513 * math.sin(a + b)
        )
        z = 0.8 * (
            0.34
            - (0.76 * 1.13 - 0.357) * math.sin(a)
            + 0.19 * math.cos(a)
            - 0.24 * 1.13 * math.sin(a + b)
            - 0.513 * math.cos(a + b)
        )
        phase = x / 0.8 / 0.32
        if phase % 1 < 0.499:
            positions.setdefault(int(phase), []).append(fx)
        traces.append((samples[i], x, fx, z))
    assert len(set(layouts)) == 3 and len(positions) > 10
    drift = max(max(v) - min(v) for v in positions.values())
    assert drift < 0.0002, drift
    assert max(row[3] for row in traces) > 0.09
    print(f"Ghost right front foot, {len(samples)} samples, maximum stance drift {drift:.7f}")
    # Evaluate a full tour, its wrap and overrides against the actual actor tracks.
    def camera_tick(t, view=8, preview=0, buttons=0):
        return (
            f"A {ix['CrabSettings']} {fields['View']} {view}\n"
            f"A {ix['CrabSettings']} {fields['Scatter preview']} {preview}\n"
            f"M {ids['HARDWARE_JOYSTICK1_RAW']} {buttons}\nM 1906 {t}\nT\n"
        )

    times = [i / 4 for i in range(701)]
    tour = [camera_tick(t) for t in times]
    tour.extend([
        camera_tick(175.1, buttons=8192), camera_tick(175.2, buttons=8192),
        camera_tick(175.3), camera_tick(175.4, buttons=1), camera_tick(175.5),
        camera_tick(176), camera_tick(190), camera_tick(202),
        camera_tick(202.1, preview=1), camera_tick(210, view=0),
    ])
    result = subprocess.run(
        [tmp_path / "host", tmp_path / "bootstrap.fth", tmp_path / "director.fth"],
        input=commands[0].split("M 1906")[0] + "".join(tour), text=True, capture_output=True, check=True,
    )
    shots = result.stdout.strip().split("END\n")
    assert len(shots) == len(tour)
    centres = {55: "Fiddler", 71.5: "Blue", 85: "Decorator", 110: "Fiddler", 126.5: "Blue", 145: "Decorator"}
    last = None
    for i, frame in enumerate(shots):
        assert "RESULT 0 dsp 0 rsp 0" in frame
        rows = [line.split() for line in frame.splitlines() if line.startswith("W ")]
        writes = {(int(a), int(field)): float(v) for _, a, field, v in rows}

        def xyz(name):
            return [writes[ix[name], ids[k + "_POS"]] for k in "XYZ"]

        eye, aim = xyz("Camera"), xyz("LookAt")
        assert eye == xyz("cs_wide")
        if i < len(times):
            t = times[i] % 165
            if last:
                assert math.dist(eye, last) < 1.65, times[i]
            last = eye
            if t in centres:
                assert math.dist(xyz(centres[t]), aim) < .6
                assert 1.4 < math.dist(eye, aim) < 2.7
            for swimmer in ("Blue", "Cove"):
                x, y, z = xyz(swimmer)
                assert -1.44 < z <= -.88 and z + .75 < xyz("Tide")[2]
                assert xyz(swimmer + "Shade") == pytest.approx([x+.11, y+.09, -1.419], abs=1e-5)
            if 10 <= t <= 16:
                assert abs(aim[0] + 13.25) < .2
            if 34 <= t <= 40:
                assert abs(aim[0] - xyz("Cove")[0]) < .01
            if not (2 < t < 24 or 26 < t < 48) and all(abs(t - c) >= 6.5 for c in centres):
                assert eye == pytest.approx(data["eye"], abs=1e-6)
                assert aim == pytest.approx([0, 0, 0], abs=1e-6)
        elif i - len(times) < 4:
            assert math.dist(eye, aim) == pytest.approx(3.3 * math.hypot(.55, .79))
        elif i - len(times) == 7:
            assert abs(aim[0] - xyz("Cove")[0]) < .01
        else:
            assert eye == pytest.approx(data["eye"], abs=1e-6)

    # Toggle each cost independently without restarting or moving the camera.
    controls = ("Rig updates", "Crab meshes", "Shore dressing", "Water layers")
    toggles = [None, *controls, None]
    inputs = commands[0].split("M 1906")[0]
    for disabled in toggles:
        inputs += "".join(f"A {ix['CrabSettings']} {fields[k]} {int(k != disabled)}\n" for k in controls)
        inputs += camera_tick(13, view=0)
    result = subprocess.run(
        [tmp_path / "host", tmp_path / "bootstrap.fth", tmp_path / "director.fth"],
        input=inputs, text=True, capture_output=True, check=True,
    )
    for disabled, frame in zip(toggles, result.stdout.strip().split("END\n"), strict=True):
        assert "RESULT 0 dsp 0 rsp 0" in frame
        assert frame.count("POSE ") == (0 if disabled == "Rig updates" else 18)
        values = {int(line.split()[2]): float(line.split()[3]) for line in frame.splitlines()
                  if line.startswith("W 0 ")}
        assert [values[i] for i in range(273, 277)] == [int(k != disabled) for k in controls]

    # Sample at a fixed clock to separate layout changes from ordinary movement.
    # At most 3 * 1500 attempts, with 64 candidates per tick.
    def trial(**changes):
        return "".join(f"A {ix['CrabSettings']} {fields[k]} {v}\n" for k, v in changes.items())

    steps = [trial(Placement=1), trial(Placement=2)]
    steps += [""] * 71
    steps += [trial(**{"Mud residents": 0, "Forest residents": 0, "Shell pairs": 0}),
              trial(**{"Mud residents": 2, "Forest residents": 8, "Shell pairs": 14})]
    steps += [trial(Seed=99, **{"Scatter preview": 1})] + [""] * 71
    steps += [trial(Seed=1)] + [""] * 71
    steps += [trial(Seed=65535, **{"Scatter preview": 0, "Minimum gap": 50})]
    steps += [trial(**{"Scatter preview": 1})] + [""] * 71
    steps += [trial(**{"Seed mode": 1})] + [""] * 71
    log = subprocess.run(
        [tmp_path / "host", tmp_path / "bootstrap.fth", tmp_path / "director.fth"],
        input=commands[0].split("M 1906")[0] + "".join(s+"M 1906 55\nT\n" for s in steps),
        text=True, capture_output=True, check=True,
    )
    state = {}
    snapshots = []
    for frame in log.stdout.strip().split("END\n"):
        assert "RESULT 0 dsp 0 rsp 0" in frame
        changes = [line.split() for line in frame.splitlines() if line.startswith("W ")]
        assert sum(a == "0" and field == "485" for _, a, field, v in changes) <= 64
        state.update({(int(a), int(field)): float(v) for _, a, field, v in changes})
        snapshots.append((state.copy(), frame.count("POSE "), changes))
    assert len(snapshots) == len(steps)
    pooled, first, empty, restored, other, replay = [snapshots[i] for i in (0, 72, 73, 74, 146, 218)]
    assert pooled[0][0, 288] == 1 and first[0][0, 288] == 2
    assert first[1] == restored[1] == 18 and empty[1] == 8
    assert all(empty[0][0, m] == 0 for m in range(600, 617))
    assert all(empty[0][ix["LookAt"], ids[k + "_POS"]] == 0 for k in "XYZ")
    assert all(not (a == "0" and field == "485") for _, a, field, v in first[2] + restored[2])

    def homes(snapshot):
        return [snapshot[0][0, m] for m in range(400, 472)]

    assert homes(first) == homes(restored) == homes(replay)
    assert homes(first) != homes(other)
    deferred, crowded, fresh = snapshots[219], snapshots[291], snapshots[363]
    assert homes(deferred) == homes(first) and deferred[0][0, 285] == 1
    assert crowded[0][0, 285] == 65535 and crowded[0][0, 286] == 50
    assert crowded[0][0, 287] == 4 and crowded[0][0, 291] < 8
    assert crowded[0][0, 494] == 1500
    assert crowded[1] == 8 + crowded[0][0, 290] + crowded[0][0, 291]
    assert fresh[0][0, 285] == 48232  # deterministic stand-in for the engine's random word
    for start, radius, count, includes, excludes in data["patches"]:
        points = [homes(first)[3*i:3*i+2] for i in range(start, start+count)]
        for i, (x, y) in enumerate(points):
            assert all(math.dist((x, y), p) >= (2*radius + 6)/100 - 1e-5 for p in points[:i])

            def clearance(area):
                # Signed distance in centimetres, positive outside.
                cx, cy, *size = area
                dx, dy = abs(100*x-cx), abs(100*y-cy)
                if len(size) == 1:
                    return math.hypot(dx, dy) - size[0]
                u, v = dx-size[0], dy-size[1]
                return math.hypot(max(0, u), max(0, v)) + min(max(u, v), 0)

            assert any(clearance(area) <= -radius+1e-3 for area in includes)
            assert all(clearance(area) >= radius-1e-3 for area in excludes)

    paths = []
    for k, colour in [(1, "#c75c35"), (2, "#00776d")]:
        pts = " ".join(
            f"{40 + 1120 * (t - 2.3):.1f},{480 - 70 * row[k]:.3f}" for row in traces for t in [row[0]]
        )
        paths.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2.5"/>')
    (OUT.parent / "stance.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 390">
    <rect width="960" height="390" fill="#fffaed"/>
    <g font-family="sans-serif" font-size="17">
    <text x="40" y="34">Ghost crab · Sideways dash · X position in level units</text>
    <text x="40" y="60" fill="#c75c35">Body</text><text x="108" y="60" fill="#00776d">Right front foot</text>
    <text x="40" y="368">2.30 s</text><text x="850" y="368">3.07 s</text>
    <text x="330" y="368">Maximum drift during stance {drift:.7f}</text>
    {"".join(paths)}</g></svg>""")


def test_blender_placement_volumes():
    """Editing a volume in memory must change the compiled patch, never the source file."""
    script = """
import bpy, sys
sys.path.insert(0, 'wflevels/crabs')
import placement
scripted = placement.load_patches('scripted')
original = placement.load_patches('blender')
assert [p[:3] for p in original] == [p[:3] for p in scripted]
box = next(o for o in bpy.context.scene.objects if o.get('placement_family') == 'shells'
           and o.get('placement_operation') == 'Include')
box.location.x += .25
box['wf_schema_path'] = '//../../wfsource/source/oas/actboxor.oad'
bpy.context.view_layer.update()
edited = placement.from_scene(bpy.context.scene.objects)
assert edited[0][3][0][0] == original[0][3][0][0] + 25
assert edited[1:] == original[1:]
assert placement.sampler(edited) != placement.sampler(original)
box['placement_operation'] = 'Invalid'
try:
    placement.from_scene(bpy.context.scene.objects)
except ValueError as exc:
    assert box.name in str(exc)
else:
    raise AssertionError('invalid area accepted')
"""
    subprocess.run(["blender", "-b", "--factory-startup", "-t", "2", "--python-exit-code", "1",
                    "--python-expr", script], cwd=ROOT, check=True)
