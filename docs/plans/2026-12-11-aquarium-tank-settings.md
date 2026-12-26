# Aquarium: a settings object for the seven tanks that have none

**TODO:** "Aquarium: a settings object for the seven tanks that have none" (T4).
**Decision (Will, 2026‑12‑11):** baseline plus species fields. Every tank offers Show framerate (global), Speed (Slow, Normal, Fast) and Caustics (only where the tank has the layer), plus one species field where the tank can use it: Population for Tiger Barbs and Blue Shrimp, Seed for Arowana, Betta and Lionfish where the layout is randomised, Palette for Discus (exists). Seasonal events joins a tank only with a researched, cited event; none is built here, so **no tank gets a Seasonal events field in this change**.
**Recipe:** [docs/level-building.md, "Adding a settings object to a level"](../level-building.md#adding-a-settings-object-to-a-level); pack HOWTO [section 5](../howto/combine-levels-chooser-and-screensaver-launch.md#5-give-every-level-settings-and-a-way-to-open-them). Model commit `53d7c718` (SeaStarsSettings).

## Step 0: which fields can really be wired

Read 2026‑12‑11 from each tank's generator, its exported `.lev` (both scripts) and its Forth sources. A field nothing reads is a dead form, so a field is kept only when a running script changes something the player sees.

| Tank (id) | Speed | Caustics | Species field | Fields shipped |
|---|---|---|---|---|
| Clownfish (`aquarium`) | **wired**: one time word, `fish-dt`, in both scripts (15 uses), and the Player writes `X/Y/ZSPEED` | **dropped**: camera `CausticStrength` 0, no caustic mesh; `wflevels/aquarium/aquarium.md` says "no caustics" | none in the decision | Speed |
| Blue Shrimp | **wired**: `sh-dt@` (15 uses), velocity written to `X/Y/ZSPEED` | **dropped**: strength 0, no layer | **Population wired**: 23 residents in disjoint authored lanes, no all-pairs scan, each posed by the Director, so a resident can be parked (hidden, skipped) | Speed, Population 0–23 |
| Betta | **wired**: `tk-dt@` (20 uses), Player writes `X/Y/ZSPEED` | **dropped** | **Seed dropped**: the layout is fixed at export (`aquarium_tanks/generate.py` imports `random` but never calls it) and nothing at run time is random | Speed |
| Lionfish | **wired**: `tk-dt@` (38 uses), and the goldfish auto-release clock | **dropped** | **Seed dropped**: fixed layout as above. The only random thing at run time is the goldfish auto-release interval (`gf-auto-draw`, a 15‑bit LCG from a constant seed): a feeding schedule, not a layout | Speed |
| Arowana | **wired**: `fish-dt` (16 uses); the Director integrates the body's position itself | **dropped** | **Seed dropped**: `aquarium_arowana/generate.py` imports `random` but never calls it; no run-time randomness | Speed |
| Tiger Barbs | **wired**: `fish-dt` (34 uses) feeds the school's `sch-set-dt` step | **dropped** | **Population wired**: 49 residents in `school.fth`; the follow, neighbour and pose loops are bounded by `sch-n`, so a live count bounds them and the rest are parked | Speed, Population 0–49 |
| Discus | **wired**: same school rig as Tiger Barbs | **dropped** | **Palette** exists and is applied by the C++ holder (`DiscusSettings::update`) | Palette, Speed (new) |

No tank has a caustics layer, so Caustics is dropped everywhere; adding the layer would change how every tank looks, which the decision did not ask for. Every tank keeps at least one wired field (Speed), so nothing here needs a new call from Will. Two possibilities are recorded for him, not built: a **Seed for the Lionfish's feeding schedule** (it would be honest, but it is not a layout), and **Caustics as a new look** for any tank (a visual change, best tried as a level setting on the TV).

Discus already had its type; the audit's `director MISSING` is fixed honestly by Speed, which its director reads with `property@`. Palette stays where it is (the holder's C++), because a director read of it would do nothing.

## Design

### What Speed means

