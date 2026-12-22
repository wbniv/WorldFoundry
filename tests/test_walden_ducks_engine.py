"""The cooked Walden Ducks level: its files, and the level running in the desktop engine at frozen clocks.

`task test-walden-ducks-engine` builds the level and runs this in the linux-test container. The engine's own mailboxes are
compared with wflevels/walden_ducks/timeline.py times SCALE, and the pictures are looked at only to count ducklings.
Plan: docs/plans/2026-12-23-walden-ducks-level.md, Verification 7 to 9.
"""
from __future__ import annotations

import json
import math
import os
import re
import struct
import subprocess
from pathlib import Path

import pytest

import level_modules

np = pytest.importorskip("numpy")
Image = pytest.importorskip("PIL.Image")

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "wflevels/walden_ducks"
OUT = ROOT / "build/walden-ducks-level"
tl, director, stage, cove, drive = level_modules.load("walden_ducks", "timeline", "director", "stage", "cove", "drive")

pytestmark = pytest.mark.skipif(not (OUT / "walden_ducks-standalone.iff").is_file(), reason="run task build-walden-ducks")
needs_engine = pytest.mark.skipif(not os.environ.get("WF_GAME"), reason="set WF_GAME to the container's dev engine")
WALL_MINUTE, WALL_DAY = 1923, 1925
SETTINGS_OAS = ROOT / "wfsource/source/oas/waldenduckssettings.oas"
SUMMER, SPRING, AUTUMN, WINTER = "2026-07-01", "2026-04-20", "2026-10-20", "2027-01-10"
# The plan's four clocks, then what they leave out: the merganser, the raft, the ice, Fast day and the held times.
MOMENTS = [
    (SUMMER, "06:00:00", {"Fast day": 0, "Season": 1}), (SUMMER, "12:30:00", {"Fast day": 0, "Season": 1}),
    (SUMMER, "16:00:00", {"Fast day": 0, "Season": 1}), (SUMMER, "16:00:05", {"Fast day": 0, "Season": 1}),
    (SPRING, "15:20:40", {"Fast day": 0, "Season": 1, "Camera motion": 4}), (AUTUMN, "10:10:10", {"Fast day": 0, "Season": 1, "Camera motion": 2}),
    (WINTER, "10:10:10", {"Fast day": 0, "Season": 1}),
    (SUMMER, "10:01:35", {}), (SUMMER, "10:01:58", {"Camera motion": 2, "Ducklings": 12}), (SUMMER, "10:00:48", {"Season": 2}),
    (SUMMER, "10:00:33", {"Time of day": 3, "Camera motion": 3}), (SUMMER, "10:00:33", {"Time of day": 4, "Camera motion": 1}),
    (SUMMER, "10:00:33", {"Time of day": 1, "Fast day": 0}), (SUMMER, "10:00:33", {"Time of day": 2}),
]


def meshes():
    """Every mesh file of the level: name -> (triangle corners in level metres, uses)."""
    listed = (OUT / "walden_ducks/walden_ducks.lev").read_text(errors="replace")
    out = {}
    for path in sorted((OUT / "walden_ducks").glob("*.iff")):
        data = path.read_bytes()
        if data[:4] != b"MODL" or path.name not in listed:
            continue
        at, end, chunks = 8, 8 + struct.unpack_from("<I", data, 4)[0], {}
        while at < end:
            size = struct.unpack_from("<I", data, at + 4)[0]
            chunks[data[at:at + 4]] = data[at + 8:at + 8 + size]
            at += 8 + (size + 3) // 4 * 4
        points = np.array([v[3:] for v in struct.iter_unpack("<iiIiii", chunks[b"VRTX"])], float) / 65536
        faces = np.array([f[:3] for f in struct.iter_unpack("<4h", chunks[b"FACE"])])
        out[path.name] = points[faces]
    return out


def date(text):
    y, m, d = map(int, text.split("-"))
    return tl.day_of_year(m, d)


def reference(day, clock, numbers):
    """(timeline Clock, timeline Settings, view name) of a moment, from the settings' numbers."""
    h, m, sec = clock.split(":")
    s = {**stage.SETTINGS, **numbers}
    return (tl.Clock(date(day), int(h) * 3600 + int(m) * 60 + float(sec)),
            tl.Settings(time=tl.TIMES[stage.time_index(s)], season=tl.SEASONS[s["Season"]], ducklings=s["Ducklings"], paddle=bool(s["Paddle"])),
            stage.VIEWS[s["Camera motion"]])


