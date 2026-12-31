# Pier Boogie with zero scene textures

**Release results and experiment plan · 20 December 2026 · 3D Clocks, slot 20**

[Current village](2026-12-19-mondriaan-cuckoo-village.md) · [Device results](../diagnostics/mondriaan-2026-12-20/deployment.md)

**Shipped in the 21-clock bundle.** The standalone shrank from 19,390,464 to 5,726,208 bytes, a **70.5% reduction**. The five original images accounted for 12.625 MiB. The [original PERM maps](#original-release-perm-texture-map) and [matched views](#desktop-reference-before-integration) preserve the painted reference.

[Cast1](../diagnostics/mondriaan-2026-12-20/fill/README.md#cast1--live-comparison) measured **59.33 → 59.24 → 59.62 engine FPS** at 0% → 100% → 0% fill. Both surfaces and sky stayed solid. The [release checks](../diagnostics/mondriaan-2026-12-20/fill/README.md#release-verification) cover desktop GL, macOS Metal, hardware WebGL 2 and Android.

## Second consumer of the materials and renderer subsystem

**50% fill selected.** Pier Boogie now uses the standard material on top of the [verified fallback](2026-12-20-material-shaders.md#unsupported-renderer-verification--20-december-2026) in `44e64469f`. Its new **Hemisphere fill** slider defaults to 50%. [Compare 0%, 50% and 100%](../diagnostics/mondriaan-2026-12-20/fill/index.html) · [Reproduction and results](../diagnostics/mondriaan-2026-12-20/fill/README.md)

The earlier [Impasto evidence recorded in `eebddd8bc`](../diagnostics/midnight-painters-2026-12-20/deployment.md) covers Cast1, Pixel 8 Pro, Chrome with SwiftShader, macOS and iOS Simulator. Desktop GL also passed. Pier Boogie’s hardware WebGL result applies to the standard material. Impasto uses separate shaders.

1. **Standard path verified.** The unchanged village reproduced the reference images outside the FPS counter. The re-export before adding the setting reproduced the standalone hash. The packed regression checks colour bytes, flags and slot order for all 144 meshes. No dummy images are authored. Metal still uses its shared fallback binding for unused texture slots.
2. **Live lighting implemented.** Only lit, untextured standard surfaces receive the fill. The renderer uses the face normal relative to world up to tint ambient light. Compare the shaded walls against the underside of the piers. Direct lighting, opacity, hard edges, prelit surfaces and the palette stay fixed. Review the results for washed-out primaries, clipped ivory or dark blue that reads as black.
3. **Shader comparison.** Keep both surface and sky solid. In one running build compare standard → proposed fill → standard with the same Still camera, time and settings. Use the cast1 timing protocol below and log the strength in each window. Review daylight, dusk, night, 50 houses and a full moving lap. Check that the dial stays readable and adjacent planes of equal colour and orientation match. Retest textured Impasto and another standard clock for regressions. The complete Day run and visual review support 50% as the default.

## Desktop reference before integration

The first solid build used the existing renderer with solid surfaces and sky (variant D). The packed audit found **zero scene texture references** in 423 material records across 144 models, including all three sky domes. The standalone fell from 19,390,464 to 5,724,160 bytes (70.5%). Empty packing records remain. This reference predates the lighting control. The original 20-clock APK used the textured village.

The solid version loses the wood grain and the horizon gradient, most visibly at dusk. The sky still fades between three prelit colours. [Capture settings](../diagnostics/mondriaan-2026-12-20/solid/summary.json) · Solid standalone at `52fbbbd3a` · SHA-256 `e311fd84ec9ad1768057c2eaf611abddebce1116968f14b764cf6a46f96e67bc`

| Textured reference | Solid materials |
|---|---|
| ![Day, textured](../diagnostics/mondriaan-2026-12-20/day.png) | ![Day, solid](../diagnostics/mondriaan-2026-12-20/solid/day.png) |
| ![Dusk, textured](../diagnostics/mondriaan-2026-12-20/dusk.png) | ![Dusk, solid](../diagnostics/mondriaan-2026-12-20/solid/dusk.png) |
| ![Night with Arabic numerals, textured](../diagnostics/mondriaan-2026-12-20/NightArabic.png) | ![Night with Arabic numerals, solid](../diagnostics/mondriaan-2026-12-20/solid/NightArabic.png) |
| ![Full village, textured](../diagnostics/mondriaan-2026-12-20/FullFront.png) | ![Full village, solid](../diagnostics/mondriaan-2026-12-20/solid/FullFront.png) |
| ![Journey, textured](../diagnostics/mondriaan-2026-12-20/journey.png) | ![Journey, solid](../diagnostics/mondriaan-2026-12-20/solid/journey.png) |

## Original release PERM texture map

These are the actual cooked pages from revision `5c733a456`. The same bytes occur in the original APK with SHA-256 beginning `edd959fa4c6e`. The figures use the game's row order, with the origin at top left. Solid black outside the tiles is unused space. The [interactive viewer](2026-12-20-pier-boogie-zero-textures/atlas.html) shows the full pages, the paint tile alone and each mip. Click to pin a pixel sample.

### Page 0 · Sky

![Perm.tga at 2048 by 512. Night above twilight at left, day above empty space at right.](2026-12-20-pier-boogie-zero-textures/Perm.png)

[Full sky page](2026-12-20-pier-boogie-zero-textures/Perm.png) · 2048 × 512 · 2 MiB of pixels · 62.5% occupied

| Tile | Top left (x, y) | Size | Material replacement |
|---|---:|---:|---|
| Night | 0, 0 | 1024 × 256 | Opaque deep blue outer dome |
| Day | 1024, 0 | 1024 × 256 | Pale blue middle dome |
| Twilight | 0, 256 | 512 × 256 | Warm horizon colour on the inner dome |

### Page 1 · Paint, dial and marks

![Perm.miptex1.tga at 2048 by 2048. The nine paint swatches fill the upper left quarter, with neutral dial samples in the corner.](2026-12-20-pier-boogie-zero-textures/Perm.miptex1.png)

[Full paint page](2026-12-20-pier-boogie-zero-textures/Perm.miptex1.png) · 2048 × 2048 · 8 MiB of pixels · 25% paint before gutters

The 1024 × 1024 tile starts at (8, 8). Its eight-texel wrapped border makes the allocation 1040 × 1040. The [mip packer](../../wftools/textile-rs/src/mipmap.rs) rounds both dimensions up to a power of two. The two small squares in the top left are the neutral face and marks. The other nine colours serve the buildings, performers, water and lights.

| Packed image | Dimensions | Pixel storage |
|---|---:|---:|
| Sky | 2048 × 512 | 2 MiB |
| Paint | 2048 × 2048 | 8 MiB |
| [Paint mip 1](2026-12-20-pier-boogie-zero-textures/Perm.miptex1.mip1.png) | 1024 × 1024 | 2 MiB |
| [Paint mip 2](2026-12-20-pier-boogie-zero-textures/Perm.miptex1.mip2.png) | 512 × 512 | 0.5 MiB |
| [Paint mip 3](2026-12-20-pier-boogie-zero-textures/Perm.miptex1.mip3.png) | 256 × 256 | 0.125 MiB |
| **Five images** | **16 bits per texel** | **12.625 MiB** |

Including the five TGA headers gives 13,238,362 bytes. The full permanent chunk payload is 13,431,276 bytes and the standalone is 19,390,464 bytes. The permanent chunk also stores other assets, including a blank 256 × 8 palette. Keep required container records. Count any remaining placeholder bytes separately. The net saving depends on material records, mesh changes, alignment and runtime allocation.

## Colour targets

Start with the median RGB555 colour inside each swatch's sampled UV rectangle, expanded to 8 bits per channel. The two neutral values come from the dial's fixed UV samples. These are starting values for the exporter. Compare the rendered colours under the same lighting before accepting them.

| Left | Centre | Right |
|---|---|---|
| <span style="background-color:#FFE6C5;color:#151515;padding:4px 10px">Ivory #FFE6C5</span> | <span style="background-color:#E6D6C5;color:#151515;padding:4px 10px">Stone #E6D6C5</span> | <span style="background-color:#C5CEDE;color:#151515;padding:4px 10px">Sea #C5CEDE</span> |
| <span style="background-color:#E62908;color:white;padding:4px 10px">Red #E62908</span> | <span style="background-color:#FFCE3A;color:#151515;padding:4px 10px">Gold #FFCE3A</span> | <span style="background-color:#083AA5;color:white;padding:4px 10px">Blue #083AA5</span> |
| <span style="background-color:#212121;color:white;padding:4px 10px">Ink #212121</span> | <span style="background-color:#BD9C8C;color:#151515;padding:4px 10px">Sand #BD9C8C</span> | <span style="background-color:#63423A;color:white;padding:4px 10px">Brown #63423A</span> |

**Dial.** Keep the face at `#EFEFEF` and marks at `#212121`, both prelit. Preserve the hands, ticks and numeral meshes. None remains the default, with Roman and Arabic as the only numbered options.

## Asset verification checklist

The asset checks cover the solid version. The separate texture comparison runs A, B and C below remain proposed.

### 1. Prove the material path on the tower

- [x] Use the [generator](../../wflevels/mondriaan_cuckoo_village/generate.py) to export the tower and dial with unlinked Principled Base Color inputs. The [Blender exporter](../../wftools/wf_blender/export_level.py) packs these values as RGB bytes. Read back the resulting material records to catch channel swaps or an unintended colour-space conversion.
- [x] Reuse one slot per distinct colour and lighting mode used by each mesh. The [scene](../../wflevels/mondriaan_cuckoo_village/scene.py) uses 17 combinations across the village and 11 on the tower alone. Preserve the `+` prefix as prelit, keep ordinary faces lit and retain winding and culling.
- [ ] Compare draw counts because the textured tower uses only two slots.
- [ ] Apply the same mapping to all 141 generated models. Keep the 19,702 model triangles, placement, visibility, animations and calendar logic fixed. Run the [coplanar face checks](../howto/cuckoo-clock-village.md#prevent-flicker-before-export) on each variant separately.

### 2. Replace the sky and remove the image inputs

- [x] Retain the [shared sky builder](../../wflevels/clock_common/sky_dome.py), dome geometry, ordering, visibility cells 570–572 and [light schedule](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py). Add a colour-only path in the tooling. Keep the current textured path for the other clocks.
- [ ] Choose one colour per layer from the horizon visible behind the tower. Keep Night opaque. Day and Warm each use a single material in slot 0 so opacity mailbox 3051 still fades the whole layer. Check dawn, dusk and the view over open water.
- [ ] If a uniform sky loses the horizon, compare a small set of horizontal colour bands. Keep one material per independently faded mesh and apply the same fade to every band in its layer. Check seams and draw counts. Treat any vertex-colour alternative as a separate experiment.
- [x] For the final candidate, remove paint and horizon image loading, UV sampling, image nodes and the `MIPMAP_TEXTURES=paint.tga` request in [textile.flags](../../wflevels/mondriaan_cuckoo_village/textile.flags). Build with no stale generated TGAs. Retain source artwork for the baseline. Keep the loading illustration, About card and shared UI font outside the scene count.

### 3. Prove zero texture use

- [x] Audit every scene model in the packed standalone, including hidden houses, all numeral rings and all three domes. Require zero textured material flags, empty texture names, zero scene texture registrations and no populated scene pages or mips in permanent or room assets. Reject any white texture used as a colour multiplier.
- [ ] Check whether the loader still reserves or uploads empty pages. Report those allocations independently. If an engine change is needed to eliminate them, document the exact dependency and seek approval first.
- [ ] Rebuild from clean inputs with rotation enabled. Verify the standalone bytes inside the 21-clock APK, its stored alignment, loading art and settings. Launch directly and through the chooser and screensaver preview. Preserve the level ID, position and saved preferences.

## Separate texture comparisons on cast1

**Result, 2026‑12‑31:** removing all textures gained about 0.7 FPS (58.50 → 59.17), halved graphics memory and cut the level load from 564 to 101 ms. [Measurements and limits](../diagnostics/mondriaan-2026-12-20/textures/README.md). Only the combined effect (A against D) was measured, by day with 30 houses.

This is the original experimental design. The release uses solid surfaces and sky. The [completed Cast1 run](../diagnostics/mondriaan-2026-12-20/fill/README.md#cast1--live-comparison) varied only hemisphere fill. It cannot establish the individual cost of the old paint and sky textures.

The asset comparisons below isolate texture removal. Leave the proposed lighting control at zero throughout these runs.

Use a single comparison build with two live settings on `MondriaanSettings`. **Surface** switches between paint and solid colours. **Sky** switches between the original and solid domes. Both default to the current artwork. Gate each variant with its original visibility conditions, including the house count and hidden performers. Never draw both copies of a surface in one frame. Check that duplicating models fits the actor, mailbox and memory budgets before building the full comparison.

| Run | Surface | Sky | What it measures |
|---|---|---|---|
| A | Paint | Original | Corrected baseline |
| B | Solid | Original | Paint cost alone |
| C | Paint | Solid | Sky cost alone |
| D | Solid | Solid | Combined effect |

1. Freeze the APK and use [coordinator-owned sessions](../device-coordinator.md). Confirm the active level from its log and capture. Show FPS. Record the build hash, settings read-back, resolution, refresh rate and thermal state. Use Still, Day, 30 houses, no numerals and the normal effects outside a show.
2. Run **A → B → A**, **A → C → A** and **A → D → A** without restarting. Allow 20 seconds to settle per phase. Record 30 seconds in six five-second windows after closing the settings form. Repeat the combined comparison at dusk and with 50 houses. Follow the [measurement guide](../howto/cuckoo-clock-village/measuring-on-cast1.md) and rerun a comparison if the two A windows drift.
3. Lead with FPS over time. Record missed refreshes, draws, triangles and material switches where available. The old 48.33 FPS result predates the geometry fixes and used Journey. Establish a fresh A in each series.
4. Measure size, first presentation, PSS and graphics memory separately using clean A-only and D-only builds. The comparison build keeps both sets of assets resident. Use three fresh launches per build with the same camera and settings, and report medians and ranges.

## Original visual review criteria

| Matched view | Check |
|---|---|
| [Day](../diagnostics/mondriaan-2026-12-20/day.png) at 10:08 and [dusk](../diagnostics/mondriaan-2026-12-20/dusk.png) at 18:08 | Preserve the neutral dial and separation of cream walls, stone and sea. Check the loss of grain. |
| [Night](../diagnostics/mondriaan-2026-12-20/NightArabic.png) and [hour show](../diagnostics/mondriaan-2026-12-20/hour.png) | Check both hands, lit windows, bird, signals and moving water highlights. |
| [Full island](../diagnostics/mondriaan-2026-12-20/Full.png) and a full Journey lap | Check the sky seam, silhouettes, horizon, tower trim, piers and plaza in motion. Repeat the morning and evening Arabic changeovers. |

**Adopt D** only after the packed audit passes, the visual review accepts the flatter surfaces and sky, and repeated measurements show no material loss of smoothness beyond baseline variation. Report any size or memory gain independently. If the sky fails, keep B as a separately labelled partial result. If the extra material changes cost too much, keep A. Remove comparison-only actors and settings from the selected release, then rerun the audit and launch checks.

## Reproduce the reference maps

Run the [extractor](2026-12-20-pier-boogie-zero-textures/extract_perm.py) from the repository root. It reads the cooked standalone directly, exports five PNGs at native resolution and refreshes the self-contained viewer. The viewer uses lossless WebP to fit the Markdown renderer’s size limit. It defaults to revision `5c733a456`. Pass a textured standalone path to override it.

```sh
python3 docs/plans/2026-12-20-pier-boogie-zero-textures/extract_perm.py
```

Reference standalone SHA-256 `0c1b3edce6e4d33ac7b6e2c27d709f86eeb4ea0ec5e232b65521249e9658583a`
