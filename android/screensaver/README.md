# Android TV screensaver APKs

`android/screensaver` builds the World Foundry Android screensaver applications. Aquarium renders the tanks of `wflevels/aquarium-menu.manifest` live. In Aquarium and WF Clocks, a Random Dream follows a persisted shuffled roster, plays every entry before repeating, and avoids a repeat at shuffle boundaries. The **Change after (minutes)** screensaver setting defaults to 1 minute and accepts 1–60; it applies when a Dream next starts. Pinned levels do not rotate. An interrupted Random Dream resumes its saved level and queue.

**One app, two modes** ([plan](../../docs/plans/2026-11-21-one-aquarium-app.md)). How the Aquarium is started decides what it does:

| Started by | Component | Does |
|---|---|---|
| The TV launcher, Homeboard's app tile or a person: plain `MAIN`, no extras | `.AquariumActivity` | the [TV picker](#tv-picker) over the playable tanks. Up and Down choose, Select starts, Back in a tank returns to the menu, Back on the menu leaves; a press shorter than one frame still counts, because the native host latches each press until the engine's next frame reads it ([plan](../../docs/plans/2026-11-21-menu-key-latch.md)). Choosing a tank never changes the saved screensaver tank |
| `--es org.worldfoundry.screensaver.LEVEL <id or random>` | `.AquariumActivity` or `.ScreensaverPreviewActivity` | that tank once, nothing saved; an unknown id is logged, shown and refused |
| `--es org.worldfoundry.screensaver.DREAM <any>` | `.AquariumActivity` or `.ScreensaverPreviewActivity` | the saved tank (or Random), as the Dream |
| No extras | `.ScreensaverPreviewActivity` | the saved tank (or Random); the preview never shows the menu |
| Android, when idle | `AquariumDreamService` | the saved tank (or Random); never the menu |

