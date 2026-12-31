"""Reduce coordinator presentation timestamps to comparable, five-second FPS traces."""
import json
from math import ceil, floor
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[2]/'build-docker'
JOBS = {
    'base':'J-a892ac58fd5e', 'garden':'J-38e146af0ca1', 'pond':'J-6861e9c6458c',
    'pond-filter':'J-6830a80f4df2', 'grid-filter':'J-789e5a8a12bd',
}


def record(seconds):
    """Each item is a list of scanline equivalents for arrivals in that second."""
    intervals = [v for values in seconds for v in values]
    counts = list(map(len,seconds))
    five = [sum(counts[i:i+5])/5 for i in range(len(counts)-4)]
    return dict(seconds=len(seconds),fps=round(mean(counts),2),low=min(five),at=five.index(min(five)),
                worst=round(max(intervals)),counts=counts)


def measure(name,period=0):
    folder = BUILD/('maple-profile-'+name)/'run-1'
    stats = json.loads((folder/'summary.json').read_text())
    times = json.loads((folder/'presents-ns.json').read_text())
    assert not stats['sampling_holes'] and not stats['empty_sample_indices']
    assert not stats['latency_statistics_may_include_unobserved_bridges']
    assert times[0]==stats['measurement_anchor_ns'] and len(times)==stats['frames']+1
    assert abs(stats['refresh_ms']-1000/59.94)<.01
    duration = int(stats['duration_seconds'])
    bins = [[] for _ in range(duration)]
    start = stats['measurement_start_wall_time']
    # Each comparison contains an integer number of whole pairs. Start at an
    # integral wall second and leave headroom for the acquisition boundaries.
    align = ceil(start)+3 if period else 0
    phase = [[] for _ in range(240)] if period else []
    for a,b in zip(times,times[1:]):
        assert b>a
        lines = (b-a)*59.94*1125/1e9
        t = (b-times[0])/1e9
        if t<duration:
            bins[floor(t)].append(lines)
        if period and align<=start+t<align+240:
            phase[floor(start+t)-align].append(lines)
    assert all(bins) and all(phase)
    summary = record(bins)
    summary.update(job=JOBS[name],fps=round(stats['fps'],2),
                   worst=round(stats['worst_ms']*59.94*1125/1000))
    if not period:
        return summary
    # Fold repeated passes by camera phase. Exclude +/-2 s at each toggle
    # from the matched comparison to allow for clock offset and camera settling.
    assert period in (60,120)
    groups = {}
    for i,values in enumerate(phase):
        minute,second = divmod(align+i,period)
        groups.setdefault(minute%2,[[] for _ in range(period)])[second].append(values)
    for mode,label in enumerate(('off','on')):
        by_second = groups[mode][2:-2]
        repeats = 120//period
        assert all(len(items)==repeats for items in by_second)
        runs = [record([entries[j] for entries in by_second]) for j in range(repeats)]
        counts = list(map(mean,zip(*(r['counts'] for r in runs))))
        windows = [mean(counts[i:i+5]) for i in range(len(counts)-4)]
        summary[label] = dict(fps=round(mean(counts),2),low=min(windows),
            at=2+windows.index(min(windows)),counts=counts,worst=max(r['worst'] for r in runs),
            lowest_single=min(r['low'] for r in runs))
    return summary


if __name__=='__main__':
    data = {}
    for name in JOBS:
        period = {'pond-filter':60,'grid-filter':120}.get(name,0)
        data[name] = measure(name,period)
        print(name,{k:data[name][k] for k in ("seconds","fps","low","at","worst")})
        for k in ('off','on'):
            if k in data[name]:
                print(k,{a:b for a,b in data[name][k].items() if a!='counts'})
    (HERE/'measurements.js').write_text('const runs = '+json.dumps(data,separators=(',',':'))+';\n')
