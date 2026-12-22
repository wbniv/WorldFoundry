# Under the Beech · Cast1 before mesh rejection · 22 December 2026

**Journey presented 11.2 → 11.4 → 10.8 → 10.8 → 10.6 → 9.8 FPS** in successive five-second windows. Mean **10.80 FPS**, minimum window **9.8 FPS**. This is a 30-second sample of the regular release after a 15-second warmup. It uses the normal settings path. The authored default is 96 houses. Use the fixed controls below for exact counts.

[Explore the frame breakdown and all 38 settings](frame.html) · [One-switch results](switches.json)

## Wide view

| Houses | Five-second FPS in each repeat | 11-second means | Combined FPS | Draws | Submitted faces | CPU scanlines |
|---:|---|---|---:|---:|---:|---:|
| 0 | 12.6 → 12.4 / 12.6 → 12.4 | 12.55 / 12.55 | 12.55 | 67 | 77,276 | 1,842 |
| 25 | 11.6 → 11.6 / 11.6 → 11.6 | 11.64 / 11.64 | 11.64 | 183 | 97,048 | 2,416 |
| 50 | 11.4 → 11.6 / 11.6 → 11.4 | 11.45 / 11.55 | 11.50 | 283 | 107,548 | 2,874 |
| 100 | 11.6 → 11.4 / 11.6 → 11.6 | 11.45 / 11.55 | 11.50 | 483 | 128,548 | 3,716 |

The 135-second session cycled the same running level every 15 seconds. We dropped two seconds at either edge and used two complete 11-second intervals per count. The arrows cover the first ten seconds of each interval. The mean includes the eleventh. Both controlled runs used winter at noon with light snowfall, moderate accumulation, icicles and a 15-second warmup.

Removing 416 draws and 51,272 submitted faces recovered 1.05 FPS. Even zero houses falls far short of 30 FPS. The count also changes the cutaway and leaves site updates running. This cannot isolate draw overhead, GPU time or the gain from culling.

## Second district · 100 houses

**11.40 FPS mean, 11.2 FPS slowest window.** Five-second windows over one minute were 11.4 → 11.4 → 11.4 → 11.4 → 11.4 → 11.4 → 11.2 → 11.4 → 11.4 → 11.4 → 11.4 → 11.4.

At route second 128 the camera looks from (263, 161, 16) toward (235, 132, 2). The [offline test](../frustum.py) rejects zero combined house bounds against the four side planes, compared with 51 at the wide pose. Distant and obscured houses can still fall inside those planes. The test omits near and far clipping and says nothing about other meshes. Use this pose to check the overhead of future rejection when few houses can be skipped.

We measured 482 draws, 128,548 submitted faces and 3,676 CPU scanlines per frame. All CPU figures are normalized equivalents at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. The 30 FPS budget is 2,250 scanlines. CPU sections can include waits. We have no separate GPU timer here.

## Verification

The scene, viewport and surface were all 1920 × 1080 with three bloom levels. All runs had continuous presentation samples and a thermal status snapshot of 0. The scratch APK used byte-identical Android bytecode and both native libraries from the corrected release. Only the diagnostic runs enable frame profiling. Repeat each comparison with the same instrumentation and view. These are individual sessions, so small differences between builds need repeated measurements.

| Cast1 session | Data | Capture |
|---|---|---|
| J‑dfd36bb34cf9 | [Release Journey](release.json) | [Journey](release.png) |
| J‑82fa0d6a031c | [Wide sweep](full.json) | [One point in the sweep](full.png) |
| J‑e552b460fb2c | [100 houses](stress.json) | [Second district](stress.png) |

[Reproduction steps](../method.md#native-pre-culling-repeat) · [Performance plan](../../../plans/2026-12-22-under-the-beech-performance.md)