# ---- The files ----------------------------------------------------------------------------------------------------------
def test_every_triangle_is_big_enough():
    """Plan step 7, on what the exporter wrote."""
    found = meshes()
    assert {"blackduck.iff", "blackduckling.iff", "woodduckdrake.iff", "woodduckhen.iff", "merganserdrake.iff", "wake.iff", "pond.iff"} <= set(found)
    small = {n: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).min() / 2 * 1e6 for n, t in found.items()}
    name = min(small, key=small.get)
    print(f"\nsmallest triangle of {len(found)} meshes, {sum(map(len, found.values()))} triangles: {small[name]:.1f} mm2 in {name}")
    assert small[name] >= 30
    # The ducks are four times life size: compare with the models' own record.
    for d in json.loads((ROOT / "wflevels/walden_duck_assets/models.json").read_text())["ducks"]:
        long = np.ptp(found[d["object"].lower() + ".iff"][..., 0])
        assert long == pytest.approx(d["length_m"] * tl.SCALE, abs=0.004), d["object"]


def test_joints_are_in_the_blocks_order():
    exported = json.loads((OUT / "walden_ducks/actor-map.json").read_text())
    models = {d["kind"]: tuple(d["joints"]) for d in json.loads((ROOT / "wflevels/walden_duck_assets/models.json").read_text())["ducks"]}
    assert len(exported["joints"]) == len(tl.ACTORS)
    for a, name in exported["ducks"].items():
        want = tl.ADULT_JOINTS if a in tl.ADULTS else tl.DUCKLING_JOINTS
        assert tuple(exported["joints"][name]) == want, name
        assert models["black" if a in tl.ADULTS else "duckling"] == want
    assert [exported["indices"][exported["ducks"][a]] for a in tl.ACTORS] == list(range(exported["indices"]["Hen"], exported["indices"]["Hen"] + 16))


def test_the_settings_are_the_plans():
    """The level's own fields, and the Clocks standard's Time of day from its shared include."""
    own = SETTINGS_OAS.read_text()
    assert own.count("@include clocktime.inc") == 1
    text = own + (SETTINGS_OAS.parent / "clocktime.inc").read_text()
    want = {"Time of day": (0, 4, 0, "Local|Dawn|Day|Dusk|Night"), "Fast day": (0, 1, 1, ""),
            "Season": (0, 4, 0, "Summer|Local|Spring|Autumn|Winter"), "Ducklings": (0, 12, 7, ""),
            "Camera motion": (0, 4, 0, "Journey|Still|Brood|Wood ducks|Merganser"), "Paddle": (0, 1, 1, ""), "Wakes": (0, 1, 1, "")}
    got = {n: (int(a), int(b), int(c), choices) for n, a, b, c, choices, _ in
           re.findall(r'TYPEENTRYINT32\(([\w ]+),,(\d+),(\d+),(\d+),"([^"]*)",(\S+)SHOW_AS_LIVE,', text)}
    assert got == want
    assert want["Season"][3] == "|".join(tl.SEASONS) and want["Camera motion"][3] == "|".join(stage.VIEWS)
    assert {n: v[2] for n, v in got.items()} == stage.SETTINGS


def test_the_two_time_settings_pick_every_time():
    """Local is Fast day or the real time; a pinned part of the day wins over Fast day."""
    picked = {(t, f): tl.TIMES[stage.time_index({"Time of day": t, "Fast day": f})] for t in range(5) for f in (0, 1)}
    assert picked == {(0, 1): "Fast day", (0, 0): "Local"} | {(t, f): n for t, n in enumerate(("Dawn", "Day", "Dusk", "Night"), 1) for f in (0, 1)}


def test_wakes_and_water():
    for angle in cove.wake_angles(cove.wake()):
        assert angle == pytest.approx(19.5, abs=0.01)
    assert len(cove.water().faces) == 1
    # Flat layers lie at least 3 cm of level apart, above the water and each other.
    layers = [0, cove.SHADE_Z, cove.PAD_Z, cove.WAKE_Z, cove.GLINT_Z]
    assert all((b - a) * tl.SCALE >= 0.03 - 1e-9 for a, b in zip(layers, layers[1:]))
    # The engine draws see-through faces farthest middle first. The water's middle must be beyond everything on it for any shot.
    middle = np.mean(cove.water().points, axis=0)
    for shape in (cove.glints(41), cove.glints(43), cove.shade()):
        on_it = np.array(shape.points).reshape(-1, 3, 3).mean(1)
        for beat in range(240):
            for season in ("Summer", "Spring", "Autumn"):
                eye, aim = (np.array(v) / tl.SCALE for v in stage.camera(tl.Clock(182, 36000 + beat), tl.Settings(season=season)))
                ahead = (aim - eye) / np.linalg.norm(aim - eye)
                assert (middle - eye) @ ahead > ((on_it - eye) @ ahead).max()


