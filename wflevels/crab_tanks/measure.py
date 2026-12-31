"""Summarize a coordinator profile of replay.py, using device monotonic timestamps."""
from bisect import bisect_left
import json
from pathlib import Path
import re
import statistics
import sys


def summarize(run):
    info = json.loads((run / 'summary.json').read_text())
    if info['sampling_holes']:
        raise ValueError(f"Missing samples in {run}")
    source = run / 'wf.log'
    if not source.exists():
        source = run / 'wf.log.txt'  # Archived frame counters only.
    log = source.read_text().split('=== wf_dream start')[-1]
    windows = []
    for block in log.split('frame-window: ')[1:]:
        start, end = map(int, re.match(r'start-ns=(\d+) end-ns=(\d+)', block).groups())
        counters = dict(re.findall(r'frame-count: ([\w-]+) frames=\d+ mean=([\d.]+)', block))
        if 'triangles' in counters:
            windows.append((start, end, float(counters['triangles']), float(counters['upload-bytes'])))
    zero = windows[0][0]
    times = [(x-zero)/1e9 for x in json.loads((run / 'presents-ns.json').read_text())]
    if times[0] > 50 or times[-1] < 530:
        raise ValueError(f"Profile does not span 50–530 s: {times[0]}–{times[-1]}")

    def fps(start, seconds):
        return (bisect_left(times, start+seconds)-bisect_left(times, start))/seconds

    results = []
    for i in range(8):
        start = 50 + 60*i
        spans = [(a, b) for a, b in zip(times, times[1:]) if start <= a < start+60]
        peak, when = max((b-a, a-start) for a, b in spans)
        inside = [(tri, size) for a,b,tri,size in windows
                  if (a-zero)/1e9 >= start+1 and (b-zero)/1e9 <= start+59]
        triangles, upload = map(statistics.median, zip(*inside))
        results.append(dict(camera='moving' if i<4 else 'fixed',
                            detail='full' if i%4 in (0,3) else 'light',
                            fps=round(fps(start,60),2),
                            bins=[fps(start+j,5) for j in range(0,60,5)],
                            rolling=[fps(start+j,5) for j in range(56)],
                            worst_refreshes=round(peak*1000/info['refresh_ms'],2),
                            at_second=round(when,2), triangles=triangles, upload_bytes=upload))
    if min(r['triangles'] for r in results if r['detail']=='full') <= max(
            r['triangles'] for r in results if r['detail']=='light'):
        raise ValueError('The measured geometry does not match the detail schedule')
    return dict(refresh_hz=round(1000/info['refresh_ms'],3), origin_ns=zero, passes=results)


if __name__ == '__main__':
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