The APK carries two bundles: `assets/cd.iff` (the autopilot variants, `wflevels/aquarium-screensaver-cd.iff`) for every screensaver start and `assets/menu-cd.iff` (the playable tanks with the menu, the game app's tracked `wflevels/aquarium-menu-cd.iff`, rebuilt by `task build-cd-iff-aquarium-menu`) for the launcher menu. The native host picks one per run before the engine opens its bundle (`WFAndroidSetBundleAsset`). The JVM test is `task test-aquarium-launch-mode`.

**Seahorse Grid** (`org.worldfoundry.seahorsegrid`) has its own DreamService, launcher icon and level bundle. Its World Foundry level has 24 visible seahorses in six columns and four rows against a dark background, alternating the existing female and male models. The level places the actors; each seahorse runs the same autonomous animation script. Build the level with `python3 scripts/build-seahorse-grid-level.py`. This Dream has no tank setting; its one setting is the orientation (see [Orientation](#orientation)). Audio is not yet configured for it.

The player has no phone-controller prompt, QR code, or controller server, and requests no `INTERNET` permission; the Aquarium's launcher menu takes the TV remote only (the game app's phone controller is not in this package). The native host hides the engine FPS counter and links the existing `wfengine` target through an app-specific CMake project hook. The Planted Tank uses the shared engine launch-override table to apply values to its settings actor before each level load.

**WF Crabs** (`org.worldfoundry.game.crabs`) has a standalone launcher and Dream. Its original crab drawing and titled banner live in `art-src/crabs-*.png`. Regenerate them with `python3 scripts/gen-screensaver-android-icons.py crabs` and run `task build-crabs-apk`. The build checks the launcher resources inside the APK.

The [WF badge standard](../../docs/reference/android-brand-badge.md#adding-a-standalone-android-screensaver) applies to square and round icons, adaptive foregrounds and TV banners. Use `python3 scripts/gen-screensaver-android-icons.py` to regenerate all registered screensaver artwork. Keep the overlay off the Dream and preview renders.

The WF Clocks package's art (a clock on brass gears, not any one clock level) is drawn by `scripts/gen-wf-clocks-art.py` into `android/screensaver/art-src/wf-clocks-*.png`; run it first (in the container), then `python3 scripts/gen-screensaver-android-icons.py clocks` (it needs the system fonts for the banner name).

All three Dreams ship as Release builds ([measurements](../../docs/diagnostics/dream-release-2026-11-09/README.md)). The release build type is signed with the debug keystore, like the game app's, so it installs by sideload.

| Dream | Build task | Output | FPS on cast1, Debug → Release |
|---|---|---|---|
| Aquarium | `task build-aquarium-screensaver-apk` | `android/screensaver/build/outputs/apk/aquarium/release/screensaver-aquarium-release.apk` | reef 2.98 → 21.8, clownfish 30 → 59 |
| Seahorse Grid | `task build-seahorse-screensaver-apk` | `android/screensaver/build/outputs/apk/seahorse/release/screensaver-seahorse-release.apk` | 4.2 → 29.6 |
| Planted Tank | `task build-planted-apk` | `android/screensaver/build/outputs/apk/planted/release/screensaver-planted-release.apk` | 6.1 → 40.0 |
| WF Clocks | `task build-clocks-apk` | `android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk` | not measured yet |

The APK tasks update their level bundles in the Linux container before running Gradle in the Android build container (`scripts/android-gradle.sh`), and verify the packaged assets afterward. Aquarium updates its canonical tanks and Dream variants; Seahorse updates the planted source tank and its own grid. The [build HOWTO](../../docs/howto/rebuild-aquarium-and-clocks.md) describes incremental inputs, offline builds and the current schema limitation. The Debug variants (`assemble<Flavor>Debug`) still build, for the coordinator's simpleperf, which needs a debuggable or profileable APK. Freeze copies before submitting coordinator jobs. The Aquarium bundle order in `scripts/build-aquarium-screensaver-levels.py` is the order of `wflevels/aquarium-menu.manifest`, the tank roster; Gradle copies that file into the Dream's assets as `levels.manifest` and `LevelCatalog` reads it, so a tank is added in the manifest only (plus a `SCRIPT_NAMES` line if it needs its own driver); the Seahorse bundle has its sole level at index zero.

The selected Dream advertises `org.worldfoundry.game.aquarium.settings` (`${applicationId}.settings`). Its shell-only provider answers `getCapabilities` with a base64-encoded schema-1 JSON choice list and accepts `setSetting` with `tank:<id>` or `orientation:<value>`. The coordinator uses a reviewed mapping for this Dream package and authority, validates the response, and offers those choices in the KDE tray. A changed preference takes effect at the next Dream start.

## Choosing the screensaver

A person picks which tank or clock the screensaver plays in the app's own **chooser**, `ScreensaverChooserActivity` ([plan](../../docs/plans/2026-11-27-screensaver-chooser.md)). The Dream's XML names it as Android's `settingsActivity`, so Homeboard's **Open ‹app› settings** button and a phone's screensaver picker (the gear beside the screensaver) both open it. It lists the roster's levels by their Dream labels, with the saved one marked **Saved**. OK or a tap saves at once and offers **Undo** on that row until you leave; **Preview** plays a level once through `ScreensaverPreviewActivity` with `LEVEL=<id>`, saving nothing; Back leaves and keeps what is saved. There is no Random row (Will, 2026‑11‑27): with nothing chosen, the screensaver keeps drawing a random level each start, the list marks no row and says so, and Undo can go back to that. A saved level the roster no longer holds is named in a notice; the Dream plays a random level meanwhile, and the stored id is kept, so the choice returns if the level does. Its words are in English, Thai and Spanish (`src/main/res/values*/chooser_strings.xml`, drafts for a native reader); level names stay the manifest's English.

**One chooser for every pack.** The activity and its logic (`ChooserModel`) name no pack: the rows are the pack's `levels.manifest` (`LevelCatalog`), the provider is the one its Dream declares in `org.worldfoundry.screensaver.SETTINGS_AUTHORITY`, and it reads and writes through the shared `level` calls every pack's provider answers through `LevelChoiceCalls`: `getLevel` (returns `level`, the choice in effect, and `stored`, the raw saved value) and `setSetting level:<id>`. The providers' own ids (`tank`, `clock`) and `getCapabilities` are unchanged, so the coordinator sees no difference. The chooser never touches SharedPreferences: `LevelChoiceCalls` is the only writer of the saved choice and only the settings providers call it (`LaunchModeTest`). It runs in its own `:chooser` process. `task test-screensaver-chooser` runs `ChooserModelTest` (including a guard that the chooser names no pack) and `tests/test_screensaver_chooser_metadata.py`.

**Adding the chooser to a new pack.** A pack offers it when its roster has more than one level; a one-level pack (Seahorse Grid) keeps the empty `@xml/dream` and declares nothing. For a new pack `<flavor>`:

1. The roster: `wflevels/<flavor>-menu.manifest`, copied into the flavor as `levels.manifest` by `build.gradle.kts` (as for `aquarium` and `clocks`). The test finds rosters by that name.
2. The settings provider: answer the shared calls first in `call()`, after the caller check: `if (LevelChoiceCalls.handle(getContext(), method, arg, result)) return result;`. Declare it with `android:authorities="${applicationId}.settings"` and name the same authority in the Dream's `org.worldfoundry.screensaver.SETTINGS_AUTHORITY` meta-data.
3. In `src/<flavor>/AndroidManifest.xml`, point the Dream at the chooser's XML and declare the activity:

    ```xml
    <meta-data android:name="android.service.dream" android:resource="@xml/dream_chooser" />
    ```
    ```xml
    <activity android:name=".ScreensaverChooserActivity"
        android:label="@string/chooser_title"
        android:process=":chooser"
        android:exported="true"
        android:excludeFromRecents="true"
        android:taskAffinity="" />
    ```

No Java and no strings are needed. `src/main/res/xml/dream_chooser.xml` names the activity by its full class name, never with a leading `.` (Homeboard would join it with the applicationId, which is not the code package) and never as `package/class` (Android ignores a component outside the Dream's own package).

## Preview metadata

Beside `org.worldfoundry.screensaver.SETTINGS_AUTHORITY`, each Dream `<service>` (Aquarium, Clocks, Seahorse Grid; not Planted Tank or the spikes) declares how a companion such as Homeboard previews it. The contract is the screensaver companion contract (`docs/plans/2026-11-26-screensaver-companion-contract.md` in the homeboard-tv repo), "What each app declares"; the values equal the coordinator registry's `preview_activity`, `preview_extra` and `preview_value`.

| Meta-data name | Value | Declared by |
|---|---|---|
| `org.worldfoundry.screensaver.PREVIEW_ACTIVITY` | `org.worldfoundry.screensaver.ScreensaverPreviewActivity`: the full class name only, never a leading `.` and never the package (the companion joins it with the Dream's own package) | all three |
| `org.worldfoundry.screensaver.PREVIEW_EXTRA` | the string extra name to send, `org.worldfoundry.screensaver.DREAM` | Aquarium, Seahorse Grid |
| `org.worldfoundry.screensaver.PREVIEW_VALUE` | the extra's value: `aquarium` or `seahorse_grid` | Aquarium, Seahorse Grid |

`ScreensaverPreviewActivity` is exported from `src/main/AndroidManifest.xml`, so every flavor has it. With no extra it plays the saved level (Clocks declares no extra); `DREAM=seahorse_grid` plays the Seahorse Grid level, and any other `DREAM` value (Aquarium's `aquarium`) plays the saved tank. `task test-screensaver-preview-metadata` checks the manifests, and the registry too when `~/chromecast-coordinator` is present (or `WF_COORDINATOR_APPLICATIONS_JSON` points at its `applications.json`); without the registry the cross-check is skipped, visibly.

Install, settings, and idle activation checks use the shared coordinator through `task chromecast:*`. See [the implementation plan](../../docs/plans/2026-10-18-aquarium-screensaver-player-and-tray-settings.md). The former video prototype and its evidence are documented in [the investigation](../../docs/investigations/2026-10-17-chromecast-screensaver-from-a-level.md).

## Orientation

All three scenes are wide, so each screensaver starts in landscape by default, also on a portrait phone or tablet. The default is the `default_orientation` string resource in `src/main/res/values/orientation.xml`, shared by all three flavors; a flavor could override it with its own `src/<flavor>/res/values/orientation.xml`, though none does. An invalid resource value falls back to `landscape`. Each app saves its own `orientation` choice (`OrientationSettings`, key `orientation` in the `screensaver` preferences of that app's package); see [the plan](../../docs/plans/2026-10-24-screensaver-landscape-orientation.md):

| Value | Requests | Use |
|---|---|---|
| `landscape` | `SCREEN_ORIENTATION_LANDSCAPE` | Default. Fixed landscape. |
| `sensor-landscape` | `SCREEN_ORIENTATION_SENSOR_LANDSCAPE` | Landscape, flipping when the device is turned 180°. |
| `follow-device` | `SCREEN_ORIENTATION_UNSPECIFIED` | The device's orientation; a portrait screen shows the scene in a 16:9 strip. |

`DreamOrientation.apply` runs in each Dream's `onAttachedToWindow` and in each launcher and preview activity's `onCreate`, before the content view is set. From Android 11 a Dream's window belongs to the system's `DreamActivity`, so it calls `setRequestedOrientation` on it; on Android 10 and earlier it sets the `TYPE_DREAM` window's `screenOrientation` attribute instead (checked in the Android source only, not run on a device). The Chromecasts are landscape already and look as before. `task test-screensaver-orientation` runs the plain-Java `OrientationChoiceTest`.

Each app's shell-only settings provider offers the choice, and a change takes effect at the next Dream start:

| App | Authority | Setting ID |
|---|---|---|
| Aquarium | `org.worldfoundry.game.aquarium.settings` | `orientation` (schema 1, beside `tank`) |
| Seahorse Grid | `org.worldfoundry.seahorsegrid.settings` (`SeahorseSettingsProvider`) | `orientation` (schema 1, its only setting) |
| Planted Tank | `org.worldfoundry.plantedtank.settings` | `31.orientation` (schema 2: the adapter appends it to the settings actor, currently actor `31`) |
| WF Clocks | `org.worldfoundry.game.clocks.settings` (`ClocksSettingsProvider`) | `orientation` (schema 1, beside `clock`) |

```sh
task chromecast:screensaver-setting DEVICE=phone-pixel-8-pro SETTING_ID=orientation VALUE=landscape
task chromecast:screensaver-setting DEVICE=phone-pixel-8-pro SETTING_ID=31.orientation VALUE=follow-device  # Planted Tank
```

The coordinator side is not done yet: its Seahorse Grid application entry has no `settings_authority`, so the tray and `screensaver-setting` do not list the Seahorse Grid's orientation until it gets one.

## TV picker

Clocks and Aquarium share one launcher picker. Hold Up or Down to scroll, press Left or Right to page six rows, then tap OK to play. Where the footer offers Settings, hold OK for one second to open the entry form. Back closes a form, returns from a scene or exits the list. The app remembers the focused ID in `launcher-picker` preferences independently of the saved Dream choice.

The native `levelmenu::Menu` owns the cursor and the first visible row. The Android TV view only draws the current state. The host resolves entry editors by exported settings schema. Only a schema with a registered entry editor can open a form before launch. Binding a new registry calls `Host::close()`, which waits for all buttons to be released. Binding as the highlight moves would interrupt D-pad repeat.

To add a scene, keep the menu name and optional Dream label in the manifest and place a landscape engine screenshot at `src/<flavor>/assets/previews/<id>.webp` (up to 960 × 540). Use a clean frame without the HUD for release artwork. The flavor's `assets/picker.json` supplies colors and optional one-line descriptions keyed by ID. The asset audit checks the packaged bytes. Run `python3 -m pytest tests/test_tv_picker.py` for the presentation data and `task test-level-catalog` for the manifest parser.

## WF Clocks

**WF Clocks** (`org.worldfoundry.game.clocks`, flavor `clocks`) holds every World Foundry clock in one app and one `cd.iff`. The package was `org.worldfoundry.clocks` until 2026‑11‑22; a new `applicationId` is a new app to Android, so the old one stays installed until removed by hand, saved settings start fresh and the Dream must be selected again. Class names in `am start` are written in full (`org.worldfoundry.screensaver.ClocksActivity`), because a leading `.` resolves against the `applicationId`, not the code package. The roster is `wflevels/clocks-menu.manifest`: 19 clocks in the chooser order, from Minute Machine through Yule Lads' Cove, including the updated Anamorphic Shards and the in-development Corolla Gauge. Run `task clocks-regenerate` to rebuild the roster and bundle. `task clocks-check` compares outputs rebuilt from a committed ref; its archived input list must be updated for newly added levels before it can validate the full roster. Keep clock IDs stable; the index is the table-of-contents position, and saved Dream choices use IDs. Keep the manifest, chooser and packed table of contents in the same order and verify saved selections after reordering. `task clocks-bundle` packs the manifest with `shell-menu.fth` and its MENU chunk (`scripts/pack-clocks-bundle.py`, which stops naming any id with no built level), and `task build-clocks-apk` builds the Release APK for arm64-v8a and armeabi-v7a and checks both are in it. See [the Tide Harbour plan](../../docs/plans/2026-11-21-tide-harbour-clock.md), "The bundle and the chooser", and [the HOWTO](../../docs/howto/combine-levels-chooser-and-screensaver-launch.md).

- **Launcher** (`ClocksActivity`): with no extra it opens the engine's chooser (`TankPlayer.start(-1)`; the host leaves out the positional level). With one clock in the bundle the engine starts it directly, as it does for any one-entry menu. The remote drives the chooser: up and down move, OK (D-pad centre or gamepad A) picks; the shared `nativeKey` latch preserves short presses. Back closes settings first, returns from a clock to the chooser, or leaves the app from the chooser.
- **One clock directly**: `adb shell am start -n org.worldfoundry.game.clocks/org.worldfoundry.screensaver.ClocksActivity --es org.worldfoundry.screensaver.LEVEL minute_machine` (or `random`). An unknown id is logged and shown, and nothing starts. It is one run only; the saved choice is not changed. The launcher accepts remote keys; Back closes an open settings form first, then leaves the app (there is no chooser).
- **Dream** (`ClocksDreamService`): the saved clock, default `random`, resolved once per run; never the chooser, and it never forwards keys (any key wakes it).
- **Chooser test build**: from before the second clock, `task build-clocks-two-entry-apk` builds the same package with Minute Machine listed twice (throwaway manifest and bundle under `android/screensaver/build/clocks-two-entry/`, via `-PwfClocksManifest` and `-PwfClocksAssets`), so the chooser appears. It replaces the shipped app on a device; `task build-clocks-apk` rebuilds the shipped one.
- **Settings** (`ClocksSettingsProvider`, shell only): `getCapabilities`, `getClock`, and `setSetting` with `clock:<id>`, `clock:random` or `orientation:<value>`, plus the shared `getLevel` and `setSetting level:<id>` the chooser uses. Only the provider writes the saved choice (the chooser writes through it), so a preview never overwrites it. See [Choosing the screensaver](#choosing-the-screensaver).

## Planted Tank

**Planted Tank** (`org.worldfoundry.plantedtank`, flavor `planted`) is a third app: the planted tank on its own, plants only, growing from seedlings to a full canopy, shown for a while, then replaced by a new tank. See [the plan](../../docs/plans/2026-10-21-planted-tank-screensaver.md). Parameters are validated once in `PlantedConfig` and saved in the `planted` preferences by `PlantedSettings`:

| Key | Values | Default |
|---|---|---|
| `water` | `freshwater`, `saltwater`, `random` (aliases `fresh`, `salt`) | `random` |
| `seed` | whole number 0 to 2147483647 | random per tank |
| `speed` | 0.25, 0.5, 1, 2, 4, 8 (0 is rejected) | `1` |
| `hold` | seconds, 0 to 86400 | `120` |
| `age`, `textures`, `sway` | developer keys: 0 to 240 s, true or false, true or false | `0`, `true`, `true` |

On the shared TVs, use the coordinator for a launch-only override or to save a value for the Dream. IDs come from the installed app's settings actor and its OAD fields; currently `31.130` is Water type, `31.129` is Seed and `31.131` is Growth speed (`4` means 2×). Check the installed app's capabilities for current IDs. A rejected value changes nothing:

```sh
task chromecast:screensaver-show DEVICE=chromecast-test-01 OVERRIDES='{"31.130":"1","31.129":"713","31.131":"4"}'
task chromecast:screensaver-setting DEVICE=chromecast-test-01 SETTING_ID=31.130 VALUE=1
```

The provider also answers `getCapabilities`, `getSettings` and `resetSettings`. `getCapabilities` serves `assets/planted-settings.json` with saved values filled in. `scripts/gen-settings-capabilities.py` generates that schema-2 file from the actor's OAD during `build_planted()`, omitting the animal fields. The app adapter adds its `random` water policy, removes the unsupported Paused speed choice, and marks the derived Random seed on entry field read-only. It also appends the app-level [Orientation](#orientation) choice. Seed uses `random` as its unset value; previously saved seeds above the current maximum are clamped when read. The generated asset is gitignored, and the provider throws if it is missing. `task test-planted-screensaver` checks the provider metadata and runs `PlantedConfigTest` against a freshly generated asset.

Build and test with tasks, from the repo root: `task build-planted-level` (Blender container, then the bundle `wflevels/planted-screensaver-cd.iff` linked into the flavor), `task build-planted-apk` (runs the level build first, then `scripts/android-gradle.sh :screensaver:assemblePlantedRelease --offline` for arm64-v8a and armeabi-v7a; the Chromecasts need armeabi-v7a) and `task test-planted-screensaver` (the C++ container tests, the python tests and `PlantedConfigTest`). The APK is `android/screensaver/build/outputs/apk/planted/release/screensaver-planted-release.apk`. The coordinator also has a declarative package allowlist; its generic Settings reader uses the provider authority and schema, without app-specific field rules. See [the device coordinator guide](../../docs/device-coordinator.md#planted-tank-screensaver) and the plan.
