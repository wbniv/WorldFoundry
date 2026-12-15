"""Exercise the moon scheduler in the shipped zForth VM, with each way of choosing a shape."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moon_vm import MF, REF, MoonVM

CELLS = range(MF.MOON_VISIBILITY_BASE, MF.MOON_VISIBILITY_BASE + MF.MOON_PHASE_COUNT)


@pytest.mark.parametrize('nearest', [False, True])
def test_scheduler_in_real_vm(tmp_path, nearest):
    vm = MoonVM(tmp_path, nearest)
    index = REF.nearest_index if nearest else REF.phase_index

    def frame(day, hour, minute, offset):
        writes = vm.frame(day, hour, minute, offset)
        phase = REF.phase(day, hour, minute, 0, offset)
        assert vm.shown == index(phase)
        assert math.isclose(vm.illumination, REF.illuminated_fraction(phase), abs_tol=.003)
        return [i for i in writes if i in CELLS], writes

    try:
        assert len(frame(9840, 0, 0, 0)[0]) == MF.MOON_PHASE_COUNT
        assert frame(9840, 0, 0, 0)[1] == []                    # nothing runs until the minute changes
        assert frame(9840, 0, 1, 0)[0] == []
        assert len(frame(9848, 0, 0, 0)[0]) == 2                # a clock jump: one shape off, one on
        frame(9840, 0, 0, 420)
        # Sample both a forward-running clock and backward jumps in a variety
        # of time zones; compare each resulting phase slot to the reference.
        for day in range(9497, 9862, 7):
            frame(day, 12, 17, 0)
        for day in range(9861, 9496, -17):
            frame(day, 23, 45, -300)
    finally:
        vm.close()


def test_nearest_shape_wraps_at_new_moon():
    count = REF.MOON_PHASE_COUNT
    assert [REF.nearest_index(i / count) for i in range(count)] == list(range(count))
    assert REF.nearest_index(.49 / count) == 0 and REF.nearest_index(.51 / count) == 1
    assert REF.nearest_index(1 - .49 / count) == 0 and REF.nearest_index(1 - .51 / count) == count - 1
