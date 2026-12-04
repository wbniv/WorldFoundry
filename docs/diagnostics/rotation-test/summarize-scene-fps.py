"""Summarize 580-second cast1 captures; run with TZ=Asia/Bangkok."""
import datetime as dt
import json
import re
import sys
from pathlib import Path

for name in sys.argv[1:]:
    p = Path(name)
    timeline = json.loads((p / 'input-timeline.json').read_text())
    anchor = timeline['device_anchor']
    uptime = anchor['device_uptime_ms'] * 1_000_000
    wall = dt.datetime.fromtimestamp(anchor['device_wall_ms'] / 1000).astimezone()
    loads = []
    pattern = re.compile(r'^(\d\d-\d\d \d\d:\d\d:\d\d\.\d+) .* DreamRotation: loaded=(\S+) position=(\d+) count=(\d+)')
    for line in (p / 'rotation-log.txt').read_text(errors='replace').splitlines():
        match = pattern.match(line)
        if match:
            stamp = dt.datetime.strptime(str(wall.year) + '-' + match[1], '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=wall.tzinfo)
            tick = uptime + int((stamp - wall).total_seconds() * 1_000_000_000)
            loads.append((tick, match[2], int(match[3]), int(match[4])))
    windows = []
    pending = None
    for line in (p / 'frame-profile.log').read_text(errors='replace').splitlines():
        match = re.match(r'^frame-window: start-ns=(\d+) end-ns=(\d+)$', line)
        if match:
            pending = tuple(map(int, match.groups()))
            continue
        match = re.match(r'^frame-profile: total frames=(\d+)\b', line)
        if match and pending:
            start, end = pending
            if end > start:
                windows.append((start, end, int(match.group(1)) * 1_000_000_000 / (end - start)))
            pending = None
    print(name)
    for i, (start, level, position, count) in enumerate(loads):
        end = loads[i + 1][0] if i + 1 < len(loads) else uptime + 580_000_000_000
        rates = [fps for a, b, fps in windows if a >= start and b <= end]
        print(level, f'{position}/{count}', len(rates), (f'{min(rates):.2f}-{max(rates):.2f}' if rates else '-'))
