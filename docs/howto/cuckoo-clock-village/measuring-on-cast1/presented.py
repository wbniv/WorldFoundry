#!/usr/bin/env python3
"""Presented frames from coordinator `profile` jobs: one run's cadence, or an A/B/A verdict.

The standard reader for docs/howto/cuckoo-clock-village/measuring-on-cast1.md, generalised from the
Cuckoo Village flowers report. A `profile` job's evidence folder holds `run-N/summary.json` (fps, p50 to
p99 and worst frame time, missed refreshes, refresh period, from SurfaceFlinger's present times of the
app's layer) and, usually, `run-N/presents-ns.json` (every present time), `meminfo.txt` (dumpsys meminfo)
and `thermal.txt`. These are frames the display showed, unlike the engine's `--frame-profile` windows.

    presented.py DIR [DIR ...] [--trim S]          # per folder: fps, frame times, refresh cadence, PSS, thermal
    presented.py --baseline DIR --candidate DIR --baseline-again DIR [--trim S] [--fps-floor 29.5]
                                                   # the gate; exit 0 PASS, 1 FAIL, 2 the baselines drifted

The gate, all of: candidate p50 and p95 each within --frame-ms (1.0) of the baselines' mean; candidate fps
at least --fps-floor and within --fps-delta (0.5) of the baselines; missed refreshes up by at most
--missed-points (2); and the two baselines' p50 within --drift-ms (0.5) of each other, else the set is
thrown away as drifted. --trim drops the first S seconds of every run (menu, load, settings form) and
recomputes every number from the present times.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

GATE = dict(frame_ms=1.0, fps_floor=29.5, fps_delta=0.5, missed_points=2.0, drift_ms=0.5)
METRICS = ('fps', 'p50_ms', 'p90_ms', 'p95_ms', 'p99_ms', 'worst_ms', 'missed_refresh_percent')


def load_runs(folder: Path) -> list[dict]:
    runs = []
    for path in sorted(Path(folder).glob('run-*/summary.json')):
        data = json.loads(path.read_text())
        data['_dir'] = path.parent
        runs.append(data)
    if not runs:
        raise SystemExit(f'{folder}: no run-*/summary.json (is this a profile job evidence folder?)')
    return runs


def percentile(sorted_vals: list[float], q: float) -> float:
    """Nearest-rank percentile of an ascending list, q in 0..100."""
    return sorted_vals[min(len(sorted_vals) - 1, max(0, int(round(q / 100 * len(sorted_vals) + 0.5)) - 1))]


def presents(run: dict, trim: float = 0.0) -> list[int] | None:
    path = run['_dir'] / 'presents-ns.json'
    if not path.exists():
        return None
    ts = json.loads(path.read_text())
    return [t for t in ts if t >= ts[0] + trim * 1e9] if trim > 0 else ts


def stats_from(ts: list[int], refresh_ms: float) -> dict:
    """fps, percentiles, worst and missed refreshes (an interval over 1.5 refresh periods) from present times."""
    if len(ts) < 31:
        raise SystemExit(f'only {len(ts)} presents: nothing left to measure')
    iv = [(b - a) / 1e6 for a, b in zip(ts, ts[1:])]
    srt = sorted(iv)
    return dict(fps=len(iv) / ((ts[-1] - ts[0]) / 1e9), p50_ms=percentile(srt, 50), p90_ms=percentile(srt, 90),
                p95_ms=percentile(srt, 95), p99_ms=percentile(srt, 99), worst_ms=srt[-1],
                missed_refresh_percent=100.0 * sum(1 for v in iv if v > 1.5 * refresh_ms) / len(iv))


def trimmed(run: dict, trim: float) -> dict:
    """The run's numbers with the first `trim` seconds dropped; without a trim or present times, the job's own."""
    ts = presents(run, trim)
    if trim <= 0 or ts is None:
        return run
    out = dict(run)
    out.update(stats_from(ts, float(run.get('refresh_ms') or 16.683)))
    return out


def cadence(run: dict, trim: float = 0.0) -> dict[int, float]:
    """Share of frames (percent) that lasted 1, 2, 3 ... refreshes. At 59.94 Hz, 2 is a steady 30 fps."""
    ts = presents(run, trim)
    if not ts:
        return {}
    refresh = float(run.get('refresh_ms') or 16.683)
    n = Counter(max(1, round((b - a) / 1e6 / refresh)) for a, b in zip(ts, ts[1:]))
    total = sum(n.values())
    return {k: 100.0 * v / total for k, v in sorted(n.items())}


def evidence_file(run_dir: Path, name: str) -> Path:
    """A run's own file, else the job folder's (some jobs keep meminfo and thermal beside run-1/)."""
    own = Path(run_dir) / name
    return own if own.exists() else Path(run_dir).parent / name


def pss(run_dir: Path) -> int | None:
    """Total PSS in KiB from dumpsys meminfo (`TOTAL PSS:` or the `TOTAL` row); it includes GL mtrack."""
    path = evidence_file(run_dir, 'meminfo.txt')
    if not path.exists():
        return None
    text = path.read_text(errors='replace')
    m = re.search(r'TOTAL PSS:\s*(\d+)', text) or re.search(r'^\s*TOTAL\s+(\d+)', text, re.M)
    return int(m.group(1)) if m else None


def gl_mtrack(run_dir: Path) -> int | None:
    """The `GL mtrack` row's PSS in KiB: the GPU texture and buffer memory the driver reports."""
    path = evidence_file(run_dir, 'meminfo.txt')
    if not path.exists():
        return None
    m = re.search(r'^\s*GL mtrack\s+(\d+)', path.read_text(errors='replace'), re.M)
    return int(m.group(1)) if m else None


