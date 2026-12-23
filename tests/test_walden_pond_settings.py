"""Exercise the exported Walden director in the engine's zForth VM."""

from datetime import date
import json
import re

import pytest

import test_clocks_settings_forth as clocks


@pytest.fixture(scope="module")
def sample(tmp_path_factory):
    folder = tmp_path_factory.mktemp("walden")
    level = "walden_pond"
    # The production script runs its body directly. Give that body a name
    # so the test can evaluate arbitrary frames in one persistent VM.
    source = clocks.director(level)
    definitions, body = source.split("\ncove-tick\n")

    class Director(clocks.Generator):
        def definitions(self, _indices):
            return ": deform-block drop drop drop drop 0 ;\n" + definitions + "\n: frame cove-tick\n" + body + " ;\n"

    names = sorted(set(re.findall(r"INDEXOF_([A-Z0-9_]+)", source)))
    ids, actors = clocks.vm.build_with(
        folder, clocks.host_source("frame"), names, Director(level)
    )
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
            "Breathing": 1,
            "Blinking": 1,
            "Head turns": 1,
            "Parade": 1,
            "Hourly waves": 1,
            "Loon dive": 1,
            "Marker flashes": 1,
            "Train": 1,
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
        for name, channel in (("Pivot", "Z_SCALE"), ("LoonHead", "ROTATION_C"),
                              ("LoonEye", "ROTATION_C"), ("Hour", "ROTATION_B"),
                              ("Minute", "ROTATION_B")):
            state[name] = writes[actors[name], ids[channel]]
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
            state = sample(6, duration * fraction, Season=5, **{"Year length": i, "Seasonal ice": 1})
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
        state = sample(6, 0, Season=5, **{"Seasonal ice": 1, "Year position": pos, "Ice transition": 2})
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