def test_nothing_stands_in_a_swimming_line():
    ducks = [(x, y) for r in (tl.FEED_ROUTE, tl.CROSSING_ROUTE, tl.BANK_ROUTE, tl.DEEP_ROUTE, tl.RAFT_ROUTE) for x, y in zip(r.xs, r.ys)]
    for x, y in ducks:
        assert cove.height(x, y) < -0.2, f"land or shallows under a swimming duck at {x:.2f}, {y:.2f}"
    for shape in (cove.rushes(False), cove.rushes(True), cove.boulders()):
        near = min(math.dist(p[:2], d) for p in shape.points if p[2] < 0.12 for d in ducks)
        assert near > 0.09


def test_the_camera_keeps_its_distance():
    """At any second of the loop, in every season and view: inside the room, over water, never straight down on its aim, and
    without a jump except where the plan allows a cut."""
    room = json.loads((OUT / "walden_ducks/actor-map.json").read_text())["room"]
    top = 0
    for season in tl.SEASONS:
        if season == "Local":
            continue
        for view in stage.VIEWS:
            last = None
            for tick in range(0, 2400, 2):
                eye, aim = stage.camera(tl.Clock(182, 36000 + tick / 10), tl.Settings(season=season, ducklings=12), view)
                assert all(room[k] < eye[k] < room[k + 3] and room[k] < aim[k] < room[k + 3] for k in range(3))
                assert math.dist(eye[:2], aim[:2]) > 2 and eye[2] > 1.4
                assert cove.height(eye[0] / 4, eye[1] / 4) < 0, (season, view, tick, eye)
                if last:
                    top = max(top, math.dist(eye, last[0]) / 0.2, math.dist(aim, last[1]) / 0.2)
                last = eye, aim
    print(f"\nfastest camera or aim in Fast day: {top / 4:.2f} m/s of life")
    assert top / 4 < 4


# ---- The engine ---------------------------------------------------------------------------------------------------------
@needs_engine
def test_the_engine_puts_every_duck_where_the_timeline_does():
    """Plan step 8. Positions in life centimetres, headings in turns, at frozen clocks."""
    worst_all, count = (0, ""), 0
    for day, clock, numbers in MOMENTS:
        at, settings, view = reference(day, clock, numbers)
        with drive.Engine(f"{day}T{clock}", numbers, log=OUT / "test.log") as e:
            got, m, want = e.ducks(), tl.resolve(at, settings), tl.frame(at, settings)
            extra = e.cells([*range(stage.SHOT, stage.SHOT + 6), *(stage.WAKES + k for k in range(4)), *stage.SKY_CELLS, 1180, stage.REFUSED,
                             stage.DICTIONARY, *stage.season_cells()])
            sun = e.read((e.ix[a], c) for a in ("Sun", "Ambient") for c in stage.DNS.RGB)
            stands = e.read((e.ix["Camera"], c) for c in (drive.X_POS, drive.Y_POS, drive.Z_POS))
        off, turned = (0, ""), (0, "")
        for a, pose in want.items():
            x, y, z, h, shown = got[a]
            off = max(off, (math.dist((x, y, z), [v * tl.SCALE for v in (pose.x, pose.y, pose.z)]) / tl.SCALE * 100, a))
            turned = max(turned, (abs((h - pose.heading + 0.5) % 1 - 0.5), a))
            assert shown == pose.visible, (clock, a)
        count, worst_all = count + len(want), max(worst_all, (*off, clock))
        print(f"\n{day} {clock} {numbers}: 16 ducks, {sum(p.visible for p in want.values())} drawn; worst position {off[0]:.4f} cm of life ({off[1]}), "
              f"heading {turned[0]:.6f} turns ({turned[1]}); dictionary {extra[stage.DICTIONARY]:.0f} of 131072 bytes", end="")
        assert off[0] < 1 and turned[0] < 0.005
        # The camera, the light, the wakes and the season's scenery.
        eye, aim = stage.camera(at, settings, view)
        assert [extra[stage.SHOT + k] for k in range(6)] == pytest.approx([*eye, *aim], abs=0.01)
        assert list(stands.values()) == pytest.approx(eye, abs=0.01)
        assert extra[1180] == pytest.approx(m.look_seconds % 86400, abs=0.5)
        day_light = stage.DNS.daylight(m.look_seconds, stage.DNS.DAWN, stage.DNS.DUSK, stage.DNS.FADE)
        warm = stage.DNS.warmth(day_light)
        for (name, cell), v in stage.DNS.light_writes(stage.LIGHTS, day_light, warm).items():
            assert sun[e.ix[name], cell] == pytest.approx(v, abs=0.01), (clock, name)
        _, cells = stage.DNS.sky(day_light, warm, "Sky", stage.SKY_CELLS, stage.WARM_OPACITY)
        assert {c: extra[c] for c in stage.SKY_CELLS} == cells
        places = tl.places(at, settings)
        for k, a in enumerate(tl.ADULTS):
            p = places[a]
            strength = p.visible * min(1, p.speed / tl.CRUISE) * min(1, max(0, 1 + p.z / 0.1))
            if abs(strength - 0.02) > 0.005:
                assert extra[stage.WAKES + k] == (strength > 0.02), (clock, a)
        for cell, seasons in stage.season_cells().items():
            assert extra[cell] == (tl.SEASONS.index(m.season) in seasons), cell
        assert extra[stage.REFUSED] == 0, "deform-block refused a pose"
        assert extra[stage.DICTIONARY] < 131072 * 0.75
        assert drive.trouble(e.log) == []
    print(f"\n{count} positions matched in {len(MOMENTS)} runs; worst {worst_all[0]:.4f} cm of life ({worst_all[1]} at {worst_all[2]})")


