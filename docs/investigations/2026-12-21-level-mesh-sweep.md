# Where the level files got smaller

**21 December 2026 · World Foundry**

The 69 top-level standalone files shrank by **972,800 bytes (950 KiB)**. Sharing removed 292 packed models from 18 levels and saved 1,026,048 bytes. Keeping both dancer sets for live testing in Cloudgate Gompa added 53,248 bytes. The other 50 standalone files were unchanged.

## What contributed to the saving

| Change | Model copies removed | Packed bytes saved |
|---|---:|---:|
| Identical models within a room or permanent slot | 261 | 929,792 |
| Six groups differing only in RGB | 31 | 96,256 |
| Gompa comparison | −7 | −53,248 |
| **Net** | **285** | **972,800** |

Shackleton Shift contributed **569,344 bytes**, over half the gross savings. Its labs, axles and other repeated parts explain the large difference. Balcony Window removed the most copies, 146. The two clownfish levels each shed a 1,248-byte fin model without crossing a 2,048-byte sector boundary. Their file sizes stayed the same.

## Packed bundles

| Bundle | Before | After | Bytes saved |
|---|---:|---:|---:|
| Clocks · 22 levels | 236,138,496 | 235,583,488 | **555,008** |
| Aquarium menu | 60,422,144 | 60,280,832 | 141,312 |
| Main CD | 5,597,184 | 5,576,704 | 20,480 |
| SMB menu | 3,362,816 | 3,360,768 | 2,048 |

These are separate repacks with the same shell, font and manifest on each side. Main CD and SMB both contain World 1-4. The bundles also contain levels counted below, so adding these numbers would count some savings twice. These measurements cover uncompressed game files. APK compression, runtime memory and frame rate were outside this measurement.

## Results by level

Each row counts one standalone file. Models count packed assets. Actors count independent model references checked before and after the change.

| Level | Models before | Models after | Actors | Bytes before | Bytes after | Saved |
|---|---:|---:|---:|---:|---:|---:|
| Shackleton shift cuckoo village | 97 | 52 | 97 | 17,942,528 | 17,373,184 | 569,344 |
| Balcony window | 220 | 74 | 220 | 2,564,096 | 2,340,864 | 223,232 |
| Aquarium thai reef anime | 38 | 36 | 45 | 9,324,544 | 9,232,384 | 92,160 |
| Aquarium plants | 43 | 27 | 70 | 4,585,472 | 4,560,896 | 24,576 |
| Aquarium thai reef | 38 | 36 | 45 | 9,547,776 | 9,523,200 | 24,576 |
| Mondriaan cuckoo village | 82 | 77 | 144 | 5,623,808 | 5,605,376 | 18,432 |
| Qbert practice | 19 | 17 | 50 | 370,688 | 352,256 | 18,432 |
| Minute machine | 60 | 37 | 79 | 4,177,920 | 4,165,632 | 12,288 |
| Condo 639 640 | 91 | 79 | 91 | 2,435,072 | 2,426,880 | 8,192 |
| Condo 639 640 touch | 94 | 82 | 94 | 2,430,976 | 2,422,784 | 8,192 |
| Condo 639 640 tour | 91 | 79 | 91 | 2,420,736 | 2,412,544 | 8,192 |
| Train loops | 11 | 10 | 14 | 5,115,904 | 5,107,712 | 8,192 |
| Mexican cuckoo village | 51 | 45 | 51 | 653,312 | 649,216 | 4,096 |
| Marble-madness-2 | 8 | 5 | 8 | 51,200 | 49,152 | 2,048 |
| Moon site01 | 15 | 13 | 17 | 2,996,224 | 2,994,176 | 2,048 |
| Smb w1 4 | 30 | 29 | 73 | 131,072 | 129,024 | 2,048 |
| Aquarium | 20 | 19 | 20 | 6,531,072 | 6,531,072 | 0 |
| Aquarium idle | 8 | 7 | 8 | 79,872 | 79,872 | 0 |
| **18 levels** | **1,016** | **724** | **1,217** | **76,982,272** | **75,956,224** | **1,026,048** |

