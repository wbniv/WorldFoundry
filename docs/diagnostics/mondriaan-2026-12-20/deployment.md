# Pier Boogie in 3D Clocks

20 December 2026 · [Implementation](../../plans/2026-12-19-mondriaan-cuckoo-village.md) · [Desktop gallery](index.html)

## Current release · 21 clocks

Pier Boogie is entry 20 (index 19). The 5,726,208-byte standalone uses zero scene textures and defaults to 50% hemisphere fill. [Compare the lighting](fill/index.html) · [Performance windows](fill/README.md#cast1--live-comparison) · [Release hashes and captures](fill/README.md#release-verification)

| Device | Coordinator job | Release result |
|---|---|---|
| Cast1 | J‑b3148e6dac12 | Installed and launched. The Journey camera advanced and the [settings capture](fill/release/input-frame-004.png) confirmed 50% fill and no numerals. |
| Pixel 8 Pro | J‑5ede48ef557e | Installation and launcher verification passed. |
| Cast2 | J‑ca70b4365ae7 | Background installation verified. Launcher verification queued behind personal use at the last check. |

All three installation receipts matched the same release APK. The following sections preserve the original 20-clock evidence.

## Original deployment

The Android package `org.worldfoundry.game.clocks` listed Pier Boogie last, at index 19. Its saved level ID is `mondriaan_cuckoo_village`. The first 19 standalones came from revision `6129513fd` to isolate concurrent Lantern Bridge edits. The original standalone with rotation enabled was 19,390,464 bytes.

## Review outcome

Will confirmed that he tested the corrected village and closed the moving-camera flicker review, device verification and final visual review. The device results below describe the earlier coordinator runs. The [solid-material release](../../plans/2026-12-20-pier-boogie-zero-textures.md) followed this review.

## Geometry correction

The corrected standalone contains 154 actors and 19,702 model triangles before the shared sky. The 43 tests in the following container run passed for [the implementation](https://github.com/wbniv/WorldFoundry/commit/5c733a456).

```sh
scripts/in-linux-container.sh python3 -m pytest -q \
    docs/howto/cuckoo-clock-village/smoke-and-translucency/test_translucency.py \
    tests/test_mondriaan_cuckoo_village.py tests/test_clock_dependencies.py
```

[Front, overhead, west and rear views](geometry-review.jpg) were captured from the corrected bundle. The lintel now stops at the tower uprights, and the gold panel ends at the lintel. The rear crossbar is cut at both vertical rails. The lantern, stage panels and hatch shelf fit their neighbours. All 20 pier crossbars are recessed on both sides, and 50 doors now start above their sills. The plaza paving passed without edits.

The shared export check compares convex faces in world space across the tower, dial, hatches, coast, pier lights, glints and all workshop models. Restoring the flush pier joints in the regression test causes the build to fail. Rebuilding the corrected standalone with the check enabled produced identical bytes. It rejects overlapping faces that point in the same direction. It allows opposite faces at internal joints. The animated figures, bird, hands and alternate numeral rings are outside this static pose check.

- Corrected APK size 252,714,734 bytes
- SHA-256 `edd959fa4c6e836108db88e60f6872ae8d814289a881461821f01a269406bce6`
- Coordinator batch `B-44c08eb55b15`

Cast1 again refused the in-place update for insufficient storage (J‑6e45247d2f31). J‑c69fb3025bdd replaced only 3D Clocks, resetting local app data, and verified the corrected hash. J‑8c3a767b08f9 launched index 19 of 20 and logged its first presentation. J‑44449003bd76 showed the village in the screensaver preview with ClocksDreamService still selected. The [launcher and preview frames](cast1-corrected.jpg) confirm both paths.

J‑f6c2b506b283 verified the corrected APK on the Pixel. J‑f34646fa7e1e installed it on cast2 in the background with launcher verification held by the reservation.

## Initial deployment

The release used the Gradle clocks asset override with a frozen copy of the standard assets and the 20-entry bundle. The APK verifier checked the stored and aligned bundle, all 20 level payloads, rotation, roster and loading art against those inputs. Both Android libraries and all 20 settings files were checked in the archive.

- APK size 252,714,725 bytes
- SHA-256 `6479b437e8766fc0d2c6063da75ce7e0a98bb2ba8fa33e390a951d2dc6432c1f`
- Coordinator install batch `B-c773354631b0`

### Initial verification

A desktop launch of the frozen bundle at index 19 passed the daytime camera check. The dial showed marks with no numerals. The registry and village test run passed 112 tests, and the dependency and rotation run passed 28 tests with some overlap.

| Device | Result |
|---|---|
| Pixel 8 Pro | J‑1a5a4096af0a restored connectivity. J‑e7d61b6c6be7 verified the installed APK hash. |
| Cast2 | J‑1a8a0aacd438 installed the release in the background. The personal reservation held launcher verification. |
| Lenovo Tab P11 Pro | Reconnection J‑0c078be5e990 found no wireless debugging advertisement or reachable enrolled address. No install. |
| Cast1 | J‑739406449623 reported insufficient storage. With approval to reset local app data, J‑7fc645af2141 replaced 3D Clocks and verified the installed hash. J‑c875fb03476a and J‑8ef98c2d4e3d showed the same selected ClocksDreamService before and after replacement. |

J‑79baad51e69a confirmed that Android started the selected Clocks Dream after idle. J‑731008508a6a opened the Pier Boogie screensaver preview. J‑4debd4917c22 displayed the clock chooser with 20 entries. Both direct launches, J‑63ae3709e3d4 and J‑01ccbc90a5a8, logged presentation of index 19 with 11 permanent assets.

### Cast1 baseline before the geometry correction

**48.33 FPS** across 1,470 presented frame intervals after 20 seconds of warm-up. Job J‑63ae3709e3d4 launched the new level by ID with default settings, 30 houses, no numerals, moving camera and local morning time. The log reports index 19 of 20. The [captured frame](cast1.png) confirms the village.

| Seconds after warm-up | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 |
|---|---:|---:|---:|---:|---:|---:|
| Presented FPS | 49.2 | 49.4 | 48.8 | 44.8 | 49.4 | 48.0 |

Count each presentation in (start, end] relative to the first [presentation timestamp](cast1-presents-ns.json). The full run includes the final partial second. Memory was 131.8 MiB PSS, including 59.5 MiB GL mtrack. This is a single baseline run. The camera moves, so use a fixed view for a material comparison.

## Material experiment

This build retains the paint atlas and day, dusk and night sky textures. The dial marks and both numeral systems already use geometry. For a zero-texture scene, map paint regions to material colours, preserve lit and unlit surfaces, and replace the sky textures with colour bands or vertex colours. Compare against this baseline with matching camera and time. Keep the loading and About images outside the scene texture count.
