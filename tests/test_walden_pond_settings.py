"""Exercise the exported Walden director in the engine's zForth VM."""

from contextlib import contextmanager
from datetime import date
import json
import re

import pytest

import test_clocks_settings_forth as clocks


@pytest.fixture(scope="module")
def sample(tmp_path_factory):
    with director_frames(tmp_path_factory.mktemp("walden")) as run:
        yield run


@contextmanager
def director_frames(folder):
    level = "walden_pond"
    # The production script runs its body directly. Give that body a name
    # so the test can evaluate arbitrary frames in one persistent VM.
    source = clocks.director(level)
    definitions, body = source.split("\ncove-tick\n")

    class Director(clocks.Generator):
        def definitions(self, _indices):
            return (
                # Observe the actual POSE call as well as its input channels.
                ": deform-block 173 sys ;\n"
                + definitions
                + "\n: frame cove-tick\n"
                + body
                + " ;\n"
            )

    names = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", source)))
    # Copy each skin block at submission, before the following goose reuses it.
    host = clocks.host_source("frame").replace(
        "else if ((int)id == 172)",
        """else if ((int)id == 173) {
            int actor = zf_pop(c), kind = zf_pop(c), count = zf_pop(c), first = zf_pop(c);
            if (first == 1250) {
                writes.push_back({-1, 1800, float(actor)});
                writes.push_back({-1, 1801, float(kind)});
                writes.push_back({-1, 1802, float(count)});
                writes.push_back({-1, 1803, float(first)});
            }
            if (first == 1400 && kind == 8) {
                writes.push_back({actor, 2000, float(count)});
                for (int j=0; j<count; j++)
                    writes.push_back({actor, 2001+j, mbx[first+j]});
            }
            zf_push(c,0.0f);
        }
        else if ((int)id == 172)""",
    )
    ids, actors = clocks.vm.build_with(folder, host, names, Director(level))
    settings = json.loads(
        (
            clocks.ROOT
            / "android/screensaver/src/clocks/assets/walden-pond-settings.json"
        ).read_text()
    )["objects"][0]
    assert actors["WaldenSettings"] == settings["owner"]
    keys = {f["key"]: int(f["id"]) for f in settings["settings"]}
    clock = clocks.Clock(folder, ids)

    def run(hour, second, day="2026-06-21", elapsed=0, **changes):
        defaults = {
            "Reflection quality": 1,
            "Ice transition": 1,
            "Dial protection": 1,
            "Mist": 1,
            "Precipitation": 1,
            "Cloud shading": 1,
            "Impact rings": 1,
            "Loon size": 1,
            "Sky sheen": 1,
            "Bank trees": 1,
            "Adult ducks": 4,
            "Black duck hen": 1,
            "Wood duck drake": 1,
            "Wood duck hen": 1,
            "Merganser": 1,
            "Show ducklings": 1,
            "Breathing": 1,
            "Blinking": 1,
            "Head turns": 1,
            "Parade": 1,
            "Blue jay": 1,
            "Fish rises": 1,
            "Migrating geese": 1,
            "Fireflies": 1,
            "Floating leaves": 1,
            "Red squirrel": 1,
            "Kingfisher": 1,
            "Deer": 1,
            "Hourly waves": 1,
            "Loon dive": 1,
            "Marker flashes": 1,
            "Train": 1,
            "Smoke": 1,
            "Steam": 1,
            "Train reflection": 1,
            "Smoke detail": 1,
            "Draw smoke": 1,
            "Ripples": 1,
            "Shore reflection": 1,
        }
        clock.clear()
        for key, value in (defaults | changes).items():
            clock.setting(settings["owner"], keys[key], value)
        days = (date.fromisoformat(day) - date(2000, 1, 1)).days
        clock.proc.stdin.write(f"M {ids['WALL_DAY']} {days}\n")
        clock.proc.stdin.write(f"M {ids['TIME']} {elapsed}\n")
        status, dsp, rsp, writes = clock.frame(3600 * hour + second)
        assert (status, dsp, rsp) == (0, 0, 0), (hour, second)
        state = {n: v for (a, n), v in writes.items() if a == -1}
        for name, channel in (
            ("Pivot", "Z_SCALE"),
            ("LoonHead", "ROTATION_C"),
            ("LoonEye", "ROTATION_C"),
            ("Hour", "ROTATION_B"),
            ("Minute", "ROTATION_B"),
        ):
            state[name] = writes[actors[name], ids[channel]]
        for name in ("IceDial", "Mirror", "MirrorWash", "Sheen"):
            state[name] = writes[actors[name], ids["MATERIAL_OPACITY"]]
        state["plume"] = {
            name: tuple(
                writes[actor, ids[channel]]
                for channel in (
                    "X_POS",
                    "Z_POS",
                    "X_SCALE",
                    "Z_SCALE",
                    "MATERIAL_OPACITY",
                )
            )
            for name, actor in actors.items()
            if name.startswith(("Smoke", "Wisp"))
            and (actor, ids["MATERIAL_OPACITY"]) in writes
        }
        state["visitors"] = {
            name: tuple(writes[actors[name], ids[axis + "_POS"]] for axis in "XYZ")
            for name in ("Squirrel", "Kingfisher", "Doe")
            if (actors[name], ids["X_POS"]) in writes
        }
        if state["visitors"]:
            (name,) = state["visitors"]
            assert (state[1800], state[1801], state[1803]) == (actors[name], 8, 1250)
            state["rotation"] = [
                writes.get((actors[name], ids["ROTATION_" + axis]), 0) for axis in "BC"
            ]
            if name == "Doe":
                state["shadow"] = [
                    writes[actors["DoeShadow"], ids[a + "_POS"]] for a in "XYZ"
                ]
        state["seasonal"] = {
            name: dict(
                position=[writes[actor, ids[a + "_POS"]] for a in "XYZ"],
                rotation=[writes.get((actor, ids["ROTATION_" + a]), 0) for a in "ABC"],
                opacity=writes.get((actor, ids["MATERIAL_OPACITY"]), 1),
                scale=writes.get((actor, ids["X_SCALE"]), 1),
                angles=[
                    writes[actor, 2001 + j]
                    for j in range(int(writes.get((actor, 2000), 0)))
                ],
            )
            for name, actor in actors.items()
            if name.startswith(
                ("BlueJay", "Trout", "FishRings", "Goose", "Maple", "Blink")
            )
            and (actor, ids["X_POS"]) in writes
        }
        return state

    try:
        yield run
    finally:
        clock.close()


