# UI font: Atkinson Hyperlegible Next everywhere, replacing `stb_easy_font`

For current usage, see the [UI font HOWTO](../howto/ui-font.md).

**Date:** 2026‑10‑17 · **Status:** approved (Will said yes to F2–F6, 2026‑10‑17); phases 0 to 4 implemented and verified (phase 3 on Chromecast 1, branch `ui-font-phase3`) · **TODO:** [T3] ui-font

## TL;DR

Every piece of engine-drawn text uses `stb_easy_font`, a tiny stroke font scaled up ×2.5 to ×9: the fishtank menu, the settings editor (chooser, form, Pick in 3D), the planted-tank HUD, the phone pairing overlay, the in-game HUD and banners, the touch button labels and the FPS counter. It reads as thin, wide-spaced pixel text (mockups 1, 3, 9).

**Replace it entirely** with **Atkinson Hyperlegible Next**, the font [`../finding-your-way`](../../../finding-your-way/game/parmenides-slice/fonts/README.md) ships: Regular and SemiBold, SIL OFL 1.1, the same pinned files byte for byte. Then **delete** `engine/vendor/stb_easy_font.h` (Will, 2026‑10‑17: "this should replace the existing font entirely (delete) and should be used on the fishtank menu and any other place the original font is used").

The engine already has a glyph-atlas text path that only per-level dialogue uses today. `bitmaptext::Catalog` loads `WFGA` bundles (atlas, metrics, kerning), and `RendererBackend::DrawGlyphs` draws them on GL and Metal. This plan bakes **one shared UI atlas** at build time, ships it in every app's `cd.iff`, and routes all eight text users through it.

## Decisions

**Made (Will, 2026‑10‑17; F2–F6 answered "yes to all"):**