The full top-level set went from 333,187,072 to 332,214,272 bytes and from 2,890 to 2,605 packed models. The [complete inventory](2026-12-21-level-mesh-sweep/levels.csv) also covers eight nested fixtures. The nested Marble Madness 2 copy saved another 2,048 bytes and three models, excluded above. The seven original full-CD levels had no identical models within a single asset slot.

The separate Aquarium screensaver builds inherit their tanks’ settings. Planted Urchin and the two reef variants together saved another 141,312 bytes in those copies. The standalone Planted Tank screensaver dropped from 208,896 to 206,848 bytes in a controlled rebuild with seven fewer models. A stale local build used different inputs, so the control used today’s sources with sharing disabled. These generated variants and local benchmark or spike files are outside the tracked standalone total.

## What happened to the 42 clock groups?

All six RGB-only groups from the [earlier clock audit](2026-12-20-material-overrides.md) now share models. The other 36 groups still need distinct appearances. Twenty change texture, five change texture and opacity, seven change UVs, two change RGB and opacity and two have other render-state differences. Gompa’s test masks add one further UV group. None of those appearance differences counted as an exact duplicate.

| Clock | What changed | Additional bytes saved |
|---|---|---:|
| Shackleton Shift | Ten labs used three colors after exact sharing. One model now carries all three via actor color. | 57,344 |
| Pier Boogie | Two keepers and two groups of three arms retain their jacket colors. | 18,432 |
| Minute Machine | All 24 dominoes share one model and keep the color gradient. | 12,288 |
| Train Loops | Both locomotives share one model with independent body and trim colors. | 8,192 |

The [clock generator helper](../../wflevels/clock_common/model_colors.py) puts varying solid colors in the first three material slots, updates face indices and emits one-time actor color writes through mailboxes 3037–3039. The director reserves cell 1812 to avoid repeating the writes. Forty actors receive overrides. No engine code changed.

## Gompa keeps the comparison

**Shared** is the default. Only Gompa offers **Level Settings → Dancer models → Original** for testing. Shared uses six body actors referencing a single model, plus six textured masks. The [six reconstructions](2026-12-20-material-overrides/check_split.py) preserve every oriented triangle and material. Keeping both modes takes 63,320,064 bytes. A shared-only build used 63,133,696 bytes, 135,168 fewer than the matched original-only control. That potential saving is excluded from the totals. [Live comparison and measurements](2026-12-20-material-overrides.md#live-comparison-in-gompa).

## Verification and reproduction

1. The baseline was `44cfae98d`. The [verifier](2026-12-21-level-mesh-sweep/verify.py) reads the compiled actor table, room IDs and model data. Across all 77 tracked standalones the final scan found **zero byte-identical model copies in the same slot**. The original redundant model payloads in the top-level files totaled 922,536 bytes before asset records and sector alignment.
2. In levels with only identical models, the compiled actor data matched byte for byte after normalizing mesh IDs. Older packs retained their original scripts, texture pages and other compiled data to avoid unrelated toolchain changes. The compiler now applies the same sharing rule on future builds. For RGB variants the verifier replayed the packed color writes and compared oriented triangles with their complete vertex and material bytes.
3. Linux desktop captures compared frame 12 at 800 × 450 with a fixed wall clock of 12:00:10 and `-rate20`. The comparison excluded the FPS overlay. Planted Tank and the two reefs used seed 42, with random seed on entry disabled for Planted Tank. All 18 pairs matched outside the overlay.
4. Rebuild levcomp before rebuilding affected levels. Run the following from the repository root. The baseline revision must be available locally.

```sh
cargo build --release --manifest-path wftools/levcomp-rs/Cargo.toml
python3 docs/investigations/2026-12-21-level-mesh-sweep/verify.py
python3 docs/investigations/2026-12-20-material-overrides/check_split.py
```

For new assets, leave Mesh Name blank for automatic reuse or explicitly name the shared file. For existing assets with independent source names, opt in with `SHARE_MODELS=1` in `mesh.flags` after checking external name references. The [compiler](../../wftools/levcomp-rs/src/asset_registry.rs) keeps the first filename and compares complete model bytes separately for each slot. The individual source files remain editable. The [workflow notes](../plans/2026-12-20-offline-mesh-reuse.md) describe the authoring choices.
