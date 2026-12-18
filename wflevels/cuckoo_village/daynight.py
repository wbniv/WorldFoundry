"""Deterministic local-time envelope for the village's day/night appearance.

The same envelope drives the sky and foreground; it is the shared day-night module's. Window/candle staggering stays
in timeline.py; a jump or restart simply evaluates this function again.
"""
from __future__ import annotations

from pathlib import Path
import sys

DAY_NIGHT = Path(__file__).resolve().parents[2] / "docs/howto/cuckoo-clock-village/day-night-and-sky"
if str(DAY_NIGHT) not in sys.path:
    sys.path.insert(0, str(DAY_NIGHT))
import day_night as DNS  # noqa: E402  the shared day-night module

DAY_SECONDS = 24 * 3600
DAWN_START, DAWN_END = DNS.DAWN, DNS.DAWN + DNS.FADE
DUSK_START, DUSK_END = DNS.DUSK, DNS.DUSK + DNS.FADE


def appearance(seconds: float) -> tuple[float, float]:
    """Return (daylight, twilight warmth), each in [0, 1]: the shared module's envelope
    (docs/howto/cuckoo-clock-village/day-night-and-sky.md), wrapped to the day."""
    day = DNS.daylight(seconds % DAY_SECONDS)
    return day, DNS.warmth(day)
