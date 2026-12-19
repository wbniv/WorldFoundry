# Measuring a village on cast1: attached resources

The files a village plan copies or runs to measure frame cost on cast1. The standard they implement is [measuring-on-cast1.md](../measuring-on-cast1.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [frame_profile.py](frame_profile.py) | Reads the engine's `--frame-profile` windows from a logcat or `wf.log` (logcat repeats merged): per log the table row a plan reports (windows, CPU ms a frame as median p50 and p95, worst window p95, frames a window and median fps, update and render p50, triangles, draws); `--windows` lists every window; `--compare A=… B=… A=…` adds each A/B/A effect against the A-to-A drift. `--paired LAP BEFORE AFTER` pairs two Journey logcats' windows by lap phase (window ends within `--tolerance`, 2 s) and gives the median difference. `LOG@i:j` slices windows, `--skip N` drops warm-up. Plain Python. |
| [presented.py](presented.py) | Reads coordinator `profile` evidence (SurfaceFlinger present times): per folder fps, p50 to p99, worst, missed refreshes, the refresh cadence (share of frames lasting 1, 2, 3 … refreshes), PSS and GL mtrack from `meminfo`, thermal status; `--baseline/--candidate/--baseline-again` applies the A/B/A gate (exit 0 PASS, 1 FAIL, 2 drifted). `--trim S` recomputes from the present times after the first S seconds. Plain Python. |
| [measurement-log.md](measurement-log.md) | The template a plan fills in for each measured effect: set-up, phases, results, reading. |
| [fixtures/](fixtures/) | Three Yule Lads' Cove runs on cast1 (night defaults, Still, Houses 24), the last 22 windows of each run's `wf.log`, frame lines only; and the Still run's logcat `total` lines, which carry wall times. `advent-atlas24-profile/` is one coordinator `profile` run (2026‑12‑02): its summary, present times and `meminfo`. |
| [test_measuring.py](test_measuring.py) | The tests: `frame_profile.py` gives back the published cast1 table for those three runs; logcat repeats merge; slicing; the A/B/A arithmetic; pairing by lap phase; `presented.py` reproduces the Cuckoo Village flowers verdict (PASS at the 29.5 fps floor, FAIL at 59, DRIFT when the baselines disagree), recomputes a committed profile run's statistics from its present times, reads its cadence, PSS and GL mtrack; and the engine facts the sub-HOWTO states, read from the source. |

**Using them.** From the repository root, on downloaded evidence (`task chromecast:evidence JOB=<id> OUT=<empty dir>`):

```
python3 docs/howto/cuckoo-clock-village/measuring-on-cast1/frame_profile.py <evidence>/logcat.txt --skip 4
python3 docs/howto/cuckoo-clock-village/measuring-on-cast1/frame_profile.py --compare A=<on>/logcat.txt B=<off>/logcat.txt A=<on2>/logcat.txt --skip 4
python3 docs/howto/cuckoo-clock-village/measuring-on-cast1/presented.py --baseline <A> --candidate <B> --baseline-again <A2> --trim 20
```

**Used by.** [`scripts/summarize-dream-fps.py`](../../../../scripts/summarize-dream-fps.py) (the pack HOWTO's Dream FPS step) reads its windows with `frame_profile.py`; [`scripts/flowers-profile-report.py`](../../../../scripts/flowers-profile-report.py) takes its statistics and gate from `presented.py`; the village [plan template](../plan-template.md)'s cost section points at both.

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider docs/howto/cuckoo-clock-village/measuring-on-cast1/test_measuring.py
```

**Not extracted** (gaps):

- **Window pairing by lap phase** was done by hand in the Gompa yak-coat and prayer-flag plans, whose logcats were not kept. `frame_profile.py --paired` implements the method as those plans describe it (window ends within 2 s of the same phase, median of the pairs' differences), tested on made-up windows and on one run paired with itself; it has **not** been checked against their published +0.33 and +0.30 ms.
- **The flowers report's extras** (a frame-time histogram PNG, level facts from `git show`, side-by-side captures, its 59 fps floor and the wording of each check) stay in `scripts/flowers-profile-report.py`; `presented.py` keeps the statistics and the gate, and the report imports them from it. Run on the same synthetic evidence, its `report.md`, `report.json` and histogram came out byte for byte as before (15 runs: pass, fail, drift, low fps and a trimmed menu, each at the default and a 29.5 fps floor, and with a 20 s trim).
- **Perfetto scheduler traces and the page-flip scopes** were one-off engine patches and trace queries; nothing reusable was kept beyond their method, which the sub-HOWTO records.
- **The VRAM probe** (`gl-vram-probe` in the WF Native Tests app) is Android code outside this tree; the sub-HOWTO gives its numbers.

The measured numbers live in one place, the sub-HOWTO's tables, not in code.
