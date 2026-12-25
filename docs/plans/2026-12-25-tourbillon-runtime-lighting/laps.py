"""One line a run and one a version, from the coordinator evidence of tourbillon-lighting-probe.sh packs.

    python3 laps.py EVIDENCE_DIR JOB=VERSION [JOB=VERSION ...]

Each run is one 60-second camera lap. Presented fps comes from the display's own frame times, cut into the camera's
six 10-second legs by the device clock; CPU is the engine's main thread (--frame-profile).
"""
import json, re, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'howto/cuckoo-clock-village/measuring-on-cast1'))
import frame_profile as F

root, runs = Path(sys.argv[1]), [a.split('=') for a in sys.argv[2:]]
rows = {}
print('| Version | Job | Pack | Presented fps | Median frame ms | Slowest 5 s, engine fps | CPU ms a frame | Triangles |')
print('|---|---|---|---:|---:|---:|---:|---:|')
for job, version in runs:
    d = root/job
    s = json.loads((d/'summary.json').read_text())['runs'][0]
    a = json.loads((d/'apk-installations.json').read_text())[0]
    level = json.loads((d/'launch-intent.json').read_text())['intent']['extras']['org.worldfoundry.screensaver.LEVEL']
    w = F.windows((d/'logcat.txt').read_text(errors='replace'))[1:]
    q = F.summary(w)
    by_leg = {}
    for x in w:
        end = float(x['wall'].split(':')[-1]) - x['seconds']/2
        by_leg.setdefault(int(end % 60 // 10), []).append(x['fps'])
    r = dict(fps=s['fps'], cpu=q['cpu_p50'], low=q['fps_min'], legs=by_leg)
    rows.setdefault(version, []).append(r)
    print(f"| {version} ({level}) | {job} | {a.get('installed_sha256', '')[:8]} | {s['fps']:.1f} | {s['p50_ms']:.1f} | {r['low']:.1f} | {r['cpu']:.2f} | {q['triangles']:.0f} |")
print('\n| Version | Mean presented fps | ' + ' | '.join(f'{10*k}–{10*k+10} s' for k in range(6)) + ' | CPU ms |\n|---|---:|' + '---:|'*7)
for v, rs in rows.items():
    legs = [st.mean([f for r in rs for f in r['legs'].get(k, [])] or [float('nan')]) for k in range(6)]
    print(f"| {v} | {st.mean(r['fps'] for r in rs):.1f} | " + ' | '.join(f'{x:.0f}' for x in legs) + f" | {st.median(r['cpu'] for r in rs):.2f} |")
