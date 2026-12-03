#!/usr/bin/env python3
"""Capture both states of the multi-facade texture trial."""
from pathlib import Path
import importlib.util
import os

root = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('advent_check', root / 'scripts/check-advent-24-buildings.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
suffix = '-snow-off' if os.environ.get('ADVENT_EXPECT_SNOW') == '0' else ''
if os.environ.get('ADVENT_COMPOSITE_WINDOWS') == '1':
    suffix += '-composite'
out = root / f'docs/diagnostics/advent-atlas-probe-2026-12-02{suffix}'
out.mkdir(parents=True, exist_ok=True)
extra = ['--vram-slot-width=2048', '--vram-slot-height=2048', '--vram-perm-width=1024',
         '--vram-perm-height=1024', '--vram-width=4096', '--vram-height=2048']
for name, clock, expected in (('unlit', '2026-12-02T18:00:04@0', 0), ('lit', '2026-12-02T18:00:07@0', 1),
                              ('station', '2026-12-12T00:03:45@0', 1)):
    level = 'advent_24_buildings_screensaver_fps_atlas_probe'
    if os.environ.get('ADVENT_COMPOSITE_WINDOWS') == '1':
        level += '_composite'
    run = check.Run(level, clock, out, name, '1920x1080', extra)
    try:
        run.until(check.L.C_STARTED, lambda value: value == 1, 'director start')
        observed = int(run.value(check.L.VIS_WINDOWS0))
        if observed != expected:
            raise SystemExit(f'{name}: expected window state {expected}, got {observed}')
        snow = int(os.environ.get('ADVENT_EXPECT_SNOW', '1'))
        for group in range(check.L.SNOW_GROUPS):
            observed = int(run.value(check.L.SNOW_CELL0 + group))
            if observed != snow:
                raise SystemExit(f'{name}: snow group {group}: expected {snow}, got {observed}')
        run.shot('view')
    finally:
        run.close()
