# Walden Pond smoke detail on Cast1

**Balanced averaged 28.04 FPS during the crossing and 28.51 FPS over the full replay.** Full measured 20.80 and 24.41 FPS respectively. The improvement was 7.24 FPS during the crossing and 4.10 FPS overall. The slowest five seconds improved from 20.0 FPS to 27.0–27.2 FPS. Neither run sustained the 29.97 FPS target.

![Presented FPS over the 20-second train cycle](crossing.svg)

## Selecting the plume

Balanced is the new default. Its ten tilted puffs keep the trail connected near the chimney. Light uses five and visibly separates the larger lobes. Its 28.33 FPS crossing was only 0.04 FPS above the faster Balanced run. Soft gives the plume a softer edge at 26.93 FPS. It uses ten four-layer puffs. Their masks, lean, width and opacity also differ from Balanced, so the comparison measures the complete visual treatments.

| [Light](plume-light.png) | [Balanced](plume-balanced.png) |
|---|---|
| ![Five tilted puffs](plume-light.png) | ![Ten tilted puffs](plume-balanced.png) |
| **[Soft](plume-soft.png)** | **[Full](plume-full.png)** |
| ![Ten four-layer puffs](plume-soft.png) | ![Thirty original puffs](plume-full.png) |

The desktop captures compare appearance at 10:00:05. Full matched the original level PNG byte for byte. Disabling drawing at Full matched the smoke-off frame. The [director tests](../../../tests/test_walden_pond_settings.py) also verified that all thirty hidden puffs retained the same scale, position and opacity updates.

## Animation and drawing

Hiding Full while leaving animation running raised crossing FPS from 20.80 to 28.40. Disabling the updates as well gave 28.13 FPS. The small reversal gives no reliable estimate of animation time. Most of the measured loss occurs when drawing the plume, which includes CPU submission, GPU work and presentation waits. The tests do not break down those costs.

Full had 687 intervals longer than 2.5 refreshes. Balanced had 203 and 198. The longest gaps did not improve consistently. Full peaked at 4,500 scanlines and the second Balanced run reached 5,625 scanlines. These are normalized equivalents at 59.94 Hz and 1,125 scanlines per refresh, independent of physical scanout.

## Every run

| Run | Full run FPS | Crossing 3–8 s | Exit 12–17 s | Slowest 5 s FPS | Lowest second | Peak scanlines | Coordinator |
|---|---:|---:|---:|---:|---:|---:|---|
| Full 1 | 24.41 | 20.80 | 28.87 | 20.0 (12–17 s) | 19 | 4,500 | J‑ff7fd90b11ee |
| Full hidden 1 | 28.82 | 28.40 | 29.07 | 28.0 (42–47 s) | 26 | 5,625 | J‑116cd19be8d5 |
| Off 1 | 28.75 | 28.13 | 29.07 | 27.8 (12–17 s) | 26 | 4,500 | J‑55f983a281ce |
| Balanced 1 | 28.47 | 27.80 | 28.93 | 27.2 (2–7 s) | 26 | 4,500 | J‑b7f01a40e267 |
| Soft 1 | 27.95 | 26.93 | 29.00 | 26.0 (9–14 s) | 25 | 4,500 | J‑91221bbb259f |
| Light 1 | 28.65 | 28.33 | 29.36 | 27.8 (4–9 s) | 27 | 4,500 | J‑3836d0ff51e7 |
| Balanced 2 | 28.55 | 28.29 | 29.33 | 27.0 (0–5 s) | 25 | 5,625 | J‑ab84ef7fbb6f |

All seven foreground runs on 24 December 2026 used the same APK, verified 1920 × 1080 surface and viewport, Summer, Dusk, Rain, Low reflections, four adults, twelve ducklings, Pan + zoom and visible FPS. Train reflection and cylinder steam stayed enabled. The panel was hidden. Each run warmed up for 15 seconds and sampled 60 seconds with no holes. Thermal status was zero at collection. The 20-second review interval exercises the normal train motion three times per minute. Ordinary hourly playback spends much less time showing smoke. The separate hourly show did not overlap any measurement window.

The [analysis](analyze.py) uses the [original matched crossing method](../walden-train-2026-12-24/README.md) to align whole seconds modulo 20. Small device and host clock differences may shift the boundaries. Full-run FPS uses the entire observed span. The two Balanced runs contribute equally to its mean. Every other setting ran once. The worst five-second window is relative to the first measured presentation.

[Per-second FPS](fps.csv) · [Aligned crossings](crossing.csv) · [Presentation timestamps, APK hash, spikes and job records](measurements.json)

## Reproduce

Use the [previous coordinator procedure](../walden-ceiling-2026-12-24/README.md#method-and-reproduction) with the level built at `bbe553689`, an empty scratch directory and `report=docs/diagnostics/walden-smoke-2026-12-24`. [Preparation](prepare.py) freezes six entries from the same level, preserving the release native libraries and launch arguments. Set `name` to full, hidden, off, balanced, soft and light with run 1, then repeat balanced with run 2. Use the verified release APK as the base and restore it after the sweep.

Coordinator job J‑73fc75e770e9 restored the full Clocks release after testing and verified the original SHA-256 `70bdb3e22568a0997f506f1add77723141963d8cc178962dde2da3f466c73f49`.
