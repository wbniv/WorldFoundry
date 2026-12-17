# Touch controls over story cards (Android phones)

**Status (2026‑12‑17):** implemented and merged (`17ef73174` is on `2026-new-level`); the Pixel check is partial (`2c2b45c30`: card open PASS, the taps NOT RUN), so on-device confirmation of the rest is still pending.
**Asked by:** Will, 2026‑11‑01.
**Evidence:** finding-your-way `docs/diagnostics/v0.11-arm64-pixel-2026-10-31/README.md` and its `pixel-temple.png` (Pixel 8 Pro, v0.11, landscape surface 2244×1008). With a card open, the touch joystick covers `SELECT: continue` and the D, B, C, A block sits over the bottom-right of the card.

## Problem

A story card (the bitmap-text reader in `game/bitmap_presenter.cc`) is a full-screen opaque backdrop with a heading, a paged body and a controls line. On a phone, `AndroidSwapBuffers()` then draws the touch HUD (`WFAndroidDrawHUD()` in `gfx/gl/android_window.cc`) on top of every frame, card or not. The HUD's joystick and its A to D block therefore cover card text. The body is paged to fill the space down to the controls line, so on a full page the last body lines run under the button block as well.

There is a second, input-side defect: the joystick stays live under the card, and `LEFT` closes the card, so a thumb resting where the (covered) joystick is can close the card the player is reading.

## How the engine knows a card is open

`bitmaptext::Presenter::Draw()` reads the reader's beat mailbox (`_catalog.Binding(0)`) every frame. A beat of 0 means no card: it draws only the world signs and returns. Any other beat draws the opaque card. That branch is the one reliable "card open" signal; nothing else in the engine draws or knows about the card. It is level-owned (the presenter lives as long as the level), so the destructor must clear the signal when the level goes away.

```mermaid
flowchart TD
    A["Level script writes the beat mailbox<br/>(A = Select near First Love)"] --> B["Level render<br/>Presenter::Draw(mailboxes, w, h)"]
    B -->|beat == 0| C["draw world signs<br/>gReaderOpen = false"]
    B -->|beat != 0| D["draw opaque card<br/>gReaderOpen = true"]
    C --> E["bitmaptext::ReaderOpen()"]
    D --> E
    E --> F["native_app_entry.cc TouchLayout(w, h)<br/>layout = androidtouch::layout(...)<br/>if ReaderOpen: androidtouch::reading(layout)"]
    F --> G["Input: RecomputeTouchState<br/>State::update / hit skip the stick, B, D"]
    F --> H["WFAndroidTouchLayout (exported)"]
    H --> I["AndroidSwapBuffers<br/>WFAndroidDrawHUD()"]
    I -->|layout.stick == false| J["skip joystick discs<br/>skip B, D<br/>A, C drawn dimmed"]
    I -->|layout.stick == true| K["joystick + A B C D as before"]
```

Input and drawing both go through the one `TouchLayout()`, so what is hit-testable is always exactly what is drawn.

## Options weighed

| Option | Clears the text | Keeps select and close by touch | Cost |
| --- | --- | --- | --- |
| **Hide joystick, B, D; keep A, C (recommended)** | joystick and B/D area fully; A/C still sit over the bottom-right corner of a full page | yes | small: one flag, one layout filter |
| Hide every control | fully | **no**: a card could only be closed with hardware keys | small, but loses the brief's hard requirement |
| Dim every control | no: text shows through but glyphs still collide | yes | trivial |
| Wrap the card body clear of the controls | fully | yes | crosses `game/` into the hal touch geometry, changes pagination per platform and per inset; a design change to the reader |
| **Recommended + dim A and C while a card is open (chosen)** | as recommended, and a body line under A/C stays readable through the lighter fill | yes | one alpha choice in the HUD |

**Chosen:** hide the joystick, B and D (drawing *and* hit-test) while a card is open; keep A and C visible and working, and draw them with a lighter fill (0.30 instead of 0.55) and a lighter label so the corner of a full page reads through them. Wrapping the body clear of the controls is the only option that clears the text completely; it is left as a follow-up because it would make the reader depend on phone-control geometry.

