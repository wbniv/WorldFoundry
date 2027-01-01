# The Night halo for every level, and no loading screen in a screensaver

**Status (2026‑12‑19): built, tested, and seen on cast1 and the Pixel: the Night halo on two Clocks levels and an Aquarium tank, the loading screen held 2 s in the app, none in the preview on either device. The real system screensaver (`DreamService`) started on cast1 but its loading path is not logged.** Will, 2026‑12‑19: "yes, but don't show the progress indicator when it's loading a screensaver; screen should stay how it was until the frame that screensaver is ready to show the world." Code in `50a359937` and the preview-activity change after it. The TODO item stays `[verify T3]` for the one thing left: a log from the system Dream.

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
2. **`LoadingIndicator.shownIn(boolean screensaver)`** is the rule, written as a plain function so the plain-Java test can check it; **`TankPlayer.loadingStarted`** asks it with `screensaver || view.getContext() instanceof DreamService` and draws nothing in a screensaver. `screensaver` is set by `ScreensaverPreviewActivity` (`player.setScreensaver(true)`), which "shows the same live level as the selected Dream on demand" (what `screensaver-show` starts), so the preview behaves like the Dream. Found while testing: the first version tested `DreamService` alone and the preview, which is an ordinary activity, still drew the loading screen. The load itself is untouched: the engine still reports its stages, `loadingGeneration` still tracks them, and `loadingFinished` finds no view to hold or remove. A load that fails in a screensaver has no screen to tap, so it exits the Dream (`exitAfterLoadingFailure`), which is what a Dream with nothing to show should do.

*Rejected:* a setting for "show the loading screen in the Dream". Will asked for the display to stay as it was, with no exception.

