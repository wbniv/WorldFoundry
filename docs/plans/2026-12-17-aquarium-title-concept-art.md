# Aquarium: a title screen for every tank

**Asked for:** Will, 2026‑12‑17: "put titlescreens on all aquarium levels, build new bundle, deploy", then "don't use screenshots for aquarium title screen; use concept art".

The player already shows a loading screen with the tank's name ([loading screens](../howto/combine-levels-chooser-and-screensaver-launch.md#loading-screens)). The Aquarium had no artwork for it, and a tank loads in about 0.23&nbsp;s on cast1, too fast to see.

## Design

```mermaid
flowchart LR
  P["prompts/&lt;tank&gt;.txt"] --> C["make_art.py<br/>Codex image generator"]
  S["reef painting (style)<br/>About picture (contents)"] --> C
  C --> A["art/&lt;tank&gt;.png<br/>1280 x 720"]
  A --> G["aquariumLoadingArt<br/>in build.gradle.kts"]
  G --> K["APK assets/loading/"]
```

```mermaid
sequenceDiagram
  participant E as Engine
  participant T as TankPlayer
  participant V as Title screen
  E->>T: loading started
  T->>V: artwork, tank name, bar
  E->>T: first frame presented (about 0.23 s)
  T->>V: "Ready", stay until 3 s after the first draw
  Note over T,V: any key press removes it at once
  T->>V: remove
```

- The art is concept art, not engine captures. [`make_art.py`](2026-12-17-aquarium-title-concept-art/make_art.py) makes 11 paintings from [one prompt each](2026-12-17-aquarium-title-concept-art/prompts/); the realistic Gulf of Thailand reef is a crop of the reef poster's painting. Sources and checksums: [PROVENANCE.md](2026-12-17-aquarium-title-concept-art/PROVENANCE.md).
- The minimum time is the `loading_title_min_ms` resource: 3000 for the Aquarium, 0 elsewhere, so the clocks do not change. The level runs underneath while the title is up.
- The About sheets keep their pictures.

## Verification

1. `tests/test_loading_art.py` and `task test-screensaver-loading-state` pass.
2. The APK check reports the 12 pictures packaged byte for byte.
3. On cast1: a tank's title screen shows its painting and name, stays about 3&nbsp;s, and gives way to the tank.
4. On cast1: a key press during the title screen removes it.

### Results, 2026‑12‑17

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

**3. PASS** for Clownfish (J‑846cd02b11a4, APK `e166f4b29ba7…`, installed SHA-256 the same). The capture 1&nbsp;s after OK shows the painting, "Clownfish" and "Ready"; the capture at 7&nbsp;s shows the tank. The 3&nbsp;s length itself was not timed on the device; its arithmetic is in `LoadingProgressTest`.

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
