"""Reference scheduler for Gompa's wall-clock performances.

Simulation time pauses in settings; wall time does not.  A performance already
in progress keeps its simulation-time phase.  If settings covered a performance
that had not started, the most recent missed performance plays after a short
camera lead-in.  Further missed performances are not queued.
"""
from dataclasses import dataclass
import math

QUARTER = 900.0
LEAD = 45.0
END = 50.0
MISSED_LEAD = 15.0


@dataclass
class ShowSchedule:
    previous_wall: float | None = None
    previous_sim: float | None = None
    active_quarter: int | None = None
    start_sim: float = 0.0
    consumed: int | None = None

    def step(self, wall: float, sim: float):
        """Return (quarter number, seconds relative to its performance), or None."""
        quarter = math.floor(wall / QUARTER)
        phase = wall - quarter * QUARTER
        gap = (self.previous_wall is not None and
               wall - self.previous_wall - (sim - self.previous_sim) > 2.0)
        if self.previous_wall is not None and wall < self.previous_wall - 2.0:
            # A clock correction must not suppress shows until the old time
            # comes around again. An already-started show still finishes.
            self.consumed = quarter - 1
        if gap:
            old_quarter = math.floor(self.previous_wall / QUARTER)
            if quarter > old_quarter:
                if self.active_quarter is None:
                    self.active_quarter = quarter
                    self.start_sim = sim + MISSED_LEAD
                # One interrupted or missed performance is enough; do not
                # replay every quarter elapsed while the settings were open.
                self.consumed = quarter

        if self.active_quarter is not None and sim - self.start_sim > END:
            self.active_quarter = None

        if self.active_quarter is None:
            candidate = quarter + 1 if phase >= QUARTER - LEAD else quarter
            relative = phase - QUARTER if candidate > quarter else phase
            if -LEAD <= relative <= END and (self.consumed is None or candidate > self.consumed):
                self.active_quarter = candidate
                self.start_sim = sim - relative
                self.consumed = candidate

        self.previous_wall, self.previous_sim = wall, sim
        if self.active_quarter is None:
            return None
        return self.active_quarter, sim - self.start_sim