def test_calendar_and_live_override(sample):
    for day, season in [
        ("2024-02-29", 4),
        ("2024-03-01", 1),
        ("2026-05-31", 1),
        ("2026-06-01", 2),
        ("2026-08-31", 2),
        ("2026-09-01", 3),
        ("2026-11-30", 3),
        ("2026-12-01", 4),
        ("2027-01-01", 4),
    ]:
        for choice in [1, 2, 3, 4, 0]:
            state = sample(6, 0, day, Season=choice)
            selected = choice or season
            assert [i for i in range(1, 5) if state[769 + i]] == [selected], day
            assert state[700] == state[701] == int(state[791] < 1)
            assert not state[780] or state[791] < 0.01


def test_hour_signals(sample):
    for h in range(24):
        count = h % 12 or 12
        for index in reversed(range(13)):
            start = 1 + index * 1.4
            for age in [0, 0.99, 1, 1.19, 1.2, 1.36]:
                frame = sample(h, start + age)
                assert frame[782] == int(index < count and age < 1.35)
                assert frame[783] == int(index < count and 1 <= age < 1.2)


def test_independent_cues(sample):
    assert sample(6, -1)[780]
    assert sample(6, 0.35)[781]
    assert not sample(6, 1)[780]
    assert sample(6, 18)[780]
    assert not sample(6, 24)[780]
    assert not sample(6, 0, **{"Loon dive": 0})[780]
    for key, off, on in [("Hourly waves", 782, 783), ("Marker flashes", 783, 782)]:
        state = sample(6, 9.1, **{key: 0})
        assert not state[off] and state[on]
    assert sample(0, 17.45, Season=4)[783]
    assert not any(sample(6, 2.1, Parade=0)[i] for i in (780, 781, 782, 783, 730))
    assert not sample(6, 62.1)[783]


