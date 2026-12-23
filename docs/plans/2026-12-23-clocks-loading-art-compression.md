# Clocks • How quickly does the loading artwork appear?

23 December 2026 · Android Clocks · Walden Pond release

**Ship full-resolution JPEG 90 with 4:4:4 sampling.** The Cast1 probe took a median 77.2 ms to prepare a JPEG bitmap. Plain LZSS was faster at 37.1 ms, but JPEG saves another 25 MB across the roster and uses the existing Android decoder. The painting is compressed once from the original PNG. Titles, lettering and progress graphics remain separate.

| Signed release | Previous PNG | JPEG 90 | Saved |
|---|---:|---:|---:|
| 26 paintings | 57.24 MB | 12.56 MB | 44.68 MB |
| Whole APK | 370.97 MB | 326.29 MB | 44.68 MB |

The released APK contains 326,287,145 bytes. The original comparison below used ImageMagick. Production uses Pillow with optimized Huffman tables, giving slightly different sizes. The Walden Pond build preserves the deployed roster. Mainline generates the same format for its own roster including Walden Ducks.

## Implementation and dependencies

1. **Build tools.** Add `python3-pil` to `task dev-setup`. The [Android setup guide](../../android/README.md#screensaver-loading-artwork) covers existing machines. Python 3.10+ with JPEG-enabled Pillow is required on build and verification hosts. This release used Pillow 12.1.1 and libjpeg-turbo 2.1.5. No additional Android runtime library is needed.
2. **Build inputs.** The [Gradle task](../../android/screensaver/build.gradle.kts) tracks the PNGs, mapping, [encoder](../../scripts/screensaver_loading_art.py), Pillow and JPEG library versions. Clocks asset merging and release lint depend on the generated directory. Remove retired derivatives and previous PNG outputs when regenerating. Keep PNG masters in source control.
3. **Runtime.** Select the file extension through the Clocks resource override. Preserve the dedicated monastery name, shared neutral fallback, display time, animation, custom indicators and screensaver suppression. Aquarium and standalone Crabs subsequently adopted the same JPEG settings. No engine changes.
4. **Gates.** Verify dimensions, JPEG quality and chroma sampling. Regenerate expected bytes in the [APK checker](../../scripts/check-screensaver-apk-assets.py). Reject missing, swapped, duplicate or stale paintings. Check stored level archives, roster, rotation and launcher branding. Compare level data and native libraries with the prior release.
5. **Rollout.** Freeze the signed APK, try in-place updates through the coordinator, verify launch and inspect a real Cast1 title screen. Record unavailable devices. Keep the previous APK available for rollback.

Keep art for every clock. A quick load today may get longer as a scene gains textures. Keep the current display timing, progress indicators, title layout and screensaver behaviour. Leave the original PNGs in the repository.

## Deployment evidence

The Walden release branch at `b94cfc369` produced the tested roster. The frozen APK SHA-256 is `7c992d87d35d764562658292e28449e43aaafba1bb8fac573ab858efe19d0c36`. All 26 JPEGs decoded at the original dimensions with 4:4:4 sampling. The level archive, other assets and native libraries matched the preceding release. The loading, packaging and authoring guide suites passed 100 tests on each branch.

Both TVs accepted an in-place update. Cast1 installed in J‑d76bd0813f8f and ran Walden Pond in J‑4f4d2bd6a79c. Cast2 installed in J‑a13a9a55bb2d and ran Cloudgate Gompa in J‑2167e8e443c6. Both runs logged a loading draw and a presented scene. The recordings began after the overlays cleared.
A separate Cast1 recording from the chooser (J‑c0bf47803645) showed the Minute Machine painting, legible Android title and glowing progress indicator, followed by the live clock.

## Cast1 results • from packaged asset to ready bitmap

Times are **milliseconds** to prepare a bitmap. The raw sample file uses normalized scanlines at 60 Hz and 1,125 scanlines per frame. Divide by 67.5 to recover milliseconds. This measures image preparation only. It excludes scene loading, screen presentation and the two-second title hold.

| Format | Walden Pond | Tide Harbour | Midnight Painters | Overall median | Worst | Median UI CPU |
|---|---:|---:|---:|---:|---:|---:|
| PNG | 137.8 | 71.4 | 131.4 | 131.4 | 140.1 | 130.7 |
| JPEG 90 | 77.2 | 49.5 | 113.7 | 77.2 | 116.7 | 76.7 |
| WebP 92 | 112.9 | 75.2 | 227.1 | 112.9 | 233.3 | 112.3 |
| Raw RGB565 | 6.6 | 4.5 | 7.1 | 6.6 | 9.2 | 6.5 |
| LZSS RGB565 | 37.1 | 22.6 | 41.2 | 37.1 | 47.4 | 36.8 |
| LZSS + Up | 55.5 | 33.5 | 60.4 | 55.5 | 65.3 | 55.2 |

Each painting column gives the median elapsed time. Overall statistics pool 36 timed samples per format. The trend repeated in both Cast1 sessions. The vertical predictor slowed all three LZSS cases.

**Scope.** Coordinator jobs J‑02951b94ab23 and J‑e1883d3c2d8e ran the same standalone 32-bit ARM Android probe on Cast1. The [sample file](2026-12-23-clocks-loading-art-compression/cast1.csv) labels these sessions `cast1` and `cast1b`. Each ran one excluded warm-up per image and format, then six rounds rotating the first format. The 252 records include 216 timed observations. The repeat reused the installed probe. These are warm reads, with no forced cache flush.

**What was timed.** All assets were stored directly in the probe APK. On the UI thread, the timer covers opening the asset, allocation, decoding or copying and closing the asset. PNG, JPEG and WebP use Android stream decoding. Raw and LZSS use native asset buffers and locked bitmap pixels. Timings compare those complete paths, including different access methods. The app verified both LZSS variants against raw RGB565 during warm-up. Every format returned RGB565 and used 3,146,704 bitmap bytes for Walden and Midnight Painters or 1,843,200 for Tide Harbour. These figures exclude temporary memory.

**Follow-up measurements.** A full launch trace would distinguish first visible artwork, peak memory, engine contention and first unobscured clock. The measurements below are a protocol for future regressions.

[Build the probe](2026-12-23-clocks-loading-art-compression/build-probe.sh) · [Android harness](2026-12-23-clocks-loading-art-compression/Probe.java) · [Native bitmap path](2026-12-23-clocks-loading-art-compression/probe.cpp) · [Shared decoder](2026-12-23-clocks-loading-art-compression/decode.h)

## What the viewer waits for

[TankPlayer](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/TankPlayer.java) posts the loading callback to the UI thread. [GompaLoadingView](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java) opens and decodes the image synchronously before the overlay is attached. The engine can load the scene in parallel. A slow decode can leave the viewer waiting for feedback even if the level itself loads just as quickly.

```text
Interactive selection
    ├─ UI       queue → open and decode → attach → draw → visible artwork ─┐
    └─ Engine   level data → assets → actors → first successful swap ──────┤
                                                                          ↓
                                      existing title hold → scene visible
```

The two paths can finish in either order. Do not add their durations. Clocks has a [two-second minimum](../../android/screensaver/src/clocks/res/values/loading.xml) from the first title draw unless dismissed. A late first draw can therefore delay the reveal even when the scene is ready. Keep that policy fixed throughout the trial.

## Device measurements

Use one monotonic timeline per load generation. Mark the selection, native load start and UI callback entry. Distinguish process startup from level selection. For cold launches use the launch request as the common start, and for warm changes use the selection event.

| Question | Measurement | How to interpret it |
|---|---|---|
| When does feedback appear? | Start to first frame visibly containing the painting and progress UI | Use a separate validation recording aligned with the trace. The first call to `onDraw` alone cannot confirm visibility. |
| Where does the UI thread wait? | Queue delay, asset open, streamed `decodeStream`, attach and first draw | Record elapsed and thread CPU time. Reads during streaming are included in decode elapsed time. |
| How expensive are reads and decoding separately? | In separate diagnostic runs, time opening and reading the packaged asset into memory, then decoding those bytes with the same options | Record APK storage method and byte count. Exclude this extra buffer from the production memory comparison. |
| Does artwork compete with level loading? | Native load start to first successful level swap, plus duration of each existing loading stage | Compare with the same level using the neutral progress overlay in a diagnostic build. This control skips only the image work. |
| When can the viewer see the clock? | Start to first unobscured scene frame, recording overlay removal and time spent waiting after the swap | Separate a delayed title from a slower engine. Report missed progress updates or blank intervals. |
| How much memory is live? | Baseline and peak process memory through reveal, decoded bitmap allocation, actual configuration and memory after removal | Record sampling interval, native and Java allocations, graphics memory where available and any GC pauses. Avoid double counting the bitmap in process totals. |

The view requests `RGB_565`. For a 1,672 × 941 image, tightly packed pixels alone would take 3.15 MB at two bytes per pixel or 6.29 MB at four. Check actual allocation, including row padding and temporary buffers. Test a second rotation to detect retained images.

## LZSS • decode directly into the image buffer

**Retain LZSS as an experiment.** The decoder needs only literal copies and backward matches. The row predictor saves a further 1.32 MB across the bundle but adds reconstruction work. The probe compared both variants with uncompressed RGB565 to isolate the cost of reading more bytes versus doing more work.

| Input to LZSS | Input MB | Encoded MB | Estimated APK MB |
|---|---:|---:|---:|
| Existing PNG files | 57.24 | 63.47 | 377.20 |
| RGB888 | 102.83 | 90.38 | 404.11 |
| RGB888 with vertical differences | 102.83 | 71.40 | 385.13 |
| RGB565 | 68.55 | 37.81 | 351.54 |
| RGB565 with vertical differences | 68.55 | 36.49 | 350.21 |

The [standalone C++ test](2026-12-23-clocks-loading-art-compression/lzss.cpp) verified **130 of 130** decoded buffers against their inputs. [Per-image byte counts](2026-12-23-clocks-loading-art-compression/lzss.csv) include the five variants for every painting. These are raw payloads without headers or APK padding. The PC supplied file sizes and correctness checks only. Only the Cast1 table above measures device speed.

LZSS preserves its input exactly. Converting RGB888 to little-endian RGB565 first discards precision. The test truncates channels without dithering. Check gradients and dark skies against Android's actual PNG output. Wrapping PNG increases the data to read and still requires PNG decoding. At Walden Pond plain RGB565 LZSS uses 1.59 MB versus 2.46 MB for PNG.

The encoder searches a 4,096-byte window for the longest match of 3–18 bytes. Each group has eight flag bits, with one byte per literal or two per match. For predicted data the first row is unchanged. Each later byte subtracts the byte above it modulo 256. Restore those differences after decoding. No encoder search tables are needed on device.

```bash
study=docs/plans/2026-12-23-clocks-loading-art-compression
work=$(mktemp -d)
g++ -O3 -std=c++17 "$study/lzss.cpp" -lpng -o "$work/lzss"
unzip -jq "$apk" 'assets/loading/*.png' assets/gompa-loading.png -d "$work"
(cd "$work" && ./lzss *.png) > "$work/results.csv"
```

## GPU-native artwork • conditional investigation

Only pursue this if image decode or upload remains a repeatable bottleneck. The current Canvas path consumes a bitmap. A compressed GPU texture would need a separate drawing path available while the engine is busy loading. Android documents [ETC2 support with OpenGL ES 3.0](https://developer.android.com/develop/ui/views/graphics/opengl/about-opengl). Verify the actual context on each target before choosing a format.

Compare a pre-encoded ETC2 RGB painting against the best bitmap result. Include surface and context startup, asset reads, compressed upload, first presentation, title and progress compositing, GPU memory, handoff to the level and teardown. Check that progress keeps moving throughout a long load. Reject the approach if it waits for the scene renderer, introduces a blank frame or loses the measured benefit to setup costs. Document the fallback and its package cost before proposing a rollout. Any engine prototype requires separate approval.

## Storage and fidelity evidence

WebP 92 saves 47.88 MB. JPEG 90 uses 3.23 MB more across the entire roster and scores higher on median RGB similarity. Neither result predicts startup speed.

The shipped APK weighs 370.97 MB. The 25 files under `assets/loading/` use 55.58 MB and the separate `assets/gompa-loading.png` adds 1.66 MB. Together they account for 15.43% of the APK. The level archive alone uses 307.98 MB.

| Encoding | Art MB | Saved MB | Estimated APK MB | Median RGB SSIM | Lowest |
|---|---:|---:|---:|---:|---:|
| Shipped PNG | 57.24 | — | 370.97 | 1.0000 | 1.0000 |
| Lossless WebP | 42.46 | 14.78 | 356.19 | 1.0000 | 1.0000 |
| JPEG 95 | 18.01 | 39.23 | 331.74 | 0.9847 | 0.9682 |
| JPEG 90 | 12.59 | 44.66 | 326.32 | 0.9728 | 0.9419 |
| WebP 92 | 9.36 | 47.88 | 323.09 | 0.9621 | 0.9148 |
| WebP 85 | 6.64 | 50.61 | 320.37 | 0.9509 | 0.8952 |

Art sizes are measured. APK estimates replace the original ZIP payload bytes with the encoded file sizes, holding everything else fixed. Actual alignment, compression and signing overhead require a release build. MB and kB are decimal. Neither the installer's free-space threshold nor the success of an in-place upgrade can be inferred from these savings.

## Visual review

Start with **Tide Harbour**. It had the lowest WebP 92 similarity at 0.9148. Check **Mirror Haze** for JPEG 90, where it scored 0.9419. Inspect the brushwork in Midnight Painters, light edges in Lantern Bridge, reflections at Walden Pond and the prayer flags overlay at Cloudgate Gompa. Review at normal TV distance as well as at native pixel size.

- Moving from WebP 92 to 85 saves only another 2.72 MB. Leave 85 out of the first device trial.
- JPEG 95 scored at least 0.9682 across all 26 scenes. Try it when a painting shows visible colour bleed, ringing or lost texture.
- Lossless WebP reproduced the RGB bytes of every painting exactly. Choose it if exact preservation is required. It saves 14.78 MB.
- At Walden Pond alone, the shipped image falls from 2,462 kB to 399 kB with WebP 92, or 556 kB with JPEG 90.

SSIM measures structural similarity, with 1 indicating a match. These scores compare decoded RGB images before Android display conversion. They help prioritize inspection. A higher score alone cannot establish that viewers prefer the result.

## Per-image measurements

The 26 Walden Pond release paintings are sorted by PNG size in decimal kB. Totals use exact bytes before rounding. **WebP 85 is the smallest total at 100%.** A value of 150% means the files take 1.5 times as much space. This comparison uses the original ImageMagick trial encodings.

| Image | PNG | Lossless WebP | JPEG 95 | JPEG 90 | WebP 92 | WebP 85 |
|---|---:|---:|---:|---:|---:|---:|
| `midnight_painters` | 4,349 | 3,210 | 1,657 | 1,196 | 937 | 751 |
| `gnome_cuckoo_village` | 3,431 | 2,361 | 1,061 | 756 | 627 | 438 |
| `cuckoo_village` | 3,283 | 2,398 | 1,104 | 787 | 612 | 445 |
| `bamboo_tipper_pond` | 3,185 | 2,352 | 1,043 | 740 | 601 | 422 |
| `dutch_cuckoo_village` | 3,175 | 2,237 | 1,090 | 780 | 620 | 468 |
| `shackleton_shift_cuckoo_village` | 2,958 | 1,988 | 814 | 572 | 480 | 336 |
| `train_loops` | 2,741 | 1,956 | 820 | 567 | 418 | 299 |
| `walden_pond` | 2,462 | 1,812 | 676 | 556 | 399 | 251 |
| `metronome_forest` | 2,451 | 1,976 | 884 | 628 | 413 | 301 |
| `lighthouse` | 2,360 | 1,676 | 621 | 414 | 315 | 198 |
| `triple_axis_tourbillon` | 2,200 | 1,563 | 614 | 426 | 290 | 189 |
| `faery_garden` | 2,189 | 1,902 | 982 | 710 | 534 | 420 |
| `mirror_haze` | 2,151 | 1,290 | 463 | 296 | 247 | 146 |
| `iceland_cuckoo_village` | 2,042 | 1,641 | 806 | 578 | 463 | 351 |
| `hour_tree` | 2,039 | 1,498 | 495 | 326 | 205 | 136 |
| `bruegel_winter` | 2,023 | 1,492 | 704 | 489 | 448 | 324 |
| `globe_sun_ring` | 1,862 | 1,335 | 450 | 291 | 173 | 110 |
| `moon_lantern` | 1,753 | 1,137 | 313 | 191 | 112 | 68 |
| `gompa-loading` | 1,659 | 1,353 | 673 | 482 | 359 | 267 |
| `lava_lamp` | 1,648 | 1,223 | 410 | 268 | 121 | 78 |
| `lantern_bridge` | 1,525 | 1,291 | 581 | 396 | 293 | 200 |
| `tide_harbour` | 1,440 | 1,261 | 574 | 390 | 276 | 185 |
| `corolla_gauge` | 1,251 | 967 | 342 | 217 | 140 | 84 |
| `minute_machine` | 1,140 | 941 | 341 | 220 | 127 | 74 |
| `mondriaan_cuckoo_village` | 1,017 | 848 | 275 | 179 | 90 | 58 |
| `anamorphic_shards` | 905 | 755 | 218 | 132 | 59 | 34 |
| **Total (kB)** | **57,242** | **42,462** | **18,011** | **12,586** | **9,359** | **6,636** |
| **Size relative to smallest** | **862.7%** | **639.9%** | **271.4%** | **189.7%** | **141.0%** | **100.0%** |

## Reproduction

The input was the 370,971,638-byte release APK with SHA-256 `ae2f1cfab7babb58a8eedadbcbfae7659f564044b2c016211a17a59506fe49ea`. Extract the 25 loading PNGs and the separate monastery PNG. Use ZIP compressed sizes for the baseline. All 26 were opaque RGB. Repeat these commands for each file with ImageMagick 7.1.2-18 and FFmpeg 8.0.1. Preserve dimensions and encode each candidate directly from the PNG.

```bash
magick "$src" -strip -define webp:lossless=true lossless.webp
magick "$src" -strip -quality 92 q92.webp
magick "$src" -strip -quality 85 q85.webp
magick "$src" -strip -sampling-factor 4:4:4 -quality 90 q90.jpg
magick "$src" -strip -quality 95 q95.jpg
cmp <(magick "$src" -depth 8 rgb:-) <(magick lossless.webp -depth 8 rgb:-)
for candidate in lossless.webp q92.webp q85.webp q90.jpg q95.jpg; do
    wc -c "$candidate"
    ffmpeg -hide_banner -i "$src" -i "$candidate" -filter_complex \
        '[0:v]format=gbrp[a];[1:v]format=gbrp[b];[a][b]ssim' -f null -
done
```

Use the FFmpeg `All` score per image and take the unweighted median and minimum for each encoding. These are offline image comparisons. The standalone Android timings are reported separately above.
