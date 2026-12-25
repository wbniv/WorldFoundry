#!/usr/bin/env python3
"""Read the engine's `--frame-profile` windows and compare runs A/B/A.

The standard reader for docs/howto/cuckoo-clock-village/measuring-on-cast1.md. With `--frame-profile`
(in an APK's assets/wf_args.txt, or on the desktop command line) the engine prints, about every 5 s
(wfsource/source/game/runtime_profile.hp):

    frame-window: start-ns=S end-ns=E
    frame-profile: <section> frames=N mean=.. p50=.. p95=.. max=.. cpu-ms     (update actors director render school pose animation total)
    frame-count: <counter> frames=N mean=.. max=..                             (level-objects render-actors draws triangles ...)
    gpu-window: start-ns=S samples=N sum-ns=T issued=.. skipped=.. disjoint=.. (GPU time up to the flush, not the whole frame)

Sections are main-thread CPU time (CLOCK_THREAD_CPUTIME_ID), `total` = update + render. The window is
steady-clock wall time, so N / (E - S) is the engine's frame rate in that window: frames the engine
finished, not frames the display presented. Lines may carry a logcat prefix (a coordinator check job's
logcat) or none (wf.log, the desktop's stderr); a logcat may repeat a window's lines, which are merged.

    frame_profile.py LOG [LOG ...] [--skip N]                 # one summary row per log
    frame_profile.py --windows LOG [--skip N]                 # every window of one log
    frame_profile.py --compare A=LOG[@i:j] B=LOG[@i:j] A=LOG[@i:j] [--skip N]
                                                              # phases in order; @i:j slices the log's windows
    frame_profile.py --paired 300 BEFORE.logcat AFTER.logcat  # Journey runs: pair windows by lap phase, median difference
"""
import argparse
import re
import statistics
import sys
from pathlib import Path

WALL = re.compile(r'^(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3})\s')
WINDOW = re.compile(r'frame-window: start-ns=(\d+) end-ns=(\d+)')
SECTION = re.compile(r'frame-profile: (\w+) frames=(\d+) mean=([\d.]+) p50=([\d.]+) p95=([\d.]+) max=([\d.]+) cpu-ms')
GPU = re.compile(r'gpu-window: start-ns=(\d+) samples=(\d+) sum-ns=(\d+) issued=\d+ skipped=\d+ disjoint=(\d+)')
COUNT = re.compile(r'frame-count: ([\w-]+) frames=(\d+) mean=([\d.]+)(?: max=(\d+))?')


def windows(text):
    """Every window in a log, in order: dicts with start_ns, end_ns, seconds, frames, fps, wall,
    sections {name: {mean, p50, p95, max}} and counts {name: {mean, max}}."""
    out, by_key, cur, gpu = [], {}, None, {}
    for line in text.splitlines():
        m = WINDOW.search(line)
        if m:
            key = (int(m.group(1)), int(m.group(2)))
            cur = by_key.get(key)
            if cur is None:
                w = WALL.match(line)
                cur = dict(start_ns=key[0], end_ns=key[1], seconds=(key[1] - key[0]) / 1e9, frames=0,
                           wall=w.group(1) if w else None, sections={}, counts={})
                by_key[key] = cur
                out.append(cur)
            continue
        m = GPU.search(line)
        if m:
            start, samples, total, disjoint = map(int, m.groups())
            gpu[start] = total / samples / 1e6 if samples and not disjoint else None
            continue
        if cur is None:
            continue
        m = SECTION.search(line)
        if m:
            cur['sections'][m.group(1)] = dict(mean=float(m.group(3)), p50=float(m.group(4)),
                                              p95=float(m.group(5)), max=float(m.group(6)))
            cur['frames'] = int(m.group(2))
            continue
        m = COUNT.search(line)
        if m:
            cur['counts'][m.group(1)] = dict(mean=float(m.group(3)), max=int(m.group(4)) if m.group(4) else None)
    for w in out:
        w['fps'] = w['frames'] / w['seconds'] if w['seconds'] > 0 else 0.0
        w['gpu'] = gpu.get(w['start_ns'])                    # mean GPU ms from render start to flush, or None: not the whole frame
    return [w for w in out if 'total' in w['sections']]


