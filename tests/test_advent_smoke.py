"""The chimney smoke in the real level director (zForth VM), against wflevels/advent_24_buildings/smoke.py.

Will, 2026-12-16: "the smoke is stuck". It was one rigid clump of cones for each chimney, sliding up for 12 s and jumping back."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify

L, smoke = verify.L, verify.AF.smoke
PUFFS = [(door, k, f'Smoke{door:02}{"abcde"[k]}') for door in L.SMOKE_DOORS for k in range(smoke.PUFFS)]
MAILBOXES = ('X_POS', 'Y_POS', 'Z_POS', 'X_SCALE', 'Y_SCALE', 'Z_SCALE')


@pytest.fixture(params=['dream', 'app'])
def puffs(request, tmp_path):
    ids, ix = verify.build(tmp_path, request.param)
    host = verify.Host(tmp_path, ids)

    def frame(sod, **settings):
        result, dsp, rsp, writes, _ = host.frame(9840, sod, **settings)
        assert (result, dsp, rsp) == (0, 0, 0)
        return {name: ([writes[ix[name], ids[m]] for m in MAILBOXES], writes[ix[name], 3051]) for *_, name in PUFFS}
    yield frame
    host.close()


def test_puffs_follow_the_reference(puffs):
    for second in (0, 1.25, 3.5, 9.9, 10, 47, 1234.5, 3599.5):
        got = puffs(9 * 3600 + second)
        for door, k, name in PUFFS:
            place, radius, opacity = smoke.puff(door, k, second)
            values, shown = got[name]
            assert all(math.isclose(a, b, abs_tol=.02) for a, b in zip(values, (*place, radius, radius, radius))), (second, name)
            assert math.isclose(shown, opacity, abs_tol=.004), (second, name)


def test_smoke_grows_thins_and_never_jumps_in_sight(puffs):
    frames = [puffs(9 * 3600 + 3590 + t / 10) for t in range(250)]             # 25 s, across the hour
    for *_, name in PUFFS:
        track = [frame[name] for frame in frames]
        assert max(v[3] for v, _ in track) > 3 * min(v[3] for v, _ in track)                        # each puff changes size
        assert min(o for _, o in track) < .01 and max(o for _, o in track) > .8 * smoke.ALPHA * (1 - smoke.FADE_IN) ** 1.5
        for (a, before), (b, after) in zip(track, track[1:]):
            if math.dist(a[:3], b[:3]) > .2:                                                       # it starts again at the chimney: unseen
                assert before < .01 and after < .03, name
    for door in L.SMOKE_DOORS:                                                                     # a plume: puffs at different heights
        heights = sorted(frames[0][name][0][2] for d, _, name in PUFFS if d == door)
        assert all(b - a > .5 for a, b in zip(heights, heights[1:]))


def test_ambient_motion_off_holds_the_plume(puffs):
    assert puffs(9 * 3600 + 5, ambient=0) == puffs(9 * 3600 + 8, ambient=0)


def test_every_chimney_clears_its_roof():
    """Door 18's chimney was buried under its gable, so its smoke came from behind the ridge."""
    for door in L.SMOKE_DOORS:
        w, d, _, _ = L.BODY[door]
        ridge = L.ROOF_RISE.get(door, min(3.5, w * .45))                    # a fitted front's roof, else the generator's plain gable
        assert L.smoke_dz(door) > ridge + .3, door