Consequences, stated so they are visible:

- While a card is open, `UP / DOWN: text size` and `LEFT: close` are not available by touch (the joystick is hidden). `C` still closes and `A` still continues; hardware keys and the TV remote are unchanged.
- A finger already holding the joystick, B or D when a card opens is released on the next touch event (its owner is dropped), so a resting thumb cannot keep sending `LEFT`. A finger on A or C keeps it.
- Nothing changes when no card is open, on TV (the HUD is already off there), or for the settings modal (it already hides the HUD).

## Mockups

Real states on a 1440×900 canvas; each thumbnail links to the live HTML.

| State | Mockup |
| --- | --- |
| Card closed, every control visible (unchanged) | [![Card closed](2026-11-01-touch-controls-over-cards/card-closed.png)](2026-11-01-touch-controls-over-cards/card-closed.html) |
| Card open, **before**: joystick over `SELECT: continue`, D B C A over the last lines | [![Card open before](2026-11-01-touch-controls-over-cards/card-open-before.png)](2026-11-01-touch-controls-over-cards/card-open-before.html) |
| Card open, **after**: joystick, B, D gone; A and C kept, dimmed | [![Card open after](2026-11-01-touch-controls-over-cards/card-open-after.png)](2026-11-01-touch-controls-over-cards/card-open-after.html) |
| Short phone 1600×720, card open, before | [![Short phone before](2026-11-01-touch-controls-over-cards/card-open-short-phone-before.png)](2026-11-01-touch-controls-over-cards/card-open-short-phone-before.html) |
| Short phone 1600×720, card open, after | [![Short phone after](2026-11-01-touch-controls-over-cards/card-open-short-phone.png)](2026-11-01-touch-controls-over-cards/card-open-short-phone.html) |

## Changes

1. `wfsource/source/hal/android/touch_controls.h`: `Layout` gains `stick` (joystick shown and live) and `shown` (mask of shown buttons), both defaulting to everything. `reading(Layout)` returns the card-open layout (`stick=false`, `shown=A|C`). `inStick`, `hit` and `State::update` honour them; `update` drops the owner of any control that is hidden.
2. `wfsource/source/game/bitmap_presenter.{hp,cc}`: `bitmaptext::ReaderOpen()`, set by `Presenter::Draw()` from the beat, cleared by the destructor.
3. `wfsource/source/hal/android/native_app_entry.cc`: `TouchLayout()` applies `androidtouch::reading()` while `bitmaptext::ReaderOpen()`.
4. `wfsource/source/gfx/gl/android_window.cc`: `WFAndroidDrawHUD()` skips the joystick when `!layout.stick`, skips buttons not in `layout.shown`, and dims A and C while reading.
5. `tests/android_touch_controls_test.cc` gains the card-open checks, and `CMakeLists.txt` registers it as the CTest `android_touch_controls` (it was not built by anything before).

## Verification

Run 2026‑11‑01 in the worktree, build trees under `~/.cache` (Linux Debug `-DWF_ASAN=OFF`; Android NDK r26c, `RelWithDebInfo`, `android-21`), removed afterwards.

1. Build and run the touch-control test through CTest: `cmake --build <build> --target android_touch_controls_test && ctest --test-dir <build> -R android_touch_controls --output-on-failure`

    ```text
    10: PASS: 182 Android touch control behavior checks
    1/1 Test #10: android_touch_controls ...........   Passed    0.01 sec
    ```

    **PASS**