def summary(ws):
    """The numbers a measurement table reports for a set of windows."""
    if not ws:
        raise ValueError('no windows')
    med = statistics.median
    sec = lambda name, stat: med(w['sections'][name][stat] for w in ws if name in w['sections'])
    cnt = lambda name: med(w['counts'][name]['mean'] for w in ws) if all(name in w['counts'] for w in ws) else None
    timed = [w['gpu'] for w in ws if w.get('gpu') is not None]
    return dict(windows=len(ws), gpu=med(timed) if timed else None,
                cpu_p50=sec('total', 'p50'), cpu_p95=sec('total', 'p95'),
                worst_p95=max(w['sections']['total']['p95'] for w in ws),
                frames_min=min(w['frames'] for w in ws), frames_max=max(w['frames'] for w in ws),
                fps=med(w['fps'] for w in ws), fps_min=min(w['fps'] for w in ws), fps_max=max(w['fps'] for w in ws),
                update=sec('update', 'p50'), actors=sec('actors', 'p50'), director=sec('director', 'p50'),
                render=sec('render', 'p50'), triangles=cnt('triangles'), draws=cnt('draws'))


def load(spec, skip=0):
    """LOG or LOG@i:j -> windows (after dropping `skip` warm-up windows, then slicing)."""
    path, _, sl = spec.partition('@')
    ws = windows(Path(path).read_text(errors='replace'))[skip:]
    if sl:
        i, _, j = sl.partition(':')
        ws = ws[int(i) if i else None:int(j) if j else None]
    return ws


def aba(phases):
    """Effect of B against the A runs around it, and the A-to-A drift that bounds the noise.

    phases: [(label, summary)] in order, at least A, B, A. For each of fps and cpu_p50:
    effect = B - mean(A before, A after); drift = |A after - A before|; clear = |effect| > drift."""
    out = []
    for k in range(1, len(phases) - 1):
        (la, a1), (lb, b), (lc, a2) = phases[k - 1], phases[k], phases[k + 1]
        if la != lc or lb == la:
            continue
        row = dict(baseline=la, candidate=lb)
        for key in ('fps', 'cpu_p50', 'gpu', 'draws', 'triangles'):
            if any(s.get(key) is None for s in (a1, b, a2)):
                continue
            base = (a1[key] + a2[key]) / 2
            row[key] = dict(effect=b[key] - base, drift=abs(a2[key] - a1[key]),
                            clear=abs(b[key] - base) > abs(a2[key] - a1[key]))
        out.append(row)
    return out


def lap_phase(wall, lap):
    """Seconds into the camera's lap for a logcat wall time 'MM-DD HH:MM:SS.mmm' (the window's end).

    The Journey camera is a function of the local clock, so two runs started at the same time modulo
    the lap see the same views at the same phase."""
    hms = wall.split()[1]
    h, m, s = hms.split(':')
    return (int(h) * 3600 + int(m) * 60 + float(s)) % lap


def paired(a, b, lap, tolerance=2.0, key=('total', 'p50')):
    """Pairs of windows, one from each run, whose ends lie within `tolerance` s of the same lap phase,
    each window used once, nearest first. Returns (pairs, median difference b - a of the section stat)."""
    if any(w['wall'] is None for w in a + b):
        raise ValueError('pairing by lap phase needs logcat wall times (a check job logcat, not wf.log)')
    pa = [(lap_phase(w['wall'], lap), w) for w in a]
    pb = [(lap_phase(w['wall'], lap), w) for w in b]
    cands = []
    for i, (fa, _) in enumerate(pa):
        for j, (fb, _) in enumerate(pb):
            d = abs(fa - fb)
            d = min(d, lap - d)
            if d <= tolerance:
                cands.append((d, i, j))
    used_a, used_b, pairs = set(), set(), []
    for d, i, j in sorted(cands):
        if i not in used_a and j not in used_b:
            used_a.add(i)
            used_b.add(j)
            pairs.append((pa[i][1], pb[j][1]))
    sec, stat = key
    diffs = [wb['sections'][sec][stat] - wa['sections'][sec][stat] for wa, wb in pairs]
    return pairs, (statistics.median(diffs) if diffs else None)


