# Pier Boogie · Hemisphere fill

**Desktop GL · PASS · 20 December 2026**
[Interactive comparison](index.html) · [Experiment plan](../../../plans/2026-12-20-pier-boogie-zero-textures.md) · [Before integration](../solid/summary.json) · [0%](off/summary.json) · [50%](half/summary.json) · [100%](on/summary.json)

The strongest change is under the piers. Ground-facing surfaces receive less blue ambient light, while the upward faces of the roofs and water pick up a cooler tint. The sky itself stays a single colour at each time of day. The dial, numerals and other prelit surfaces bypass lighting. Use **Pier Boogie → Hemisphere fill** to try it live. The default is **50%**. [Cast1 results](#cast1--live-comparison) · [Moving camera](#visual-decision)

| Standard (0%) | Half (50%) | Full (100%) |
|---|---|---|
| ![Day at 0%](off/day.png) | ![Day at 50%](half/day.png) | ![Day at 100%](on/day.png) |
| ![Dusk at 0%](off/dusk.png) | ![Dusk at 50%](half/dusk.png) | ![Dusk at 100%](on/dusk.png) |
| ![Night with Arabic numerals at 0%](off/NightArabic.png) | ![Night with Arabic numerals at 50%](half/NightArabic.png) | ![Night with Arabic numerals at 100%](on/NightArabic.png) |
| ![50 workshops at 0%](off/FullFront.png) | ![50 workshops at 50%](half/FullFront.png) | ![50 workshops at 100%](on/FullFront.png) |
| ![Journey at 0%](off/journey.png) | ![Journey at 50%](half/journey.png) | ![Journey at 100%](on/journey.png) |

## What changed

- The desktop release at `44e64469f` reproduced the previous five solid reference views. Re-exporting before adding the control reproduced the standalone byte for byte.
- The new slider writes its percentage divided by 100 to mailbox 579. The renderer resets the strength to zero for other levels. The standard material uses the camera view’s world-up direction and the eye-space normal. Their dot product ranges from −1 underneath to +1 on top. It interpolates between ground RGB multipliers (0.82, 0.74, 0.66) and sky multipliers (1.00, 1.06, 1.14). The slider blends that result with the original ambient light. Direct light, fog, opacity and material slots stay unchanged.
- The packed test matches all 423 ordered material records against 144 meshes, including the 11-slot tower and three sky layers. No scene texture or mip is registered. GL skips texture sampling for these draws. Metal still binds its existing shared white placeholder to the unused texture slot. Engine UI and empty packing records are separate from the scene.
- All 15 captures reached their requested camera positions with 0 mm error. Outside the FPS rectangle (1280 × 720, x in [1170,1260), y in [680,700)), 0% matches the integrated reference pixel for pixel. At 50% each RGB channel is within half a byte value of the midpoint between 0% and 100%. The largest full-strength change was 21 of 255. The Journey view is a single pose.
- The initial 0% Android build contained the new 5,726,208-byte standalone at offset 186,361,856 in `assets/cd.iff`. The bundle, roster and loading art check passed. Release SHA-256 `c3dfd906bdd538ffca2dc7c66248813a55c9fc5f37a6901128fbfac607651b16`. Standalone SHA-256 `c819e2a757a48eec064962da5aad703e5d39c5ae04c4276a463411ee4c108e26`.
- 86 Linux tests passed for the director, material records, GL pixels, GLES compilation, Metal source, clock dependencies, sky layers, time of day and Midnight Painters. The native Metal test requires Apple tools. The earlier Apple Impasto verification predates this change.

## Reproduce the desktop views

Run from the repository root after building the desktop engine and level.

```sh
for fill in 0 50 100; do
  scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" \
    python3 wflevels/mondriaan_cuckoo_village/capture.py "/build/mondriaan/fill-$fill" \
    day dusk NightArabic FullFront journey --fill "$fill"
done
```

## Cast1 · Live comparison

**59.33 → 59.24 → 59.62 FPS** were the median engine rates over three consecutive settings in the full 21-clock bundle. The full-strength median was 0.09 FPS below the initial baseline. The two baselines differed by 0.29 FPS. This run shows no clear slowdown at full strength near the 59.94 Hz display limit. It does not measure presentation or GPU headroom.

| Fill | Seconds from input anchor | FPS in successive complete windows | Frames |
|---|---|---|---:|
| 0% | 52.934–82.965 | 59.31, 59.71, 59.55, 59.15, 59.15, 59.35 | 1,783 |
| 100% | 128.028–158.055 | 59.15, 59.98, 59.92, 59.33, 58.96, 58.94 | 1,783 |
| 0% restored | 213.163–243.208 | 59.56, 59.92, 59.96, 59.68, 59.55, 59.38 | 1,793 |

Coordinator job J‑673645d14d2a used one launch on chromecast-test-01 with [Still and 30 houses](day/input-frame-001.png), [Day](day/input-frame-002.png), no numerals and FPS visible. BACK releases occurred at 28.179, 107.158 and 189.158 seconds. Each sample starts at least 20 seconds later and covers six complete windows. Mean draws stayed at 72 and triangles rounded to 8,896 per frame throughout. Total PSS was 93,174 KiB, GL mtrack 28,784 KiB and thermal status 0.

[Input script](day/input.json) · [Window data](day/windows.csv) · [Initial](day/input-frame-003.png) · [100% control](day/input-frame-004.png) · [Full](day/input-frame-005.png) · [0% control](day/input-frame-006.png) · [Restored](day/input-frame-007.png) · [After sampling](day/input-frame-008.png) · [Day confirmed](day/input-frame-009.png)

The profiling APK enabled frame logging and started at 0% before the default was changed. Its SHA-256 was `7ef6cac4525242c8c8581aa8c3f4241dfea69d1c5b4ac9942ce293b3ca4c281e`. The release uses the same lighting calculation with a 50% starting value. This comparison measures the endpoints.

## Visual decision

**50%** keeps the ivory walls warm while giving the roof planes a cooler edge and darkening the underside of each pier. At dusk and night the blue buildings remain distinct from black trim. The clock marks and lit windows stay legible. At full strength the horizontal surfaces looked too cool beside the warm walls on the overhead pass.

I sampled 17 frames during each continuous desktop Journey run at 0%, 50% and 100%, starting at 10:00:20 with the clock at five times normal speed. Each run covered both quays, the back of the tower and the return to the dial. The roof colours stayed consistent as the camera turned. These samples check appearance during motion and cannot rule out single-frame defects.

![Journey at 50% through both quays](lap.jpg)

## Earlier Dawn pilot


**36.18 FPS at zero and 36.12 FPS at full strength** were the median engine rates. The return to zero was visible but the log ended during warm-up. The missing third sample prevents a conclusion about the cost of fill.

| Strength | Six consecutive engine FPS windows | Median | Draws | Triangles |
|---|---|---:|---:|---:|
| 0% | 36.17, 36.21, 36.17, 36.02, 36.86, 36.18 | 36.18 | 78 | 14,858 |
| 100% | 35.95, 35.78, 36.33, 36.19, 36.04, 37.15 | 36.12 | 78 | 14,858 |
| Restored 0% | Only two warm-up windows, 35.86 and 36.73 | — | 78 | 14,858 |

[Camera and houses](cast1/input-frame-001.png) · [Time](cast1/input-frame-002.png) · [Initial](cast1/input-frame-003.png) · [100% setting](cast1/input-frame-004.png) · [100% scene](cast1/input-frame-005.png) · [Restored setting](cast1/input-frame-006.png) · [Restored scene](cast1/input-frame-007.png)

Job J‑14ccf3894a3c on chromecast-test-01 used Still, 30 workshops, no numerals, FPS visible and a 1920 × 1080 surface. The settings capture shows Dawn, one step short of the planned Day. All phases used that same lighting. The device reported total PSS of 102,297 KiB, GL mtrack of 35,780 KiB and thermal status 0. The measurements count frames completed by the engine. Display presentation was not sampled.

The [input script](cast1/input.json) closed the form at 28, 107 and 189 seconds. [Frame windows](cast1/windows.csv) use the device input anchor. After at least 20 seconds to settle, windows 12–17 and 28–33 each span about 30 seconds. The log stops at 204.2 seconds. Exclude the settings form and transition windows. On a repeat, select Day explicitly, verify it on screen and schedule a final capture after the restored sample.

The full profiling APK failed installation for insufficient space in J‑ffe5372fca7c. The test used a one-clock package with the same standalone and native libraries, a single-entry roster and `--frame-profile` enabled. Probe SHA-256 `298ca6e412eb06277782b9d3e22935fd453e4f56750cda22219cc919696f71a6`.

After the test, J‑168cab6b86d8 restored and verified the exact pre-test 21-clock APK, SHA-256 `af5e655b050c5a3aaec2f7d4f88de1bfae12dfdb30e8b3fc717a9af18fe4f404`.

## Desktop controls

The rebuilt engine linked IMPA and SKYI for Midnight Painters. Turning surface relief off changed 237,614 pixels outside the counter at its Detail camera. Yule Lads’ Cove matched the reference camera, performers and dial at 10:08. Three separate Pier Boogie desktop launches at Still, 10:08, 30 houses and 0%, 100%, 0% each settled at 72 draws and 8,896 triangles. These separate launches check geometry counts only.

## Release verification

The [implementation](https://github.com/wbniv/WorldFoundry/commit/5e363709e) ships 50% fill. With no override, all five desktop captures matched the explicit 50% references outside the FPS counter. The gallery passed all 15 selections and press-and-release comparisons in Chrome.

### Metal

[Codemagic macOS run](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b27a644db7b7560fc28aac8) ran `macos-style-metal-scenes` with `WF_METAL_PIER=1` on the Apple Paravirtual device. At 10:08, Still, Day, 30 houses, the offscreen render was 1280 × 720. In the first 670 rows, full strength changed **442,119 pixels**. The half-strength image stayed within one channel value of the midpoint and the default matched it exactly. The bottom rows were excluded to avoid FPS digits.

[Off](metal/pier-0.png) · [Half](metal/pier-50.png) · [Full](metal/pier-100.png) · [Default](metal/pier-default.png)

### Android release

The 267,224,525-byte APK contains both ARM ABIs. Bundle, roster and loading art checks passed. The settings asset has a default of 50. The 5,726,208-byte Pier Boogie standalone matches the bytes at offset 186,361,856 in `assets/cd.iff`.

| Artifact | SHA-256 |
|---|---|
| 21-clock APK | `0e699a3979f8fb45a008637fd30a5a375fa2a5fd2ee520c7758bca5529b3d1d4` |
| Pier Boogie | `acbecf416391d0060d998eb23bc520fd7cf29b71e1e4f44be7b8c4b6762f12a5` |

### Hardware WebGL 2

Chrome 158.0.8127.88 used ANGLE on Mesa Intel Iris Xe (TGL GT2, OpenGL ES 3.2). The Emscripten Release build used `-DWF_WEB_EXTRA_LEVELS=mondriaan_cuckoo_village-standalone`. The preload contained the exact release standalone at byte 47,104. A local Playwright harness fixed browser time at 10:08 UTC, prepended the desktop VRAM, Still, Day and fill arguments to `Module.callMain`, and used the same WebAssembly and data files throughout.

Across the 1280 × 800 screenshots, the comparison region x in [27,1253), y in [55,694) excludes the page frame and FPS. Full strength changed 405,732 pixels from zero. The default matched explicit 50% exactly. After forced loss and restoration through `WEBGL_lose_context`, the same region again matched the default exactly. All five queries returned GL error 0 with an active context.

[Off](webgl/web-0.png) · [Half](webgl/web-50.png) · [Full](webgl/web-100.png) · [Default](webgl/web-default.png) · [Restored](webgl/web-restored.png)

### Coordinator deployment

All three installation receipts verified the APK SHA-256 above for `org.worldfoundry.game.clocks`.

| Device | Job | Result |
|---|---|---|
| Cast1 | J‑b3148e6dac12 | Completed the release check. Journey advanced across [9 s](release/input-frame-001.png), [21 s](release/input-frame-002.png) and [33 s](release/input-frame-003.png). The [settings screen](release/input-frame-004.png) showed 50% and no numerals without editing either value. |
| Pixel 8 Pro | J‑5ede48ef557e | Install and launcher verification completed. |
| Cast2 | J‑ca70b4365ae7 | Background installation verified. Launcher verification was queued behind personal use at report time. |