def test_open_by_default(sample):
    date = "2026-12-23"
    assert sample(19, 480, date)[791] == 0
    auto = {"Seasonal ice": 1}
    assert 0 < sample(19, 480, date, **auto)[791] < 1
    for cover in (0, 50, 100):
        manual = {"Manual ice": 1, "Ice coverage": cover}
        assert sample(19, 480, date, **auto, **manual)[791] == cover / 100


def test_acceleration_and_ice(sample):
    for i, duration in enumerate((300, 900, 1800, 3600)):
        for fraction, cover in [
            (0, 1),
            (1 / 16, 0.5),
            (0.25, 0),
            (37 / 48, 0.5),
            (0.95, 1),
            (1, 1),
        ]:
            state = sample(
                6,
                duration * fraction,
                Season=5,
                **{"Year length": i, "Seasonal ice": 1},
            )
            assert state[791] == pytest.approx(cover, abs=0.0003)
    for cover in (0, 25, 50, 75, 100):
        state = sample(
            6, 9.1, **{"Manual ice": 1, "Ice coverage": cover, "Reflection quality": 3}
        )
        assert sum(state[i] for i in range(1050, 1066)) == cover * 16 // 100
        assert state[800] == (3 if cover < 100 else 0)
        assert state[783]


def test_daylight_weather(sample):
    assert sample(0, 0)[753]
    assert sample(12, 0)[751]
    assert sample(12, 0, **{"Time of day": 3})[799]
    assert sample(12, 0, Weather=2)[1071]
    assert sample(12, 0, Weather=3)[1076]
    assert not sample(12, 0, Weather=3, Season=4, **{"Seasonal ice": 1})[1076]
    assert sample(12, 0, Weather=4)[1074]
    assert not sample(12, 0, Weather=4, Precipitation=0)[1074]


def test_mask_and_foliage(sample):
    for pos in (1, 10, 25, 51, 83, 100):
        state = sample(
            6,
            0,
            Season=5,
            **{"Seasonal ice": 1, "Year position": pos, "Ice transition": 2},
        )
        assert state[805] == state[791]
        for group in range(8):
            assert sum(state[1100 + 8 * s + group] for s in range(4)) == 1
    assert sample(0, 0, "2024-02-29")[790] == pytest.approx(11 + 28 / 29, abs=1e-5)
    assert sample(0, 0, "2100-02-28")[790] == pytest.approx(11 + 27 / 28, abs=1e-5)


def test_open_water_flock(sample):
    for count in (0, 7, 12):
        state = sample(12, 0, Ducks=1, Ducklings=count, Paddle=1, Wakes=1)
        assert state[1147] == 1
        assert [state[i] for i in range(1150, 1166)] == (
            [1] + [1] * count + [0] * (12 - count) + [1] * 3
        )
        assert state[1193] != 0  # head yaw on the final adult
    for overrides in ({"Ducks": 0}, {"Ducks": 1, "Season": 4, "Seasonal ice": 1}):
        state = sample(12, 0, Ducklings=12, Wakes=1, **overrides)
        assert state[1147] == 0
        assert not any(state[i] for i in range(1150, 1166))
    still = sample(12, 0, Ducks=1, Ducklings=7, Paddle=0)
    assert still[1193] == still[1140] == 0


def test_flock_selection(sample):
    adults = ("Black duck hen", "Wood duck drake", "Wood duck hen", "Merganser")

    def check(expected, chicks=7, wakes=True, **settings):
        state = sample(10, 0, **({"Ducks": 1, "Ducklings": 7, "Wakes": 1} | settings))
        assert [state[i] for i in (1150, 1163, 1164, 1165)] == expected
        assert [state[i] for i in range(1232, 1236)] == (expected if wakes else [0] * 4)
        chicks = chicks if expected[0] else 0
        assert [state[i] for i in range(1151, 1163)] == [1] * chicks + [0] * (
            12 - chicks
        )

    for count in range(5):
        check([1] * count + [0] * (4 - count), **{"Adult ducks": count})
    for name in adults:
        check([int(a != name) for a in adults], **{name: 0})
    check([0, 1, 1, 0], **{"Black duck hen": 0, "Adult ducks": 2})
    check([1] * 4, chicks=0, **{"Show ducklings": 0})
    check([1] * 4, wakes=False, Wakes=0)
    check([0] * 4, chicks=0, Ducks=0)
    check([0] * 4, chicks=0, Season=4, **{"Seasonal ice": 1})


