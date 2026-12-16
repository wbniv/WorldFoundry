"""Candle modes: Night follows the Time of day setting (the local clock only with Follow the clock); all are independent of window lights."""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_advent_24_buildings_forth as verify


def test_candle_modes_in_real_vm(tmp_path):
    ids, _ = verify.build(tmp_path, 'app')
    host = verify.Host(tmp_path, ids)
    epoch = datetime.date(2000, 1, 1)

    def frame(date, seconds, mode, lights=1, forest_candles=1, many_candles=1, flicker=1, tod=verify.L.TOD_CLOCK):
        day = (datetime.date.fromisoformat(date) - epoch).days
        result, dsp, rsp, _, cells = host.frame(day, seconds, candles=mode, lights=lights,
                                                 forest_candles=forest_candles,
                                                 many_candles=many_candles, flicker=flicker, tod=tod)
        assert (result, dsp, rsp) == (0, 0, 0)
        return cells

    try:
        for date in ('2026-11-30', '2027-01-01'):
            for mode in (0, 1, 2):
                for tod in (verify.L.TOD_DUSK, verify.L.TOD_CLOCK, verify.L.TOD_DAY, verify.L.TOD_NIGHT):
                    assert frame(date, 23 * 3600, mode, tod=tod)[verify.L.VIS_CANDLES] == 0
        for seconds, night in ((0, 1), (5 * 3600 + 59 * 60, 1), (6 * 3600, 0),
                               (17 * 3600 + 59 * 60, 0), (18 * 3600, 1), (23 * 3600, 1)):
            for mode, expected in ((0, 0), (1, 1), (2, night)):
                for lights in (0, 1):
                    cells = frame('2026-12-12', seconds, mode, lights=lights)
                    assert cells[verify.L.VIS_CANDLES] == expected
                    assert cells[verify.L.VIS_FOREST_CANDLES] == expected
                    assert cells[verify.L.VIS_MANY_CANDLES] == expected
                    assert cells[verify.L.VIS_FIN_CANDLES] == 0
        # a fixed Time of day decides by itself, whatever the clock says (Will, 2026-12-16)
        for seconds in (0, 6 * 3600, 12 * 3600, 18 * 3600, 23 * 3600):
            for tod, dark in ((verify.L.TOD_DUSK, 1), (verify.L.TOD_DAY, 0), (verify.L.TOD_NIGHT, 1)):
                for mode, expected in ((0, 0), (1, 1), (2, dark)):
                    cells = frame('2026-12-12', seconds, mode, tod=tod)
                    assert (cells[verify.L.VIS_CANDLES], cells[verify.L.VIS_FOREST_CANDLES], cells[verify.L.VIS_MANY_CANDLES]) == (expected,) * 3, (seconds, tod, mode)
        cells = frame('2026-12-24', 23 * 3600, 2, forest_candles=0, many_candles=0, flicker=0)
        assert cells[verify.L.VIS_CANDLES] == cells[verify.L.VIS_FIN_CANDLES] == 1
        assert cells[verify.L.VIS_FOREST_CANDLES] == cells[verify.L.VIS_MANY_CANDLES] == 0
    finally:
        host.close()