def thermal(run_dir: Path) -> list[int]:
    path = evidence_file(run_dir, 'thermal.txt')
    return [int(x) for x in re.findall(r'Thermal Status:\s*(\d+)', path.read_text(errors='replace'))] if path.exists() else []


def summarise(runs: list[dict], trim: float = 0.0) -> dict:
    """Median of each metric over the runs, plus PSS, GL mtrack and the hottest thermal status."""
    runs2 = [trimmed(r, trim) for r in runs]
    out = {k: statistics.median(float(r[k]) for r in runs2) for k in METRICS}
    out['runs'] = len(runs2)
    for name, fn in (('pss_kib', pss), ('gl_mtrack_kib', gl_mtrack)):
        vals = [v for v in (fn(r['_dir']) for r in runs) if v is not None]
        out[name] = statistics.median(vals) if vals else None
    temps = [t for r in runs for t in thermal(r['_dir'])]
    out['thermal_max'] = max(temps) if temps else None
    return out


def verdict(base: dict, cand: dict, base2: dict, gate: dict = GATE) -> tuple[str, list[tuple[bool, str]]]:
    """'PASS', 'FAIL' or 'DRIFT', with one line per condition."""
    mean = {k: (base[k] + base2[k]) / 2 for k in METRICS}
    rows = []
    drift = abs(base['p50_ms'] - base2['p50_ms'])
    drift_ok = drift <= gate['drift_ms']
    rows.append((drift_ok, f"baselines agree: p50 {base['p50_ms']:.2f} and {base2['p50_ms']:.2f} ms, {drift:.2f} apart (at most {gate['drift_ms']})"))
    for key in ('p50_ms', 'p95_ms'):
        d = cand[key] - mean[key]
        rows.append((d <= gate['frame_ms'], f"{key[:-3]}: {cand[key]:.2f} ms against {mean[key]:.2f}, {d:+.2f} (at most +{gate['frame_ms']})"))
    rows.append((cand['fps'] >= gate['fps_floor'], f"fps {cand['fps']:.2f} (at least {gate['fps_floor']:g})"))
    dfps = abs(cand['fps'] - mean['fps'])
    rows.append((dfps <= gate['fps_delta'], f"fps differs from the baselines by {dfps:.2f} (at most {gate['fps_delta']})"))
    dm = cand['missed_refresh_percent'] - mean['missed_refresh_percent']
    rows.append((dm <= gate['missed_points'], f"missed refreshes {cand['missed_refresh_percent']:.1f} % against {mean['missed_refresh_percent']:.1f} %, {dm:+.1f} points (at most +{gate['missed_points']})"))
    if not drift_ok:
        return 'DRIFT', rows
    return ('PASS' if all(ok for ok, _ in rows) else 'FAIL'), rows


def fmt_set(label: str, s: dict) -> str:
    kib = lambda v: '—' if v is None else f'{v / 1024:.1f}'
    return (f"| {label} | {s['runs']} | {s['fps']:.2f} | {s['p50_ms']:.2f} | {s['p95_ms']:.2f} | {s['p99_ms']:.2f} | "
            f"{s['worst_ms']:.1f} | {s['missed_refresh_percent']:.1f} | {kib(s['pss_kib'])} | {kib(s['gl_mtrack_kib'])} | "
            f"{'—' if s['thermal_max'] is None else s['thermal_max']} |")


HEADER = ('| Set | runs | fps | p50 ms | p95 ms | p99 ms | worst ms | missed % | PSS MiB | GL mtrack MiB | thermal |\n'
          '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folders', nargs='*', type=Path, help='profile evidence folders to summarise')
    ap.add_argument('--baseline', type=Path)
    ap.add_argument('--candidate', type=Path)
    ap.add_argument('--baseline-again', type=Path)
    ap.add_argument('--trim', type=float, default=0.0, help='seconds to drop from the start of every run')
    for key in ('frame_ms', 'fps_floor', 'fps_delta', 'missed_points', 'drift_ms'):
        ap.add_argument('--' + key.replace('_', '-'), type=float, default=GATE[key])
    a = ap.parse_args(argv)
    gate = {k: getattr(a, k) for k in GATE}
    if a.baseline or a.candidate or a.baseline_again:
        if not (a.baseline and a.candidate and a.baseline_again):
            ap.error('--baseline, --candidate and --baseline-again go together')
        sets = [(n, summarise(load_runs(p), a.trim)) for n, p in
                (('baseline', a.baseline), ('candidate', a.candidate), ('baseline again', a.baseline_again))]
        print(HEADER)
        for n, s in sets:
            print(fmt_set(n, s))
        result, rows = verdict(sets[0][1], sets[1][1], sets[2][1], gate)
        print(f'\n**{result}**')
        for ok, text in rows:
            print(f"- {'ok' if ok else 'NO'}: {text}")
        return {'PASS': 0, 'FAIL': 1, 'DRIFT': 2}[result]
    if not a.folders:
        ap.error('give evidence folders, or --baseline/--candidate/--baseline-again')
    print(HEADER)
    for folder in a.folders:
        runs = load_runs(folder)
        print(fmt_set(folder.name, summarise(runs, a.trim)))
    for folder in a.folders:
        for r in load_runs(folder):
            c = cadence(r, a.trim)
            if c:
                print(f"{folder.name} {r['_dir'].name}: frames lasting " +
                      ', '.join(f'{k} refresh{"es" if k > 1 else ""} {v:.1f} %' for k, v in c.items()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