def test_pivot_motion_keeps_time(sample):
    still = sample(10, 480, elapsed=2.46, Breathing=0, Blinking=0, **{"Head turns": 0})
    assert still["Pivot"] == 1 and still[1132] == 1
    assert still["LoonHead"] == still["LoonEye"] == 0
    for t in (0, 1.15, 2.46, 3.45, 9):
        frame = sample(10, 480, elapsed=t)
        assert frame["LoonHead"] == frame["LoonEye"]
        assert frame[1132] == int(t != 2.46)
        assert (frame["Hour"], frame["Minute"]) == (still["Hour"], still["Minute"])
    assert sample(10, 480, elapsed=1.15)["Pivot"] > 1
    assert sample(10, 480, elapsed=3.45)["Pivot"] < 1
    assert sample(10, 480, elapsed=2.46)["LoonHead"] < 0
    assert sample(9, 3599)["LoonHead"] < 0
    assert sample(9, 3599, **{"Loon dive": 0})["LoonHead"] == 0


def test_sheen_independent_of_glints(sample):
    dusk = {"Time of day": 3}
    for key in ("Ripples", "Shore reflection"):
        frame = sample(12, 0, **dusk, **{key: 0})
        assert frame[1081] and frame["Sheen"] > 0.8
    assert not sample(12, 0, **dusk, Weather=3)[1081]
    assert not sample(12, 0, **{"Time of day": 4})[1081]
    frame = sample(12, 0, **dusk, **{"Sky sheen": 0})
    assert not frame[1081] and frame[788]


def test_ice_sweep(sample):
    for transition in (1, 2):
        for quality in range(5):
            forward = {}
            for percent in [*range(101), *range(100, -1, -1)]:
                frame = sample(
                    6,
                    0,
                    Ducks=1,
                    Weather=3,
                    **{
                        "Manual ice": 1,
                        "Ice coverage": percent,
                        "Ice transition": transition,
                        "Reflection quality": quality,
                    },
                )
                assert frame[800] == (quality if percent < 100 else 0)
                assert frame[780] == frame[1076] == frame[1148] == int(percent == 0)
                assert frame["MirrorWash"] == frame["Mirror"]
                assert frame[775] == frame[1083] == int(frame["Mirror"] > 0)
                assert frame[778] == int(frame["IceDial"] > 0)
                assert frame["IceDial"] / 0.76 + frame["Mirror"] == pytest.approx(
                    1, abs=0.0001
                )
                assert frame["Mirror"] == forward.setdefault(percent, frame["Mirror"])
            assert forward[0] == 1 and forward[100] == 0
            assert 0 < forward[86] < 1
            assert all(0 <= forward[i] - forward[i + 1] < 0.13 for i in range(100))
    for percent in (49, 50):
        frame = sample(
            6, 0, **{"Ice transition": 0, "Manual ice": 1, "Ice coverage": percent}
        )
        assert frame[791] == int(percent == 50)


def test_loon_size_never_moves_the_hands(sample):
    for h, m in [(3, 15), (6, 0), (7, 35), (10, 8), (11, 55), (12, 0)]:
        ref = sample(h, m * 60)
        for size, scale in enumerate((0.8, 1, 1.2)):
            for motion in (0, 1):
                frame = sample(
                    h,
                    m * 60,
                    elapsed=2.46,
                    Breathing=motion,
                    Blinking=motion,
                    **{"Loon size": size, "Head turns": motion},
                )
                if not motion:
                    assert frame["Pivot"] == pytest.approx(scale, abs=0.0001)
                assert (frame["Hour"], frame["Minute"]) == (ref["Hour"], ref["Minute"])
                assert frame["Hour"] == pytest.approx(
                    (h % 12 + m / 60) / 12, abs=0.0001
                )
                assert frame["Minute"] == pytest.approx(m / 60, abs=0.0001)