Speed scales the tank's **script time**: Slow, Normal and Fast are 0.5, 1 and 2 times the authored speed, the ratios Sea Stars uses. Every one of these tanks keeps time through a single word (`fish-dt`, `sh-dt@`, `tk-dt@`) that reads `INDEXOF_DELTA_TIME`; its clamp stays as it is and the result is multiplied by the speed factor. Because the engine moves the Player from the velocity the script writes, the velocity is scaled at that one boundary too: multiplied on every write of `X/Y/ZSPEED`, divided on every read back. Together the two make an exact time warp of what the scripts drive (a body at speed *v* for script time *F·dt* covers what *F·v* covers in real time *dt*). Two kinds of `INDEXOF_DELTA_TIME` read are left on real time on purpose: the stall checks (`… .2 >`, a frame gap means the controller was paused), and the Dream drivers' rest pauses. At Normal the factor is exactly 1, so every value is bit-identical to today. The engine also clips a body's speed at its Max Air and Max Ground Speed, so those caps are doubled for Fast, except in Tiger Barbs: there the player's dart already touches the cap at Normal (the engine clips it), and doubling the cap moved the player 29 µm after the dart in the desktop check, while the old cap left the run identical to HEAD. Tiger Barbs keeps its cap, so at Fast its dart is clipped to it (`KEEP_CAPS` in `tank_settings.py`).

The Director polls the holder every frame (`property@`, one syscall) and writes the factor to one level-global cell; the Player reads that cell, where 0 (before the first poll) means 1.

```mermaid
flowchart LR
  H["&lt;Tank&gt;Settings holder<br/>(OAD + launch overrides + hold-A edits)"] -->|"property@ owner Speed"| P["Director: speed poll<br/>0,1,2 → 0.5,1,2"]
  P -->|"write-mailbox"| C["speed cell (level-global)"]
  C --> D1["Director time word<br/>dt × factor"]
  C --> D2["Player time word<br/>dt × factor"]
  C --> V["Player velocity boundary<br/>write × factor, read ÷ factor"]
  D1 --> A["fins, schools, residents, poses"]
  D2 --> M["steering, darts, timers"]
  V --> E["engine moves the Player"]
```

### What Population means