def fmt(v, nd=2):
    return '—' if v is None else f'{v:,.{nd}f}'.replace(',', ' ')


def row(label, s):
    return (f"| {label} | {s['windows']} | {fmt(s['cpu_p50'])} ({fmt(s['cpu_p95'])}) | {fmt(s['worst_p95'])} | "
            f"{s['frames_min']}–{s['frames_max']} ({s['fps']:.1f}) | {fmt(s['update'])} | {fmt(s['render'])} | "
            f"{fmt(s['triangles'], 0)} | {fmt(s['draws'], 0)} | {fmt(s['gpu'])} |")


HEADER = ('| Run | windows | CPU ms a frame: median p50 (p95) | worst window p95 | frames a window (median fps) | '
          'update p50 | render p50 | triangles | draws | GPU ms to flush |\n|---|---:|---|---:|---|---:|---:|---:|---:|---:|')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('logs', nargs='+', help='logcat or wf.log files; with --compare, LABEL=LOG[@i:j]')
    ap.add_argument('--skip', type=int, default=0, help='drop this many windows at the start of each log (warm-up)')
    ap.add_argument('--windows', action='store_true', help='list every window of each log')
    ap.add_argument('--compare', action='store_true', help='phases in order; report each A/B/A effect against its drift')
    ap.add_argument('--paired', type=float, metavar='LAP',
                    help='two logcats: pair windows by phase of a LAP-second camera lap and report the median difference')
    ap.add_argument('--tolerance', type=float, default=2.0, help='with --paired: seconds of lap phase a pair may differ by')
    a = ap.parse_args(argv)
    if a.paired:
        if len(a.logs) != 2:
            ap.error('--paired takes two logcats: before, after')
        wa, wb = (load(p, a.skip) for p in a.logs)
        pairs, d50 = paired(wa, wb, a.paired, a.tolerance)
        _, d95 = paired(wa, wb, a.paired, a.tolerance, ('total', 'p95'))
        if not pairs:
            print('no windows share a lap phase: start the runs at the same time modulo the lap')
            return 1
        print(f'{len(pairs)} pairs within {a.tolerance:g} s of lap phase: CPU p50 {d50:+.2f} ms, p95 {d95:+.2f} ms '
              f'(median of the pairs\' differences, after minus before)')
        return 0
    if a.windows:
        for path in a.logs:
            print(f'{path}\n| # | wall | seconds | frames | fps | total p50 | p95 | render p50 | draws | triangles |\n'
                  '|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|')
            for i, w in enumerate(load(path, a.skip)):
                c = w['counts']
                print(f"| {i} | {w['wall'] or ''} | {w['seconds']:.2f} | {w['frames']} | {w['fps']:.1f} | "
                      f"{w['sections']['total']['p50']:.2f} | {w['sections']['total']['p95']:.2f} | "
                      f"{w['sections'].get('render', {}).get('p50', 0):.2f} | {fmt(c.get('draws', {}).get('mean'), 0)} | "
                      f"{fmt(c.get('triangles', {}).get('mean'), 0)} |")
        return 0
    print(HEADER)
    phases = []
    for spec in a.logs:
        label, path = spec.split('=', 1) if a.compare else (Path(spec).name, spec)
        s = summary(load(path, a.skip))
        phases.append((label, s))
        print(row(label, s))
    if a.compare:
        for r in aba(phases):
            print(f"\n{r['candidate']} against {r['baseline']}:")
            for key in ('fps', 'cpu_p50', 'gpu', 'draws', 'triangles'):
                if key in r:
                    e = r[key]
                    print(f"  {key}: {e['effect']:+.2f} (A-to-A drift {e['drift']:.2f}) "
                          f"{'clear' if e['clear'] else 'NOT clear of the drift'}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
