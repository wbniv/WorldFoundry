"""Cloudgate Gompa's yaks on their routes: a planted hoof never moves, there or back, round a bend or out of a stall
(docs/plans/2026-12-15-yak-walk-on-the-climb.md). timeline.selftest() covers the whole half hour; here the same check runs on
a crossing each way, and has to notice the two faults it was written for."""
import pytest

import level_modules

L, tl = level_modules.load("monastery_village", "layout", "timeline")
COMING, GOING = (35, 300), (325, 620)                  # the caravan's first two crossings in the 10:00 hour


def slip(span, at=None):
    return tl.route_slip("CaravanYak0", 1.0, tl.CARAVAN_ROUTES["CaravanYak0"]["L"], L.CARAVAN_CELLS[0], *span, at=at)


@pytest.mark.parametrize("span", [COMING, GOING])
def test_a_planted_hoof_stays_put(span):
    steps, slid, lean = slip(span)
    assert steps > 100 and slid < .001 and lean < 52, (steps, slid, lean)


def altered(change):
    def frame(*when):
        writes, cells = tl.frame(*when)
        return {k: change(k, v) for k, v in writes.items()}, cells
    return frame


def test_legs_running_backwards_are_noticed():
    assert slip(GOING, altered(lambda k, v: -v if "Legs" in k[0] and k[1] == "a" else v))[1] > .5


def test_hooves_that_turn_with_the_body_are_noticed():
    assert slip(GOING, altered(lambda k, v: 0.0 if "Legs" in k[0] and k[1] == "b" else v))[1] > .05


def test_the_pace_is_the_one_the_gait_was_worked_out_for():
    assert abs(tl.STRIDE / tl.V_YAK - 1.6) < 1e-9
