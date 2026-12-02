#!/usr/bin/env python3
"""Capture unlit/lit chalet layers in the isolated texture review build."""
from pathlib import Path
import importlib.util

root = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('advent_check', root / 'scripts/check-advent-24-buildings.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
out = root / 'docs/diagnostics/advent-texture-probe-2026-12-02'
out.mkdir(parents=True, exist_ok=True)
extra = ['--vram-slot-width=1024', '--vram-slot-height=1024', '--vram-perm-width=1024',
         '--vram-perm-height=1024', '--vram-width=2048', '--vram-height=1024']
for name, clock, expected in (('unlit', '2026-12-02T18:00:04@0', 0), ('lit', '2026-12-02T18:00:07@0', 1)):
    run = check.Run('advent_24_buildings_screensaver_fps_texture_probe', clock, out, name, '1920x1080', extra)
    try:
        run.until(check.L.C_STARTED, lambda value: value == 1, 'director start')
        observed = int(run.value(check.L.VIS_WINDOWS0))
        if observed != expected:
            raise SystemExit(f'{name}: expected window state {expected}, got {observed}')
        run.shot('view')
    finally:
        run.close()
