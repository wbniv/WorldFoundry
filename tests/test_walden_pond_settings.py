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
            return definitions + "\n: frame cove-tick\n" + body + " ;\n"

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

    def run(hour, second, day="2026-06-21", **changes):
        defaults = {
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
        status, dsp, rsp, writes = clock.frame(3600 * hour + second)
        assert (status, dsp, rsp) == (0, 0, 0), (hour, second)
        return {n: v for (a, n), v in writes.items() if a == -1}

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
            assert state[780] == state[700] == state[701] == int(selected != 4)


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
