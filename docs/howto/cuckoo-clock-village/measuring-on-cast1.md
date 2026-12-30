# Measuring a village on cast1: the frame budget and the A/B/A method

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for how a village's cost is measured on cast1 (the Chromecast HD, `chromecast-test-01`, the performance target): what the frame budget is, which counters to read, how to compare one effect against its absence, what to record, and how to read memory and video memory. Its attached resources are in [`measuring-on-cast1/`](measuring-on-cast1/) ([README](measuring-on-cast1/README.md)); a plan runs them and fills in the [measurement log](measuring-on-cast1/measurement-log.md) rather than linking to older plans. The device recipes (install, `check`, the LEVEL extra) are in the pack HOWTO's [section 6](../combine-levels-chooser-and-screensaver-launch.md#6-test-it-on-a-real-chromecast-through-the-coordinator).

**Use it when** a village plan states a cost, adds an effect that may cost frame time, or is about to deploy.

## The standard

1. **30 fps is the floor, 60 fps the aim.** A village passes when no steady window falls below 30 fps on cast1 with its default settings and the Journey camera. Below 60 is reported, not fixed by visible cuts. A slow scene may go lower only by Will's decision.
2. **Every independently investigated effect has a live level setting** (snow, smoke, water, cloth, a geometry variant), so it is compared in one running build, not by swapping APKs.
3. **A/B/A, everything else held:** the effect on, off, on again, with the same APK, device, resolution, camera, clock window and other settings. The effect counts only if it is larger than the drift between the two A runs.
4. **Report windows, not a number:** five-second windows, their medians and ranges, the worst window, and which windows were dropped and why. An on-screen counter reading is not a measurement.
5. **Name the counter:** engine frame windows (`--frame-profile`) measure frames the engine finished and its main-thread CPU; presented frames (`profile` jobs) measure what the display showed. Neither measures GPU time. cast1 does have a GPU timer (this guide used to say it had none), but it covers only part of a frame: see `gpu-window` below.
6. **Record memory with every run** (total PSS and GL mtrack from `dumpsys meminfo`) and stay inside the 64&nbsp;MB engine arena and the level's texture page.
7. **Leave the device as found** and say so, with the read-back job.

## What cast1 can show

The panel refreshes at 59.94&nbsp;Hz, so a presented frame lasts a whole number of refreshes: 59.94&nbsp;fps at one, **29.97 at two** (33.4&nbsp;ms), 19.98 at three. Presented rates cluster at those values; an average between them is a mix of cadences.

| Rate | Frame period | Scanline equivalents (1/1080 of a refresh, 15.45&nbsp;µs) |
|---|---:|---:|
| 59.94&nbsp;fps (aim) | 16.7&nbsp;ms | 1 080 |
| 29.97&nbsp;fps (floor) | 33.4&nbsp;ms | 2 160 |
| 19.98&nbsp;fps | 50.1&nbsp;ms | 3 240 |

Scanline equivalents are a time unit some plans quote; they are not real scanlines.

**Where villages sit (measured):**

| Village, view | Engine CPU ms a frame (median p50) | Rate | Reading |
|---|---:|---|---|
| Yule Lads' Cove, five runs (defaults day and night, Still, Houses 24, the hour's procession) | 9.9 to 11.6 | engine 40.6 to 47.0&nbsp;fps | CPU a third of the floor; the limit is GPU or presentation (2026‑12‑11 build; [later builds measured lower](../../investigations/2026-12-12-yule-lads-cove-checklist-audit.md)) |
| Cloudgate Gompa, fixed view, before mipmaps | render alone about 22 to 30 | presented 19.98&nbsp;fps, every frame three refreshes | texture sampling of large tiled surfaces; mip levels moved it to 29.74 |
| Cuckoo Village | not recorded | presented 29.97&nbsp;fps, every frame two refreshes | steady at the floor |

## The two counters

```mermaid
flowchart LR
    A["probe APK<br/>wf_args.txt: --frame-profile"] --> C["check job<br/>(100 s, LEVEL extra)"]
    C --> L["logcat + wf.log<br/>frame-window every 5 s"]
    L --> FP["frame_profile.py<br/>CPU, engine fps, draws"]
    P["any APK"] --> PJ["profile job<br/>warmup, runs, duration"]
    PJ --> S["run-N/summary.json<br/>presents-ns.json, meminfo"]
    S --> PR["presented.py<br/>presented fps, cadence, gate"]
```

### Engine windows: `--frame-profile`

Add `--frame-profile` to the APK's `assets/wf_args.txt` (keep the Clocks slot lines, `--vram-slot-width=2048` and `--vram-slot-height=1024`), or pass it to the desktop engine. About every five seconds the engine prints ([runtime_profile.hp](../../../wfsource/source/game/runtime_profile.hp), read from the source):

