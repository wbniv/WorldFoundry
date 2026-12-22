"""Extract one complete Flat / Phong / Flat comparison per coordinator run."""
import argparse
import csv
from itertools import groupby
from pathlib import Path
import re


def intervals(log):
    text = log.rsplit('=== wf_game android_main', 1)[-1]
    windows = {}
    gpu = {}
    for line in text.splitlines():
        fields = dict(re.findall(r'([a-z-]+)=([0-9.]+)', line))
        if line.startswith('gpu-window:'):
            gpu[int(fields['start-ns'])] = fields
        if line.startswith('frame-window:'):
            start = int(fields['start-ns'])
            row = windows[start] = dict(start_ns=start, end_ns=int(fields['end-ns']))
        if not windows:
            continue
        if line.startswith(('frame-profile: ', 'frame-count: ')):
            key = line.split()[1]
            if key in ('total', 'render'):
                row['frames'] = int(fields['frames'])
                row[key+'_ns'] = round(float(fields['mean'])*1e6)
            if key in ('phong-draws', 'draws', 'triangles', 'static-draws'):
                row[key.replace('-', '_')] = float(fields['mean'])
    for start, row in windows.items():
        if 'phong_draws' not in row:
            continue
        g = gpu.get(start, {})
        row.update(gpu_samples=int(g.get('samples', 0)), gpu_sum_ns=int(g.get('sum-ns', 0)),
                   gpu_disjoint=int(g.get('disjoint', 0)), gpu_skipped=int(g.get('skipped', 0)))
        row['mode'] = {0: 'flat', 8: 'phong'}.get(row['phong_draws'], 'mixed')
        yield row


def comparison(log):
    groups = [(mode, list(rows)) for mode, rows in groupby(intervals(log), key=lambda r: r['mode'])
              if mode != 'mixed']
    if [mode for mode, _ in groups] != ['flat', 'phong', 'flat']:
        raise ValueError(f'Expected Flat / Phong / Flat, saw {[(m,len(g)) for m,g in groups]}')
    selected = []
    for i, (_, rows) in enumerate(groups):
        # First window can include loading. Ignore it and two whole warmup intervals.
        offset = 3 if i == 0 else 2
        block = rows[offset:offset+6]
        if len(block) != 6 or any(a['end_ns'] != b['start_ns'] for a,b in zip(block,block[1:])):
            raise ValueError(f'Incomplete window {i+1}, {len(rows)} available intervals')
        if any(r['end_ns']-r['start_ns'] < 5_000_000_000 for r in block):
            raise ValueError('Short interval')
        selected.extend(dict(window=i+1, **r) for r in block)
    for key in ('triangles','draws','static_draws'):
        if len({r[key] for r in selected}) != 1:
            raise ValueError(f'Changed {key} in selected intervals')
    return selected


def summary(rows):
    frames = sum(r['frames'] for r in rows)
    seconds = sum(r['end_ns']-r['start_ns'] for r in rows)/1e9
    samples = sum(r['gpu_samples'] for r in rows)
    scale = 60*1125/1e9
    cpu = sum(r['frames']*r['total_ns'] for r in rows)/frames
    gpu = sum(r['gpu_sum_ns'] for r in rows)/samples if samples else None
    return frames/seconds, cpu*scale, gpu*scale if gpu else None, samples, frames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('logs', type=Path, nargs='+')
    args = parser.parse_args()
    result = []
    print('FPS, CPU and GPU in normalized scanlines/frame at 60 Hz and 1125 scanlines, samples, frames')
    for run, log in enumerate(args.logs, 1):
        rows = comparison(log.read_text(errors='replace'))
        for window, block in groupby(rows, key=lambda r: r['window']):
            print(run, window, summary(list(block)))
        result.extend(dict(run=run, **r) for r in rows)
    with args.output.open('w', newline='') as target:
        writer = csv.DictWriter(target, result[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


if __name__ == '__main__':
    main()
