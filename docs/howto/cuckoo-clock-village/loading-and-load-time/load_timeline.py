#!/usr/bin/env python3
"""Load phases of one level launch, from a coordinator `check` job's logcat.

The standard reader for docs/howto/cuckoo-clock-village/loading-and-load-time.md. It finds the
marker lines the Android player and the engine write while a level loads and gives the time
between each marker and the next, so a village can compare its launch with the numbers in the
sub-HOWTO, or a pack with a one-level probe.

Markers, in order (the first match after the previous marker; a missing one is left out):

  host start      wf_dream: start level N          (dream_host.cc, engine thread)
  audio ready     wf_dream: audio: ... ready       (stdio, forwarded: an upper bound)
  UI_FONT         wf_dream: UI_FONT WxH atlas      (stdio, forwarded: an upper bound)
  loading: start  wf_dream: loading: start level=N generation=G
  leveldata       wf_dream: Level::Level: leveldata=   (stdio, forwarded: an upper bound)
  assets=0/N      wf_dream: loading: progress ... stage=1 done=0 total=N: the permanent assets, stage 1 of six since
                  2026-12-14. The engine writes 0 of 1 before it reads them and 0 of N once it has: the last one counts.
                  Older builds: the first  ... assets=0/N  with N > 0
  assets=N/N      first  ... stage=1 done=N total=N  (older: assets=N/N)  after it
  presented       wf_dream: loading: presented generation=G

and, from the loading view (GompaLoadingView): `WFLoading: artwork drawn` (first draw of the
overlay) and `WFLoading: completed indicator drawn; draws=D draw-fps=F` (the overlay's draw rate).

    load_timeline.py LOGCAT [LOGCAT ...]            # markdown table, one column per logcat
    load_timeline.py --json LOGCAT                  # every marker's time, for a script
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# logcat -v threadtime: "12-11 11:34:40.710  4487  4510 I wf_dream: start level 18"
LINE = re.compile(r'^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3})\s+\d+\s+\d+\s+[VDIWEF]\s+([\w.$-]+)\s*: ?(.*)$')

MARKERS = [  # (name, tag, regex on the message)
    ('host start', 'wf_dream', re.compile(r'^start level (\d+)$')),
    ('audio ready', 'wf_dream', re.compile(r'^audio: \S+ .*ready')),
    ('UI_FONT', 'wf_dream', re.compile(r'^UI_FONT \d+x\d+ atlas')),
    ('loading: start', 'wf_dream', re.compile(r'^loading: start level=(\d+) generation=(\d+)')),
    ('leveldata', 'wf_dream', re.compile(r'^Level::Level: leveldata=')),
    ('assets=0/N', 'wf_dream', re.compile(r'^loading: progress generation=\d+ (?:assets=0/([1-9]\d*)|stage=1 done=0 total=([1-9]\d*))$')),
    ('assets=N/N', 'wf_dream', None),  # filled in from the total found at assets=0/N
    ('presented', 'wf_dream', re.compile(r'^loading: presented generation=\d+')),
]
ZERO = dict((name, rx) for name, _, rx in MARKERS)['assets=0/N']
ARTWORK = re.compile(r'^artwork drawn uptime-ms=(\d+)')
COMPLETED = re.compile(r'^completed indicator drawn; draws=(\d+) draw-fps=([\d.]+)')

# Stages reported in the table: (label, from marker, to marker)
STAGES = [
    ('host start → audio ready', 'host start', 'audio ready'),
    ('audio ready → UI_FONT', 'audio ready', 'UI_FONT'),
    ('UI_FONT → loading: start', 'UI_FONT', 'loading: start'),
    ('loading: start → leveldata', 'loading: start', 'leveldata'),
    ('leveldata → assets=0/N', 'leveldata', 'assets=0/N'),
    ('assets=0/N → assets=N/N', 'assets=0/N', 'assets=N/N'),
    ('assets=N/N → presented', 'assets=N/N', 'presented'),
    ('loading: start → assets=0/N', 'loading: start', 'assets=0/N'),
    ('loading: start → presented', 'loading: start', 'presented'),
    ('host start → presented', 'host start', 'presented'),
    ('artwork drawn → presented', 'artwork drawn', 'presented'),
]


def stamp(text):
    """Seconds since the start of the year (logcat has no year; a launch never spans New Year)."""
    t = datetime.strptime('2000-' + text, '%Y-%m-%d %H:%M:%S.%f')
    return (t - datetime(2000, 1, 1)).total_seconds()


def timeline(text):
    """{marker: seconds} for the first launch in a logcat, plus 'assets', 'level', 'draw-fps'."""
    found, i = {}, 0
    for raw in text.splitlines():
        m = LINE.match(raw)
        if not m:
            continue
        when, tag, msg = stamp(m.group(1)), m.group(2), m.group(3).strip()
        if tag == 'WFLoading':
            if 'artwork drawn' not in found and ARTWORK.match(msg):
                found['artwork drawn'] = when
            c = COMPLETED.match(msg)
            if c and 'draw-fps' not in found:
                found['draw-fps'] = float(c.group(2))
            continue
        if tag != 'wf_dream' or 'presented' in found:
            continue
        again = ZERO.match(msg)
        if again and again.group(2) and found.get('assets=0/N') and 'assets=N/N' not in found:
            found['assets=0/N'], found['assets'] = when, int(again.group(2))   # 0 of 1 was before the read
            continue
        # A marker may be absent in an older build; look for any later one, in order.
        for j in range(i, len(MARKERS)):
            name, _, rx = MARKERS[j]
            if name == 'assets=N/N':
                n, head = found.get('assets'), f'loading: progress generation={found.get("generation")} '
                if n is None or msg not in (f'{head}assets={n}/{n}', f'{head}stage=1 done={n} total={n}'):
                    continue
                hit = True
            else:
                mm = rx.match(msg)
                hit = bool(mm)
                if hit and name == 'loading: start':
                    found['level'], found['generation'] = int(mm.group(1)), mm.group(2)
                if hit and name == 'assets=0/N':
                    found['assets'] = int(mm.group(1) or mm.group(2))
                if hit and name == 'host start' and 'level' not in found:
                    found['level'] = int(mm.group(1))
            if hit:
                found[name] = when
                i = j + 1
                break
        if 'draw-fps' in found and 'presented' in found:
            break
    return found


def stages(found):
    """[(label, seconds or None)] for STAGES."""
    return [(label, round(found[b] - found[a], 3) if a in found and b in found else None) for label, a, b in STAGES]


def table(paths):
    runs = [(Path(p).name, timeline(Path(p).read_text(errors='replace'))) for p in paths]
    out = ['| Stage | ' + ' | '.join(name for name, _ in runs) + ' |',
           '|---|' + '---:|' * len(runs)]
    columns = [stages(found) for _, found in runs]
    for k, (label, _, _) in enumerate(STAGES):
        cells = [f'{c[k][1]:.3f}' if c[k][1] is not None else '—' for c in columns]
        out.append(f'| {label} | ' + ' | '.join(cells) + ' |')
    out.append('| level, assets | ' + ' | '.join(f"{f.get('level', '—')}, {f.get('assets', '—')}" for _, f in runs) + ' |')
    out.append('| overlay draw-fps | ' + ' | '.join(f"{f['draw-fps']:.1f}" if 'draw-fps' in f else '—' for _, f in runs) + ' |')
    return '\n'.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('logcat', nargs='+', help='logcat.txt from a coordinator check job (logcat -v threadtime)')
    ap.add_argument('--json', action='store_true', help='print the markers of each logcat as JSON')
    a = ap.parse_args(argv)
    if a.json:
        print(json.dumps({p: timeline(Path(p).read_text(errors='replace')) for p in a.logcat}, indent=1))
        return 0
    print(table(a.logcat))
    return 0


if __name__ == '__main__':
    sys.exit(main())
