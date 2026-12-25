# Measurement log: <village>, <effect>

Copy this into the village plan's cost section, one block per effect. The standard it follows is [measuring-on-cast1.md](../measuring-on-cast1.md). Leave no row blank: write "not recorded" and why.

## Set-up

| Field | Value |
|---|---|
| Question | Does <effect> cost frame time on cast1, and how much? |
| Device | cast1 `chromecast-test-01`, Chromecast HD, 1920 × 1080 at 59.94 Hz |
| APK | file name, sha256 (first 8 … last 6), one APK for every phase |
| How it was made | full pack / one-level probe (`swap-apk-assets.py`: bundle, one-line `levels.manifest`, `wf_args.txt` with `--frame-profile`) |
| Level launch | `check` / `profile` job with `org.worldfoundry.screensaver.LEVEL=<id>` |
| Camera | Still / Journey (Journey only with laps or a time window that repeats) |
| Clock | local time of every phase (the director follows it); hour show in or out of the windows |
| Other settings | every live setting, read back from the job or `screensaver-list` |
| Warm-up dropped | N windows / S seconds, and why |
| Windows excluded | settings form open, transitions, a window spanning a switch |

## Phases

| Phase | Setting value | Job | Time | Windows |
|---|---|---|---|---|
| A | <effect> On | J‑… | HH:MM–HH:MM | n |
| B | <effect> Off | J‑… | HH:MM–HH:MM | n |
| A again | <effect> On | J‑… | HH:MM–HH:MM | n |

## Results

Paste the output of `frame_profile.py --compare A=… B=… A=…` (engine windows) and, when a `profile` job ran, `presented.py --baseline … --candidate … --baseline-again …` (presented frames), unedited.

```text
<paste>
```

| Measure | A | B | A again | Effect (B − mean A) | A-to-A drift | Clear of the drift? |
|---|---:|---:|---:|---:|---:|---|
| engine fps, median of windows | | | | | | |
| CPU ms a frame, median p50 | | | | | | |
| presented fps | | | | | | |
| refresh cadence (share of frames at 1 / 2 / 3 refreshes) | | | | | | |
| draws, triangles | | | | | | |
| GPU ms to flush (part of the frame) | | | | | | |
| PSS, GL mtrack (MiB) | | | | | | |

## Reading

- **Verdict:** against the 30 fps floor (no steady window below 30) and the 60 fps aim.
- **What it does not show:** the frame's whole GPU time, other views, other devices.
- **Runs that did not count,** with their job ids and why.
- **Device restored:** APK, settings, read back by job J‑….
