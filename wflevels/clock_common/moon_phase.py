"""Reference model for the Advent sky's approximate geocentric lunar phase.

Clock inputs match the wall-clock mailboxes: day is local days since
2000-01-01, and utc_offset_minutes is local time minus UTC.
"""
import math

MOON_PHASE_COUNT = 32


def phase(day, hour, minute, second, utc_offset_minutes):
    """Return a cycle in [0, 1), with new at 0 and full at 0.5."""
    d = day + (hour * 3600 + minute * 60 + second - utc_offset_minutes * 60) / 86400 - 0.5
    moon = 218.316 + 13.176396 * d + 6.289 * math.sin(math.radians(134.963 + 13.064993 * d))
    sun = 280.460 + 0.9856474 * d + 1.915 * math.sin(math.radians(357.528 + 0.9856003 * d))
    return ((moon - sun) / 360) % 1


def phase_index(value):
    """Select one of 32 shapes for a phase in [0, 1)."""
    if not 0 <= value < 1:
        raise ValueError('phase must be in [0, 1)')
    return int(value * MOON_PHASE_COUNT)


def nearest_index(value):
    """The shape nearest to a phase in [0, 1): shape 0 (new) is shown from half a step before new to half a step after."""
    if not 0 <= value < 1:
        raise ValueError('phase must be in [0, 1)')
    return int(value * MOON_PHASE_COUNT + .5) % MOON_PHASE_COUNT


def illuminated_fraction(value):
    return (1 - math.cos(2 * math.pi * value)) / 2


class PhaseScheduler:
    """Reference for minute-sampled phase visibility updates.

    ``update`` returns (index, visible) writes. A new instance, or reset,
    initializes the entire range; later phase changes write only two cells.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self.clock_key = None
        self.index = None

    def update(self, day, hour, minute, utc_offset_minutes):
        key = (day, hour, minute, utc_offset_minutes)
        if key == self.clock_key:
            return []
        self.clock_key = key
        index = phase_index(phase(day, hour, minute, 0, utc_offset_minutes))
        if self.index is None:
            self.index = index
            return [(i, int(i == index)) for i in range(MOON_PHASE_COUNT)]
        if self.index == index:
            return []
        old = self.index
        self.index = index
        return [(old, 0), (index, 1)]
