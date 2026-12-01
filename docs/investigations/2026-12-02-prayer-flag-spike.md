# Spike: rippling prayer flags on the Chromecast HD

**Verdict, 2026‑12‑02: use one mesh per string, coarse (1 × 2 quads a flag), moved by the existing fin deformer.** It costs about 0.3 ms of CPU a frame for 240 flags and needs no engine change. For the [Cloudgate Gompa plan](../plans/2026-12-02-himalayan-monastery-cuckoo-village.md).

## What was measured

240 flags on screen in every case: 10 strings of rectangular flags and 2 of triangular pennants. Five variants ran in one bundle on cast1, 35 s each (the last about 85 s), with `--frame-profile`. Medians of the 300-frame windows, first window of each level dropped, CPU milliseconds a frame.

| Variant | Actors | Triangles | Script | Actors | Render | **Total p50** | Total p95 | Over static (p50) |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| static (no motion) | 12 | 2880 | 0.03 | 0.18 | 0.95 | **1.28** | 1.81 | 0 |
| deform, 3 × 2 quads | 12 | 2880 | 0.03 | 0.17 | 2.84 | **3.09** | 4.19 | +1.81 |
| **deform, 1 × 2 quads** | 12 | 960 | 0.03 | 0.18 | 1.32 | **1.61** | 2.64 | **+0.33** |
| one actor per flag | 240 | 480 | 0.03 | 1.12 | 9.91 | **11.13** | 13.20 | +9.85 |
| one actor per 5 flags | 48 | 480 | 0.27 | 0.35 | 2.49 | **3.15** | 4.19 | +1.87 |

Triangle counts are before double-siding. The static baseline has the fine mesh, so the coarse variant's difference from it understates its own motion cost a little.

![The flags on cast1 during the last variant](2026-12-02-prayer-flag-spike/cast1.png)

## What it means

- **One actor per flag is out:** 240 actors cost about 10 ms, mostly in rendering.
- **Deformed strings are cheap** and ripple properly. A whole string is one actor and one `fin-deform` call: `phase amplitude sweep spread actor fin-deform`.
- **Keep the mesh coarse.** Cost follows vertex count.
- **Pivoted segments** cost as much as the fine deformer and only swing stiffly.

How to author a string: UV `u` is the place along the whole string, `v` is 0 on the cord and 1 at the flag's tip. The deformer pins `v = 0`, moves the tip most and staggers the wave along `u`. Colours are separate plain materials. Source: [generate.py](../../wflevels/flag_spike/generate.py).

## Not covered

- CPU time only; GPU time and the real frame rate were not measured.
- Nothing else was in the scene, the flags were small on screen and faced the camera.
- Strings were level and aligned with X. Sagging and diagonal strings still need a look.
- The walking yak and the bridge sway are not tested.

## Reproduce

```
bash wflevels/flag_spike/build.sh
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 /src/wflevels/flag_spike/capture.py
```

The device run packed the five standalones with `shell.fth` into one `cd.iff`, put it in the Clocks APK with `--frame-profile` added to `wf_args.txt`, ran `chromecast:check` for 220 s (job `J‑7f91f469ae71`), then reinstalled the real Clocks APK (`J‑db638df7e8e3`).
