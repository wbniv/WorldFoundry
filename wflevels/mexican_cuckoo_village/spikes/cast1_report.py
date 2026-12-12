"""Phase 0 cast1 runs: split a probe job's logcat into the spike levels' phases and summarise each.

    python3 cast1_report.py mip LOGCAT        the mip chain (mcvs_mip0, mip1, mip0b): front, lakeshore, lookout each
    python3 cast1_report.py fx LOGCAT         the effects level: its twelve 25 s windows (A, B, A, ...)

The director prints `7700N` (stderr, so a logcat line) when phase N starts; each level starts again at 77000, so in
the mip chain the k-th 77000 is the k-th level. A frame-profile window (about 5 s) belongs to a phase when it starts
after the phase's marker and ends before the next one; windows that straddle a marker are dropped, and so is the first
window of every phase (the camera's glide and the switch settling). Uses the HOWTO's frame_profile.py reader.
"""
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'docs/howto/cuckoo-clock-village/measuring-on-cast1'))
import frame_profile as FP  # noqa: E402

STAMP = re.compile(r'^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3})\s')
MARK = re.compile(r'\b770(\d\d)\b')
FX_NAMES = ['warm-up', 'A all on', 'B papel picado off', 'A', 'B candle clusters off', 'A', 'B halos off', 'A',
            'B marigolds off', 'A', 'B all four off', 'A']
MIP_LEVELS = ['Mipmapping 0', 'Mipmapping 1', 'Mipmapping 0 again']
VIEWS = ['front (held)', 'lakeshore', 'lookout']


def t(stamp):
    return datetime.strptime('2026-' + stamp, '%Y-%m-%d %H:%M:%S.%f').timestamp()


def markers(text):
    out = []
    for line in text.splitlines():
        m, s = MARK.search(line), STAMP.match(line)
        if m and s and 'frame-' not in line:
            out.append((t(s.group(1)), int(m.group(1))))
    dedup = []                                         # a logcat may repeat lines
    for when, n in out:
        if not dedup or abs(dedup[-1][0] - when) > .5 or dedup[-1][1] != n:
            dedup.append((when, n))
    return dedup


def phases(text, kind):
    marks = markers(text)
    labels, level = [], -1
    for when, n in marks:
        if n == 0:
            level += 1
        labels.append((when, f'{MIP_LEVELS[level] if kind == "mip" and level < 3 else "?"} · {VIEWS[n] if n < 3 else n}'
                       if kind == 'mip' else f'{n:2d} {FX_NAMES[n] if n < len(FX_NAMES) else "all on"}'))
    wins = FP.windows(text)
    rows = []
    for k, (start, label) in enumerate(labels):
        end = labels[k + 1][0] if k + 1 < len(labels) else float('inf')
        inside = []
        for w in wins:
            if not w.get('wall'):
                continue
            w_end = t(w['wall'])
            w_start = w_end - w['seconds']
            if w_start >= start and w_end <= end:
                inside.append(w)
        inside = inside[1:]                            # drop the first window of each phase
        if not inside:
            rows.append((label, 0, None, None, None, None, None))
            continue
        med = lambda f: statistics.median(f(w) for w in inside)
        rows.append((label, len(inside), med(lambda w: w['fps']),
                     min(w['fps'] for w in inside),
                     med(lambda w: w['sections']['total']['p50']),
                     med(lambda w: w['counts'].get('draws', {}).get('mean', 0)),
                     med(lambda w: w['counts'].get('triangles', {}).get('mean', 0))))
    return rows


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    kind, path = sys.argv[1], Path(sys.argv[2])
    print(f'| Phase | windows | fps (median) | fps (worst window) | CPU ms p50 | draws | triangles |')
    print('|---|--:|--:|--:|--:|--:|--:|')
    for label, n, fps, worst, cpu, draws, tris in phases(path.read_text(errors='replace'), kind):
        if n:
            print(f'| {label} | {n} | {fps:.1f} | {worst:.1f} | {cpu:.2f} | {draws:.0f} | {tris:.0f} |')
        else:
            print(f'| {label} | 0 | | | | | |')
