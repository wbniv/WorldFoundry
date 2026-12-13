"""The live sky settings and moon selection in the real level director."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify


def test_sky_switches_and_night_fade(tmp_path, monkeypatch):
    marker = '(kv.first >= 300 && kv.first < 600)'
    assert marker in verify.HOST
    monkeypatch.setattr(verify, 'HOST', verify.HOST.replace(marker, '(' + marker + ' || (kv.first >= 920 && kv.first < 975))'))
    ids, ix = verify.build(tmp_path, 'dream')
    host = verify.Host(tmp_path, ids)
    base = verify.AF.moon_forth.MOON_VISIBILITY_BASE
    count = verify.AF.moon_forth.MOON_PHASE_COUNT
    try:
        def frame(**kwargs):
            result, dsp, rsp, writes, cells = host.frame(9840, kwargs.pop('sod', 23 * 3600), tod=1, **kwargs)
            assert (result, dsp, rsp) == (0, 0, 0)
            return writes, cells

        # A moving camera can lag far behind the requested shot. Both veils
        # must follow the camera actor, not the requested eye position.
        camera_position = (12.0, -7.0, 5.0)
        for axis, value in zip(('X_POS', 'Y_POS', 'Z_POS'), camera_position):
            host.proc.stdin.write(f"A {ix['Camera']} {ids[axis]} {value}\n")
        writes, cells = frame()
        for veil in ('TodVeilDay', 'TodVeilNight'):
            for axis, value in zip(('X_POS', 'Y_POS', 'Z_POS'), camera_position):
                assert writes[(ix[veil], ids[axis])] == value
        assert cells[verify.L.VIS_SKY_STARS] == 1 and cells[verify.L.VIS_SKY_MOON_GLOW] == 1
        assert sum(cells.get(i, 0) for i in range(base, base + count)) == 1
        assert writes[(ix['NightMoonGlow0'], 3051)] > writes[(ix['NightMoonGlow7'], 3051)] > 0
        star_opacity = writes[(ix['NightStars0'], 3051)]
        writes, _ = frame(sod=23 * 3600 + 1)
        assert abs(writes[(ix['NightStars0'], 3051)] - star_opacity) > .01
        writes, cells = frame(twinkle=0)
        assert all(abs(writes[(ix[f'NightStars{i}'], 3051)] - 1) < 1e-5 for i in range(4))
        writes, cells = frame(stars=0)
        assert cells[verify.L.VIS_SKY_STARS] == 0
        assert not any((ix[f'NightStars{i}'], 3051) in writes for i in range(4))
        writes, cells = frame(moon=0)
        assert cells[verify.L.VIS_SKY_MOON_GLOW] == 0
        assert sum(cells.get(i, 0) for i in range(base, base + count)) == 0
        assert not any((ix[f'NightMoonGlow{i}'], 3051) in writes for i in range(8))
        writes, cells = frame(glow=0)
        assert cells[verify.L.VIS_SKY_MOON_GLOW] == 0
        assert not any((ix[f'NightMoonGlow{i}'], 3051) in writes for i in range(8))
        assert sum(cells.get(i, 0) for i in range(base, base + count)) == 1
        _, cells = frame(sod=12 * 3600)
        assert cells[verify.L.VIS_SKY_STARS] == 0 and cells[verify.L.VIS_SKY_MOON_GLOW] == 0
        assert sum(cells.get(i, 0) for i in range(base, base + count)) == 0
        for seconds, visible in [(5 * 3600 + 59 * 60, 1), (6 * 3600, 0),
                                 (17 * 3600 + 59 * 60, 0), (18 * 3600, 1)]:
            _, cells = frame(sod=seconds)
            assert cells[verify.L.VIS_SKY_STARS] == visible
            assert sum(cells.get(i, 0) for i in range(base, base + count)) == visible
        _, cells = frame()
        assert cells[verify.L.VIS_SKY_STARS] == 1 and cells[verify.L.VIS_SKY_MOON_GLOW] == 1
        assert sum(cells.get(i, 0) for i in range(base, base + count)) == 1
    finally:
        host.close()