Population is the number of residents (the player's own animal always swims). The level still places the maximum, as Sea Stars does; the Director parks the residents beyond the count: it skips them in every loop that moves, follows or poses them, and hides them (scale 0.001). Parking the highest indices keeps the rest of the school unchanged; the Tiger Barbs' sizes are already a permutation of the index, so a smaller school keeps its mix of sizes. At the maximum (the default) every loop runs over exactly the same fish as today.

```mermaid
sequenceDiagram
  participant U as Hold-A form / phone
  participant R as Runtime properties
  participant D as Director (each frame)
  participant E as Engine actors
  U->>R: Population = 30
  D->>R: property@ owner Population
  R-->>D: 30 valid
  D->>E: residents 31..49: scale .001 (once, on the change)
  D->>D: follow / neighbour / pose loops run 1..30
  U->>R: Population = 49
  D->>E: residents 31..49: scale back (once)
```

### Where the code goes

- **Engine (pre-approved routine change):** six types appended to `objects.mac` after `IcelandVillageSettings`, in manifest order: `ClownfishSettings`, `BlueShrimpSettings`, `BettaSettings`, `LionfishSettings`, `ArowanaSettings`, `TigerBarbsSettings`; each a `.oas` (`settings.inc`, one sheet, `global_settings.inc` last), its `.oad` and `.ht`, and a trivial holder (`CanRender`/`CanUpdate` false). `DiscusSettings` gains Speed after Palette.
- **Generators:** one shared helper, `wflevels/aquarium_tanks/tank_settings.py`, places the holder (replacing the generic `LevelSettings`), reads the field indices from the catalog tool, writes the Forth words and applies the time and velocity rewrites. The rewrites are made on each tank's assembled script text, with an exact-count assertion for every pattern, so a changed Forth source stops the build instead of silently missing a site, and the shared Forth files (which Jellyfish, Planted, Sea Stars and the reefs also load) are not edited.
- **Rejected: one shared `TankSettings` type** for the Speed-only tanks. The phone registry and the launch overrides key a level's values by its holder's schema, so two tanks sharing one would carry one tank's values into the next (`tests/test_level_settings_registry.py` forbids two rows on one schema).
- **Rejected: an engine time scale** (the holder scales the level's `deltaTime`, physics included). It is one line and exact for everything, the camera too, but it is an engine change outside the pre-approved settings-holder scope, so it would need Will's permission; the Forth route follows the Sea Stars precedent.

## Mockups

The visible surface is the engine's generic hold-A form, which lists a holder's live fields; nothing about its drawing changes. The [form capture per tank](#verification) in the verification section shows the real form at defaults instead of a mockup.

## Verification

1. `python3 scripts/audit-level-settings.py --roster aquarium`: the `type`, `fields`, `level`, `director` and `test` columns read `yes` for the seven tanks (`phone` is the separate phone-assets item).

    ```
    aquarium                   ClownfishSettings      yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_blue_shrimp       BlueShrimpSettings     yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_betta             BettaSettings          yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_lionfish          LionfishSettings       yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_arowana           ArowanaSettings        yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_tiger_barbs       TigerBarbsSettings     yes      yes      yes      yes      MISSING  yes      hold A
    aquarium_discus            DiscusSettings         yes      yes      yes      yes      MISSING  yes      hold A
    ```
    Before this change the seven read `director MISSING` and six of them held `LevelSettings`. **PASS** (2026‑12‑11; `phone` is the separate item).
2. `scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_tank_settings.py`: fields, ranges, defaults and live flags per type; registry append order; trivial holders; `.oad` equals a fresh `oas2oad`; each level holds one holder whose actor index and field indices match what its director reads.

    ```
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_tank_settings.py tests/test_aquarium_tank_settings_levels.py
    50 passed in 6.82s
    ```
    The level checks are in `tests/test_aquarium_tank_settings_levels.py`. Related suites (`tests/test_aquarium_*.py`, global level settings, registry, tank dependencies, lionfish feeding): `6 failed, 428 passed, 10 skipped, 11 xfailed`; the six failures also fail at the base commit and are not this change (Balcony's "Off|On", the audit fixture's Mipmapping, four that need the generated screensaver levels). **PASS**
3. `scripts/in-linux-container.sh python3 tests/verify_aquarium_tank_settings_forth.py`: each tank's exported Director and Player load in the real zForth VM with `: property@ 178 sys ;`; Speed absent, Slow, Normal and Fast give factors 1, 0.5, 1 and 2, the time words return `dt × factor`, a Player tick writes velocities in that ratio, and Population parks exactly the residents beyond the count.

    ```
    $ scripts/in-linux-container.sh python3 tests/verify_aquarium_tank_settings_forth.py --against-dir /build/before
    aquarium: ok (holder ClownfishSettings actor 33; fields Speed 129)
    aquarium_blue_shrimp: ok (holder BlueShrimpSettings actor 160; fields Speed 129, Population 130)
    aquarium_betta: ok (holder BettaSettings actor 33; fields Speed 129)
    aquarium_lionfish: ok (holder LionfishSettings actor 32; fields Speed 129)
    aquarium_arowana: ok (holder ArowanaSettings actor 33; fields Speed 129)
    aquarium_tiger_barbs: ok (holder TigerBarbsSettings actor 70; fields Speed 129, Population 130)
    aquarium_discus: ok (holder DiscusSettings actor 50; fields Speed 130)
      aquarium_tiger_barbs Director: 0 frames moving, 16227 actor and deform writes compared
      ...
    7 tanks; 0 failures
    ```
    `--against-dir` holds HEAD's seven `.lev` (the container has no `.git`): with no holder answering, every actor write and every mailbox of the new scripts equals HEAD's for 24 frames with input. **PASS**
4. Desktop engine, linux-test container, Xvfb: each touched tank before (HEAD) and after, at defaults, the same frame: identical. Then Slow and Fast (and Population 0 and the maximum) visibly change the running tank.

    Traces are keyed by the simulated frame; `scripts/aquarium-settings-capture.py` waits for the engine to take each input before stepping (two HEAD runs of Clownfish and Discus: identical traces and shots). Player position, HEAD level against this change's, defaults (frames compared, first, worst difference, first differing frame), then the shots with the framerate overlay masked (its number is real time):
    ```
    aquarium (158, 3, 0.0, None            aquarium_blue_shrimp (158, 3, 0.0, None
    aquarium_betta (158, 3, 0.0, None      aquarium_lionfish (158, 3, 0.0, None
    aquarium_arowana (155, 6, 0.0, None    aquarium_tiger_barbs (159, 2, 0.0, None
    aquarium_discus (159, 2, 0.0, None
    every tank, frames 60 and 160: 0.00% pixels differ, bbox None
    except aquarium_lionfish: 12 and 4 pixels (max 21/255) inside the fish
    ```
    The Lionfish pixels come from the rebuild's re-cooked atlas, not from the settings: since `b7ebf8f5d` a one-room level cooks into the perm page, so its `Perm.tga` went from 512×256 to 512×272 and `Room0.tga` became an empty page. The first run doubled every player's speed cap; Tiger Barbs then drifted 29 µm after the dart, and a build with its old cap matched HEAD exactly, so Tiger Barbs keeps its cap (Design).

    Speed, path of the player over frames 10–50 (held right), Slow, Normal, Fast:
    ```
    aquarium             2.66  5.83  7.10   (10-22, before the wall: 0.74 1.48 3.55)
    aquarium_blue_shrimp 0.66  1.46  3.07
    aquarium_betta       0.68  1.53  3.23
    aquarium_lionfish    0.68  1.53  3.23
    aquarium_arowana     2.19  4.98 10.58
    aquarium_tiger_barbs 1.57  3.44  6.37   (10-22: 0.44 0.87 1.80)
    aquarium_discus      1.01  2.21  4.71
    speed cell at Slow / Fast: 0.5 / 2.0 in every tank
    ```
    Population (cell 10 and 0 for Tiger Barbs, 5 and 0 for Blue Shrimp) leaves that many residents: [![Tiger Barbs 49 and 10, Blue Shrimp 23 and 5](2026-12-11-aquarium-tank-settings/population-compare.png)](2026-12-11-aquarium-tank-settings/population-compare.png). **PASS**
5. `bash scripts/aquarium-levels.sh regenerate` on HEAD first: record which tanks' committed outputs drift without any change of ours; commit rebuilt bytes only for the tanks this change touches.

    Run once in the worktree with this change (2026‑12‑11, public Blender image). All five tanks this change does not touch came out different from their committed files, with no edit of ours in them:
    ```
    aquarium_jellyfish   .lvl 64124 -> 65620, Room0.tga 146 -> 18, both .iff
    aquarium_plants      .lev gains "Show framerate 1" (its generator sets it; the committed .lev was stale), .lvl, Perm/Room0 .ruv/.tga, both .iff
    aquarium_sea_stars   .lvl 68340 -> 69836, Room0.tga 524306 -> 18, Perm.ruv/Room0.ruv 60 -> 108, .iff.txt +4 lines, both .iff
    aquarium_thai_reef   .lvl 73320 -> 74816, .ruv, Room0.tga, .iff.txt, seven reef_*.iff meshes (Anime the same)
    ```
    Every `.lvl` grew by 1496 bytes (probably the global settings added since, such as Mipmapping); the empty `Room0.tga` is `b7ebf8f5d` (a one-room level cooks into the perm page). Those five tanks keep their committed bytes: they were restored before both bundles were packed, and the menu bundle holds HEAD's bytes of each. The seven touched tanks are committed with the drift (decided 2026‑12‑11). Tracing it is the TODO item "The committed Clocks levels no longer match what their sources build". **PASS** (drift recorded, nothing committed for the untouched tanks)
6. Device check (hold OK one second, expect the form): pending the phone-asset item; no device is used in this change.

    Run 2026‑12‑12 with the phone-asset item (`be3749333`), on cast1 with APK `bf9f64e8…` (installed by J‑d14c8d4278ef). The form itself was not opened; the check writes a saved value the way the phone does, through the coordinator's `screensaver-setting-set`, then starts the tank with `org.worldfoundry.screensaver.LEVEL`:

    ```
    J-35690068725a  setting-set tiger-barbs.population=10   failed: "setting is not offered by the installed app"
                    (the job asks the selected Dream's provider; Clocks was selected)
    J-b65daeddccf7  select AquariumDreamService             completed
    J-baff54bb567b  setting-set tiger-barbs.population=10   completed; provider readback 49 -> 10, 60 settings advertised
    J-bd081c1467f5  setting-set blue-shrimp.population=5    completed
    J-3fc81deee541  select ClocksDreamService               completed (Aquarium selected for 56 s)
    J-ae3cf517323b  check aquarium_tiger_barbs, 45 s        about 10 barbs at 38 s, 63.0 fps (default: about 49, 29.8 fps)
    J-b9b709593f75  check aquarium_blue_shrimp, 45 s        about 5 shrimp at 38 s (default: about 23)
    logcat: no FATAL, SIGSEGV or SIGABRT in either check
    restore: J-0ebccd96a1bb select Aquarium, J-eac5e902060e barbs 49, J-2d44a31bb9b9 shrimp 23, J-572e8def342f select Clocks
             (all four completed; readback barbs 49, shrimp 23)
    ```

    Evidence in `build/coordinator-artifacts/`: `cast1-phonesettings-tigerbarbs-pop10-38s.png`, `cast1-phonesettings-blueshrimp-pop5-38s.png` (against `cast1-tanksettings-tigerbarbs-38s.png` and `cast1-tanksettings-blueshrimp-38s.png` at the defaults), both logcats, the Tiger Barbs `wf.log`, and `cast1-phonesettings-barbs-pop10-setting.json` (the provider's readback). **PASS** for the saved-setting path; the hold-OK form was not opened on the device.

### Checklist

Filled in 2026‑12‑12, from the shared plan template's checklist.

- [x] ~~**Steps recorded.**~~ Steps 1 to 5 have raw output and PASS. Step 6 is PASS for the saved-setting path, but the hold-OK form was not opened (see **Not verified**).
- [x] ~~**Tests.**~~ Step 2 in the linux-test container: 50 passed. The phone-asset tests were rerun 2026‑12‑12 in the container (`test_level_settings_registry.py`, `test_jellyfish_settings.py`, `test_global_level_settings.py`, `test_sea_stars_settings.py`): `2 failed, 179 passed in 77.42s`. Both failures are baseline failures (next line). `LevelOverridesTest.java` ran in the APK build.
- [x] ~~**Regression guard.**~~ n/a: this adds a feature and fixes no reported bug. The coordinator limit found on the way has a TODO item with its own regression test (next to last line).
- [x] ~~**Baseline failures.**~~ Six failures in the related suites also fail at the base commit (step 2): Balcony's "Off|On", the audit fixture's Mipmapping, and four that need the generated screensaver levels. Today's two (`test_the_audit_finds_the_field_in_a_built_level_and_reports_its_absence` and `test_no_settings_holder_declares_an_on_off_setting_as_off_on_radio_buttons`) are among them.
- [x] ~~**Generated files fresh.**~~ `python3 scripts/gen-aquarium-settings-assets.py --check` exits 0 (2026‑12‑12). The level drift without our change is recorded in step 5 and filed as "The committed Clocks levels no longer match what their sources build".
- [x] ~~**Real target.**~~ cast1 ran APK `bf9f64e8…`, installed by J‑d14c8d4278ef without selecting its Dream. The saved settings were written through the coordinator, and both tanks were started with the `LEVEL` extra (J‑ae3cf517323b and J‑b9b709593f75).
- [x] ~~**Before and after evidence.**~~ The screenshots are in `build/coordinator-artifacts/`, taken at 38&nbsp;s with defaults (`cast1-tanksettings-*-38s.png`) and with the saved values (`cast1-phonesettings-*-38s.png`). The desktop comparison is in step 4 (`population-compare.png`).
- [x] ~~**Shared state restored.**~~ Readback shows Tiger Barbs 49 and Blue Shrimp 23 (`cast1-phonesettings-restore-setting.json`). `cast1-phonesettings-screensaver-after.json` shows the Clocks Dream selected, `activate_on_sleep` 1 and `stay_on_while_plugged_in` 0, never 3. Aquarium was the selected Dream for 56&nbsp;s while the values were written, and again while they were restored.
- [x] ~~**Docs.**~~ The HOWTO's settings table ([combine levels, chooser and screensaver launch](../howto/combine-levels-chooser-and-screensaver-launch.md)) lists each tank's holder and fields (`be3749333`).
- [x] ~~**TODO.**~~ "Phone settings assets for the levels that have a type" is in Done with this plan's link, and the launcher-shell item's Aquarium `LEVEL` extra is struck through (`7c3d9141c`). The coordinator item "`screensaver-setting-set` can write only the selected Dream's settings" is in `~/chromecast-coordinator/TODO.md`.
- [x] ~~**Commits.**~~ `4e94caa7a`, `629791fbe`, `be3749333` and `7c3d9141c` are pushed to `2026-new-level`. Files with other people's changes were committed with the blob method, after checking `git diff --cached`.
- [x] ~~**Cleanup.**~~ The agent worktree and its local branch are removed. `origin/aquarium-tank-settings` (`42f43e40c`, superseded WIP) was deleted 2026‑12‑12 by the coordinating session with `git push origin --delete aquarium-tank-settings`. Will had said "delete if not needed", and every file the branch added is on `2026-new-level` in a later form. `git ls-remote --heads origin aquarium-tank-settings` prints nothing.

**Not verified:**

- **The hold-OK form on the device.** Holding OK for a second has not been checked to open the form, and no value has been entered through the form; a check on cast1 with remote input would cover both.
- **An override line in `wf.log`.** None appears for Population. The values were judged by counting fish against the default screenshots. A log line written when an override is read would make that check mechanical.
- **Population at its maximum on the device.** This was checked only on the desktop (step 4).

## Settings IDs checked again, 2026‑12‑26

On 2026‑12‑22 every field ID after the inherited ones moved up by three (129 became 132), and the phone assets lagged behind the levels. `041b80961` and `3f8326f66` rebuilt both the same evening. This checks the result, on the desktop only.

| Check | Result |
|---|---|
| `gen-aquarium-settings-assets.py --check` | exit 0, no stale asset |
| `test_level_settings_registry.py`, with the Sea Stars and Jellyfish settings tests | 43 passed |
| The tank settings, level, capability and Thai Reef tests, with the registry again | 114 passed |
| `verify_aquarium_tank_settings_forth.py`: scripts read the fields by ID | 7 tanks, 0 failures |
| All 14 levels compiled again from their committed `.lev` | The same bytes as the level inside each `-standalone.iff` |
| All 14 started at the defaults, 40 frames each | All ran |
| All 14 started with every phone setting changed | No value refused; 13 ran, **Jellyfish crashed** (below) |

The levels were compiled with the light descriptor from before the [engine lamps](2026-12-25-engine-lighting.md). With today's, each Light actor gains 44 bytes, so a fresh rebuild no longer equals the committed levels until they are next regenerated. The settings IDs do not move.

Saved values reach the right rows, and a start without them shows the defaults. Left: defaults; right: every setting changed, sent the way the phone's saved values are sent.

<img src="2026-12-11-aquarium-tank-settings/saved-values-2026-12-26.png" width="700" alt="The settings forms of Sea Stars, Thai Reef and Tiger Barbs, at the defaults and with every value changed">

**Jellyfish crashes above 12 companions**, and did before this check too. The slider went to 50. The cause is the engine's fixed queue for see-through triangles, not the IDs: see the [level README](../../wflevels/aquarium_jellyfish/README.md).

**Fixed 2026‑12‑27: the Companions slider stops at 12.** No engine change was needed. Every jellyfish is 614 see‑through triangles, so 12 companions and the original draw 7,982 of the 8,192 the engine queues, and in October cast1 managed only 33 fps with 15 companions and 17 fps with 30. Checked on the desktop, 40 frames each:

| Check | Result |
|---|---|
| Jellyfish with 12 companions, and with every setting at its maximum, debug and release | Ran |
| Jellyfish started with a saved 13 or 50, debug and release | Value refused, the tank ran with its default of 5 |
| The other 13 tanks with every setting at its maximum, then at its minimum, debug | All 26 ran |
| `test_jellyfish_settings.py`, with a new test that the most companions fit the queue | Failed on 0 to 50, passes on 0 to 12 |
| `test-codegen`, and `gen-aquarium-settings-assets.py --check` | Pass; only the Companions row changed, and its ID is still 134 |

Not run on a Chromecast.

**Not verified:** nothing was run on a Chromecast, phone or tablet, so saving and resetting on the phone itself was covered only by the plain‑Java test.
