"""Opening and closing the Level Settings form with OK leaves the level where it was (the real director in the zForth VM).

The engine (engine/runtime_property_host.cpp, Host::gesture) adds at most 0.2 s a frame while OK is held, opens the form on the frame
that completes a second, and runs no level frame from that one until the form is closed and OK is up."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify

L = verify.L
TODAY, NOON = 9842, 12 * 3600                  # 2026-12-12


@pytest.fixture
def app(tmp_path, monkeypatch):
    marker = '(kv.first >= 300 && kv.first < 600)'
    assert marker in verify.HOST
    monkeypatch.setattr(verify, 'HOST', verify.HOST.replace(marker, f'({marker} || kv.first == {L.C_PHASE})'))      # it prints only the cells it checks
    ids, _ = verify.build(tmp_path, 'app')
    host = verify.Host(tmp_path, ids)
    yield lambda raw, dt: host.frame(TODAY, NOON, dt=dt, raw=raw, mode=0)[4][L.C_PHASE]
    host.close()


@pytest.mark.parametrize('dt', [1 / 60, 1 / 30, 1 / 12, .199, .2, .3])
def test_the_hold_that_opens_the_form_opens_no_door(app, dt):
    assert app(0, dt) == L.PH_WIDE
    held = min(dt, .2)
    while held < 1 - 1e-6:                     # the frame that reaches a second is the form's, not the level's
        app(L.BTN_A, dt)
        held += min(dt, .2)
    for _ in range(5):                         # the form is closed and OK is up
        assert app(0, dt) == L.PH_WIDE


@pytest.mark.parametrize('seconds', [1 / 60, .3, .6])
def test_a_short_press_still_opens_the_door(app, seconds):
    app(0, 1 / 60)
    for _ in range(round(seconds * 60)):
        assert app(L.BTN_A, 1 / 60) == L.PH_WIDE
    assert app(0, 1 / 60) == L.PH_IN
