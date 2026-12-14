"""Tide Harbour's phase selection and live glow in the actual Forth director."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
import verify_tide_harbour_forth as v


def test_live_phase_and_glow_in_real_vm(tmp_path):
    ids, ix = v.build(tmp_path)
    host = v.Host(tmp_path, ids)
    host.ix, host.fields = ix, v.forth.settings_fields()
    try:
        # Large forward/backward date jumps exercise re-selection and startup.
        for day in [9497, 9504, 9511, 9518, 9525, 9497]:
            for options in ({}, {'moon_glow': 1}, {'moon': 1}):
                status, dsp, rsp, writes = host.frame_at(day, 21 * 3600, options)
                assert (status, dsp, rsp) == (0, 0, 0)
                expected = v.tl.scene(day, 21 * 3600, options)
                for i in range(32):
                    cell = v.tl.VIS[f'moon_{i:02}']
                    assert host.read(cell) == expected.visible[cell]
                assert host.read(v.tl.VIS['moon_glow']) == expected.visible[v.tl.VIS['moon_glow']]
                phase = v.tl.lunar.phase(day, 21, 0, 0, 420)
                illumination = v.tl.lunar.illuminated_fraction(phase)
                for ring in range(8):
                    actual = writes[ix[f'moon_glow_{ring}'], ids['MATERIAL_OPACITY']]
                    want = v.forth.moon_geometry.glow_alpha(ring) * illumination
                    assert math.isclose(actual, want, abs_tol=.004)
        host.frame_at(9497, 12 * 3600)
        assert host.read(v.tl.VIS['moon_glow']) == 0
        assert not any(host.read(v.tl.VIS[f'moon_{i:02}']) for i in range(32))
    finally:
        host.close()


def test_live_night_preview_preserves_clock_and_lunar_date(tmp_path):
    ids, ix = v.build(tmp_path)
    host = v.Host(tmp_path, ids)
    host.ix, host.fields = ix, v.forth.settings_fields()
    day, sod = 9844, 12 * 3600 + 12
    try:
        frames = []
        for options in ({}, {'night_preview': 1}, {}):
            status, dsp, rsp, writes = host.frame_at(day, sod, options)
            assert (status, dsp, rsp) == (0, 0, 0)
            expected = v.tl.scene(day, sod, options)
            assert host.read(v.tl.VIS['moon']) == expected.visible[v.tl.VIS['moon']]
            for i in range(32):
                cell = v.tl.VIS[f'moon_{i:02}']
                assert host.read(cell) == expected.visible[cell]
            frames.append((host.read(v.TIDE_CELL), writes[ix['hand_h'], ids['ROTATION_B']],
                           host.read(v.forth.moon_forth.MOON_NEXT)))
        assert frames[0] == frames[1] == frames[2]
    finally:
        host.close()