def test_five_minute_year(sample):
    frames = [sample(12, t, Season=5, **{"Seasonal ice": 1}) for t in range(301)]
    assert frames[0][791] == frames[-1][791] == 1
    assert frames[150][791] == 0
    assert all(abs(a[791] - b[791]) < 0.05 for a, b in zip(frames, frames[1:]))
    assert all(bool(f[1083]) or bool(f[778]) for f in frames)


def test_fallback_tiles_the_pond(monkeypatch):
    monkeypatch.syspath_prepend(str(clocks.ROOT / "wflevels/walden_pond"))
    import shore_ice

    area = [0.0] * shore_ice.BANDS
    for i, (a, b, c) in shore_ice.contours():
        signed = ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        assert signed < 0
        area[i] -= signed
    assert min(area) > 0
    assert sum(area) == pytest.approx(1 - shore_ice.FAR, abs=1e-7)


def test_left_bank_follows_the_far_seasons(sample):
    for season in (1, 2, 3, 4, 5):
        on = sample(12, 0, Season=season)
        off = sample(12, 0, Season=season, **{"Bank trees": 0})
        assert on[1084] == 1 and off[1084] == 0
        assert sum(on[1200 + i] for i in range(32)) == 8
        for i in range(32):
            assert on[1200 + i] == on[1100 + i] == off[1100 + i]
            assert not off[1200 + i]


def test_plume_detail_and_drawing_are_independent(sample):
    gates = (704, 706, 707, 708)
    for detail, prefix, indices, visible in (
        (3, "Smoke", range(30), (1, 1, 0, 0)),
        (0, "Wisp", range(0, 10, 2), (0, 0, 1, 0)),
        (2, "Smoke", range(0, 30, 3), (1, 0, 0, 0)),
        (1, "Wisp", range(10), (0, 0, 1, 1)),
    ):
        settings = {"Smoke detail": detail, "Crossing": 2}
        frame = sample(10, 5, **settings)
        assert tuple(frame[i] for i in gates) == visible
        assert set(frame["plume"]) == {prefix + str(i) for i in indices}
        for x, z, sx, sz, opacity in frame["plume"].values():
            assert x > 0 and z > 0 and sx > 0 and sz > 0 and 0 <= opacity <= 1
        hidden = sample(10, 5, **settings, **{"Draw smoke": 0})
        assert hidden["plume"] == frame["plume"]
        assert not any(hidden[i] for i in gates)
        assert sample(10, 25, **settings)["plume"] == frame["plume"]
        assert sample(10, 6, **settings)["plume"] != frame["plume"]
        assert sample(10, 5, **settings, Steam=0)[705] == 0
        for second, changes in (
            (12, {}),
            (17, {}),
            (5, {"Smoke": 0}),
            (5, {"Train": 0}),
            (5, {"Parade": 0}),
        ):
            quiet = sample(10, second, **settings, **changes)
            assert not any(quiet[i] for i in gates)
            assert not quiet["plume"]
            if changes == {"Smoke": 0}:
                assert quiet[705] == quiet[740] == 1


@pytest.mark.parametrize(
    "index,actor,control,joints",
    [
        (0, "Squirrel", "Red squirrel", 12),
        (1, "Kingfisher", "Kingfisher", 7),
        (2, "Doe", "Deer", 18),
    ],
)
def test_quarter_hours(sample, index, actor, control, joints):
    start = (index + 1) * 900
    for offset in (-0.1, 0, 2.125, 4, 7.99, 8, 10):
        state = sample(10, start + offset)
        active = 0 <= offset < 8
        assert [state[1236 + i] for i in range(3)] == [
            int(active and i == index) for i in range(3)
        ]
        assert list(state["visitors"]) == ([actor] if active else [])
        if active:
            assert state[1802] == 3 * joints
            review = sample(
                10, 0, elapsed=index * 10 + offset, **{"Wildlife timing": 1}
            )
            assert review["visitors"][actor] == pytest.approx(
                state["visitors"][actor], abs=0.001
            )
            for cell in range(1250, 1250 + joints * 3):
                assert review[cell] == pytest.approx(state[cell], abs=0.001)
    for switch in (control, "Parade"):
        assert not sample(10, start + 3, **{switch: 0})["visitors"]
    assert bool(sample(10, start + 3, **{"Bank trees": 0})["visitors"]) == (index != 0)
    first, later = (sample(10, start + t) for t in (1.1, 2.6))
    assert first["visitors"] != later["visitors"]
    assert sum(first[i] != later[i] for i in range(1250, 1250 + joints * 3)) >= 4
    assert not sample(10, 0, elapsed=index * 10 + 8.5, **{"Wildlife timing": 1})[
        "visitors"
    ]