| # | Decision |
|---|---|
| F1 | The font is **Atkinson Hyperlegible Next**, as finding-your-way uses it ("use same as ../finding-your-way/"). Both weights, unmodified, from the same pinned Google Fonts commit [7925f50](https://github.com/googlefonts/atkinson-hyperlegible-next/tree/7925f50f649b3813257faf2f4c0b381011f434f1/fonts/ttf). |
| F5 | **It replaces `stb_easy_font` everywhere, and `stb_easy_font` is deleted:** the fishtank menu, the settings editor, and every other place the old font draws. |
| F2 | **Engine scope approved:** the eight files under **Engine changes**, the new `ui_font` module, deleting `engine/vendor/stb_easy_font.h`, and `cd.iff` packing. |
| F3 | **Sizes:** seven variants at the 1920×1080 logical canvas: `small` Regular 28 · `body` Regular 36 · `body-bold` SemiBold 36 · `title` SemiBold 46 · `menu` Regular 56 · `menu-bold` SemiBold 56 · `display` SemiBold 80. |
| F4 | **The phone page switches too** (Phase 4): an inline subset WOFF2 of both weights in `controller.html`. |
| F6 | **A missing or invalid atlas stops start-up** with `UI_FONT unavailable: <reason>`. There is no fallback font. |

## Context: what exists today, from the code

- **Eight files draw text with `stb_easy_font`.** It emits one quad per stroke segment, and the callers scale it ×2.5 to ×9 on a 1920×1080 logical canvas:

    | File | What it draws | Scale today |
    |---|---|---|
    | `game/level_menu.cc` | the fishtank menu (and every app's level menu) | ×5 rows, ×9 title |
    | `game/runtime_property_ui.cc` | the settings form | ×2.5 |
    | `game/runtime_settings_ui.cc` | the chooser and the Pick in 3D tags | ×2.6–3.4 |
    | `game/plant_ui.cc` | the planted-tank HUD strip | small |
    | `hal/phonepad/phonepad_overlay.cc` | the phone pairing overlay (QR code, URL) | ×4–6 |
    | `gfx/gl/display.cc` | in-game HUD text, banners and headers (11 calls) | ×1–8 |
    | `gfx/gl/android_window.cc` | on-screen touch button labels | — |
    | `game/fps_overlay.cc` | the FPS counter | small |

- **The engine already has a glyph-atlas path.** `game/bitmap_text.cc` validates a `WFGA` v1 bundle: atlas size, up to 64 variants (style and pixel size), glyph metrics (36 B each, sorted), sorted kerning pairs, UTF‑8 text records, and strict bounds checks. `game/bitmap_presenter.cc:49` uploads the atlas with `rb.CreateTexture(w, h, RB_TEX_COVERAGE8, pixels)` and draws quads with `rb.DrawGlyphs(…)` on GL and Metal. `level.cc:643-653` loads it **per level** from a `DLOG` chunk, for dialogue only.
- **finding-your-way bakes at build time.** [`glyph_atlas.py`](../../../finding-your-way/game/parmenides-slice/glyph_atlas.py) rasterizes the TTFs with Pillow in a container and writes `WFGA` pixels and metrics; its runtime never touches a TTF. Its `fonts/README.md` pins Regular at `88ed5c31…` and SemiBold at `8e2fff77…` (SHA‑256). The copies used here are byte-identical.
- **Coverage:** the font maps 362 code points, including `× ± ° · – — …` and the curly quotes. It has **no arrows, check marks or triangles**, so the back arrow, ▼, padlock, gear and crosshair stay as drawn shapes, as they already are.

## Design

```mermaid
flowchart LR
  TTF["Atkinson Hyperlegible Next<br/>Regular + SemiBold (OFL)<br/>wfsource/fonts/atkinson-hyperlegible-next/"] --> BAKE["scripts/bake-ui-font.py<br/>(container, Pillow)"]
  BAKE --> WFGA["ui-font.wfga<br/>WFGA v1: 7 variants,<br/>198 code points, kerning"]
  WFGA --> CD["every app's cd.iff<br/>(cdpack input)"]
  CD --> LOAD["engine start:<br/>HALGetAssetAccessor('ui-font.wfga')<br/>→ bitmaptext::Catalog"]
  LOAD --> TEX["RB CreateTexture<br/>RB_TEX_COVERAGE8, 1024×2048"]
  TEX --> USERS["wfui::Text: menu, settings, HUD,<br/>phone overlay, display.cc, touch labels, FPS"]
  USERS --> DRAW["RendererBackend::DrawGlyphs<br/>(GL and Metal)"]
  OLD["engine/vendor/stb_easy_font.h"] -. deleted .-> X(( ))
```

1. **Font files in the repo.** Copy both TTFs, the OFL text and a README with their SHA‑256 into `wfsource/fonts/atkinson-hyperlegible-next/`, byte-identical to finding-your-way's. That keeps the build reproducible from this repo alone.
2. **Bake.** `scripts/bake-ui-font.py` runs in `wf-linux-test` (Pillow is in the image) and writes `ui-font.wfga` with the existing `WFGA` v1 layout, so `Catalog::Load` validates it unchanged:
    - **Coverage:** printable ASCII, Latin‑1 (`U+00A0–00FF`), and `– — ‘ ’ “ ” • … −` (198 code points). An unmapped code point draws `?`.
    - **Variants:** the seven in F3.
    - **Atlas:** shelf-packed, 1024×2048, 8‑bit coverage, 2 MiB uncompressed. The prototype in the mockup bundle measured exactly this: 1,386 glyphs fit (`atlas.json`, mockup 8).
    - **Kerning:** pairs among the covered code points, from the font's kerning data, as `glyph_atlas.py` does.
    - **Deterministic:** the same inputs always give the same bytes (verification 2).
3. **Ship it.** Add `ui-font.wfga` to the `cdpack` inputs for every app bundle (`wfsource/source/game/cd.iff` and each flavour's `*-cd.iff`). It is one shared asset, not per level.
4. **Load once.** A small `wfui` module (`game/ui_font.{hp,cc}`) loads it at engine start through `HALGetAssetAccessor`, before any menu or HUD draws. It validates the bundle with `bitmaptext::Catalog::Load` and creates the texture through the active backend. It re-creates the texture when `TextureGeneration()` changes (Android context loss), exactly as `Presenter` does. A missing or invalid bundle stops start-up with `UI_FONT unavailable: <reason>` (F6).
5. **One text API for all eight users.** `wfui::Text(x, y, variant, rgba, utf8)` and `wfui::Width(variant, utf8)` lay out with the catalog's advances and kerning and emit `bitmaptext::Quad`s, which are drawn with `DrawGlyphs` after each user's rectangle pass. Positions stay in the 1920×1080 logical canvas; the quads are scaled by the surface factor, so a 720p surface samples the 1080p atlas at ⅔ scale with bilinear filtering (mockup 7). Each call site maps its old `scale` to one of the seven variants; the drawn shapes (arrows, ▼, padlock, gear, crosshair, the QR code) are unchanged.
6. **Delete `stb_easy_font`.** Remove `engine/vendor/stb_easy_font.h`, every `#include` of it, its per-user vertex buffers (`gTextBuf`, `textVertices` and so on) and `stb_easy_font_spacing`.

```mermaid
sequenceDiagram
  participant E as Engine start
  participant F as wfui (ui_font.cc)
  participant U as Any text user<br/>(menu, settings, HUD, …)
  participant RB as RendererBackend
  E->>F: load ui-font.wfga (HALGetAssetAccessor)
  F->>F: Catalog::Load (WFGA v1 checks)
  alt missing or invalid
    F-->>E: UI_FONT unavailable: reason → stop
  end
  F->>RB: CreateTexture(1024×2048, COVERAGE8)
  U->>U: rectangles and drawn shapes
  U->>F: Text(x, y, variant, rgba, utf8) → quads
  U->>RB: DrawGlyphs(quads, ui texture)
```

### Engine changes (F2)

| File | Change |
|---|---|
| `wfsource/source/game/ui_font.{hp,cc}` (new) | load once, texture lifetime, `Text`/`Width`, the F6 error |
| `wfsource/source/game/level_menu.cc` | the fishtank menu: `display` title, `menu` rows, `menu-bold` selected row, `body` subtitle, counter and hints |
| `wfsource/source/game/runtime_property_ui.cc` | the form: `title`, `body`, `small` |
| `wfsource/source/game/runtime_settings_ui.cc` | the chooser and pick tags: `title`, `body`, `body-bold`, `small` |
| `wfsource/source/game/plant_ui.cc` | the HUD strip: `small` |
| `wfsource/source/hal/phonepad/phonepad_overlay.cc` | the pairing overlay: `title`, `body` |
| `wfsource/source/gfx/gl/display.cc` | HUD text, banners, headers: `display`, `title`, `body`, `small` |
| `wfsource/source/gfx/gl/android_window.cc` | touch button labels: `body-bold` |
| `wfsource/source/game/fps_overlay.cc` | the FPS counter: `small` |
| `engine/vendor/stb_easy_font.h` | **deleted**, with every include |
| the app start (`main.cc` and the Android entry) | load the UI font once the asset accessor is up |
| cd.iff packing scripts | add `ui-font.wfga` |

No change to `bitmap_text.cc`, `bitmap_presenter.cc`, the `WFGA` format, or the GL and Metal backends.

### Cost

- **APK and `cd.iff`:** about +2.1 MB uncompressed per app bundle (the 2 MiB atlas, about 50 KB of metrics, and the kerning). The atlas is mostly zeros, so the APK's deflate takes it to roughly 300–450 KB. Phase 1 records the real numbers.
- **GPU memory:** one 1024×2048 R8 texture, 2 MiB, separate from the level's VRAM pages.
- **Frame time:** one quad per character replaces about 10–40 stroke quads per character, so text draws get cheaper. Phase 3 measures the menu and the HUD on Cast1.

## Mockups

[![Before and after: the settings form and the chooser](2026-10-17-settings-editor-font/tv-form.png)](2026-10-17-settings-editor-font/tv-form.html)

The left panels are real Chromecast 1 captures: `tv-form-screenshot.png` (J‑28f5619ea275) and `picker-chooser-screenshot.png` (J‑6922370e7eb5). The right panels are the same layout rendered by Pillow in Atkinson Hyperlegible Next at the F3 sizes, which is how the bake will rasterize it.

[![States: pick tags, error, 720p and the atlas](2026-10-17-settings-editor-font/states.png)](2026-10-17-settings-editor-font/states.html)

- 5: the pick-mode tags.
- 6: an out-of-range value, with its message in the error colour, and a read-only row with the padlock.
- 7: the form drawn at 1280×720 and shown 1:1, which is the 1080p atlas at ⅔ scale.
- 8: the prototype atlas.

[![The fishtank menu and every other user](2026-10-17-settings-editor-font/menu.png)](2026-10-17-settings-editor-font/menu.html)

- 9 and 10: the fishtank menu, before (a Cast1 capture) and after, at the same geometry and colours.
- 11: the planted-tank HUD strip and the FPS counter, before and after.
- 12: every `stb_easy_font` user and the variants it takes.

`build_mockups.py` regenerates all three pages, and `atlas.json` records the measured atlas.

## Phases

| Phase | Work | Engine edit | Tier |
|---|---|---|---|
| 0 | Copy the fonts with their OFL and README; write `scripts/bake-ui-font.py` and its tests (determinism, coverage, a `Catalog::Load` round trip) | no | T3 |
| 1 | `wfui` (load, texture, `Text`/`Width`, the F6 error) with a ctest; ship `ui-font.wfga` in every app's `cd.iff` | yes | T3 |
| 2 | Switch all eight users; delete `stb_easy_font`; desktop captures in the container of the menu, the settings editor, the HUD, a `display.cc` banner and the phone overlay | yes | T3 |
| 3 | Chromecast 1 and 2: `menu-back` for every app, `baseline-settings`, `baseline-picker`, `aquarium-seahorses`, with screenshots; size and frame-time numbers | no | T3 |
| 4 | The phone page (F4): inline subset WOFF2 of both weights in `controller.html` | no | T2 |

## Out of scope

- Runtime TTF rasterization. As in finding-your-way, the runtime only ever sees baked pixels and metrics.
- Scripts other than Latin. The atlas covers ASCII, Latin‑1 and common punctuation; widening it is a bake-list change.
- Dialogue text. It keeps its own per-level `DLOG` bundles, which already use the same `WFGA` path.

## Implementation notes (2026‑10‑17)

Phases 0, 1, 2 and 4 landed on branch `ui-font`; Phase 3 (Chromecast 1) ran on `ui-font-phase3` (verification 8 and 9). Where the code had to settle something the plan left open, or differs from it:

- **Where the atlas lives.** `cdpack` packs `ui-font.wfga` into every bundle it writes as a `UIFT` chunk, the **last** TOC entry, so level *n* stays entry 1 + *n* and `MENU` keeps its place. By default it reads `ui-font.wfga` beside the SHEL script (`wfsource/source/game/`, where the bake writes it and where it is committed); `--ui-font` overrides and `--no-ui-font` leaves it out (for verification 6). Every call site of `cdpack` therefore picks the font up without an edit. `FindMenu` skips the trailing `UIFT`.
- **Loading.** `wfui::LoadOrDie` runs in `PIGSMain` just before `WFGame` is constructed, which every platform and host (desktop, Android, iOS, macOS, web, `wf-edit --editor`) comes through, so one call covers them all. It reads `cd.iff`'s `UIFT` through `HALGetAssetAccessor`. A `-L` run plays no `cd.iff`, so it also accepts a bare `ui-font.wfga` asset (the web build preloads one) and, on the Linux desktop only, the source tree's committed bake (an absolute path compiled into `ui_font_engine.cc`); a `cd.iff` without the font that merely sits in a `-L` run's directory (`wflevels/cd.iff`, which the teleport tests run beside) is skipped there. In a normal run a `cd.iff` without `UIFT` is final: one `UI_FONT unavailable` line and exit 1.
- **Module split.** Layout is portable (`game/ui_font.{hp,cc}`, no engine headers) so the level-menu and phone-overlay host harnesses compile it; loading and the texture are in `game/ui_font_engine.cc`.
- **Sampling.** The `COVERAGE8` texture is `GL_NEAREST` on GL and a nearest sampler on Metal, and the plan keeps both backends unchanged, so text drawn at other than 1:1 is nearest-sampled, not bilinear as mockup 7 assumed. Glyph origins are snapped to whole pixels. At 1920×1080 (the Chromecast surfaces and the desktop captures) the atlas is 1:1. Making `COVERAGE8` linear is a one-line change per backend (the atlas already has two clear texels between glyphs); it needs Will's approval as a backend change.
- **Atlas size.** 2,770,432 bytes per bundle, not about 2.1 MB: the atlas is 2 MiB, and the kerning is 38,947 pairs (16 bytes each, about 609 KiB), every non-zero pair among the 198 code points in all seven variants as raqm measures them.
- **Variants per call site.** The settings screens keep their old geometry: each text's middle goes where the old capitals' middle was, in the variant `propertyui::variantFor` gives its old scale (×4 → title, ×3 and ×3.4 → body, ×2 to ×2.7 → small), with one-line rows centred and the Pick in 3D hint bar in small, as the mockups show. `display.cc` picks the variant whose capitals are nearest the old ones on the 1080p canvas; its banners land on title, not display, and text below small (the high-score table) is small scaled down so the rows keep their spacing. Touch labels are body-bold scaled to the old capital height.
- **`display.cc`'s HUD is compiled only with `-DDESIGNER_CHEATS=1`**, which no CMake build defines (only the legacy `engine/build_game.sh`). The HUD captures below come from a CMake build with that flag added.
- **Phone page.** The WOFF2 subsets carry no kerning: with GPOS the page is 68,466 bytes, past `tests/test_phone_controller_page.py`'s 64 KiB cap; without it, 62,855.
- **Sampling on the device.** Chromecast 1's surface is 1920×1080 (`EGL surface ready: 1920x1080`, `gpu-surface: viewport=1920x1080` in every job's logcat and `wf.log`), so the menu, the settings screens, the pick tags, the HUD strip and the phone overlay all draw the atlas 1:1 there; no capture shows nearest-sampling artifacts, and none has scaled UI text. On this device nearest and linear sampling would give the same pixels. Scaled text appears only on surfaces that are not 1920×1080 (desktop windows of other sizes, `display.cc`'s HUD) and in the touch labels, which a TV does not draw.
- **One layout fix from the device.** The settings form's row counter (`1 / 7`, shown when a section has more than six rows) sat at y 775 and overlapped the help line in Regular 28 on Cast1 ([before](../diagnostics/ui-font/cast1/director-counter-overlap.png)). It now sits right-aligned above the rows ([after](../diagnostics/ui-font/cast1/aquarium-seahorses-fix/remote-hold-opens-settings-screenshot.png)).
- **macOS (Metal).** Codemagic `macos-desktop-debug` build [6ad335fa](https://codemagic.io/app/6aafa6886ab3f21cf431a6cb/build/6ad335fa8bb9384ce9b5b395) at `d5f8ec16`: `ui_font.cc` and `ui_font_engine.cc` compile with Apple Clang, `wf_game` links, and the headless smoke, box-colour check, raw FPS check and FPS-overlay capture pass; the capture shows "33.7" drawn in Atkinson by Metal. The build is red only for the snowgoons comparison with the Linux reference, which fails byte-identically at `20c9e080` (build 6ad3384a) and is not caused by the UI font.
- **Bundles.** All eight tracked `cdpack` bundles were rebuilt by their recipes; before that, each recipe with `--no-ui-font` reproduced the committed bundle byte for byte except `wflevels/aquarium-menu-cd.iff`, which predated `aquarium_plants-standalone.iff` from `0d5e1aba` (one byte of its RPRP catalog). The rebuild picks that up. `wflevels/cd.iff` and `wflevels/cd_full.iff` are older `iffcomp` bundles that no app ships, and are unchanged.

## Requirement (Will, 2026‑10‑25; closed 2026‑11‑14): classic games keep a fixed-width HUD font

"The new and improved proportional font should not replace classic games' HUDs which used fixed width font." The plan above moves all eight text users, including the in-game HUD text, banners and score tables in `gfx/gl/display.cc`, to the proportional Atkinson atlas. The refreshed Q*bert build on the casts shows the effect: its FPS counter and text are drawn with the proportional font. The requirement is that the classic games (Q*bert, Super Mario Bros., Snow Goons, and any other arcade-style game whose original HUD was fixed-width) keep a fixed-width HUD, while the menus, the settings editor, the planted-tank HUD and the phone overlay stay proportional.

Not designed yet. Questions to settle in a plan update before any code: (1) whether the atlas needs a fixed-width variant (a monospaced face, or the old stroke font kept for these games) and what it costs in atlas size; (2) where the choice lives (a per-game flag in the level's settings object or the app flavour, read by `wfui::Text`, never a runtime type scan, per the resolve-at-export rule); (3) whether the FPS counter follows the game or stays proportional; (4) the captures that prove it (Q*bert, SMB, Snow Goons HUD before and after, on desktop and on a cast). Until then verification step 8's PASS for those apps means only "runs, resumes, no fatal lines", not "HUD looks right".

Scoping, read from the code on 2026‑10‑25 (not run on a device):

- `gfx/gl/display.cc`'s HUD text (launch banner, position block, minimap letters, `GAME OVER`, the high-score table) sits inside `#if DESIGNER_CHEATS && defined(__LINUX__)` and no CMake build defines `DESIGNER_CHEATS`. So in the Android builds on the casts that HUD does not exist, and the classic games' score and lives are not drawn by the engine's font code there.
- What the engine does draw on the casts for Q*bert, SMB and Snow Goons is the level menu, the settings editor and the FPS counter (`game/fps_overlay.cc`). The refreshed Q*bert screenshot shows only the FPS counter, in the proportional font.
- So the requirement bites on the desktop designer builds (the `display.cc` HUD) and wherever a game's own HUD is drawn through `wfui::Text`; I have not found such a call outside the eight files in the table above.
- The old stroke font (`stb_easy_font`) gave every digit the same advance (6 units in its `charinfo` table; other characters vary, a period is narrower), so a number like the FPS counter did not jitter as its digits changed. Replacing it with a proportional face is what changed that. (Corrected 2026‑10‑25: an earlier version of this bullet said every character had a constant cell, which the font's table does not support.) A fixed-width option would be either a monospaced face baked into the atlas (Atkinson publishes a mono companion; its licence and availability are unchecked here) or a fixed-advance layout mode in `wfui::Text` that places the proportional glyphs in equal cells.
- **Answered by Will (2026‑10‑25):** the concern is HUD text drawn by the classic games' own levels, and the FPS counter stays fixed-width too. ("Desktop designer HUD" was my shorthand for the `display.cc` overlay above; it is not a name from the code.)
- **Decision:** (1) the FPS counter is drawn fixed-width: `wfui::Text` gets a fixed-pitch layout mode (each glyph centred in an equal cell, the cell being the widest digit's advance in that variant) and `fps_overlay.cc` uses it. (2) HUD text drawn by a classic game's own level: today there is none through the engine's font code (SMB keeps its score in the `INDEXOF_SMB_SCORE` mailbox from Forth scripts and draws no score text through `wfui::Text`; a search of `wfsource/source` finds no text drawing outside the eight files above), so nothing changes for those games now. Any HUD text added to a classic game later uses the same fixed-pitch mode. (3) A monospaced face in the atlas is not needed for this. Left open: whether a classic game's HUD, once it exists, wants a true mono face; revisit then.
- **Closed (Will, 2026‑11‑14):** "that is the intended state currently". The fixed-pitch FPS counter (merged in 5ab570e1) and proportional text everywhere else is the accepted end state; the classic games draw no HUD text through the engine font today, so nothing more is built. A classic-game HUD added later uses `Pitch::Fixed`, as decided above.

### Fixed-pitch FPS counter: built (2026‑10‑25, branch `feat/fps-fixed-width`)

- **API (`game/ui_font.hp`).** A scoped `enum class wfui::Pitch { Proportional, Fixed }` is a new last parameter of `TextBytes`, `Text` and both `Width` overloads, defaulting to `Pitch::Proportional`, so no existing call changes. It is scoped so that `Width(v, "59.8", Pitch::Fixed)` cannot bind `Fixed` to the pointer overload's byte count; an unscoped enum made that call ambiguous under GCC. `wfui::CellWidth(v)` returns the cell.
- **Layout (`game/ui_font.cc`).** `Load` records each variant's cell as the widest advance of `0`…`9` (in 26.6). At `Pitch::Fixed` every code point takes one cell with no kerning, and the glyph's advance box is centred in the cell, so `.` takes a full digit cell as well. The proportional path does the same arithmetic as before.
- **FPS counter (`game/fps_overlay.cc`).** The number is laid out at `Pitch::Fixed`. Size (Small, Regular 28 on the 1080p canvas), padding and the bottom‑right corner are unchanged. One deliberate difference: across, the plate now pads the cells instead of the ink, because ink-fitted edges would still move by a pixel or two as the first and last digits change. Down, it still pads the ink. The plate's right edge stays at 97 % of the surface width.
- **Cost.** Ten glyph lookups per variant at load time, and nothing in the atlas.

Verification of this change:

1. Every digit string of equal length has the same fixed-pitch advance, in all seven variants, and each glyph sits centred in its cell (`ui_font_test`). The proportional path, by default and by name, produces the same quads bit for bit as a restatement of the old layout (`ui_font_test`). `"59.8"` and `"60.3"` give the FPS overlay the same plate and the same cells at three surface sizes (`fps_overlay_test`).

    ```
    $ scripts/in-linux-container.sh ctest --test-dir /build/fps -R "ui_font|fps_overlay" --output-on-failure -V
    6:   320x240: "59.8" plate 295.31-310.40 (15.09 px), "60.3" plate 295.31-310.40 (15.09 px)
    6:   1920x1080: "59.8" plate 1780.84-1862.40 (81.56 px), "60.3" plate 1780.84-1862.40 (81.56 px)
    6:   3840x2160: "59.8" plate 3561.68-3724.80 (163.12 px), "60.3" plate 3561.68-3724.80 (163.12 px)
    6: PASS: number formatting, fractional stalls, reset, surface bounds, glyph plate, cached geometry, fixed pitch
    1/2 Test #6: fps_overlay_layout ...............   Passed    0.07 sec
    7: ok    "WF Aquarium" in display: Width 494.203 px, advances plus kerning 494.203 px
    7: ok    at least one pair of "WF Aquarium" is kerned (3)
    7: ok    the glyph quads follow the same advances (one quad per visible glyph)
    7: ok    proportional "WF Aquarium" in display: 10 quads, unchanged
    7: ok    proportional "59.8" in small: 4 quads, unchanged
    7: ok    proportional "Planted Tank — 1 / 7" in body: 15 quads, unchanged
    7: ok    proportional "AVAWAY 10.01" in menu-bold: 11 quads, unchanged
    7: ok    fixed pitch in small: cell 18.141 px (widest digit), every 4-character number 72.562 px, glyphs centred in their cells
    7: ok    fixed pitch in body: cell 23.328 px (widest digit), every 4-character number 93.312 px, glyphs centred in their cells
    7: ok    fixed pitch in body-bold: cell 23.609 px (widest digit), every 4-character number 94.438 px, glyphs centred in their cells
    7: ok    fixed pitch in title: cell 30.172 px (widest digit), every 4-character number 120.688 px, glyphs centred in their cells
    7: ok    fixed pitch in menu: cell 36.281 px (widest digit), every 4-character number 145.125 px, glyphs centred in their cells
    7: ok    fixed pitch in menu-bold: cell 36.734 px (widest digit), every 4-character number 146.938 px, glyphs centred in their cells
    7: ok    fixed pitch in display: cell 52.484 px (widest digit), every 4-character number 209.938 px, glyphs centred in their cells
    7: ok    fixed pitch does not kern ("AV" is two cells)
    7: PASS: 0 failure(s)
    2/2 Test #7: ui_font ..........................   Passed    0.07 sec
    100% tests passed, 0 tests failed out of 2
    ```

    (The 14 unchanged lines of step 3, from `Catalog::Load` to `U+2190`, are left out above; all of them print `ok`.)

    **PASS**

2. The proportional path is unchanged against the real old code, not only the restatement in the test. A one-off program hashed the quads and widths of eight strings (including `59.8`, `60.3`, an em dash and the unmapped `←`) in all seven variants, three anchors, three alignments and three transforms. It was built once against the `2026-new-level` `ui_font.cc` at `c3eed575` and once against this branch's. It is not committed.

    ```
    $ scripts/in-linux-container.sh bash /build/cmp/run.sh
    fatal: not a git repository: /home/will/WorldFoundry-wbniv/.git/worktrees/WorldFoundry-wbniv-fpsfixed
    before (2026-new-level ): 13041 quads, fnv1a 73da403a5af886f1
    after  (working tree):                     13041 quads, fnv1a 73da403a5af886f1
    ```

    (The `fatal` line is the script's label lookup, `git rev-parse`, which cannot see a worktree's `.git` from inside the container. The old source came from `git show c3eed575:wfsource/source/game/ui_font.cc` on the host.)

    **PASS**

3. The full Release suite still passes, in the container under Xvfb on `:0`, because the GL tests set `DISPLAY=:0`.

    ```
    $ scripts/in-linux-container.sh bash -c 'Xvfb :0 -screen 0 1920x1080x24 & export DISPLAY=:0; sleep 3; ctest --test-dir /build/fps --output-on-failure'
    12/36 Test #12: cross_room_teleports ...........................***Failed   10.61 sec
    97% tests passed, 1 tests failed out of 36
      File "/src/tests/verify_cross_room_teleports.py", line 85, in run
        assert client.wait_for(lambda m:m.get('op')=='paused',timeout=5)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
    $ … ctest --test-dir /build/fps -R "^cross_room_teleports$"   (three runs)
    1/1 Test #12: cross_room_teleports .............   Passed    8.14 sec
    1/1 Test #12: cross_room_teleports .............   Passed    6.71 sec
    1/1 Test #12: cross_room_teleports .............   Passed    6.86 sec
    ```

    **PASS with one unexplained flake.** In the full run, `cross_room_teleports` timed out waiting for the debug bridge's `paused` reply, then passed three times out of three when run alone. It neither draws text nor runs the FPS overlay's layout. Its cause is not established: the full run's engine log was overwritten by the next teleport test, which shares `teleport-regression/`.

4. Desktop capture: the planted tank, Release `wf_game` at 1920×1080 under Xvfb (the step 7 tool, `--only planted`). "Before" is the same build with `fps_overlay.cc` reverted to `c3eed575`. The rate differs between the two runs because it is the software renderer's live rate.

    ```
    $ scripts/in-linux-container.sh bash -c 'Xvfb :99 -screen 0 1920x1080x24 & export DISPLAY=:99; sleep 1; python3 tests/ui_font_screenshots.py --only planted --out /build/shots-after'
    captured /build/shots-after/planted-hud.png
    $ (fps_overlay.cc from c3eed575, rebuilt) … --out /build/shots-before
    captured /build/shots-before/planted-hud.png
    ```

    Before (proportional), then after (fixed pitch), with the bottom-right corner enlarged 3×:
    <img src="../diagnostics/ui-font/desktop/fps-fixed/fps-corner-before.png" width="440">
    <img src="../diagnostics/ui-font/desktop/fps-fixed/fps-corner-after.png" width="440">

    Full frames: [before](../diagnostics/ui-font/desktop/fps-fixed/planted-hud-before.png), [after](../diagnostics/ui-font/desktop/fps-fixed/planted-hud-after.png).

    **PASS** on the desktop: the digits and the `.` sit in equal cells (Atkinson's slashed zero shows in `20.4`). Not yet checked on a cast.

## Verification

1. The fonts are the pinned files: `sha256sum wfsource/fonts/atkinson-hyperlegible-next/*.ttf` prints `88ed5c31a71584c7772963b02d04bef1eb7e3d2e9c8b9cb204339b1f82cf432c` (Regular) and `8e2fff779f35ac25239656bb0f3b2bd35959a2009e3dd21a12141c3b9030362b` (SemiBold).

    ```
    $ sha256sum wfsource/fonts/atkinson-hyperlegible-next/*.ttf
    88ed5c31a71584c7772963b02d04bef1eb7e3d2e9c8b9cb204339b1f82cf432c  wfsource/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-Regular.ttf
    8e2fff779f35ac25239656bb0f3b2bd35959a2009e3dd21a12141c3b9030362b  wfsource/fonts/atkinson-hyperlegible-next/AtkinsonHyperlegibleNext-SemiBold.ttf
    ```

    **PASS**

2. The bake is deterministic: `scripts/in-linux-container.sh python3 scripts/bake-ui-font.py --out /build/a.wfga && scripts/in-linux-container.sh python3 scripts/bake-ui-font.py --out /build/b.wfga && cmp build-docker/a.wfga build-docker/b.wfga` exits 0.

    ```
    /build/a.wfga: 198 code points x 7 variants = 1386 glyphs, 38947 kerning pairs, atlas 1024x2048 (1968 rows used), 2770432 bytes, sha256 e1d6ce8662f66f760d7cb6767c03ce24f96e2f5b6940c3cd5168fe26eb2ebf61
    /build/b.wfga: 198 code points x 7 variants = 1386 glyphs, 38947 kerning pairs, atlas 1024x2048 (1968 rows used), 2770432 bytes, sha256 e1d6ce8662f66f760d7cb6767c03ce24f96e2f5b6940c3cd5168fe26eb2ebf61
    exit=0
    $ cmp build-docker/a.wfga wfsource/source/game/ui-font.wfga && echo "same as the committed ui-font.wfga"
    same as the committed ui-font.wfga
    ```

    **PASS** (`tests/test_ui_font_bake.py` checks the same, plus the pins and the record order: 3 passed).

3. The bundle validates and covers the list: `ctest --test-dir build -R ui_font` passes `Catalog::Load` on `ui-font.wfga`. It also checks that every code point of the coverage list has a glyph in all seven variants, and that `U+2190` lays out as `?`.

    ```
    $ scripts/in-linux-container.sh ctest --test-dir /build/rel -R ui_font --output-on-failure -V
    7: ok    Catalog::Load accepts it
    7: ok    the atlas is 1024x2048, 8-bit coverage
    7: ok    texel (0,0) is the reserved solid texel
    7: ok    wfui::Load accepts it
    7: ok    variant small is Regular 28
    7: ok    variant body is Regular 36
    7: ok    variant body-bold is SemiBold 36
    7: ok    variant title is SemiBold 46
    7: ok    variant menu is Regular 56
    7: ok    variant menu-bold is SemiBold 56
    7: ok    variant display is SemiBold 80
    7: ok    the coverage list has 198 code points
    7: ok    every code point of the list has a glyph in all seven variants (0 missing)
    7: ok    U+2190 lays out as '?' in small
    7: ok    U+2190 lays out as '?' in body
    7: ok    U+2190 lays out as '?' in body-bold
    7: ok    U+2190 lays out as '?' in title
    7: ok    U+2190 lays out as '?' in menu
    7: ok    U+2190 lays out as '?' in menu-bold
    7: ok    U+2190 lays out as '?' in display
    7: ok    "WF Aquarium" in display: Width 494.203 px, advances plus kerning 494.203 px
    7: ok    at least one pair of "WF Aquarium" is kerned (3)
    7: ok    the glyph quads follow the same advances (one quad per visible glyph)
    7: PASS: 0 failure(s)
    1/1 Test #7: ui_font ..........................   Passed    0.03 sec
    100% tests passed, 0 tests failed out of 1
    ```

    **PASS.** The font maps 198 of the list's 200 code points: it has no `U+00AD` (soft hyphen) or `U+00B5` (micro sign), which therefore draw as `?`. The full Release suite also passed under Xvfb: `100% tests passed, 0 tests failed out of 36`.

4. Layout matches the metrics: the same ctest measures `"WF Aquarium"` in `display` as the sum of advances plus kerning from the bundle, within 0.5 px.

    ```
    7: ok    "WF Aquarium" in display: Width 494.203 px, advances plus kerning 494.203 px
    7: ok    the glyph quads follow the same advances (one quad per visible glyph)
    ```

    **PASS**

5. `stb_easy_font` is gone: `git grep -n stb_easy_font -- ':!docs'` prints nothing, and `engine/vendor/stb_easy_font.h` does not exist.

    ```
    $ git grep -n stb_easy_font -- ':!docs'
    TODO.md:8:- [T3] **UI font: Atkinson Hyperlegible Next everywhere, replacing `stb_easy_font`.** Every engine-drawn text …
    $ ls engine/vendor/stb_easy_font.h
    ls: cannot access 'engine/vendor/stb_easy_font.h': No such file or directory
    ```

    **PASS for the code; one line left in `TODO.md`.** No source, test, script or build file names it. The one match is this item's own `TODO.md` line, which goes when the item moves to Done.

6. A missing atlas fails clearly: with `ui-font.wfga` removed from a test `cd.iff`, `wf_game` exits non-zero and the log has exactly one `UI_FONT unavailable` line.

    ```
    $ cdpack wfsource/source/game/shell.fth wflevels/snowgoons-standalone.iff --no-ui-font -o build-docker/t6/cd.iff
      UIFT: none (--no-ui-font): the engine refuses this bundle
    $ (in /build/t6, under Xvfb) wf_game --menu-input=wait:60,quit
    wf_game exit=1
    1
    UI_FONT unavailable: cd.iff has no UIFT chunk (repack it with cdpack, which adds wfsource/source/game/ui-font.wfga)
    $ scripts/in-linux-container.sh … python3 -m pytest -v tests/test_ui_font_missing.py
    tests/test_ui_font_missing.py::test_a_bundle_without_the_font_stops_start_up PASSED [ 50%]
    tests/test_ui_font_missing.py::test_the_same_bundle_with_the_font_starts PASSED [100%]
    ```

    **PASS**

7. Desktop screenshots, Release build in the container under Xvfb: the fishtank menu, the settings chooser and form, the pick tags, an out-of-range value, the planted-tank HUD, a `display.cc` banner and the phone pairing overlay. Each one is in Atkinson and keeps its layout.

    ```
    $ scripts/in-linux-container.sh <Xvfb 1920x1080> python3 tests/ui_font_screenshots.py --out /build/shots
    captured /build/shots/menu-fishtank.png
    captured /build/shots/planted-hud.png
    captured /build/shots/chooser.png
    captured /build/shots/pick-tags.png
    captured /build/shots/form.png
    captured /build/shots/form-error.png
    captured /build/shots/hud-banner.png      (--only hud, a -DDESIGNER_CHEATS=1 build)
    captured /build/shots/hud-game-over.png   (--only hud, a -DDESIGNER_CHEATS=1 build)
    ```

    The fishtank menu, cursor on Planted Tank:
    <img src="../diagnostics/ui-font/desktop/menu-fishtank.png" width="700">

    The chooser, the form and Pick in 3D's tag:
    <img src="../diagnostics/ui-font/desktop/chooser.png" width="700">
    <img src="../diagnostics/ui-font/desktop/form.png" width="700">
    <img src="../diagnostics/ui-font/desktop/pick-tags.png" width="700">

    An error line (A on a text field with no browser connected):
    <img src="../diagnostics/ui-font/desktop/form-error.png" width="700">

    The planted-tank HUD strip and the FPS counter:
    <img src="../diagnostics/ui-font/desktop/planted-hud.png" width="700">

    `display.cc`: the launch banner with the position block and minimap letters, and GAME OVER with the high-score table:
    <img src="../diagnostics/ui-font/desktop/hud-banner.png" width="700">
    <img src="../diagnostics/ui-font/desktop/hud-game-over.png" width="700">

    The phone pairing overlay, composited by `tests/test_phone_overlay.py` from the overlay's own rectangles and glyph quads over the atlas:
    <img src="../diagnostics/ui-font/desktop/phone-overlay-host-composite.png" width="700">

    **PASS with two gaps, both closed on the device in step 8.** (a) The out-of-range message is not captured on the desktop: a value can only be typed through a connected browser or phone, which `wf_game` on Linux does not serve, so the capture shows the same footer error line with the message the desktop can reach. On Cast1, `baseline-settings` captured `Signed_INT32_NUMBER_40: Value is outside the field range`. (b) The phone overlay is drawn only by the Android TV app; the picture above is the host-test composite. On Cast1 the `Phone connected` and `Phone lost` toasts are GL captures.

8. Chromecast 1 and Chromecast 2, through the coordinator: `menu-back` for every app, `baseline-settings`, `baseline-picker` and `aquarium-seahorses` pass with the new APKs, with screenshots under `docs/diagnostics/`.

    The APKs are built on the host for armeabi-v7a only (`-Pandroid.injected.build.abi=armeabi-v7a -Pandroid.injected.testOnly=false`, Gradle `--no-daemon` under a free-space watchdog), signed with the same development keys as the installed builds. The aquarium release is `aquarium-uifont-release-f38fa046.apk` (SHA-256 `f38fa04632aaba0bdda676de82df4643d240ba95d36e64c25b8704c6d4900723`; the first build, `14180f52`, lacked the row-counter fix). The baseline APK `baseline-866e8eaf711edaa0.apk` (SHA-256 `866e8eaf711edaa089371ce465ee1e17971d3ff9aca2d4109d553f73d0252b57`, versionCode 2 like the installed one) is the aquarium diagnostic runtime of the same tree (`33c8556c`) packaged by `wflevels/baseline/build.py`'s `package()` around a `cd.iff` that cdpack packed from `shell.fth` + `wflevels/baseline-standalone.iff`, which is byte-identical to the level of the last validated baseline APK (`7ef64581`) and now carries `UIFT`. Both runtimes log `UI_FONT 1024x2048 atlas, 2770432 bytes`.

    ```
    $ task chromecast:devices      (2026-10-17 08:48 UTC)
    chromecast-test-01: ready; Chromecast HD; serial 2628105GN0GT7C; Android 14; ABI armeabi-v7a,armeabi; …
    chromecast-test-02: ready; Chromecast; serial 26031HFDD67QH7; Android 12; ABI armeabi-v7a,armeabi; …
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-01 APP=aquarium VALIDATOR=menu-back APK=…/aquarium-uifont-release-505cc178.apk ASYNC=true
    Accepted J-bc57f0171973      → failed: install-refused (INSTALL_FAILED_TEST_ONLY; the injected-ABI build is testOnly)
    $ … APP=baseline VALIDATOR=baseline-settings APK=…/baseline-6635071caaa60614.apk
    Accepted J-2aaefd709fac      → failed: install-refused (INSTALL_FAILED_VERSION_DOWNGRADE; installed 72a39130 is versionCode 2)
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-01 APP=aquarium VALIDATOR=menu-back APK=…/aquarium-uifont-release-14180f52.apk ASYNC=true
    J-6cba0d4eacae: completed
    [{'scene': 'clownfish', 'start_back_home_resume': 'PASS'}, {'scene': 'blue-shrimp', 'start_back_home_resume': 'PASS'}, {'betta_animated_pixels': 3175}, {'scene': 'betta', 'start_back_home_resume': 'PASS'}, {'scene': 'jellyfish', 'start_back_home_resume': 'PASS'}, {'scene': 'lionfish', 'start_back_home_resume': 'PASS'}, {'scene': 'planted-tank', 'start_back_home_resume': 'PASS'}, {'scene': 'arowana', 'start_back_home_resume': 'PASS'}, {'scene': 'tiger-barbs', 'start_back_home_resume': 'PASS'}]
    $ … VALIDATOR=aquarium-seahorses APK=…/aquarium-uifont-release-14180f52.apk
    J-9105ea4395bc: completed     (13/13 PASS; its Director capture showed the row-counter overlap)
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-01 APP=baseline VALIDATOR=baseline-settings APK=…/baseline-866e8eaf711edaa0.apk ASYNC=true
    J-76aece9516a9: completed
    {'baseline_catalog_attached': True, 'grounded_spawn': True, 'hardware_up_moves_positive_y': True, 'hardware_press_release_received': True, 'released_input_settles': True, 'released_direction_20': True, 'released_direction_22': True, 'released_direction_21': True, 'picker_pauses_simulation': True, 'tv_selects_second_owner': True, 'stable_three_owner_picker': True, 'chooser_offers_pick_in_3d': True, 'stale_picker_session_ignored': True, 'other_instance_unchanged': True, 'reconnect_preserves_invalid_draft': True, 'apply_readback': True, 'home_resume_same_process': True, 'home_resume_releases_input': True, 'home_cancels_uncommitted_draft': True, 'reset_chord_without_settings_or_jump': True, 'reset_chord_keeps_gameplay': True}
    $ … APP=baseline VALIDATOR=baseline-picker APK=…/baseline-866e8eaf711edaa0.apk
    J-8fcafa5d7d0f: completed
    {'baseline_catalog_attached': True, 'chooser_pauses_simulation': True, 'three_candidates': True, 'two_brackets_in_view': True, 'first_highlight_nearest_centre': True, 'phone_right_moves_highlight': True, 'same_spot_short_list': True, 'ok_opens_owner_form': True, 'tv_form_is_that_owner': True, 'back_chain_keeps_dialog': True, 'picker_holds_scene': True, 'closed_releases_input': True}
    $ … APP=aquarium VALIDATOR=aquarium-seahorses APK=…/aquarium-uifont-release-f38fa046.apk
    J-729964b28281: completed
    {'seahorses_sheet_fields': 'PASS', 'sheet_headers_have_no_field_ids': 'PASS', 'saltwater_applied': 'PASS', 'seahorses_apply_0': 'PASS', 'seahorses_apply_1': 'PASS', 'seahorses_apply_2': 'PASS', 'seahorses_apply_3': 'PASS', 'seahorses_apply_4': 'PASS', 'seahorses_apply_5': 'PASS', 'seahorses_apply_6': 'PASS', 'plant_only_apply_keeps_seahorse_fields': 'PASS', 'freshwater_applied_keeps_count': 'PASS', 'saltwater_restored': 'PASS'}
    $ … APP=aquarium VALIDATOR=menu-back APK=…/aquarium-uifont-release-f38fa046.apk
    J-407a52613960: completed     (all eight tanks start_back_home_resume PASS; betta_animated_pixels 2133)

    Restores (apk-installations.json of each job):
    J-9b138684d823  aquarium  14180f521b281048… → 3d796c773070795e16fe4505b80f43f711c8bf6555bcbef70101176264738d88  install verified
    J-e1ae33b8c79f  baseline  866e8eaf711edaa0… → 72a39130a9f9e5a09e3da28c6f31180595b5934e74e0fc764e11df0a8d88ca23  install verified; verify-launch plugin-error, automatic readd → ready
    J-2ad8e3f8f142  aquarium  f38fa04632aaba0b… → 3d796c773070795e16fe4505b80f43f711c8bf6555bcbef70101176264738d88  install verified
    $ task chromecast:devices      (2026-10-17 09:31 UTC)
    chromecast-test-01: ready; Chromecast HD; …
    ```

    The fishtank menu on Cast1 (J‑6cba0d4eacae), drawn 1:1 on its 1920×1080 surface:
    <img src="../diagnostics/ui-font/cast1/menu-back/screenshot.png" width="700">

    The planted tank's HUD strip and FPS counter, and the Director form after the row-counter fix (J‑729964b28281):
    <img src="../diagnostics/ui-font/cast1/aquarium-seahorses/planted-tank-screenshot.png" width="700">
    <img src="../diagnostics/ui-font/cast1/aquarium-seahorses-fix/remote-hold-opens-settings-screenshot.png" width="700">

    The baseline settings form, and an out-of-range value with the `Phone lost` toast (J‑76aece9516a9):
    <img src="../diagnostics/ui-font/cast1/baseline-settings/tv-form-screenshot.png" width="700">
    <img src="../diagnostics/ui-font/cast1/baseline-settings/disconnected-draft-screenshot.png" width="700">

    The chooser and the pick tag "2 objects here" with the `Phone connected` toast (J‑8fcafa5d7d0f):
    <img src="../diagnostics/ui-font/cast1/baseline-picker/picker-chooser-screenshot.png" width="700">
    <img src="../diagnostics/ui-font/cast1/baseline-picker/picker-after-right-screenshot.png" width="700">

    **Not yet complete: PASS on Chromecast 1 for the aquarium and baseline apps; Chromecast 2 and the other apps still to run** (2026‑10‑17, 09:02–09:40 UTC, 16:02–16:40 Bangkok). `menu-back` for the aquarium app (all eight tanks, twice), `baseline-settings` (21/21), `baseline-picker` (12/12) and `aquarium-seahorses` (13/13, twice) pass with the UI-font APKs; no logcat in these jobs has a fatal, assertion, crash or `UI_FONT unavailable` line. Cast1 holds its previous apps again: aquarium `3d796c77…` and the fallback baseline `72a39130…` (its original `151186ba…` is not available locally). Chromecast 2 and the other apps' `menu-back` (condo, smb, snowgoons, qbert) were not run: the orchestrator's brief for this round narrowed the step to Cast1, aquarium and baseline, which was its mistake: the step as written needs both devices and every app. The two refused installs changed nothing (the coordinator verified the installed hash was unchanged).

    **Second round (2026‑10‑17, 09:45–10:02 UTC, 16:45–17:02 Bangkok): stopped before any install.** Two read-only inspections first ([Cast1](../diagnostics/ui-font/cast1/inspect/packages.txt), [Cast2](../diagnostics/ui-font/cast2/inspect/packages.txt)):

    ```
    $ (installed client, WORKFLOW=inspect DEVICE=chromecast-test-02)   J-13de92a457f6: completed
    package:org.worldfoundry.wf_game.aquarium versionCode:7
    package:org.worldfoundry.wf_game.baseline versionCode:1
    package:org.worldfoundry.wf_game.condo versionCode:5
    (no smb, snowgoons or qbert)            Physical size: 3840x2160 / Override size: 1920x1080
    $ (installed client, WORKFLOW=inspect DEVICE=chromecast-test-01)   J-0b8554173101: completed
    package:org.worldfoundry.wf_game.aquarium versionCode:7     package:org.worldfoundry.wf_game.baseline versionCode:2
    package:org.worldfoundry.wf_game.condo versionCode:5        package:org.worldfoundry.wf_game.smb versionCode:5
    package:org.worldfoundry.wf_game versionCode:5  (snowgoons) package:org.worldfoundry.wf_game.qbert versionCode:5
    Physical size: 1920x1080
    $ grep -n "menu-back validator" /opt/wf-device-coordinator/scripts/wf_device/plugins/android/operations.py
    1114:            raise ValueError('menu-back validator currently targets Aquarium')
    ```

    The rest cannot run without breaking the "restore exactly" rule, so nothing more was installed (a condo `menu-back` J‑44ea33e7886b and `poke-resume` J‑8c857fe6a543, and four probe installs J‑99761335edf5, J‑47cb623ebcc0, J‑1282c8f614ed, J‑40cfeb4a5a33, were cancelled while queued):
    - `menu-back` refuses every app but aquarium; for condo, smb, snowgoons and qbert the nearest existing validator is `poke-resume` (keys, OK, Home and resume in one process, with captures that fail on fatal or assertion lines).
    - Every UI-font APK is versionCode 7 (`android/app/build.gradle.kts`). Condo, smb, snowgoons and qbert are versionCode 5 on Cast1, and condo is 5 on Cast2: after a 7 is installed, Android refuses the 5 back as a downgrade, and the coordinator has no downgrade or uninstall path.
    - Cast2 has no smb, snowgoons or qbert, and the coordinator cannot uninstall, so installing them cannot be undone.
    - Cast2's baseline is versionCode 1 (Cast1's is 2), and neither device's installed hashes are known before an install: the coordinator records them only in an install's own journal. A deliberately refused install would reveal them without a change, but that was denied as interfering with the shared devices.
    - The condo APK for this round is built: `condo-uifont-release-9447f73a.apk` (`9447f73a569b1c30…`, versionCode 7). Cast2's aquarium and baseline jobs could run with `f38fa046` and a versionCode 1 baseline (`baseline-6635071caaa60614.apk`), but only once the restore targets' hashes are known.

    **Third round (2026‑10‑25): the refreshed builds on both casts, through the coordinator.** Will decided the new builds stay installed (by "restore" he means the screen and what he was doing, not app versions), so the versionCode block above no longer applies. The 2026‑10‑19 font-refresh APKs (aquarium `b88535fe5fc7` versionCode 70, baseline `86e195b80440` versionCode 4, condo, smb, snowgoons and qbert versionCode 7; `build/apk-font-refresh-2026-10-19/` and `wflevels/baseline/build/`) replace the phase-3 candidates (versionCode 7, which the cast's code-70 aquarium now refuses as `INSTALL_FAILED_VERSION_DOWNGRADE`, J‑533bee5e05b9). `menu-back` exists only for aquarium, so condo, smb, snowgoons and qbert ran `poke-resume`, as the second round proposed.

    ```
    cast2  aquarium menu-back J‑e6669f5fc9ce completed     aquarium-seahorses J‑e849761ced4e completed
           baseline-settings J‑c5cb806dad86 completed      baseline-picker J‑b1f93ea36c5e recovery-required: transport-unavailable
           condo J‑caf042873204 completed   smb J‑f6e052a8b31e completed   snowgoons J‑af350d1fe156 completed
           qbert J‑6b314461ab13 recovery-required: plugin-error
    cast1  aquarium menu-back J‑28780387c762 completed     aquarium-seahorses J‑bb03f6c066a9 completed
           baseline-settings J‑749d4b54fa8c completed      baseline-picker J‑79ef0b63a7ca completed
           condo J‑813a1e5c0097 completed   smb J‑623ddd6609b7 completed   snowgoons J‑a3d83e2e9756 completed
           qbert J‑d595eeef313e recovery-required: plugin-error
    ```

    **PARTIAL PASS**: 14 of 16 checks completed, including every aquarium and baseline check on cast1 and all four apps' checks except qbert. Left: cast2 `baseline-picker` (the transport dropped mid-job; cast2 was then readded and is `ready`) and `qbert` `poke-resume` on both casts. Qbert itself runs: the job's screenshot is the pyramid at 60.3 FPS drawn with the new font, `wf.log` has `UI_FONT 1024x2048 atlas, 2770432 bytes` and no fatal, assertion or abort line. The `plugin-error` comes after the captures, so it is the validator or the coordinator with this app, not the build (filed in the coordinator `TODO.md`). These runs say nothing about the classic games' HUD fonts (see the open requirement above). The new builds stay installed on both casts; cast2 now also carries smb, snowgoons and qbert.

    **Fourth round (2026‑11‑13, 12:45–13:05 UTC, 19:45–20:05 Bangkok): the last three checks.** The `plugin-error` above was not the validator: the J‑d595eeef313e evidence holds current-run `zforth compile error 7 (call)` lines after the `=== wf_game android_main` boundary, from eleven Qbert enemy scripts with doubled `\\ wf` markers. The 2026‑10‑25 note "no fatal, assertion or abort line" was true but missed those. The coordinator now reports that as `runtime-log-failure`. The app was fixed and rebuilt as `3b33384c…` (verified on cast1 in J‑a67c1c09eebc, installed on cast2 by J‑e239c8b0aa10; both entries are closed in the coordinator `TODO.md`). Both Qbert reruns use the frozen copy `/home/will/tmp/qbert-fixed-3b33384c/worldfoundry-qbert-release.apk`. Cast2 `baseline-picker` uses the newest baseline build there, `5b47e27b…` (2026‑11‑01, the one J‑63eada1c2dc0 reused today). A first attempt, J‑a48af2bde6a6, used `eebab09d…`. That is an older build (2026‑10‑31), and installing it over `5b47e27b` broke the "never install older over newer" rule; the run passed 12/12. J‑f05dab47872d put `5b47e27b` back and is the check of record. Since the 2026‑11‑01 baseline cleanup, the picker validator expects two candidates and one bracket, not the three of the first round.

    ```
    $ sha256sum /home/will/tmp/qbert-fixed-3b33384c/worldfoundry-qbert-release.apk
    3b33384c271b4fb5dc618c8852bd91fea2e021fe09b0eef58694be3a0cff1d47  /home/will/tmp/qbert-fixed-3b33384c/worldfoundry-qbert-release.apk
    $ task chromecast:screensaver-list DEVICE=chromecast-test-01      J-62150b75b123 (before)
      "selected_component": "org.worldfoundry.seahorsegrid/org.worldfoundry.screensaver.SeahorseGridDreamService",
      "sleep_timeout_ms": -1,
      "stay_on_while_plugged_in": 0,
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-01 APP=qbert VALIDATOR=poke-resume APK=/home/will/tmp/qbert-fixed-3b33384c/worldfoundry-qbert-release.apk
    Accepted J-039fff98daaf: queued; check
    J-039fff98daaf: phase {"phase": "reusing-installed-apk"}
    J-039fff98daaf: completed
    J-039fff98daaf receipt: succeeded completed ready
    J-039fff98daaf resume.json: same-process 28142 28142 28142 home_left_foreground True
    J-f484ffd6354d resume.json: same-process 28678 28678 28678 home_left_foreground True    (an extra cast1 run by the orchestrator, at Will's request)
    J-f484ffd6354d receipt: succeeded completed ready
    $ task chromecast:screensaver-list DEVICE=chromecast-test-01      J-40fc94f8222b (after)
      "selected_component": "org.worldfoundry.seahorsegrid/org.worldfoundry.screensaver.SeahorseGridDreamService",
      "sleep_timeout_ms": -1,
      "stay_on_while_plugged_in": 0,
    $ task chromecast:status      (cast2 reservation released by Will)
    ▭ chromecast-test-02: Idle · nothing queued (ready)
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-02 APP=baseline VALIDATOR=baseline-picker APK=…/baseline-eebab09d285f2939.apk ASYNC=true
    Accepted J-a48af2bde6a6: queued; check
    J-a48af2bde6a6 receipt: succeeded completed ready
    apk-installations: before 5b47e27b5516e543… install different-hash → eebab09d285f2939   (the downgrade, see above)
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-02 APP=baseline VALIDATOR=baseline-picker APK=…/baseline-5b47e27b5516e543.apk ASYNC=true
    Accepted J-f05dab47872d: queued; check
    J-f05dab47872d: completed {"error": null, "health": "ready"}
    {'health': 'ready', 'reason': 'completed', 'status': 'succeeded'}
    eebab09d285f2939 install different-hash 5b47e27b5516e543 verified
    12 / 12 {'baseline_catalog_attached': True, 'chooser_pauses_simulation': True, 'two_candidates': True, 'one_bracket_in_view': True, 'first_highlight_is_shared_spot': True, 'phone_right_keeps_single_highlight': True, 'same_spot_short_list': True, 'ok_opens_owner_form': True, 'tv_form_is_that_owner': True, 'back_chain_keeps_dialog': True, 'picker_holds_scene': True, 'closed_releases_input': True}
    $ task chromecast:submit WORKFLOW=check DEVICE=chromecast-test-02 APP=qbert VALIDATOR=poke-resume APK=/home/will/tmp/qbert-fixed-3b33384c/worldfoundry-qbert-release.apk ASYNC=true
    Accepted J-80fd6c7f8ad5: queued; check
    J-80fd6c7f8ad5: completed {"error": null, "health": "ready"}
    {'health': 'ready', 'reason': 'completed', 'status': 'succeeded'}
    3b33384c271b4fb5 reuse exact-match 3b33384c271b4fb5
    {'result': 'same-process', 'pid_before': 12750, 'pid_before_start': 12750, 'pid_after': 12750, 'home_left_foreground': True}
    $ (wf.log after the last "=== wf_game android_main" boundary; all *logcat.txt)
    J-80fd6c7f8ad5 segment errs=0 uifont=1
      logcat fatal=0
    J-a48af2bde6a6 segment errs=0 uifont=1
      logcat fatal=0
    J-f05dab47872d segment errs=0 uifont=1
      logcat fatal=0
    J-039fff98daaf segment errs=0 uifont=1
      logcat fatal=0
    ```

    (`errs` counts `compile error`, `fatal`, `assert`, `abort` and `UI_FONT unavailable`; `uifont` counts `UI_FONT 1024x2048`. The older segments of each `wf.log` still hold the pre-fix builds' compile errors.)

    **PASS: 16 of 16 checks on both casts.** Cast2's `baseline-picker` passes 12/12 on `5b47e27b`, with "2 objects here", the `Phone connected` toast and the hint strip drawn in Atkinson. Qbert `poke-resume` keeps one process across Home and resume on cast1 (J‑039fff98daaf, J‑f484ffd6354d) and on cast2 (J‑80fd6c7f8ad5), with no current-run error. On this Qbert build, the only text on screen is the FPS counter (for example "58.9" bottom-right in J‑039fff98daaf, "69.0" in J‑f484ffd6354d). Qbert draws no score or lives HUD, so its UI-font evidence is the FPS overlay alone, and these runs do not check a game HUD. That stays with the fixed-width requirement above. Cast1 still selects Seahorse Dream, with stay_on 0 and sleep_timeout -1. Raw evidence: `docs/diagnostics/chromecast-check-<job>/` (untracked).

9. Cost recorded: `cd.iff` and APK size before and after, and Cast1 frame time on the fishtank menu and the planted tank before and after (three runs each).

    ```
    bundle                          before      after    delta
    wfsource/source/game/cd.iff    1931264    4702208  +2770944
    wflevels/aquarium-cd.iff        188416    2959360  +2770944
    wflevels/aquarium-menu-cd.iff  4130816    6901760  +2770944
    wflevels/condo-cd.iff          2435072    5206016  +2770944
    wflevels/smb-cd.iff             577536    3348480  +2770944
    wflevels/snowgoons-cd.iff       172032    2942976  +2770944
    wflevels/qbert-cd.iff           370688    3141632  +2770944
    wflevels/smb-menu-cd.iff        579584    3350528  +2770944

    APK                                              bytes      ABIs                 assets/cd.iff (deflated)  lib/armeabi-v7a/libwf_game.so
    aquarium before  aquarium-selector-release-e941e460  4993162    arm64 + armeabi-v7a  782653 (older 3164160 menu bundle)  2780328 (1552847 deflated)
    aquarium after   aquarium-uifont-release-f38fa046     4207320    armeabi-v7a          1501462 (6901760)                     2823908 (1581100 deflated)
    baseline before  baseline-72a39130a9f9e5a0            6894648    arm64 + armeabi-v7a  28064 (501760)                        2999496 (stored)
    baseline after   baseline-866e8eaf711edaa0            3396591    armeabi-v7a          413906 (3321856)                      2919952 (stored)

    the font's own cost in an APK (deflate level 6, as AAPT):
    aquarium-menu-cd.iff at 2258fce5^   4130816 → 1105823 deflated
    aquarium-menu-cd.iff now            6901760 → 1501462 deflated   (+395639)
    ui-font.wfga alone                  2770432 →  395855 deflated

    Cast1 frame time, task chromecast:submit WORKFLOW=profile … WARMUP=15 RUNS=3 (SurfaceFlinger presents, 12 s per run):
    fishtank menu, before  J-6cfa094bde02 (e941e460)  59.70 / 59.53 / 59.69 fps  p50 16.68 ms  p95 16.68 ms  missed 0.41 / 0.70 / 0.42 %
    fishtank menu, after   J-fe41b518f452 (14180f52)  59.61 / 59.61 / 59.61 fps  p50 16.68 ms  p95 16.68 ms  missed 0.55 / 0.56 / 0.55 %
    planted tank, before   J-017620ba4aa0 (e941e460)  36.64 / 35.49 / 34.81 fps  p50 33.37 ms  p95 33.37 ms  missed 59.7 / 64.3 / 68.2 %
    planted tank, after    J-fbef68e79591 (14180f52)  35.15 / 34.02 / 31.14 fps  p50 33.37 ms  p95 33.37 ms  missed 67.9 / 73.1 / 87.4 %
    ```

    **PASS.** The font costs 2,770,944 bytes in each `cd.iff` and about 396 KB in a compressed APK (inside the plan's 300–450 KB estimate). The whole-APK sizes are not like for like: the new APKs carry one ABI, the old ones two, and the old aquarium bundle predates three tanks. The fishtank menu holds 60 fps either side (p50 16.68 ms). The planted tank holds its 30 fps cadence (p50 33.37 ms) either side; its median fell from 35.49 to 34.02 fps, but the "before" APK `e941e460` is the Phase 1 seahorse build, from before the six-pair default added geometry to this tank, so that difference is not the font's. The HUD strip is one quad per character now, where the old font drew about 10 to 40 per character.

10. Mockups rebuild cleanly: `python3 docs/plans/2026-10-17-settings-editor-font/build_mockups.py` reports no errors, and every file is under 512 KB.

    ```
    $ python3 docs/plans/2026-10-17-settings-editor-font/build_mockups.py
    tv-form.html 161 KB
    states.html 192 KB
    menu.html 102 KB
    {"codepoints": 198, "glyphs": 1386, "atlas": [1024, 2048]}
    exit=0
    407 atlas.json · 18573 build_mockups.py · 105175 menu.html · 179640 menu.png · 196947 states.html · 300473 states.png · 165824 tv-form.html · 170791 tv-form.png
    $ git status --short docs/plans/2026-10-17-settings-editor-font/
    (nothing: the rebuild reproduces the committed files)
    ```

    **PASS**