- `frame-window: start-ns=… end-ns=…`: the window on the steady clock; frames over its length is the **engine** frame rate.
- `frame-profile: <section> frames=N mean p50 p95 max cpu-ms` for `update` (with `actors` and `director` inside it), `render`, and `total` = update + render. These are **main-thread CPU** times (`CLOCK_THREAD_CPUTIME_ID`): they exclude waits, so frame interval minus CPU is not GPU time.
- `gpu-window: start-ns=… samples=N sum-ns=…`: `GL_TIME_ELAPSED` from the start of rendering to the engine's flush, summed over the frames it sampled; `frame_profile.py` shows it as **GPU ms to flush**. It is **not** the frame's GPU cost when a level draws straight to the screen. On the Triple-axis Tourbillon it stayed at 1.34 to 1.47&nbsp;ms while the frame rate moved between 30 and 54&nbsp;fps with the view (2026‑12‑25), probably because this tiled GPU shades most pixels after the flush. Judge GPU cost by presented frames.
- `frame-count: <counter> frames=N mean max` for `level-objects`, `render-actors`, `draws`, `triangles`, uploads, culled faces and the static-mesh counters.

[`frame_profile.py`](measuring-on-cast1/frame_profile.py) turns a logcat or `wf.log` into the row a plan reports:

```text
$ frame_profile.py --compare A=yule-defaults-0041.wf.log B=yule-houses24-0951.wf.log A=yule-still-0947.wf.log
| Run | windows | CPU ms a frame: median p50 (p95) | worst window p95 | frames a window (median fps) | update p50 | render p50 | triangles | draws |
| A | 22 | 10.62 (12.21) | 13.04 | 188–237 (44.8) | 1.94 | 8.63 | 12 361 | 127 |
| B | 22 | 11.57 (13.18) | 15.91 | 130–229 (40.6) | 2.02 | 9.52 | 13 951 | 130 |
| A | 22 | 10.22 (12.25) | 12.93 | 178–220 (42.5) | 1.99 | 8.16 | 12 349 | 113 |

B against A:
  fps: -3.08 (A-to-A drift 2.38) clear
  cpu_p50: +1.15 (A-to-A drift 0.39) clear
  draws: +10.00 (A-to-A drift 14.00) NOT clear of the drift
```

These three runs are the [fixtures](measuring-on-cast1/fixtures/), and the rows are the published cast1 numbers. They also show **why the two A runs must match**: this "A" pair is the night defaults and the daytime Still view, whose draws differ by 14 (the lit windows), so the draw comparison is not clear. A real A/B/A keeps both A runs at the same settings and time of day.

### Presented frames: the `profile` job

The coordinator's `profile` workflow launches the app, waits `warmup` seconds, then records SurfaceFlinger's present times of the app's layer for `duration` seconds, `runs` times. Its evidence has `run-N/summary.json` (fps, p50 to p99 and worst frame time, missed refreshes, refresh period), `presents-ns.json`, `meminfo.txt` and `thermal.txt`. An `input_script` with `panel: "require-hidden"` can pick the level in the chooser and set a setting through the form inside the run; `--trim` then drops those seconds. The coordinator lists `profile` as implemented on its CLI, MCP and GUI, with hardware acceptance not yet recorded in its own registry.

[`presented.py`](measuring-on-cast1/presented.py) summarises folders (fps, frame times, the share of frames at 1, 2, 3 refreshes, PSS, GL mtrack, thermal) and applies the A/B/A gate:

| Condition | Threshold |
|---|---|
| The two baselines agree (p50) | within 0.5&nbsp;ms, else the set is thrown away as drifted |
| Candidate p50 and p95 against the baselines' mean | each at most +1.0&nbsp;ms |
| Candidate fps | at least the floor: 29.5 for a 30&nbsp;fps scene, 59 for a 60&nbsp;fps one |
| Candidate fps against the baselines | within 0.5 |
| Missed refreshes | at most +2 points |

The Cuckoo Village flowers passed it: 29.97, 29.96 and 29.97&nbsp;fps Off, On, Off, identical median frame. A missed refresh is an interval over 1.5 refreshes, so a steady 30&nbsp;fps scene reads **100 % missed**; compare the percentage between phases, never against zero.

## The A/B/A method

```mermaid
sequenceDiagram
    participant P as Plan
    participant C as Coordinator
    participant D as cast1
    P->>C: install one APK (WF_CC_LARGE_APK=bytes over 64 MB)
    P->>C: screensaver-setting-set: effect On, every other setting fixed
    P->>C: check or profile, LEVEL=village, start at lap phase 0
    D-->>P: A: windows, meminfo, screenshot
    P->>C: setting Off
    P->>C: same job, same lap phase
    D-->>P: B
    P->>C: setting On
    P->>C: same job, same lap phase
    D-->>P: A again
    P->>P: frame_profile.py --compare, presented.py gate, measurement log
    P->>C: restore APK and settings, read back
```

