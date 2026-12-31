# The Midnight Painters renderer checks, 20 December 2026

## Android baseline before live relief

Cast1 presented **38.7, 38.3 and 37.5 FPS** in successive ten-second windows after a 20-second warm-up. The coordinator measured 38.2 FPS overall. The clock followed the Journey camera at local time, with the panel hidden, 16 houses, 64 cypresses, full haystacks and night stars enabled. Android uses the prelit panorama. The 95/100 setting controls desktop GL.

| Cast1 profile | First 10 s | Next 10 s | Final 10 s | PSS |
|---|---:|---:|---:|---:|
| Eight cottages and four farms, J‑ed3c1fb3b940 | 38.1 FPS | 37.8 FPS | 38.3 FPS | 149.5 MiB |
| Twelve cottages and four farms, J‑be8548328d06 | 38.7 FPS | 38.3 FPS | 37.5 FPS | 163.7 MiB |

These are playback samples. The camera followed the clock, so the views differed between runs. Neither sample had gaps in the presentation timestamps.

## Release

The 21-clock bundle uses index 20 for `midnight_painters`. The other 20 standalones came from `27a4f148c`. The APK contains both Android ARM libraries and weighs 280,516,084 bytes. Its SHA-256 is `433afcf90218ec925201b4f671059950a69228c01fb3a29c662ddfc1e2096cbc`. The bundle, roster, rotation, settings and loading art passed verification. All 119 targeted tests passed.

- Cast1 verified the release hash and presented level 20 in 1.743 s from the engine loading marker. An in-place update had failed for lack of storage during the first deployment. Installing a smaller signed build of the same app before the full release kept the app data intact.
- Cast1 reused the release on the second launch, J‑f2cc412844de. The recording shows the daylight sky, café and church as the camera leaves the square. The coordinator verified application logs and cleanup.
- Cast2 verified the same hash during a background install, J‑b5d62816fca8. The personal reservation deferred launcher verification.
- The Pixel and Lenovo did not reconnect on J‑243b6c1bb065 and J‑5a78dd917517. Neither received this APK.

## Live impasto release

Cast1 measured **30.0, 30.5 and 30.6 FPS** over successive ten-second windows after a 20-second warm-up. The coordinator reported 30.4 FPS overall with no gaps, and 158.4 MiB PSS. Journey followed local time. Sky relief was 95%, Surface relief 100%, Night stars on, Houses 16, Cypresses 64 and Haystacks full. The different camera positions prevent attributing the change from the prelit run to one effect.

The 280,520,431-byte APK has SHA-256 `2487b6bc6db2ce6072e68a4acd7ca3aafda9666ce98874d1fc01d46f7bc7a9f8`. The original comparison textures replace the extra baked lighting. Both Android ARM libraries ship the same built-in GLSL ES programs as WebGL 2.

| Job | Evidence |
|---|---|
| Cast1 J‑0897e6e3701e | Verified the installed hash. Level 20 started loading at 12:15:48.713. The renderer logged IMPA at 12:15:50.384 and SKYI at 12:15:50.567. The engine presented at 12:15:50.579. |
| Cast1 J‑28663b5f8828 | The second launch was a one-time screensaver preview of The Midnight Painters. The [screenshot](cast1-first-preview.png) shows the church, café and sky. |
| Cast2 J‑052a9b392ba1 | Verified the same hash in a background install. Personal use deferred playback checks. |

On desktop GL, the same 1280 × 720 views at full and zero Surface relief differed at 238,020 pixels in Detail, 112,579 in Cafe and 71,588 in Cypresses. The zero-strength runs linked SKYI alone. Turning only Sky relief down to zero in the late view changed 576,672 pixels and kept both programs active. These checks used the frozen clock and fixed camera in [capture.py](../../../wflevels/midnight_painters/capture.py).

## WebGL 2

The local Emscripten build included `midnight_painters-standalone` through `WF_WEB_EXTRA_LEVELS`. Chrome 158.0.8127.88 on Linux used ANGLE with SwiftShader. The full village selected both programs before and after a forced loss through `WEBGL_lose_context`. The first run found a queued animation frame after loss. After guarding that frame and restoring GL state, the second run logged both program links twice with no GL errors or assertions. The isolated pixel test also reproduced its samples after restoring the context. No public web bundle was published.

## iOS Simulator

[Codemagic build 30](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2768c6ac0101bfdd179424) installed and launched The Midnight Painters. The app was still running after 20 seconds. The launch log recorded both `IMPA` and `SKYI` bound for Metal draws. The portrait screenshot shows the painted sky, church spire and part of the café behind the touch controls. Physical iPhone performance and landscape framing remain untested.

## macOS Metal

[Codemagic build 4](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6b2773b5c819d9d0b96b295d) rendered all four Midnight Painters views at 1280 × 720 on revision `69a783846`. The macOS window needed the QuartzCore declarations for its loading overlay. Standalone launches also needed the UI atlas in the app bundle.

The fixed camera at frame 20 showed a blue daytime sky and a darker night sky with gold stars. With Surface relief at 100 and Sky relief at 95, both materials logged draw bindings. Setting Surface relief to zero removed the IMPA binding. Setting Sky relief to zero kept SKYI active.

| Change from the painted daytime frame | Changed RGB pixels | Excluding the bottom-right 110 × 40 FPS area |
|---|---:|---:|
| Surface relief to 0 | 13,002 | 12,933 |
| Sky relief to 0 | 575,555 | 575,405 |
| Night | 905,900 | 901,538 |

Outside the counter area the two relief masks shared zero pixels. Four geometry and flat control captures repeated exactly. Both reef repeats differed only within the counter at x = 601–617 and y = 457–462. The full historical sweep was disabled.

## Mainline deployment at `417049bbd`

Cast1 and Pixel 8 Pro verified the same 21-clock APK with SHA-256 `af5e655b050c5a3aaec2f7d4f88de1bfae12dfdb30e8b3fc717a9af18fe4f404`. The standalone village in the bundle matched the committed level. Both previews reported 64 cypresses with a live range of 0–192. The new mesh removes overlapping paving and the duplicate top face below the spire. Still captures establish scene selection and framing. Flicker during camera movement needs a separate check.

| Device | Install or check | Midnight Painters preview |
|---|---|---|
| Cast1 | J‑1c673f784ff3 | J‑d528d49d20e3, [picture](cast1-mainline.png) |
| Pixel 8 Pro | J‑5b54c8c9d50f logged both IMPA and SKYI linked for draw | J‑6480f32c1cd9, [picture](pixel-mainline.png) |
