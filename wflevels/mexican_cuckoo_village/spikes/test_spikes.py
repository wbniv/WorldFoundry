"""Tests for the Marigold Plaza Phase 0 spike code (plain Python; run in the Linux container):

    scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider wflevels/mexican_cuckoo_village/spikes/test_spikes.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scene as S                     # noqa: E402
import string_check as SC             # noqa: E402
import lookout_compare as LC          # noqa: E402


def test_five_all_year_strings_carry_the_plans_sheet_count():
    strings = S.strings()
    assert [p.name for p in strings] == list(S.STRINGS_ALL_YEAR)
    assert sum(len(p.string.pieces) for p in strings) == 126          # the plan's 126 sheets
    assert sum(p.triangles() for p in strings) == 126 * 4              # 1 x 2 quads a sheet


def test_turned_strings_run_along_their_world_cord():
    for p in S.strings():
        a, b = p.string.a, p.string.b
        assert a[1] == b[1] == 0                                       # authored along local X
        end = SC.to_world(b, p.location, p.yaw)
        name, wa, wb, *_ = next(s for s in S.D.PAPEL_PICADO if s[0] == p.name)
        assert math.dist(end[:2], wb[:2]) < 1e-9


def test_turned_strings_flutter_across_the_cord_and_gompas_way_would_not():
    for name, head, n, amp, along, across, up, g_along, g_across in SC.table():
        assert abs(across - min(amp, .25)) < 1e-3 and along <= .031    # the ripple is across, the sweep along
        if head in (90, -90):                                          # a front-to-back string authored Gompa's way
            assert abs(g_along - min(amp, .25)) < 1e-3                 # would ripple along its own length


def test_the_scene_keeps_the_square_lake_and_ground_out_of_one_plane():
    zs = {p.name: {round(v[2], 3) for v in p.vertices} for p in S.ground()}
    assert zs['Square'] == {.02} and zs['Lake'] == {-.05} and zs['Earth'] == {0.0}


def test_alternative_lookout_sees_the_square_and_the_proposed_does_not():
    proposed, alt = LC.report('proposed'), LC.report('alt')
    LC.load('proposed')
    assert proposed['square_seen'] < .1 and proposed['dial'] == 'faces away'
    assert alt['square_seen'] > .7 and alt['dial'] == 'visible'