1. **One APK for every phase.** For engine windows, a one-level probe: `scripts/swap-apk-assets.py --apk <pack> --file assets/cd.iff=<one-level bundle> --file assets/wf_args.txt=<args with --frame-profile> --file assets/levels.manifest=<one-line roster> --out <probe>`. The one-line roster matters: with the pack's roster the LEVEL extra asks the one-level bundle for the pack's index and the app leaves (`target-left-foreground`).
2. **Set the setting, then launch by id.** `screensaver-setting-set` writes a saved setting (the level needs its row in `LevelSettingsRegistry`); a `check` started with the `org.worldfoundry.screensaver.LEVEL` extra applies it. Pass the extra as `WF_CC_INTENT='{"extras":{"org.worldfoundry.screensaver.LEVEL":"<id>"}}'` (or `intent` in a recipe): `LEVEL=<id>` works for `screensaver-show` only, and a `check` or `profile` job ignores it and measures the menu at 59&nbsp;FPS. Look at the job's screenshot before using a number. Starting from the engine's own menu does **not** apply saved settings. For a level without a phone settings asset, set the field through the form with an `input_script` (hold A, move, Left or Right, Back); the form's change is not saved, so every run sets it.
3. **Hold the camera.** Use the Still view for isolating an effect. For the Journey, which is a function of the clock, start every run at the same time modulo the lap (Gompa's lap is 300&nbsp;s) and pair windows by lap phase: `frame_profile.py --paired 300 BEFORE AFTER` gives the median of the pairs' differences.
4. **Hold the clock.** The director follows local time: keep all three phases inside the same part of the hour (outside the show, or all across it) and the same part of the day.
5. **Drop the start.** Some runs open with windows locked at exactly 150 frames (30&nbsp;fps) for 15 to 30&nbsp;s at the same CPU cost before rising (three of five Yule Lads' Cove runs). Drop that warm-up (`--skip`), or the 20&nbsp;s `warmup` of a `profile` job, and say how much.
6. **Drop windows that overlap the settings form or a transition:** the profiler keeps accumulating while updates are paused.
7. **Repeat when the effect is near the drift.** A difference smaller than the A-to-A drift is not a result.

**A variant benchmark** compares candidates the same way: a level setting selects the original or the candidate (mesh, texture variant, waterfall with fewer streaks) in one APK, or bundles differ by one setting byte (the mipmap test: 19.98 → 26.78 → 19.97&nbsp;fps, off, on, off). Both variants sit in memory, so the comparison build's memory is not the final build's; measure memory again after one is chosen.

## What to record

Fill in the [measurement log](measuring-on-cast1/measurement-log.md) for each effect: the APK (name and sha256), device and resolution, how the level was launched, camera, local time of each phase, every other setting (read back), the warm-up and excluded windows, each phase's job id and window count, the tool output unedited, the effect against the drift, memory, the runs that did not count and why, and the restore record. The Yule Lads' Cove cost table (per run: CPU median p50 and p95, worst window p95, frames a window and median fps, triangles, draws, PSS; then update, actors, director and render) is the reporting form `frame_profile.py` prints.

## Memory and video memory

| Reading | Where | What it counts |
|---|---|---|
| **TOTAL PSS** | `dumpsys meminfo` (`meminfo.txt` in `check` and `profile` evidence) | the app's memory **including** the GPU's (the `GL mtrack` row) |
| **GL mtrack** | the same table | texture and buffer memory the Mali driver reports through memtrack; the app cannot read it itself |
| smaps PSS | `/proc/self/smaps_rollup` in the app | CPU memory only: a texture page's CPU copy shows, the texture does not |
| `GL_MAX_TEXTURE_SIZE` | the engine log at start-up | the largest page edge |

**Measured on cast1:** `GL_MAX_TEXTURE_SIZE` 16383; an 8192 × 8192 texture uploaded and sampled; four 2048 × 2048 pages kept with no GL error and no kill, 370&nbsp;MB still available; each page cost 16.4&nbsp;MiB of smaps PSS (its CPU copy) and 32&nbsp;MiB of available memory (copy and texture). Memory class 128&nbsp;MB (a Java heap limit; native and GL memory are not bound by it). Villages in the Clocks app: Yule Lads' Cove 75 to 83&nbsp;MB PSS; Cloudgate Gompa about 95 to 127&nbsp;MB across its builds. Gompa's mipmap spike added about 17.9&nbsp;MiB of GL mtrack (single snapshots).

**The texture page.** The engine's page limit is 8192 × 8192 (`VideoMemory` default and the Dream host's `--vram-perm-width=8192`); the slot is allocated at the cooked page's size, and textile grows a one-room level's permanent page up to 4096 × 4096. A page costs width × height × 4 bytes on the GPU (RGBA8), plus the same again while the CPU copy is kept, plus a third more with a mip chain. Cloudgate Gompa runs one 4096 × 4096 permanent page inside the 64&nbsp;MB engine arena. How much of cast1's memory a village may take is the HOWTO's [assets and care](../cuckoo-clock-village.md#assets-and-care) rule; this page gives the readings.

**PSS is noisy.** The flowers' three sets of one scene read 142.9, 137.4 and 162.3&nbsp;MiB; single snapshots cannot attribute a change under about 20&nbsp;MiB. Take PSS from every run and compare medians.

## Pitfalls

- **Engine fps is not presented fps.** Yule Lads' Cove finished 45 frames a second at 10&nbsp;ms of CPU; the display can show 60 or 30. Use a `profile` job for what the viewer sees.
- **CPU is not the frame.** Frame interval minus CPU time is unattributed (GPU, waits, presentation overlap); it is not GPU time. A Perfetto trace showed Gompa's render thread running about 2 050 of 2 245 scanline equivalents between swaps, so a long frame can be CPU-bound even when the scopes look small.
- **Geometry is often not the cost.** Gompa's hidden-face removal, pre-tiling and shader repeat each cut triangles and left it at 20&nbsp;fps; texture sampling without mips was the limit. Measure before cutting.
- **Mixed views.** Windows from different views, or a moving camera against a still one, do not compare.
- **The settings form** keeps the profiler counting while updates pause: drop those windows. To measure with the form open on purpose, launch with `--open-form` ([switches](../../command-line-switches.md)), so no test presses the remote.
- **Queue one install at a time.** A newer install of the same app replaces one still waiting, which ends `superseded` and never runs. After a restore, check the job's `installation` hash, and submit the restore again if it was replaced (met 2026‑12‑26).
- **A full Clocks pack may not fit beside the old one.** Android keeps both copies until the install finishes. With 696 MB free, a 336 MB pack was refused (`INSTALL_FAILED_INSUFFICIENT_STORAGE`, job reason `install-refused`) and the old pack stayed. Install a small one-level Clocks APK first, then the full pack: the saved settings survive both (met 2026‑12‑31). Never uninstall Clocks to make room, which deletes them.
- **Bounded logs.** The logcat buffer can lose the baseline (one Gompa isolation run lost its full-scene windows), and a 100&nbsp;s run's logcat held 21 of its 22 windows where the `wf.log` tail held all 22. Collect both, and collect long runs during the run.
- **`wf.log` holds earlier launches too.** It grows across launches and other builds up to about 4 MB, then drops the oldest. Read only from the last `frame-profile: update frames=1` line on, or the numbers are another build's (met 2026‑12‑16).
- **First launch after install** and **another job on the device** (another app in the background) change the numbers: note both; a screenshot proves which app was in front.
- **A launch from the engine's menu** runs the level at its defaults, whatever was saved.
- **Missed-refresh percentages** at a steady 30&nbsp;fps read 100 %.
- **The desktop engine** under Xvfb with Mesa llvmpipe gives the same counters for the same scene, but its timings say nothing about cast1. Whether its draw and triangle counts match the device's for the same view was not checked.

## Open items

- No GPU timing source on cast1; the remainder of a frame is unattributed.
- Profiler overhead against a matched unprofiled run was never measured.
- `--paired` reproduces the method of the Gompa yak-coat and flag measurements but not their numbers (their logcats were not kept).
- The coordinator records `profile` as implemented without its own hardware acceptance; the presented-frame runs in the sources worked on cast1.
- The tablet and the Pixel have no frame budget of their own here; their memory and texture limits were not measured.

---

Provenance: `docs/investigations/2026-12-05-gompa-path-to-30-fps.md`, `docs/investigations/2026-12-12-gompa-30-fps-and-snow-summary.md`, `docs/plans/2026-12-05-gompa-texture-review-and-flags.md`, the "Profiling before and after" section of `docs/plans/2026-11-22-cuckoo-village-flowers.md` and `scripts/flowers-profile-report.py`, the "Cost on cast1" section of `docs/plans/2026-12-02-icelandic-cuckoo-village.md` and its runs in `build/coordinator-artifacts/iceland-p7/`, the memory sections of `docs/plans/2026-12-04-single-room-levels-use-perm-vram.md`, the pairing method of `docs/plans/2026-12-03-gompa-yak-coats.md` and `docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md`, `docs/plans/2026-12-06-production-mipmapping.md`, the HOWTO's profiling guidance, the pack HOWTO's coordinator and profiling steps, `wfsource/source/game/runtime_profile.hp`, and the coordinator's capability list for `profile`.
