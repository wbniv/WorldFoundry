"""The Marigold kit's clock (wflevels/marigold_common/marigold_clock.py): Phase 2's gate in
docs/plans/2026-12-12-mexican-cuckoo-village.md."""
import math
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import verify_marigold_forth as V  # noqa: E402

L, tl, D, CK = V.load('mexican_cuckoo_village')


def test_the_director_matches_the_timeline_in_the_real_vm():
    count, _, bad, _ = V.run()
    assert count > 3000 and not bad, bad[:10]


@pytest.mark.parametrize('was, now', [('1.4 * 1.8 +', '1.5 * 1.8 +'), ('18 <', '19 <'), ('12 mc-mod dup 0 =', '12 mc-mod dup 1 ='),
                                      ('sqrt', 'sqrt 1.01 *'), ('mc-solo2 else', 'mc-rest2 else'), ('800 54 8', '801 54 8'),
                                      ('1461 mc-mod', '1460 mc-mod'), ('property@ if else drop 18', 'property@ if else drop 17'), ('.999 <', '.9 <')])
def test_a_wrong_director_fails(was, now):
    """The gate can fail: a late last call, a sun that stays out past 18:00, a wrong count, a wrong
    pace round the loop, a trumpeter who never plays, a skeleton read one cell late,
    a wrong leap year, a wrong default number of houses, a night sky hidden too early."""
    def spoil(script):
        assert was in script, was
        return script.replace(was, now)
    assert V.run(spoil=spoil, first=True)[2]


def test_the_model_itself():
    tl.selftest()
    assert CK.dial_problems(L.D) == []


def test_sun_and_moon():
    for hour, minute, sun in ((6, 0, 1), (17, 59, 1), (18, 0, 0), (5, 59, 0), (12, 0, 1), (0, 0, 0)):
        cells = tl.frame(hour, minute, 0)[1]
        assert (cells[CK.SUN_CELL], cells[CK.MOON_CELL]) == (sun, 1 - sun), (hour, minute)


def test_exactly_one_ring_shows():
    for hour in range(24):
        for numerals in (0, 1):
            cells = tl.frame(hour, 0, 0, nu=numerals)[1]
            assert sum(cells[c] for ring in CK.RING_CELLS.values() for c in ring) == 1, (hour, numerals)


def test_entry_during_the_hour():
    """A start at 10:00:10 shows the seventh call; no call is replayed, and none sounds outside the hour's show."""
    assert CK.Clock.call(10, 0, 10.0)[0] == 7
    assert CK.Clock.call(9, 59, 59.0) == CK.Clock.call(10, 30, 4.0) == CK.Clock.call(23, 59, 59.0) == (0, 0.0)
    shut = tl.frame(10, 8, 0)[0]
    assert shut['HatchL', 'c'] == shut['HatchR', 'c'] == 0 and shut['XoloBody', 'y'] > L.D.CLOCK['face_y'] + 0.5


def test_no_two_faces_of_the_clock_share_a_plane():
    """The HOWTO's flicker check, doors shut and the dog indoors, then doors open and the dog out. The Roman strokes
    cross each other on purpose (one colour, one plane), so the rings are left out."""
    sys.path.insert(0, str(ROOT / 'docs/howto/cuckoo-clock-village/smoke-and-translucency'))
    import zfight
    sys.path[:0] = [str(ROOT / 'wflevels/marigold_common')]
    try:
        import marigold_kit as K
        from marigold_mesh import Scene
    finally:
        del sys.path[:2]
    for second in (30.0, 2.9):
        s = Scene()
        K.add_clock(s, L.D)
        pose, models = tl.frame(1, 0, second)[0], []
        for name, (mesh, at, *_) in s.models.items():
            if name.startswith(('DialRoman', 'DialArabic', 'DialMoon')):
                continue
            c = math.tau * pose.get((name, 'c'), 0.0)
            mesh.vertices = [(x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c), z) for x, y, z in mesh.vertices]
            models.append((name, mesh, tuple(pose.get((name, k), v) for k, v in zip('xyz', at))))
        zfight.check_scene(models)


def test_the_next_village_gets_its_own_plan_numbers():
    """Both villages' plans have a layout_data.py: loading this one must not leave its numbers for Yule Lads' Cove."""
    import level_modules
    assert hasattr(level_modules.load('iceland_cuckoo_village', 'layout').P, 'N_BAYS')
