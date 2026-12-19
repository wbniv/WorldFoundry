# The Night halo for every level, and no loading screen in a screensaver

**Status (2026‑12‑19): built and tested in plain Java and Python; not yet built into an APK or looked at on a device.** Will, 2026‑12‑19: "yes, but don't show the progress indicator when it's loading a screensaver; screen should stay how it was until the frame that screensaver is ready to show the world." The code is in commit `50a359937`. The TODO item is `[verify T3]`.

## Context

Yule Lads' Cove got a styled loading indicator on 2026‑12‑11: variation 4.13, the **Night halo** (a lava crack that fills as the level loads, with a halo at its head and no bar). It is in `LoadingIndicator.STYLES`; Cloudgate Gompa has its prayer flags; every other level drew the plain tan bar. The [progress-bar investigation](../investigations/2026-12-11-yule-lads-cove-progress-bars.md) left each other level's style for Will to pick.

Two facts made this work:

- **Will chose one style for all the rest** (2026‑12‑19: "yes" to the Night halo for the other levels), so no per-level picking is left.
- **A screensaver drew the loading screen too.** `ClocksDreamService`, `AquariumDreamService` and the other Dream services build the same `TankPlayer` as the app, and `TankPlayer.loadingStarted` put the artwork, title and indicator over the display for every level, then held the title for at least 2 s (`loading_title_min_ms`, Clocks and Aquarium). A screensaver that starts, or rotates to its next level, should not flash a loading screen: Will wants the display to stay as it was until the level's first frame.

Will also confirmed the 2 s title hold is right (2026‑12‑19: "2 seconds is better, good"); it stays, in the app.

