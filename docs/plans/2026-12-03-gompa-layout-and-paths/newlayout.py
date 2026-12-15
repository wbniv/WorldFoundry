# Layout 3 (docs/plans/2026-12-15-gompa-village-climb.md) replaced what this reads: it reproduces layout 2 only at 7f22d7817.
"""Cloudgate Gompa, layout 2, as the mockup reads it: since 2026-12-03 every number lives in the level's own
wflevels/monastery_village/layout.py (and the routes and timetable in paths.py), so the mockup and the level cannot
drift. OLD is the shipped first layout, frozen in shipped_layout.py for the comparison views.

Plan: docs/plans/2026-12-03-gompa-layout-and-paths.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'wflevels' / 'monastery_village'))
sys.path.insert(0, str(HERE))
from layout import *  # noqa: E402,F401,F403
import shipped_layout as OLD  # noqa: E402,F401
