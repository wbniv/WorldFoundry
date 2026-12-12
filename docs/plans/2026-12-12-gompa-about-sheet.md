# Cloudgate Gompa: an About sheet in the level's settings

**Status:** done 2026‑12‑12, every phase verified on cast1 and the Pixel; see [Results](#results) for what was verified and what was not · **Decisions so far:** Will (2026‑12‑12): add an About page to the mountain village's settings with its name, its version number and a small version of some concept artwork; the TV form gets an image row (an engine change, approved), and the artwork is **not an independent file**: it lives in the level's own chunks · **Level:** `monastery_village` (Cloudgate Gompa; "the mountain village" in Will's words, the prayer-flag village) · **Mockups:** [TV](2026-12-12-gompa-about-sheet/about-tv.html) · [phone](2026-12-12-gompa-about-sheet/about-phone.html)

[![The real About sheet, captured from the engine](2026-12-12-gompa-about-sheet/about-real.png)](2026-12-12-gompa-about-sheet/about-real.png)
The capture above is the real engine on the built Gompa (`tests/capture_gompa_about_sheet.py`, 1920 × 1080, Xvfb in the container); re-captured 2026‑12‑12 on the engine after the slider-steps merge, it is pixel-identical. Below it, the touch form's About sheet as the engine's own touch layout draws it (`tests/capture_gompa_about_touch.py`, a Pixel 8 Pro held sideways, 2244 × 1008 at density 2.25); the desktop engine never turns the touch form on, so this is the layout's draw list painted into a PNG, not a GL frame. The mockups after them were the target.

[![The touch form's About sheet, drawn by the engine's touch layout](2026-12-12-gompa-about-sheet/about-touch-real.png)](2026-12-12-gompa-about-sheet/about-touch-real.png)

[![About sheet on the TV, mockup](2026-12-12-gompa-about-sheet/about-tv.png)](2026-12-12-gompa-about-sheet/about-tv.html)
[![About sheet on the phone](2026-12-12-gompa-about-sheet/about-phone.png)](2026-12-12-gompa-about-sheet/about-phone.html)

## What the sheet shows

A last sheet, **About**, after Display, in the TV form's rail and the phone form's tabs. Three read-only rows, drawn as plain information with **no padlock** (Will, 2026‑12‑12: "a padlock???"):

| Row | Value | Source |
|---|---|---|
| Name | Cloudgate Gompa | the settings holder's `Editor Label`, already in the level |
| Version | 1.0.0 | `VERSION` in `wflevels/monastery_village/generate.py` (Will chose a per-level version in the level's source; no level has one today). Bump it when the level changes |
| Artwork | the bridge concept art, 256 × 144 | cut from [`bridge-view.png`](2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png) at export |

The sheet is appended after `global_settings.inc`, so no existing field id moves and a level built earlier keeps working; it lacks the sheet until rebuilt.

## Where the artwork lives (decided 2026‑12‑12, phase 1)

**Inside the level, never a loose file** (Will, 2026‑12‑12). The card is one **`ABUT` chunk** appended to the standalone level after its other payloads, sector-aligned, and found through a 12-byte locator (`'ABUT'`, offset, length) in the RAM sector's padding. This is the mechanism the indexed palettes (`IPLT`, `scripts/attach_indexed_palette.py`) and the glyph catalog (`DLOG`) already use: every existing byte offset stays put, the level length grows by whole sectors, and an engine that does not know `ABUT` skips the locator. It travels in the standalone level and in `cd.iff` with the level's other chunks. It is read once at load, after the level's assets, so PERM's single forward read is untouched.

Payload (little endian): `u16` version 1, `u16` format 1 (RGB, 3 bytes a pixel), `u16` width, `u16` height, `u8` name length, `u8` version length, the name and the version as UTF‑8, zero padding to a multiple of 4, then the pixels. 256 × 144 is 110 592 bytes, 54 sectors with the header.

**One field, three rows.** The OAD catalog carries numbers, not string defaults, so the name and the version cannot be OAD fields. The sheet is one field, `About`, with the new show-as **`SHOW_AS_ABOUT` (14)**, an `Int32` that is never live and so always read-only. The engine draws its three rows (Name, Version, Artwork) from the chunk, and the phone asset lists it as one read-only entry of type `about`. (13 is taken: the legacy `xml.s` uses it for object references.)

**One function, two users.** `scripts/about_art.py` cuts the thumbnail (centre crop to 16:9, then resize), packs and attaches the chunk, and reads it back; the mockup builder imports the same cut, so the mockup and the level show the same pixels. `python3 scripts/about_art.py LEVEL ART OUT --name … --version …` attaches a card to a built level.

## Implementation phases

1. ~~**Chunk and field:**~~ done 2026‑12‑12: the chunk and `scripts/about_art.py`, `SHOW_AS_ABOUT` in `oad.h`, `iff.s` and `oas2oad`, the phone asset's `about` entry, and `tests/test_about_art.py` (9 tests). No engine drawing code touched.
2. ~~**Forms:**~~ engine side done 2026‑12‑12: `engine/about_card.h` (parse, the active card, the picture as runs of one colour); `level.cc` reads the `ABUT` locator beside `IPLT`; a new `Control::About` in `runtime_property_presentation.hpp`; the TV form draws Name, Version and a 384 × 216 picture (128 × 72 cells, one rectangle a run); the touch form draws name, version and a 96 × 54 picture in its one row. A damaged card logs `ABOUT_CARD invalid …` and the sheet shows without it. Tests: `tests/test_about_card_cpp.py` (C++ reads what `about_art.py` writes) and the About case in `tests/test_runtime_property_presentation.py`; the engine builds in the container. ~~Still to do: a desktop capture of the real sheet~~ done: `about-real.png` (TV form, phase 3) and `about-touch-real.png` (touch form, 2026‑12‑12, `tests/capture_gompa_about_touch.py` over `tests/about_touch_capture.cpp`), both at the top of this page.
3. ~~**Gompa:**~~ done 2026‑12‑12: `wfsource/source/oas/about_settings.inc` (the About sheet, last, `SHOW_AS_ABOUT`, never live) included by `monasterysettings.oas`; `monasterysettings.oad` and `.ht` regenerated; `wflevels/monastery_village/about.py` holds `NAME`, `VERSION = '1.0.0'` and the art and attaches the card; `build.sh` runs it after the palette table; the level was rebuilt in the Blender container and carries one `IPLT` and one `ABUT`; the phone asset lists `About` (id 153) as a read-only `about` entry; `tests/test_gompa_about.py`. The capture shows Name, Version and the thumbnail on the real sheet, with no padlock and the form paused. **Found, triaged 2026‑12‑12:** (a) the rebuild moved four phone-asset ids, not three: `Waterfall streaks` 147 → 146, `Simplified waterfall` 148 → 147, `Show framerate` 150 → 149, and the level's own `Mipmapping test` (146) became the global `Mipmapping` (151). The cause is `b7620040b` (2026‑12‑06), which moved Mipmapping from `monasterysettings.oas` to `global_settings.inc` without rebuilding the Gompa; this rebuild was the first since, so it only caught the outputs up. Not a regression: saved choices and launch overrides are keyed by the field's key (`LevelSettings` prefs, `wfprops::LaunchOverrides`), never its id, and no APK shipped the Gompa's phone asset before `fe02f19d5`. Left as is. (b) The phone asset is in the clocks APK since `fe02f19d5`; the audit shows the Gompa complete. (c) **Caused by this work, fixed:** the rebuild ran a plain `build.sh`, without `WF_ROTATION_TIMER=1`, so the committed standalone and the bundle packed from it had no rotation timer and `check-screensaver-apk-assets.py` refused the APK. Rebuilt with `scripts/clocks-levels.sh update monastery_village` and repacked (`22ffaab59`); `tests/test_rotation_timer.py` now checks every committed clock and the bundle.
4. ~~**Pack and device:**~~ done 2026‑12‑12: build the clocks pack, cast1 check that the form opens and the About sheet shows (a look, not a measurement), and that load time and level size are unchanged within noise. The pack was rebuilt with the rotation timer (`22ffaab59`), the APK `848e7480…` passed `check-screensaver-apk-assets.py` and is on cast1 and the Pixel; both show the sheet (the Pixel's touch form through injected touches, J‑3674c173c0d9). Load time and level size are **not** unchanged, for a reason outside this work: see [Results](#results).

## Tests

Field order unchanged for every existing id; the version string equals `VERSION`; the thumbnail chunk decodes to 256 × 144 and matches the source art; an unrelated level without the chunk opens its form with no About sheet; the sheet is read-only on both forms.

## Risks and open questions

- Which chunk, and whether it belongs in PERM or beside the settings object (phase 1).
- 110 kB is small beside Gompa's permanent page; it is counted in the perm budget.
- Whether other villages get an About sheet at once; the HOWTO now makes it standard for new villages, existing ones adopt it when next rebuilt.
- **Rebuilding a packed level drops its rotation timer unless it goes through `scripts/clocks-levels.sh`** (met 2026‑12‑12). The village HOWTO's Bundle step now says so, and `tests/test_rotation_timer.py` fails on any committed clock without the timer.

## Verification

Steps written 2026‑12‑12 from the Tests section and phase 4; run the same day. Containers for every test; cast1 and the Pixel through the coordinator.

1. The About tests and the presentation test pass in the container.

    ```
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_about_art.py tests/test_about_card_cpp.py tests/test_gompa_about.py tests/test_runtime_property_presentation.py
    .................................                                        [100%]
    33 passed in 80.92s (0:01:20)
    ```

    PASS.
2. The clocks settings audit lists the Gompa complete.

    ```
    $ scripts/in-linux-container.sh python3 scripts/audit-level-settings.py --roster clocks
    monastery_village          MonasterySettings      yes      yes      yes      yes      yes      yes      hold A + phone
    19 levels audited, 13 without a complete settings object
    (exit 0)
    ```

    PASS for the Gompa (the 13 incomplete levels are other clocks without phone assets).
3. The real TV form shows the sheet on the desktop.

    ```
    $ scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1920x1080x24" python3 tests/capture_gompa_about_sheet.py --binary /build/wf-game/src/engine/wf_game --level <HEAD's standalone> --out about-tv.png
    captured /build/gompa-about/about-tv.png
    diff bbox against about-real.png: None
    ```

    PASS, pixel-identical to `about-real.png`. The script now presses keys frame by frame (a key is held until a screenshot shows it was seen): its 1.2&nbsp;s wall-clock hold never opened the form on a loaded host at 1.6&nbsp;fps.
4. The touch form shows the sheet (desktop, the engine's touch layout).

    ```
    $ scripts/in-linux-container.sh python3 tests/capture_gompa_about_touch.py --level <HEAD's standalone> --out about-touch.png
    sections: [Cloudgate Gompa] [Display] [About]
    about row: field 153, 1192 rects, 134 glyph quads, card Cloudgate Gompa 1.0.0
    about_touch_capture: ok
    ```

    PASS: `about-touch-real.png`, no padlock, name, version and picture.
5. The Clocks APK carries the bundle, stored, with every rotation timer.

    ```
    $ python3 scripts/check-screensaver-apk-assets.py clocks screensaver-clocks-release.apk     (before the fix, bundle of fe02f19d5)
    ValueError: rotation timer missing from monastery_village-standalone.iff
    $ python3 scripts/check-screensaver-apk-assets.py clocks screensaver-clocks-release.apk     (after 22ffaab59)
    verified clocks APK bundle, roster and loading art (4 entries), level bundles stored: …/screensaver-clocks-release.apk
    848e7480cd9bc04864150437c13c7579823570f1ffaebf4431f07c0dffa9b67f
    ```

    FAIL before, PASS after.
6. cast1: the form opens and the About sheet shows Name, Version and the picture.

    ```
    J-2a89e06e5809: completed   (menu → Cloudgate Gompa 17/19 → hold OK 2 s → Left → Down → Down)
    ```

    PASS: [cast1 evidence](../diagnostics/gompa-about-cast1-2026-12-12/README.md), `about.png`.
7. cast1: load time and level size unchanged within noise against the previous Gompa.

    ```
    loading: start → presented   before 2.189 s (7 assets)   now 7.426 s and 7.924 s (13 assets)
    standalone                   before 37 324 800 bytes     now 55 906 304 bytes (ABUT card 113 904)
    ```

    FAIL as written, not caused by this work: the growth is the 2026‑12‑06 mipmapped texture pages (PERM 33.7 → 51.9&nbsp;MB) that the phase 3 rebuild carried in. See Results.
8. The Pixel: the touch form shows the sheet.

    ```
    J-3674c173c0d9: completed   (touch session: drag the menu, tap Cloudgate Gompa, Settings, About, Cancel)
    apk-installations.json: before 848e7480…, action reuse, exact-match
    ```

    PASS: the About tab shows "Cloudgate Gompa  1.0.0" and the picture, no padlock, the same layout as `about-touch-real.png`. The Dream selection and settings read back unchanged. [Pixel evidence](../diagnostics/gompa-about-cast1-2026-12-12/README.md#the-phones-touch-form-on-the-pixel-j3674c173c0d9-pass).

### Checklist

- [x] **Steps recorded.** Steps 1 to 8 have output and PASS/FAIL.
- [x] **Tests.** `tests/test_gompa_about.py` gained the touch-form test and now fails when the committed level lacks the card (it skipped before); `tests/test_rotation_timer.py` gained the committed-clocks test. 33 passed (step 1).
- [x] **Regression guard.** `test_committed_clocks_levels_and_bundle_carry_the_rotation_timer` failed on HEAD's bundle (`rotation timer missing from monastery_village-standalone.iff`) and passes on `22ffaab59`'s level and bundle. In the shared tree it fails today on another session's uncommitted Yule Lads' Cove rebuild, the same mistake.
- [x] **Baseline failures.** None in the About tests. The audit's 13 incomplete clocks predate this work.
- [x] **Generated files fresh.** The Gompa was rebuilt with `scripts/clocks-levels.sh update monastery_village`; `actor-map.json`, `settings-capabilities.json` and the `.lev` came out byte-identical to HEAD, and the standalone matched an independent rebuild byte for byte. `task clocks-check` was not run (it rebuilds all 19 clocks).
- [x] **Real target.** cast1 J‑2a89e06e5809; installs J‑1a34fe4f267c (cast1), J‑c68dfcbdbd97 (Pixel).
- [x] **Before and after evidence.** `about-real.png`, `about-touch-real.png`, the cast1 captures; the APK check before and after (step 5).
- [x] **Shared state restored.** Check jobs restore the foreground; no setting or selection was changed. cast1 and the Pixel now run APK `848e7480…`, the newest Clocks build.
- [x] **Docs.** This plan; the village HOWTO's Bundle step. The HOWTOs' About paragraphs are another session's uncommitted text and were left alone.
- [x] **TODO.** Moved to Done after the Pixel check (step 8).
- [x] **Commits.** `22ffaab59` and the docs and tests commit after it; only my hunks staged.
- [x] **Cleanup.** The `gompa-about-deploy` worktree is removed once the commits are pushed.

**Not verified:** a second, cached launch on cast1; FPS was read off the captures, not profiled.

## Results

- **Phase 2's leftover (desktop capture):** done. The TV capture re-run on HEAD's engine is pixel-identical to `about-real.png`. The touch form cannot be captured from the desktop engine without an engine change, so `tests/about_touch_capture.cpp` runs the engine's touch layout over the Gompa's real OAD catalog and About card and `tests/capture_gompa_about_touch.py` paints its draw list.
- **Phase 3's "found, not mine":** the id shift is real, four ids not three, and comes from `b7620040b` (2026‑12‑06), not this work. It is harmless because nothing keys saved values by id. The same rebuild did break something: it dropped the Dream's rotation timer, and the APK check refused the pack. Fixed in `22ffaab59`.
- **Phase 4:** APK `848e7480…` passes the asset check. It is installed on cast1 and the Pixel, and both show Name, Version and the picture on the About sheet (cast1's TV form, the Pixel's touch form). Load time is about 3.4 times the documented Gompa (7.4 to 7.9&nbsp;s against 2.19&nbsp;s) and the level is 18.6&nbsp;MB larger. The About card is 0.11&nbsp;MB of that. The rest is the production-mipmapping texture pages from 2026‑12‑06, which the plan for that work deploys only after every level in the bundle is tested. Whether this Gompa should stay in the shipped pack before that sweep finishes is a decision for Will.