Existing documents that this builds on: the [Yule Lads' Cove plan](2026-12-02-icelandic-cuckoo-village.md) (loading screen and the Night halo), the [Gompa loading screen](2026-12-06-gompa-loading-screen.md), the [Aquarium title art](2026-12-17-aquarium-title-concept-art.md), and the standard in [Loading screen and load time](../howto/cuckoo-clock-village/loading-and-load-time.md).

## Approach

Two small changes in the Android screensaver module (`android/screensaver/src/main/java/org/worldfoundry/screensaver/`):

1. **`LoadingIndicator.forLevel`** returns `LAVA_HALO` for a level not in `STYLES` (it returned `BAR`). Gompa keeps `PRAYER_FLAGS`; Yule Lads' Cove stays listed. `BAR` stays in the code, used by no level.
2. **`LoadingIndicator.shownIn(boolean screensaver)`** is the rule, written as a plain function so the plain-Java test can check it; **`TankPlayer.loadingStarted`** asks it with `view.getContext() instanceof DreamService` and draws nothing in a screensaver. The load itself is untouched: the engine still reports its stages, `loadingGeneration` still tracks them, and `loadingFinished` finds no view to hold or remove. A load that fails in a screensaver has no screen to tap, so it exits the Dream (`exitAfterLoadingFailure`), which is what a Dream with nothing to show should do.

*Rejected:* a setting for "show the loading screen in the Dream". Will asked for the display to stay as it was, with no exception.

```mermaid
flowchart TD
    A["engine: loading started<br/>for level N"] --> B["TankPlayer.loadingStarted<br/>(UI thread)"]
    B --> C{"context is a<br/>DreamService?"}
    C -- "yes: screensaver" --> D["draw nothing<br/>display stays as it was"]
    C -- "no: the app" --> E["GompaLoadingView:<br/>artwork and title"]
    E --> F{"LoadingIndicator.forLevel"}
    F -- "monastery_village" --> G["prayer flags"]
    F -- "any other level" --> H["Night halo"]
    D --> I["level's first frame<br/>(the Dream shows the world)"]
    G --> J["title held at least 2 s,<br/>then the first frame"]
    H --> J
```

```mermaid
sequenceDiagram
    participant E as Engine thread
    participant P as TankPlayer
    participant V as Loading view
    participant D as Display
    Note over E,D: In the app
    E->>P: loading started
    P->>V: add over the surface
    V->>D: artwork, title, Night halo
    E->>P: stages, then finished
    P->>V: hold title at least 2 s, then remove
    V-->>D: the level's first frame
    Note over E,D: In a screensaver
    E->>P: loading started
    P-->>P: shownIn(true) is false: return
    E->>P: stages, then finished (no view to update)
    D-->>D: unchanged until the first frame
```

## Mockups

[![The Night halo over three levels' art, and the screensaver row](2026-12-19-night-halo-for-every-level/night-halo-levels.png)](2026-12-19-night-halo-for-every-level/night-halo-levels.html)

The top row is the app's loading view replayed from each level's own concept art at 50 % (Minute Machine, Betta, Lighthouse), made by [`build_halo_mock.py`](2026-12-19-night-halo-for-every-level/build_halo_mock.py) from the loading view's drawing code and `LoadingIndicator.java`'s constants; DejaVu Sans stands in for Roboto. The bottom row is a diagram of the screensaver rule, not a capture. [Open the interactive mockup](2026-12-19-night-halo-for-every-level/night-halo-levels.html).

The states this does not show: the halo at 12 % and 90 % (the [Yule Lads' Cove panels](2026-12-02-icelandic-cuckoo-village/loading-lava-p012-panel.png) show them for the same code), a level with no art (dark background, same halo), and the failure screen.

## Out of scope

- **A halo that suits each level's palette.** The halo is orange (a lava crack) over every level's art, a good match for a village and a plain choice over an aquarium. Will chose it for all; a per-level colour would be a new style entry.
- **Showing a picture in a screensaver** (a still, a fade). Will: the display stays as it was.
- **The Android capture-only hold** (`WF_LOADING_TEST_HOLD_MS` exists only on macOS and iOS): still parked in `TODO.md`; the 2 s title hold already lets a finished screen be photographed in the app.

## Verification

1. **Plain-Java checks of the rule.** `task test-screensaver-loading-state`

```
$ task test-screensaver-loading-state
LoadingGeneration: 18 checks passed
LoadingProgress: staged checks passed
LoadingIndicator: 21 checks passed
```

**PASS** — every level not listed (and an unknown or null id) gets `LAVA_HALO`; Gompa and Yule Lads' Cove keep theirs; `shownIn(false)` is true and `shownIn(true)` is false.

2. **Python source checks.** `scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider tests/test_loading_art.py docs/howto/cuckoo-clock-village/loading-and-load-time/test_loading.py`

```
67 passed in 60.29s (0:01:00)
```

**PASS** — the style table, the default, the `DreamService` test in `TankPlayer` and the packaged art are pinned. (These read the Java source; they do not compile it.)

3. **The APKs build.** `task` for the Clocks and Aquarium screensaver flavors, then `python3 scripts/check-screensaver-apk-assets.py clocks <apk>`. **Not run.** The `TankPlayer` change uses the fully qualified `android.service.dreams.DreamService` and has not been compiled.
4. **The app shows the halo on other levels.** Install the Clocks pack on cast1; start three levels from the chooser (a village, a clock and an aquarium tank from the Aquarium pack); read the logcat for `WFLoading: artwork drawn` and `completed indicator drawn`, and take a capture of the half-filled halo if a long enough load can be had. **Not run.**
5. **A screensaver draws nothing.** Start the Clocks Dream on cast1 and let its Random queue rotate through at least three levels. For each level the logcat shows `loading: start` and `presented`, and **no** `WFLoading: artwork drawn` line. Tell Will before any key-press job. **Not run.**
6. **The Pixel.** Repeat 4 and 5 (Dream through **Start now**). **Not run.**

### Checklist

- [x] **Steps recorded.** Steps 1 and 2 have output; steps 3 to 6 are not run and listed below.
- [x] **Tests.** `LoadingIndicatorTest` updated (default, `shownIn`), `tests/test_loading_art.py` and `loading-and-load-time/test_loading.py` updated; counts above.
- [x] **Regression guard.** n/a — this is a feature change, but `shownIn` and the `TankPlayer` call are pinned by the tests above, so the screensaver rule cannot be dropped silently.
- [x] **Baseline failures.** None seen in the three test sets run.
- [x] **Generated files fresh.** n/a — no generated files; the mock-up is built by `build_halo_mock.py` and its PNG by headless Chrome.
- [ ] **Real target.** Not yet: cast1 and the Pixel (steps 4 to 6).
- [ ] **Before and after evidence.** The mock-up is not device evidence. A device capture of the halo over another level, and a Dream logcat with no `artwork drawn`, are still to come.
- [ ] **Shared state restored.** Nothing changed on a device yet; when 4 to 6 run, the previous APK and settings go back and are read back with `screensaver-list`.
- [x] **Docs.** [Loading screen and load time](../howto/cuckoo-clock-village/loading-and-load-time.md), the [pack HOWTO](../howto/combine-levels-chooser-and-screensaver-launch.md) and `loading_art.py`'s header say the Night halo is the default and a screensaver shows none.
- [x] **TODO.** The item is `[verify T3]` and links the HOWTO; it now links this plan.
- [x] **Commits.** `50a359937`, pushed to `2026-new-level`.
- [x] **Cleanup.** n/a — no worktrees or scratch left.

**Not verified:** that the Android module compiles with the change; the halo over a real level on a device; that a Dream really draws nothing before its first frame (the logcat check in step 5) and what the display shows at that moment on each device; the look of the halo over the Aquarium tanks' art (the mock-up shows Betta only).
