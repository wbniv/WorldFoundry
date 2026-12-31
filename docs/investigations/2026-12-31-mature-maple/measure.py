"""Reduce cast1 presentation timestamps. Re-run without device access from samples.json.gz."""
import argparse
import gzip
import json
import math
from pathlib import Path
from statistics import mean

from viewer import embed
from replay import HERE, MODES

NAMES = list(MODES)
CYCLE = 60*len(MODES)
SECONDS = CYCLE+8
HZ = 59.94
SCANLINES = 1125
ARCHIVE = HERE/'samples.json.gz'


def extract(folder, package='org.worldfoundry.wf_game.pondwood'):
    s = json.loads((folder/'summary.json').read_text())
    times = json.loads((folder/'presents-ns.json').read_text())
    assert s['duration_seconds'] == SECONDS
    assert package+'/' in s['layer']
    assert not s['sampling_holes'] and not s['empty_sample_indices']
    assert not s['latency_statistics_may_include_unobserved_bridges']
    assert abs(s['refresh_ms']-1000/HZ) < .01
    assert times[0] == s['measurement_anchor_ns'] and len(times) == s['frames']+1
    delta = [b-a for a,b in zip(times, times[1:])]
    assert min(delta) > 0 and abs(len(delta)*1e9/sum(delta)-s['fps']) < 1e-6
    return dict(phase=s['measurement_start_wall_time'] % CYCLE, intervals_ns=delta)


def bins(sample, shift=0):
    start = sample['phase'] + shift
    first = math.ceil(start)+3
    whole = [[] for i in range(SECONDS)]
    by_phase = [[[] for i in range(60)] for name in NAMES]
    elapsed = 0
    for delta in sample['intervals_ns']:
        elapsed += delta
        t = elapsed/1e9
        if t < SECONDS:
            whole[int(t)].append(delta)
        second = math.floor(start+t)
        if first <= second < first+CYCLE:
            minute, pos = divmod(second % CYCLE, 60)
            by_phase[minute][pos].append(delta)
    assert all(whole) and all(all(lap) for lap in by_phase)
    assert sum(map(len,whole)) >= sum(len(section) for lap in by_phase for section in lap)
    return whole, by_phase


def cost(ns):
    return round(ns*1e-9*HZ*SCANLINES)


def window(counts, start):
    low, i = min((mean(counts[i:i+5]), i) for i in range(len(counts)-4))
    return dict(low=round(low, 2), at=start+i)


def stats(intervals):
    values = sorted(intervals)
    # Three or more display refreshes, allowing for presentation timestamp jitter.
    return dict(worst=cost(values[-1]), p99=cost(values[math.ceil(.99*len(values))-1]),
                long=sum(ns*1e-9*HZ >= 2.5 for ns in values), frames=len(values))


def series(groups, start):
    counts = list(map(len,groups))
    return dict(counts=counts, **window(counts,start), fps=mean(counts),
                peak=start+max(range(len(groups)), key=lambda i: max(groups[i])),
                **stats([v for g in groups for v in g]))


def reduce(samples, shift=0, trim=2, names=NAMES):
    assert len(set(names)) == len(names) == len(NAMES)
    full, laps = [], {name: [] for name in names}
    for sample in samples:
        whole, minutes = bins(sample,shift)
        out = series(whole, 0)
        all_deltas = sample['intervals_ns']
        out.update(stats(all_deltas))
        out.update(fps=round(len(all_deltas)*1e9/sum(all_deltas), 3),
                   peak=round(sum(all_deltas[:all_deltas.index(max(all_deltas))+1])/1e9, 2),
                   span=round(sum(all_deltas)/1e9, 3), phase=round(sample['phase'], 3))
        full.append(out)
        for name, minute in zip(names, minutes, strict=True):
            laps[name].append(minute[trim:60-trim])
    modes = {}
    for name, passes in laps.items():
        runs = [series(p, trim) for p in passes]
        counts = [mean(pair) for pair in zip(*(r['counts'] for r in runs), strict=True)]
        values = [v for p in passes for g in p for v in g]
        modes[name] = dict(counts=counts, runs=runs, fps=mean(counts),
                           **window(counts,trim), **stats(values))
    return dict(full=full, modes=modes)


def report(data):
    for i, row in enumerate(data['full']):
        print('Full', i+1, {k:v for k,v in row.items() if k != 'counts'})
    for name, row in data['modes'].items():
        print(name, {k:v for k,v in row.items() if k not in ('counts', 'runs')})
        print('   laps',[(r['fps'],r['at'],r['low'],r['long'],r['worst'],r['peak']) for r in row['runs']])
        print('   windows', [(s, mean(row['counts'][s-2:s+3])) for s in (10, 20, 37, 47)])
    for a,b in [('normal','still'),('normal','hidden'),('normal','no-sprays'),('wood-sway','wood-still')]:
        A,B = (data['modes'][k] for k in [a,b])
        print(a,'to',b, 'FPS difference by run',
              [round(y['fps']-x['fps'],3) for x,y in zip(A['runs'], B['runs'])])
        diffs = [round(mean(B['counts'][i:i+5])-mean(A['counts'][i:i+5]),2)
                 for i in range(len(A['counts'])-4)]
        print('   smallest and largest 5 s gains (start second, gain)',
              [(2+diffs.index(d),d) for d in (min(diffs),max(diffs))])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, help='Coordinator evidence directory with run-1 and run-2')
    args = parser.parse_args()
    if args.evidence:
        samples = [extract(args.evidence/f'run-{n}') for n in (1,2)]
        ARCHIVE.write_bytes(gzip.compress(json.dumps(samples, separators=(',', ':')).encode(), mtime=0))
    samples = json.loads(gzip.decompress(ARCHIVE.read_bytes()))
    results = reduce(samples)
    report(results)
    for i, sample in enumerate(samples, 1):
        first = math.ceil(sample['phase'])+3
        clock = sample['phase']
        print('Long frames, run', i)
        for interval in sample['intervals_ns']:
            clock += interval/1e9
            if interval*HZ/1e9 >= 2.5:
                inside = first <= clock < first+CYCLE and 2 <= clock % 60 < 58
                print('matched' if inside else 'excluded', NAMES[int(clock//60) % len(NAMES)],
                      round(clock % 60, 2), cost(interval))
    for offset in (-1, 0, 1):
        check = reduce(samples, shift=offset)
        print('Clock shift', offset, {k:r['fps'] for k,r in check['modes'].items()})
    embed('laps', results)