def blobs(mask, least):
    """How many separate patches of at least `least` pixels."""
    mask, found = mask.copy(), 0
    for y, x in np.argwhere(mask):
        if not mask[y, x]:
            continue
        size, todo = 0, [(y, x)]
        mask[y, x] = False
        while todo:
            r, c = todo.pop()
            size += 1
            for v, u in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= v < mask.shape[0] and 0 <= u < mask.shape[1] and mask[v, u]:
                    mask[v, u] = False
                    todo.append((v, u))
        found += size >= least
    return found


@needs_engine
def test_the_ducklings_setting_shows_that_many(tmp_path):
    """Plan step 9: in the visibility cells the engine reads, and by counting yellow birds in the picture."""
    pictures = {}
    for n in (0, 7, 12):
        with drive.Engine(f"{SUMMER}T15:59:59", {"Fast day": 0, "Camera motion": 1, "Ducklings": n}, log=OUT / "test.log", size=(1920, 1080)) as e:
            shown = [e.ducks()[a][4] for a in tl.DUCKLINGS]
            e.capture(tmp_path / f"{n}.png")
        assert shown == [1] * n + [0] * (12 - n)
        pictures[n] = np.asarray(Image.open(tmp_path / f"{n}.png").convert("RGB")).astype(int)
        assert drive.trouble(e.log) == []
    counted = {}
    for n in (0, 7, 12):
        new = np.abs(pictures[n] - pictures[0]).max(-1) > 60
        counted[n] = blobs(new, 12)
    print(f"\nducklings asked for: seen in the picture {counted}")
    assert counted == {0: 0, 7: 7, 12: 12}


@needs_engine
def test_paddle_and_wakes_off():
    at = f"{SUMMER}T10:00:50"
    legs = [director.ADULT_BLOCK + 3 * tl.ADULT_JOINTS.index(j) + 1 for j in ("leg_l", "leg_r")]
    seen = {}
    for on in (1, 0):
        with drive.Engine(at, {"Paddle": on, "Wakes": on}, log=OUT / "test.log") as e:
            got = e.cells(legs + [stage.WAKES + k for k in range(4)])
        seen[on] = [got[c] for c in legs], [got[stage.WAKES + k] for k in range(4)]
    assert any(seen[1][0]) and any(seen[1][1])
    assert not any(seen[0][0]) and not any(seen[0][1])


def test_build_script_help():
    r = subprocess.run(["bash", str(HERE / "build.sh"), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "build/walden-ducks-level" in r.stdout


@needs_engine
@pytest.mark.parametrize("day, numbers, rate, cell, turns", [
    (SUMMER, {"Fast day": 0, "Season": 1, "Ducklings": 12}, 1800, WALL_DAY, 1),      # midnight to midnight and a little more
    (SPRING, {"Season": 1}, 12, WALL_MINUTE, 5),                                # a whole Fast day, whistle included
])
def test_a_whole_day_runs_without_trouble(day, numbers, rate, cell, turns):
    """An actor outside the room, shown or not, ends the engine without a word, and only at the moment it is there."""
    with drive.Engine(f"{day}T00:00:10", numbers, log=OUT / "test.log", rate=rate) as e:
        e.bridge.watch(e.boss, cell)
        e.until(lambda: not math.isnan(e.value(cell)), "clock")
        first = e.value(cell)
        e.until(lambda: e.value(cell) >= first + turns, "end of the day")
        assert e.cells([stage.REFUSED])[stage.REFUSED] == 0
    assert drive.trouble(e.log) == []
