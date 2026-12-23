# Aquarium: a title screen for every tank

**Asked for:** Will, 2026‑12‑17: "put titlescreens on all aquarium levels, build new bundle, deploy", then "don't use screenshots for aquarium title screen; use concept art".

The player already shows a loading screen with the tank's name ([loading screens](../howto/combine-levels-chooser-and-screensaver-launch.md#loading-screens)). The Aquarium had no artwork for it, and a tank loads in about 0.23&nbsp;s on cast1, too fast to see.

## 23 December 2026 · Android packaging

All 14 tanks now use full-size JPEG 90 paintings with 4:4:4 chroma sampling. The [shared encoder](../../scripts/screensaver_loading_art.py) uses the [same build dependencies as Clocks](../../android/README.md#screensaver-loading-artwork). The original paintings remain PNGs. The title and progress graphics are drawn separately. The generated JPEGs preserve 1280 × 720 resolution. Seahorse Grid's redundant alpha channel is dropped only after verifying every pixel is opaque.

Aquarium and standalone Crabs both load the [orange crab on shore and blue crab in the water](2026-12-17-aquarium-title-concept-art/art/crabs.png). The [sunset painting](2026-12-15-aquarium-about/art/crabs.png) stays on the About page. The two APKs must contain identical bytes at `assets/loading/crabs.jpg`.

| Release APK | PNG control | JPEG 90 | Saved |
|---|---:|---:|---:|
| Aquarium | 124.03 MB | 108.80 MB | 15.23 MB |
| Standalone Crabs | 15.71 MB | 14.56 MB | 1.15 MB |

### Per-image measurements

Sizes are decimal kB from the signed Aquarium APKs. Totals use unrounded bytes. The smaller total is 100%. Crabs counts once in the Aquarium roster.

| Tank | PNG | JPEG 90 |
|---|---:|---:|
| `aquarium_thai_reef` | 2,085 | 701 |
| `aquarium_sea_stars` | 1,870 | 565 |
| `aquarium_blue_shrimp` | 1,797 | 547 |
| `aquarium_tiger_barbs` | 1,670 | 480 |
| `aquarium_jellyfish` | 1,621 | 427 |
| `aquarium` | 1,604 | 454 |
| `aquarium_discus` | 1,587 | 419 |
| `crabs` | 1,549 | 400 |
| `aquarium_plants` | 1,547 | 426 |
| `aquarium_betta` | 1,512 | 388 |
| `aquarium_thai_reef_anime` | 1,504 | 465 |
| `aquarium_lionfish` | 1,476 | 361 |
| `aquarium_arowana` | 1,235 | 246 |
| `seahorse_grid` | 98 | 51 |
| **Total (kB)** | **21,155** | **5,929** |
| **Size relative to smallest** | **356.8%** | **100.0%** |

## Design

```mermaid
flowchart LR
  P["prompts/&lt;tank&gt;.txt"] --> C["make_art.py<br/>Codex image generator"]
  S["reef painting (style)<br/>About picture (contents)"] --> C
  C --> A["art/&lt;tank&gt;.png<br/>1280 x 720"]
  A --> G["aquariumLoadingArt<br/>in build.gradle.kts"]
  G --> J["JPEG 90 · 4:4:4"]
  J --> K["APK assets/loading/&lt;tank&gt;.jpg"]
```

```mermaid
sequenceDiagram
  participant E as Engine
  participant T as TankPlayer
  participant V as Title screen
  E->>T: loading started
  T->>V: artwork, tank name, bar
  E->>T: first frame presented (about 0.23 s)
  T->>V: "Ready", stay until 2 s after the first draw
  Note over T,V: any key press removes it at once
  T->>V: remove
```

- The art is concept art, not engine captures. [`make_art.py`](2026-12-17-aquarium-title-concept-art/make_art.py) makes 11 paintings from [one prompt each](2026-12-17-aquarium-title-concept-art/prompts/); the realistic Gulf of Thailand reef is a crop of the reef poster's painting. Sources and checksums: [PROVENANCE.md](2026-12-17-aquarium-title-concept-art/PROVENANCE.md).
- The minimum time is the `loading_title_min_ms` resource: 2000 for the Aquarium and WF Clocks, 0 elsewhere. It was 3000 for the Aquarium alone in the first version; Will, 2026‑12‑17: "adjust to 2 seconds instead of 3, apply same to clock levels". The level runs underneath while the title is up.
- The About sheets keep their pictures.

## Three more clocks, 2026‑12‑17

Anamorphic Shards, Corolla Gauge and Lantern Bridge still used engine captures as title art. `make_art.py` now paints all three at 1280 x 720, and `clocksLoadingArt` packages the paintings. Content references: the shards plan's own [illustration](2026-12-17-aquarium-title-concept-art/refs/anamorphic_shards.png), the Corolla Gauge [concept mockup](2026-11-24-corolla-gauge/concept-mockup.png) (nearly square, so repainted wide) and a Lantern Bridge capture used for layout only. All 19 clock title screens are now paintings.

`tests/test_loading_art.py`: 44 passed. Deployed to cast1 (J‑712d3587eb97, APK `8fc6cf4bc2c5…` from `3a8a27489` with the level bundle of the 09:15 build, installed SHA‑256 the same): all three title screens were captured with their names and progress bars, each followed by its level. Not verified: the screensaver (Dream) and any other device.

## Lantern Bridge About picture, 2026‑12‑17

The Lantern Bridge About card was cut from the level's sky panorama. It now uses the title painting. The card was swapped in `lantern_bridge-standalone.iff` without re-running Blender (removing and re-attaching the old card reproduces the old file byte for byte), and the new bundle went into the installed APK, re-signed with the same key. Verified on cast1 (J‑8ccaf518e891, installed SHA‑256 `53754479a596…`): the About page and its full-screen artwork show the painting.

## Anamorphic Shards About picture, 2026‑12‑17

The Shards About card was an engine capture; it now uses the title painting, swapped the same way as Lantern Bridge's. Verified on cast1 (J‑e974804bc9d8, installed SHA‑256 `7669a148c3f2…`): the About page and its full-screen artwork show the painting.

## Verification

1. `tests/test_loading_art.py` and `task test-screensaver-loading-state` pass.
2. The APK check reports the 12 pictures packaged byte for byte.
3. On cast1: a tank's title screen shows its painting and name, stays about 2&nbsp;s, and gives way to the tank.
4. On cast1: a key press during the title screen removes it.

### Results, 2026‑12‑17

Steps 3 and 4 below ran on the first version, with the 3&nbsp;s hold; the 2&nbsp;s results are under [2&nbsp;s hold and the clocks](#2s-hold-and-the-clocks).

**1. PASS**

```text
$ scripts/in-linux-container.sh python3 -m pytest -q tests/test_loading_art.py
38 passed in 11.27s
$ task test-screensaver-loading-state
LoadingGeneration: 18 checks passed
LoadingProgress: staged checks passed
LoadingIndicator: 19 checks passed
```

**2. PASS**

```text
$ python3 scripts/check-screensaver-apk-assets.py aquarium android/screensaver/build/outputs/apk/aquarium/release/screensaver-aquarium-release.apk
verified aquarium APK bundle, roster and loading art (15 entries), level bundles stored: android/screensaver/build/outputs/apk/aquarium/release/screensaver-aquarium-release.apk
```

The Clocks package, which shares the changed Java, also compiles (`:screensaver:compileClocksReleaseJavaWithJavac`, exit 0).

**3. PASS** for Clownfish (J‑846cd02b11a4, APK `e166f4b29ba7…`, installed SHA-256 the same). The capture 1&nbsp;s after OK shows the painting, "Clownfish" and "Ready"; the capture at 7&nbsp;s shows the tank. The length of the hold was not timed on the device; its arithmetic is in `LoadingProgressTest`.

**4. PASS** for Blue Shrimp, same job: a key 1&nbsp;s after OK, and the capture 0.5&nbsp;s later already shows the tank.

<img src="2026-12-17-aquarium-title-concept-art/cast1-check.png" width="900">

The APK grew from 90,864,873 to 107,415,424 bytes.

### Checklist

- [x] **Steps recorded.** Above.
- [x] **Tests.** As above.
- [x] **Regression guard.** `tests/test_loading_art.py` requires concept art for every tank in the menu; `LoadingProgressTest` covers the minimum time.
- [x] **Baseline failures.** n/a: none in the files run.
- [x] **Generated files fresh.** Art and `PROVENANCE.md` come from `make_art.py`.
- [x] **Real target.** cast1, two tanks.
- [x] **Before and after evidence.** The first APK's cast1 check (J‑1cf3dec368e6) loaded a tank in about 0.23&nbsp;s; the sheet above is after.
- [x] **Shared state restored.** n/a: the new APK is the deployment and stays installed.
- [x] **Docs.** HOWTO "Loading screens".
- [x] **TODO.** n/a: nothing left open from this request.
- [x] **Commits.** With this file.
- [x] **Cleanup.** No worktree was made.

**Not verified:** the other 10 tanks on a device; the screensaver (Dream), where the same minimum applies; phone and tablet (both disconnected, not installed).

## 2 s hold and the clocks

Steps 1 to 3 again, 2026‑12‑17. The APKs were built from the remote branch head (`9a66dd44d`), which carries the new mesh mattes, with the bundle files of the two apps already installed on cast1.

```text
$ scripts/in-linux-container.sh python3 -m pytest -q tests/test_loading_art.py
39 passed in 8.00s
$ task test-screensaver-loading-state
LoadingGeneration: 18 checks passed
LoadingProgress: staged checks passed
LoadingIndicator: 19 checks passed
$ python3 scripts/check-screensaver-apk-assets.py aquarium <aquarium apk>
verified aquarium APK bundle, roster and loading art (15 entries), level bundles stored
$ python3 scripts/check-screensaver-apk-assets.py clocks <clocks apk>
verified clocks APK bundle, roster and loading art (21 entries), level bundles stored
```

**PASS** on cast1. Each app's first level: the title is up 1&nbsp;s after OK and the level is on screen 4&nbsp;s after it. The exact 2&nbsp;s was not timed on the device.

| App | APK SHA‑256 | Install | Check |
|---|---|---|---|
| Aquarium | `944b99a39fd0…` | J‑be98252aff06: `launcher-unverified`, installed hash matches | J‑6a339db1d0ef |
| WF Clocks | `55a1e82e8fad…` | J‑27761093da3d | J‑bf8f50308ee6 |

<img src="2026-12-17-aquarium-title-concept-art/cast1-2s.png" width="900">

Minute Machine's and Tide Harbour's title art were engine captures here; they were painted next ([below](#two-clock-paintings)).

**Not verified:** the other clocks and tanks on a device; the screensavers; the home-screen tile check for this Aquarium install; phone, tablet and cast2 (not installed).

## Two clock paintings

Asked, 2026‑12‑17, whether to paint concept art for Minute Machine and Tide Harbour, whose title art was engine captures, Will answered "sure". [`make_art.py`](2026-12-17-aquarium-title-concept-art/make_art.py) paints both, from their [prompts](2026-12-17-aquarium-title-concept-art/prompts/) and one picture of each scene.

| Minute Machine | Tide Harbour |
|---|---|
| <img src="2026-12-17-aquarium-title-concept-art/art/minute_machine.png" width="420"> | <img src="2026-12-17-aquarium-title-concept-art/art/tide_harbour.png" width="420"> |

**PASS** on cast1 (install J‑4477198035e1, check J‑e0d76fe87a83, APK `b583f4f99f87…`, installed hash the same): each clock shows its painting and name 1&nbsp;s after OK, and Tide Harbour's scene is on screen 10&nbsp;s after it. The APK check reports 21 entries, and `tests/test_loading_art.py` 41 passed.

<img src="2026-12-17-aquarium-title-concept-art/cast1-clocks.png" width="900">

