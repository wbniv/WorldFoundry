# Chromecast scene resolution · 800 × 450 on Auto

**Every level using Auto in the modern GL scene lighting pass now renders at 800 × 450 on Chromecast HD and Chromecast 4K.** A level inherits Auto unless its author selects another mode. The screen, menus and FPS counter retain their output resolution. Players can still choose Full, Half or Third.

## Why 800 × 450?

In Færy Garden’s fixed view, 800 × 450 delivered **22.05 FPS on cast1** and **23.18 FPS on cast2**. The previous Auto rule divided the viewport by an integer. On cast1 that left room for a sharper picture. On cast2 it asked the GPU to render over twice as many scene pixels as the new default.

![Mean FPS at six scene sizes for both Chromecasts. The highlighted 800 × 450 row delivers 22.05 and 23.18 FPS.](../diagnostics/faery-garden-gpu-2026-12-22/auto-resolution.svg)

| Device and output | Previous Auto | Previous FPS | New FPS | Change |
| --- | --- | ---: | ---: | ---: |
| cast1 · 1920 × 1080 | 640 × 360 | 22.86 | 22.05 | 56% more scene pixels for 0.82 FPS less |
| cast2 · 3840 × 2160 | 1280 × 720 | 15.18 | 23.18 | 8.00 FPS more with 61% fewer scene pixels |

Changes use the unrounded means. Both devices used the same fixed scene and image settings. The figures compare the previous and new sample sizes within the same sweep.

- **640 × 540** ran within 0.14 FPS of 800 × 450 on both devices. It samples the vertical direction more densely. At 800 × 450, a 16:9 scene uses square samples and has 25% more horizontal samples.
- **960 × 540** cost about 2 FPS on cast1 and 3 FPS on cast2 compared with 800 × 450.
- **320 × 240** still fell short of 30 FPS, averaging 23.27 and 25.86 FPS. Reducing resolution alone cannot meet that goal in this view.

[Drag the divider to compare all six sizes](../diagnostics/faery-garden-gpu-2026-12-22/index.html) · [Read the investigation](../investigations/2026-12-22-faery-garden-performance.html) · [cast1 data](../diagnostics/faery-garden-gpu-2026-12-22/cast1-cycle.json) · [cast2 data](../diagnostics/faery-garden-gpu-2026-12-22/cast2-cycle.json)

The sweep used Still at 10:08:33, seed 121, mipmapping, three bloom levels, culling and batching. Both devices displayed FPS with the settings panel hidden. After a 15-second warm-up the coordinator recorded 206 seconds. Each size received two scored 11-second windows, starting two seconds after a switch. The chart shows fixed-view measurements from Færy Garden. Other levels can have different bottlenecks.

## Implementation and precedence

1. Resolve the level’s live **Scene resolution** value each frame. The [shared lighting sheet](../../wfsource/source/oas/scenelighting.inc) defaults to Auto. Færy Garden inherits it. Under the Beech explicitly requests Full and keeps it unless switched to Auto.
2. For Auto, the [shared GL policy](../../wfsource/source/gfx/glpipeline/scene_resolution.hp) identifies the Android product device once. Both `boreal` and `sabrina` select 800 × 450, capped to the viewport on each axis. The same rule works when the 4K model drives a 1080p TV. Other Android products retain the previous width-based divisor. Desktop GL and WebGL retain full resolution on Auto. Metal is unchanged.
3. Full, Half and Third divide each viewport dimension by 1, 2 and 3 respectively. The diagnostic flag `--scene-size=WIDTHxHEIGHT` takes precedence over all four modes for that launch. It can also cycle comma-separated sizes every 15 seconds.
4. Allocate the scene targets before bloom and scale the result into the existing viewport. Keep camera framing, UI and display mode unchanged. Levels that draw directly to the surface bypass this pass. No level name, device serial or coordinator alias controls the choice.

## Verification on both TVs

The [tests](../../tests/test_scene_lighting.py) cover Auto on both device identifiers, explicit selections, small viewports and unchanged fallback behavior. Both TVs then ran the same diagnostic APK with the normal Færy Garden level and no scene-size override. The runtime logs confirmed three bloom levels and the requested scene allocation.

| Coordinator run | App surface | Scene | Complete five-second windows in FPS | 35 s mean FPS |
| --- | --- | --- | --- | ---: |
| cast1 · J‑94fbf6b0f87c | 1920 × 1080 | 800 × 450 | 18.6 · 19.6 · 19.6 · 17.8 · 18.0 · 17.6 · 17.6 | 18.40 |
| cast2 · J‑ddf6648bfb39 | 3840 × 2160 | 800 × 450 | 19.8 · 19.8 · 19.0 · 19.4 · 19.4 · 19.0 · 19.2 | 19.40 |

The moving camera used Cottage Walk and the live clock. The 35-second measurement followed a 15-second warm-up, with FPS visible and the settings panel hidden. These short runs verify the default on real devices. Use the fixed-view sweep for resolution comparisons.

**The performance target is 30 FPS during Cottage Walk.** The [cast1 CPU investigation](../investigations/2026-12-22-faery-garden-cpu.html) shows where the earlier 640 × 360 walk slowed down. The [complete 800 × 450 lap](../investigations/2026-12-22-faery-garden-lap.html) covered the same 292 seconds for each test. The original garden averaged 25.63 FPS with five-second averages of 20.0 to 30.0 FPS. The 35-second check above supplies presentation data only. A faster Still view cannot establish a gain on the walk.

[Runtime log excerpts, APK identity and presentation timestamps](../diagnostics/faery-garden-gpu-2026-12-22/auto-verification.json)
