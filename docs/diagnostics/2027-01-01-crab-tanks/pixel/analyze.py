"""Cross-check complete Pixel frame counters against observed display intervals."""
import gzip
import json
from pathlib import Path
import re
from statistics import median

root = Path(__file__).parent
log = (root / 'wf.log.txt').read_text()
windows = [tuple(map(int, row)) for row in re.findall(
    r'frame-window: start-ns=(\d+) end-ns=(\d+)\n'
    r'frame-profile: total frames=(\d+).*\nframe-count: triangles frames=\d+ mean=(\d+)', log)]
assert len(windows) == log.count('frame-window:') >= 106
assert all(a[1] == b[0] for a, b in zip(windows, windows[1:]))
zero = windows[0][0]
info = json.loads((root / 'summary.json').read_text())
holes = {(h['prior_last_ns'], h['next_first_ns']) for h in info['sampling_holes']}
with gzip.open(root / 'presents-ns.json.gz') as source:
    times = json.load(source)
assert times[0] < zero + 50e9 and times[-1] > zero + 530e9
observed = [(a, b) for a, b in zip(times, times[1:]) if (a, b) not in holes]


def fps(rows):
    return sum(r[2] for r in rows) * 1e9 / sum(r[1] - r[0] for r in rows)


def display(start, end):
    gaps = [b - a for a, b in observed if start <= a and b < end]
    return (round(len(gaps) * 1e9 / sum(gaps), 2), round(sum(gaps) / 1e9, 2),
            round(max(gaps) * 120 * 1125 / 1e9))


print('Display FPS, covered seconds, largest observed gap in normalized scanlines')
print('Whole capture', display(times[0], times[-1] + 1))
print('Eight passes', display(zero + 50e9, zero + 530e9))
print('Engine FPS across eight passes', round(fps(windows[10:106]), 2))
for i in range(8):
    start = zero + (50 + 60*i) * 10**9
    rows = windows[10 + 12*i:22 + 12*i]
    assert abs(rows[0][0] - start) < 0.5e9
    full = i % 4 in (0, 3)
    assert median(r[3] for r in rows) == (23188 if full else 11326)
    print(i+1, 'moving' if i < 4 else 'fixed', 'full' if full else 'light',
          round(fps(rows), 2), display(start, start + 60e9),
          [round(fps([r]), 1) for r in rows])