def test_jay_replaces_dive_and_keeps_count(sample):
    frozen = {"Season": 4, "Seasonal ice": 1}
    for hour in (6, 0):
        for t in (-2, 0, 2.1, 9.1, 17.45, 22.9, 23, 25):
            frame = sample(hour, t, **frozen)
            assert frame[1310] == int(t < 23)
            assert not frame[780]
            plain = sample(hour, t, **frozen, **{"Blue jay": 0})
            assert not plain[1310]
            assert (frame[782], frame[783]) == (plain[782], plain[783])
    assert sample(6, 0, Season=4)[780]
    assert not sample(6, 0, Season=4)[1310]
    assert not sample(6, 0, Parade=0, **frozen)[1310]
    assert len(sample(6, 2, **frozen)["seasonal"]["BlueJay"]["angles"]) == 21


def test_jump_and_rings(sample):
    jump = sample(10, 0, elapsed=0.55)["seasonal"]["Trout"]
    quiet = sample(10, 0, elapsed=12.55)["seasonal"]["Trout"]
    assert len(jump["angles"]) == 9 and jump["position"][2] > quiet["position"][2]
    a, b = [sample(10, 0, elapsed=t)["seasonal"]["FishRings"] for t in (1.4, 3)]
    assert a["scale"] < b["scale"] and a["opacity"] > b["opacity"]
    for opts in ({"Fish rises": 0}, {"Manual ice": 1, "Ice coverage": 1}):
        for t in (0.55, 2.1):
            state = sample(10, 0, elapsed=t, **opts)
            assert not state[1311] and not state[1312]


def test_fireflies_and_migration(sample):
    for season in (1, 2, 3, 4):
        for light in (1, 2, 3, 4):
            frame = sample(10, 0, elapsed=7, Season=season, **{"Time of day": light})
            assert frame[1314] == int(season == 2 and light in (3, 4))
            assert frame[1313] == int(season in (1, 3))
    spring, fall = [sample(10, 0, elapsed=7, Season=s)["seasonal"] for s in (1, 3)]
    for i in range(7):
        name = f"Goose{i}"
        assert spring[name]["position"][0] == pytest.approx(-fall[name]["position"][0])
        assert len(spring[name]["angles"]) == 21
    assert spring["Goose1"]["angles"] != spring["Goose2"]["angles"]
    assert not sample(10, 0, elapsed=19, Season=3)[1313]
    assert not sample(10, 0, Season=1, **{"Migrating geese": 0})[1313]
    assert not sample(10, 0, Season=2, Fireflies=0, **{"Time of day": 3})[1314]
    bugs = sample(10, 0, Season=2, **{"Time of day": 4})["seasonal"]
    assert max(bugs[f"Blink{i}"]["opacity"] for i in range(14)) > 0.2


def test_autumn_wake_contact_and_dial(sample):
    def leaves(t, **kw):
        state = sample(10, 0, elapsed=t, Season=3, **kw)
        assert state[775] and state[702] and state[700]
        return [state["seasonal"][f"Maple{i}"] for i in range(10)]

    hits = 0
    for t in range(0, 64, 2):
        still = leaves(t, Ducks=1, Wakes=0)
        assert still == leaves(t, Ducks=0, Wakes=1)
        hits += leaves(t, Ducks=1, Wakes=1) != still
    assert hits > 0
    assert not sample(10, 0, Season=3, **{"Floating leaves": 0})[1315]
    assert not sample(10, 0, Season=3, **{"Manual ice": 1, "Ice coverage": 5})[1315]
