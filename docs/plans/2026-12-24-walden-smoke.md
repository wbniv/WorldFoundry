# Walden Pond · Keep the plume, recover the crossing

**Goal** · Keep a continuous, soft trail behind the engine and recover as much of the 7.88 FPS crossing cost as possible. Keep the train, reflection, cylinder steam, weather, camera motion and sixteen ducks intact at 1920 × 1080.

![Cast1 train with its smoke and reflection in the rain](../diagnostics/walden-ceiling-2026-12-24/train.png)

## Why start with smoke

The [Cast1 study](../diagnostics/walden-train-2026-12-24/README.md) measured all eight combinations of reflection, smoke and steam. During seconds 3–8, removing just the smoke raised the full train from 20.75 to 28.60 FPS. The mean cost of reflection was 0.01 FPS and steam cost 0.41 FPS. With the train completely absent, the same interval averaged 29.53 FPS. The goal remains 30 FPS.

![Matched train crossings](../diagnostics/walden-train-2026-12-24/crossing.svg)

## 1 · Separate animation from drawing

Use the existing **Smoke** switch as the master. Append live settings through the Walden settings schema. **Draw smoke** defaults on. Turning it off keeps the selected puffs moving, scaling and fading while closing their visibility gates. Compare Smoke off, animated but hidden, and visible at the original detail. These differences include frame pacing and renderer submission. They cannot measure GPU time directly.

## 2 · Reduce overlap

Keep the original four nested alpha masks in the vapour atlas. Reuse the existing plume trajectory, fade timing and wind. Space the surviving puffs evenly through the full four-second cycle. Adjust density and width to avoid a dotted trail. Test two contours at the same puff count to isolate the value of the softer edges.

| Smoke detail | Puffs | Contours per puff | Visible quads | Purpose |
|---|---:|---:|---:|---|
| Light | 5 | 2 | 10 | Lower limit for coverage |
| Balanced | 10 | 2 | 20 | Candidate for Cast1 |
| Soft | 10 | 4 | 40 | Compare edges at the same count |
| Full | 30 | 4 | 120 | Original plume and motion |

Keep idle puffs hidden and skip their updates. Update the gates immediately on changes and clear them when the train leaves. Keep the five steam jets independent. The level script and exported meshes own the change.

### Matched frames at five seconds past the hour

The desktop captures use a stationary camera at 10:00:05. The Full image matched the previous committed level byte for byte. All four versions leave the clock face and the reflected train in place.

| Light · 5 puffs | Balanced · 10 puffs |
|---|---|
| ![Light trail](../diagnostics/walden-smoke-2026-12-24/plume-light.png) | ![Balanced trail](../diagnostics/walden-smoke-2026-12-24/plume-balanced.png) |
| **Soft · 10 puffs** | **Full · 30 puffs** |
| ![Soft trail](../diagnostics/walden-smoke-2026-12-24/plume-soft.png) | ![Original trail](../diagnostics/walden-smoke-2026-12-24/plume-full.png) |

## 3 · Select the default

1. Rebuild both level packages and the phone menu. Check live changes, disappearing smoke, the train switch and a second crossing in the zForth interpreter.
2. Compare desktop frames at fixed clock times. Check the attachment at the chimney, continuous taper, wispy edges, clearing after the last coach and an unobstructed dial.
3. Profile on Cast1 with Summer, Dusk, Rain, Low reflection, four adults, twelve ducklings, Pan + zoom, FPS visible and a crossing every 20 seconds. Use 15 seconds of warm-up and 60 seconds of sampling. Compare full runs, matched seconds 3–8, worst five seconds and frame spikes. Repeat the proposed default.
4. Choose a visually acceptable setting using measured performance. Keep Smoke and Draw smoke enabled in normal play. Restore the original device bundle after profiling and record any gap to 30 FPS.

## 4 · Implemented and verified on 24 December

**Balanced is the default.** It recovered 7.24 FPS in the busiest part of the crossing. Both **Smoke** and **Draw smoke** start enabled. Find **Smoke** under Railway and the two new controls under Locomotive smoke. Select Full to restore the original look.

| Mode | Crossing FPS | Full run FPS | Slowest 5 s FPS |
|---|---:|---:|---:|
| Full | 20.80 | 24.41 | 20.0 |
| Full animated with drawing off | 28.40 | 28.82 | 28.0 |
| Smoke off | 28.13 | 28.75 | 27.8 |
| Light | 28.33 | 28.65 | 27.8 |
| **Balanced** | **27.80 / 28.29** | **28.47 / 28.55** | **27.2 / 27.0** |
| Soft | 26.93 | 27.95 | 26.0 |

![Cast1 smoke comparison aligned by train phase](../diagnostics/walden-smoke-2026-12-24/crossing.svg)

Hiding Full recovered most of the loss. Stopping animation too gave no further measurable gain. The 30 FPS target remains open, including in the rain control with smoke off. Balanced gave a more continuous trail than Light and a smaller performance penalty than Soft. A spike reached 5,625 normalized scanlines in the second Balanced run, compared with 4,500 for Full, using 59.94 Hz and 1,125 scanlines per refresh. These are presentation intervals expressed in scanlines, independent of physical scanout.

The [seven-run report](../diagnostics/walden-smoke-2026-12-24/README.md) includes the evidence, controls, limitations and reproduction steps. The desktop regression suite passed with 126 captures. The settings, clock dependency and time-of-day suites passed all 72 tests.

**Verification PASS** · Both packages rebuilt. The live director checks, fixed-frame comparisons and seven Cast1 measurements completed. The coordinator restored and verified the original release in job J‑73fc75e770e9. Sustained 30 FPS remains an open performance goal.