```mermaid
flowchart TD
    A["engine: loading started<br/>for level N"] --> B["TankPlayer.loadingStarted<br/>(UI thread)"]
    B --> C{"context is a DreamService,<br/>or the preview activity?"}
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

3. **The APKs build.** `task` for the Clocks and Aquarium screensaver flavors, then `python3 scripts/check-screensaver-apk-assets.py clocks <apk>`.

```
$ ANDROID_HOME=/home/will/android-sdk-local ./gradlew :screensaver:assembleClocksRelease     # run directly: build-clocks-apk first rebuilds the levels, which is not this change
BUILD SUCCESSFUL in 21m 25s
$ python3 scripts/check-screensaver-apk-assets.py clocks android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk
verified clocks APK bundle, roster and loading art (21 entries), level bundles stored: android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk
```

**PASS for Clocks** (sha256 `78c087b5…`, 234 179 126 bytes), which compiles the `TankPlayer` and preview-activity change. **PASS for the Aquarium** (`./gradlew :screensaver:assembleAquariumRelease`, BUILD SUCCESSFUL in 51 s; `check-screensaver-apk-assets.py aquarium` verified; sha256 `dcb1f82a…`, 107 420 845 bytes). **One correction:** the Clocks APK was built with Gradle directly, which copies the bundle on disk without repacking it, and that bundle was dated 2026‑12‑15 while five of its 19 levels (Anamorphic Shards, Dutch Cuckoo Village, Cloudgate Gompa, Lantern Bridge, Yule Lads' Cove) were newer in git. The levels used below (Minute Machine, Tide Harbour) were current in it, so the results stand, but the build was not a clean release candidate. `check-screensaver-apk-assets.py` now fails on such a bundle (see the [bundles HOWTO](../howto/rebuilding-screensaver-bundles.md)); an APK for deployment needs `task bundles-build` and a rebuild.

4. **The app shows the halo on other levels.** Install the Clocks pack on cast1; start three levels from the chooser (a village, a clock and an aquarium tank from the Aquarium pack); read the logcat for `WFLoading: artwork drawn` and `completed indicator drawn`, and take a capture of the half-filled halo if a long enough load can be had.

Install J‑719c5071155f put `clocks-halo.apk` on cast1 (the coordinator's record names `78c087b5…`). One level, Minute Machine, was started by id with a `check` job (J‑a62458fcf126); the excerpt is [evidence-app-launch.txt](2026-12-19-night-halo-for-every-level/evidence-app-launch.txt):

```
12-19 14:10:38.763 wf_dream: loading: start level=0 generation=1
12-19 14:10:38.852 WFLoading: artwork drawn uptime-ms=21637668
12-19 14:10:39.111 wf_dream: loading: presented generation=1
12-19 14:10:39.151 WFLoading: completed indicator drawn; draws=6 draw-fps=20.066889
```

That run could not show the picture: a `check` job's captures start about 8 s after the launch, and a `record` job's first frame is already the running level. **The halo is on the device, seen by starting the level from the menu inside a `record` job** (an `input_script` presses OK at 2 s into the run, so the video contains the whole load). Jobs J‑9c1807bf1842 (Minute Machine) and J‑97b7ff2f734b (Tide Harbour, one Down then OK), the same APK, cast1:

[![Minute Machine's loading screen on cast1: the Night halo at "Ready"](2026-12-19-night-halo-for-every-level/device-halo-minute-machine.png)](2026-12-19-night-halo-for-every-level/device-halo-minute-machine-sequence.png)

[![Tide Harbour's loading screen on cast1: the halo part-filled](2026-12-19-night-halo-for-every-level/device-halo-tide-harbour-filling.png)](2026-12-19-night-halo-for-every-level/device-halo-tide-harbour-sequence.png)

Each picture links to the sequence of video frames around it (the menu, the loading screen, the running level). In both, the lit crack fills left to right with the halo at its head ("Starting scene…", "Drawing first frame…", "Ready"), the finished screen stays up for about 1.9 s (the 2 s title hold), and then the level appears. Tide Harbour's load took about 1 s (`loading: start` 15:19:10.398, completed indicator 15:19:11.315), so its part-filled halo shows on the device too.

**PASS for two Clocks levels** (Minute Machine, Tide Harbour) in the app. The Aquarium, with `aquarium-halo.apk` installed on cast1 (J‑ebb66c5b8e11; before it `944b99a3…`), through the same menu-launch recording:

[![The Aquarium's Blue Shrimp loading screen on cast1: the Night halo over the title art](2026-12-19-night-halo-for-every-level/device-halo-aquarium-blue-shrimp-sequence.png)](2026-12-19-night-halo-for-every-level/device-halo-aquarium-blue-shrimp-sequence.png)

J‑e67c97198e8e (one Down, then OK) started Blue Shrimp (`loading: start level=1` 16:04:06.332, completed indicator 16:04:06.932): "Reading level…", "Drawing first frame…", "Ready", the halo at the head of the crack, held about 1.9 s, then the tank. J‑13d6701eac88 (OK on the first entry) logged `artwork drawn` and `completed indicator drawn` too. **PASS for one tank.**

5. **A screensaver draws nothing.** Start the Clocks Dream on cast1 and let its Random queue rotate through at least three levels. For each level the logcat shows `loading: start` and `presented`, and **no** `WFLoading: artwork drawn` line. Tell Will before any key-press job.

Run for the preview path only: the same level started through `ScreensaverPreviewActivity` with a `record` job (J‑833c743f2c7a; a `check` job, J‑9ce07dbc52ea, failed `target-process-exited` because the preview runs in its own `:preview` process, and kept no logcat). Excerpt: [evidence-preview-launch.txt](2026-12-19-night-halo-for-every-level/evidence-preview-launch.txt).

```
1797665260.269 wf_dream: loading: start level=0 generation=1
1797665260.523 wf_dream: loading: presented generation=1
# lines containing 'WFLoading: artwork drawn': 0
```

**PASS for the preview path, one level**: the level is started and presented 0.25 s later and no loading screen is drawn, against the app's run of the same level in step 4.

The real system screensaver: `screensaver-trigger` (J‑a4f488c6a9f8) started it on cast1, and its evidence names the Dream: `observed_component` is `org.worldfoundry.game.clocks/org.worldfoundry.screensaver.ClocksDreamService`, and the foreground dump shows `DreamActivity` in process `org.worldfoundry.game.clocks:dream`. The job keeps no logcat, so **the Dream's loading path is not read from a log**: that the loading screen is skipped there rests on `view.getContext() instanceof DreamService` (the service itself is the context its view is built with) and on the preview's identical result. The job's own cleanup could not return to the Home screen at first (`foreground-restore-failure.json`: its `am start` of the launcher exceeded 30 s); a later screenshot shows the Google TV Home, so cast1 was left in a good state. **NOT RUN** for the Dream: a rotation over several levels, and any log of the skip. Nothing here needed a key press except the menu OK in step 4.

**The Dream itself, 2027‑01‑01, PASS.** An observing `check` job (`"foreground": "observe"`, pictures only, no key presses) opens the Clocks menu and waits. The menu does not hold the screen on, so cast1 goes idle and starts its own screensaver, and the job keeps the log of the whole app, the `:dream` process included. J‑aebb8b4a6ad4, Random with a change every minute: eight starts of six levels, each presented in under a second, and no `WFLoading` line ([evidence](2026-12-19-night-halo-for-every-level/evidence-dream-rotation.txt)).

```
# cast1, Clocks 8af23968…, system Dream (ClocksDreamService), J-aebb8b4a6ad4, 2027-01-01; app-UID logcat
01-01 11:26:39.083 16195 16218 I wf_dream: loading: start level=15 generation=1
01-01 11:26:39.226 16195 16218 I DreamRotation: loaded=lava_lamp position=23 count=27 intervalSeconds=60
01-01 11:26:39.403 16195 16218 I wf_dream: loading: presented generation=1
01-01 11:27:39.350 16195 16218 I wf_dream: loading: start level=2 generation=2
01-01 11:27:39.440 16195 16218 I DreamRotation: loaded=train_loops position=24 count=27 intervalSeconds=60
01-01 11:27:39.483 16195 16218 I wf_dream: loading: presented generation=2
01-01 11:28:39.495 16195 16218 I wf_dream: loading: start level=7 generation=3
01-01 11:28:39.585 16195 16218 I DreamRotation: loaded=metronome_forest position=25 count=27 intervalSeconds=60
01-01 11:28:39.674 16195 16218 I wf_dream: loading: presented generation=3
01-01 11:29:39.709 16195 16218 I wf_dream: loading: start level=26 generation=4
01-01 11:29:40.480 16195 16218 I DreamRotation: loaded=walden_pond position=26 count=27 intervalSeconds=60
01-01 11:29:40.628 16195 16218 I wf_dream: loading: presented generation=4
01-01 11:30:40.631 16195 16218 I wf_dream: loading: start level=7 generation=5
01-01 11:30:40.678 16195 16218 I DreamRotation: loaded=metronome_forest position=0 count=27 intervalSeconds=60
01-01 11:30:40.752 16195 16218 I wf_dream: loading: presented generation=5
01-01 11:31:40.785 16195 16218 I wf_dream: loading: start level=2 generation=6
01-01 11:31:40.829 16195 16218 I DreamRotation: loaded=train_loops position=1 count=27 intervalSeconds=60
01-01 11:31:40.864 16195 16218 I wf_dream: loading: presented generation=6
01-01 11:32:40.895 16195 16218 I wf_dream: loading: start level=19 generation=7
01-01 11:32:41.030 16195 16218 I DreamRotation: loaded=mondriaan_cuckoo_village position=2 count=27 intervalSeconds=60
01-01 11:32:41.103 16195 16218 I wf_dream: loading: presented generation=7
01-01 11:33:41.121 16195 16218 I wf_dream: loading: start level=25 generation=8
01-01 11:33:41.310 16195 16218 I DreamRotation: loaded=walden_ducks position=3 count=27 intervalSeconds=60
01-01 11:33:41.463 16195 16218 I wf_dream: loading: presented generation=8
# lines containing 'WFLoading': 0
```

![Frames from that run: the menu, then Lava Lamp, Train Loops, Metronome Forest, Walden Pond, Metronome Forest, Train Loops and Mondriaan, with no loading screen](2026-12-19-night-halo-for-every-level/device-dream-rotation-cast1.png)

Two shorter runs the same morning agree: J‑b9810613dc56 (one level, until Will closed the screensaver) and J‑fc571ecc31ea (two levels; the Dream began 221 s into the run instead of about 60 s, cause not known).

6. **The Pixel.** Repeat 4 and 5 (Dream through **Start now**).

The Pixel 8 Pro (Android 17) was reachable after a routine `readd` (it had dropped off the network twice, `device-not-found-on-network` and `transport-unavailable`). The `check` job (J‑ffbd09a018c3) installed `78c087b5…` itself (`apk-installations.json`: before `c9180891…`, `different-hash`, verified) and started Minute Machine by id:

```
15:53:52.284 wf_dream: loading: start level=0 generation=1
15:53:52.302 WFLoading: artwork drawn uptime-ms=671862
15:53:52.321 wf_dream: loading: presented generation=1
15:53:52.326 WFLoading: completed indicator drawn; draws=3
```

The preview activity through a `record` job (J‑e5fd5fda625d, exact build `78c087b5…` reused):

```
1797670696.854 wf_dream: loading: start level=0 generation=1
1797670696.891 wf_dream: loading: presented generation=1
# lines containing 'WFLoading: artwork drawn': 0
```

**PASS on the Pixel for the app (loading screen drawn) and the preview (none drawn; started and presented 37 ms apart).** A phone refuses scripted captures and timed input, so no picture of the halo, and **NOT RUN**: the system Dream (**Start now**) on the Pixel, and the tablet (its coordinator control was unavailable).

**The tablet, 2027‑01‑01, PASS for the app.** Lenovo Tab P11 Pro, Clocks `8af23968…` already installed, Tide Harbour started by id (J‑1afe8d5f7245):

```
# Lenovo Tab P11 Pro (Android 11), Clocks 8af23968…, Tide Harbour started by id, J-1afe8d5f7245, 2027-01-01
12-31 23:07:43.090 29718 29747 I wf_dream: loading: start level=1 generation=1
12-31 23:07:43.126 29718 29718 I WFLoading: artwork drawn uptime-ms=754485246
12-31 23:07:43.318 29718 29747 I wf_dream: loading: presented generation=1
12-31 23:07:43.338 29718 29718 I WFLoading: completed indicator drawn; draws=4 draw-fps=18.867924
```

Its preview run (J‑cb89ab341b74) ended before starting, `recording-log-scope-unavailable`: Android 11's `logcat` has no `--uid`, so neither the preview nor the Dream can be logged there through the coordinator.

**The system Dream on the Pixel, 2027‑01‑01: starts and draws its clock; the skip is not logged.** With the phone charging and its idle time set to 1 minute, `screensaver-trigger` saw `ClocksDreamService` running twice (J‑53e6d7307c67 and J‑f5b5f36cf4c0). Two observing `check` jobs afterwards (J‑58e73e7ed34f and J‑c8b92b2029d3, the second about 97 s after the Dream began) found the Dream process's lines in the system log buffer but none in the main buffer, where `wf_dream` and `WFLoading` write. So their lack of a `WFLoading` line proves nothing. The idle time is back at 30 minutes, read back.

![The Clocks screensaver on the Pixel, started by the phone itself](2026-12-19-night-halo-for-every-level/device-dream-pixel.png)

Left: someone watches the Pixel's screensaver start and change clocks, and sees no loading screen.

### Checklist

- [x] **Steps recorded.** Steps 1 to 6 have output: 3 Clocks and Aquarium; 4 two Clocks levels and one tank on cast1; 5 the preview path on cast1 and the Dream starting; 6 the Pixel's app and preview paths.
- [x] **Tests.** `LoadingIndicatorTest` updated (default, `shownIn`), `tests/test_loading_art.py` and `loading-and-load-time/test_loading.py` updated; counts above.
- [x] **Regression guard.** n/a — this is a feature change, but `shownIn` and the `TankPlayer` call are pinned by the tests above, so the screensaver rule cannot be dropped silently.
- [x] **Baseline failures.** None seen in the three test sets run.
- [x] **Generated files fresh.** n/a — no generated files; the mock-up is built by `build_halo_mock.py` and its PNG by headless Chrome.
- [x] **Real target.** cast1 (Chromecast HD): the app (J‑9c1807bf1842, J‑97b7ff2f734b, J‑13d6701eac88, J‑e67c97198e8e), the preview (J‑833c743f2c7a) and the system Dream starting (J‑a4f488c6a9f8). The Pixel 8 Pro: the app (J‑ffbd09a018c3) and the preview (J‑e5fd5fda625d). 2027‑01‑01: the Dream's loading path on cast1 (J‑aebb8b4a6ad4) and the app on the tablet (J‑1afe8d5f7245).
- [x] **Before and after evidence.** Device stills and frame sequences of the halo on two levels, and logcat excerpts of the app launch (drawn) and the preview launch (none drawn), all beside this plan.
- [x] **Shared state restored.** cast1's Clocks APK `c9180891…` (J‑6974a6b0ea72, J‑2edad46f1824) and its Aquarium APK `944b99a3…` (J‑36cd86cfa1de) came back and read back by installed hash; the Pixel's Clocks APK `c9180891…` (J‑645ce2225a11) likewise. Settings were unchanged (Clocks Dream selected, idle 600 000 ms, stay-on 0 on cast1); after the system Dream was triggered cast1 showed the Google TV Home. Separately, at Will's request, cast1's saved Clocks level was changed from Yule Lads' Cove to Lantern Bridge and read back (`clock` = `lantern_bridge`).
- [x] **Docs.** [Loading screen and load time](../howto/cuckoo-clock-village/loading-and-load-time.md), the [pack HOWTO](../howto/combine-levels-chooser-and-screensaver-launch.md) and `loading_art.py`'s header say the Night halo is the default and a screensaver shows none.
- [x] **TODO.** The item is `[verify T3]` and links the HOWTO; it now links this plan.
- [x] **Commits.** `50a359937`, pushed to `2026-new-level`.
- [x] **Cleanup.** n/a — no worktrees or scratch left.

### Deployed, 2026‑12‑19

After the testing, the finished builds went onto the devices (Will: "why is that a question?"). **cast1** has the Clocks APK `672a17de…` (J‑bf1c08363d23; built after repacking the bundle from the committed levels, and it passes the fresh-levels check that the first build failed) and the Aquarium APK `dcb1f82a…` (J‑9ff2eb9e4373), both read back by installed hash. The **Pixel** has the Clocks APK `672a17de…` too (J‑b376ff824d31 reads back that hash). I first wrote that the Pixel was still on the old build and needed an unlock; that was wrong. Its first install (J‑0c9f520f02d3) and the one after it (J‑ee4474e6bdf8) did install and verify the APK (`apk-installations.json` of the second shows before and after `672a17de…`); each then failed `device-locked` in the launch check, which woke the phone and found the lock screen up (`isKeyguardShowing=true` in `foreground-after-wake.txt`). Will said the phone was not locked, so that check can fail on a phone that is in use; worth a coordinator look, not a reason to doubt the install. The jobs carry the coordinator's requester name `claude-code:WorldFoundry-wbniv:ecad7bcf`. cast1's saved Clocks level is Lantern Bridge (set the same day).

**Not verified:** that the Pixel's Dream skips the loading screen (it starts and draws, but its log was not kept); the preview and the Dream on the tablet (Android 11 gives no app log); a picture of the halo on the Pixel.