2. The new checks fail without the fix: revert only `touch_controls.h` to `origin/2026-new-level`, rebuild; the test must fail to compile or fail its assertions.

    ```text
    # original header:
    tests/android_touch_controls_test.cc:65:23: error: 'reading' was not declared in this scope
    tests/android_touch_controls_test.cc:66:14: error: 'struct androidtouch::Layout' has no member named 'stick'
    # original behaviour with the new names stubbed in (shown() always true, hit/update unchanged):
    tct_stub: tests/android_touch_controls_test.cc:73: int main(): Assertion `shown(card,c)==kept' failed.
    rc=134
    ```

    **PASS** (fails both ways without the fix)

3. Full engine CTest suite passes: `ctest --test-dir <build> --output-on-failure`

    ```text
    93% tests passed, 3 tests failed out of 45
    The following tests FAILED:
    	  3 - deformer_golden (Failed)
    	 15 - cross_room_teleports_mutation (Failed)            gl teleport
    	 26 - opaque_material_programs (Failed)                 gl
    # the same three on origin/2026-new-level (this change stashed, same build tree):
    1/3 Test  #3: deformer_golden ..................***Failed    0.55 sec
    2/3 Test #14: cross_room_teleports_mutation ....   Passed    7.92 sec
    3/3 Test #25: opaque_material_programs .........***Failed    0.28 sec
    # with this change, serially, three times:
    2/2 Test #15: cross_room_teleports_mutation ....   Passed    7.87 sec
    2/2 Test #15: cross_room_teleports_mutation ....   Passed    8.38 sec
    2/2 Test #15: cross_room_teleports_mutation ....   Passed    7.81 sec
    ```

    **PASS with known failures:** `deformer_golden` (`atlas U outside bound texture: 319.84`, `gfx/material.cc:366`) and `opaque_material_programs` fail identically on the base branch. `cross_room_teleports_mutation` failed once under `ctest -j4` with `assert client.wait_for(... 'paused', timeout=5)` (`tests/verify_cross_room_teleports.py:85`), a 5 s wait while GL tests ran alongside it; it passes on the base and three times serially with the change.

4. Android libraries compile and link for `arm64-v8a` and `armeabi-v7a`.

    ```text
    arm64-v8a configure=0
    arm64-v8a build=0
    libwf_game.so: ELF 64-bit LSB shared object, ARM aarch64, version 1 (SYSV), dynamically linked, for Android 21, built by NDK r26c (11394342)
    armeabi-v7a configure=0
    armeabi-v7a build=0
    libwf_game.so: ELF 32-bit LSB shared object, ARM, EABI5 version 1 (SYSV), dynamically linked, for Android 21, built by NDK r26c (11394342)
    arm64-v8a: warnings in touched files: 0
    armeabi-v7a: warnings in touched files: 0
    ```

    **PASS** (`gfx/display.cc` carries `android_window.cc`; `native_app_entry.cc` and `bitmap_presenter.cc` compiled in both)

5. On a phone (not done here; Will's Pixel is off limits): open a card, see the joystick, B and D gone and A, C dimmed; A continues, C closes; close the card and the full HUD returns.

    Run 2026‑11‑01 on Will's Pixel 8 Pro (approved by Will that day) through the coordinator: the published v0.11 APK with only `lib/arm64-v8a/libwf_game.so` replaced by this commit's build (`b7b6335a…`), variant SHA-256 `37fbb45a53775e086467bfa6fc0ad2e8e2d31d5af12491ecc8fdadd63e0e0699`, versionCode 1100, installed by plain update (`J‑92b6d08c0267`). Evidence: `finding-your-way/docs/diagnostics/touch-controls-over-cards-pixel-2026-11-01/README.md`.

    ```text
    J-9ec308aae2c2 check 30 s: completed; reusing-installed-apk (37fbb45a...)
    screenshot.png 2244x1008: THE TEMPLE card open; joystick, B and D absent; only C and A drawn
    A/C panel fill  (38,52,71)   was (42,59,85) on v0.11 2026-10-31; background (32,43,54)
    brightest label (168,174,181) was (244,245,246)
    before card / A continues / C closes / HUD returns / joystick-area tap: not run
    J-bdc1b6b0d5fa cleanup: am start -W -n com.google.android.apps.nexuslauncher/.NexusLauncherActivity
    J-130f06b6317f restore: installed_sha256 b984f5ec395c618e9d12036f7575c77aa66fe0cf698b5e8cb3a574663a3e376f
    ```

    **PARTIAL:** card open **PASS** (joystick, B and D hidden; A and C lighter). The rest is **NOT RUN**: each coordinator `phone-input` job starts the launcher again in cleanup, and `check` force-stops the app, so taps need Will to open the game on the Pixel first.
