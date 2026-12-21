# Using Atkinson Hyperlegible Next in World Foundry

Use `wfui::Body` for an ordinary settings row, `wfui::Title` for a heading and `wfui::Pitch::Fixed` for a changing number. If you are editing a level name or About description, change the text in the level’s data. The existing form handles the font.

| I want to… | Start here |
|---|---|
| Change a menu label | Edit the [Clocks](../../wflevels/clocks-menu.manifest) or [Aquarium](../../wflevels/aquarium-menu.manifest) manifest. Check [character coverage](#check-character-coverage) and repack. |
| Set an About title and description on the same line | [Align the two runs on one baseline](#keep-a-title-and-description-together), then wrap the remaining words. |
| Draw a label or a counter | [Choose a variant](#choose-a-variant), then [draw one line](#draw-one-line). |
| Show more text than a row can hold | [Fit a label or wrap a paragraph](#fit-a-label-or-wrap-a-paragraph). |
| Add a missing character | [Update the atlas and the consumers](#update-the-atlas-and-the-consumers). |

## Choose a variant

The engine ships two weights, Regular (400) and SemiBold (600). The two names ending in `Bold` select SemiBold. The specimen uses the actual [UI atlas](../../wfsource/source/game/ui-font.wfga) and [engine layout](../../wfsource/source/game/ui_font.cc). Open the image at its original size to see the glyphs at 1:1.

[![Seven engine variants showing Tide Harbour and a comparison of proportional and fixed-width times](ui-font/specimen.png)](ui-font/specimen.png)

| C++ variant | Weight | Baked size | Line step | Typical use |
|---|---|---:|---:|---|
| `wfui::Small` | Regular | 28 | 37 | Help, TV About prose, FPS |
| `wfui::Body` | Regular | 36 | 48 | Settings labels and values |
| `wfui::BodyBold` | SemiBold | 36 | 48 | Emphasis within a form, touch headings |
| `wfui::Title` | SemiBold | 46 | 61 | Panel titles, TV About level names |
| `wfui::Menu` | Regular | 56 | 74 | Level chooser rows |
| `wfui::MenuBold` | SemiBold | 56 | 74 | Selected chooser row |
| `wfui::Display` | SemiBold | 80 | 105 | Main chooser heading |

Sizes and line steps are in logical pixels. Use `wfui::LineHeight(v)` for the default baseline spacing. It includes the ascent and descent. A 36 px face, for example, has a 48 px line step. Use the measured advance to place the next word.

The [level chooser](../../wfsource/source/game/level_menu.cc) fits the label using `MenuBold` before it draws either state. That keeps the same text visible as the selection moves. This desktop capture shows an earlier Aquarium roster.

[![WF Aquarium menu with a Display heading, Menu rows and the selected Planted Tank row in MenuBold](../diagnostics/ui-font/desktop/menu-fishtank.png)](../diagnostics/ui-font/desktop/menu-fishtank.png)

## Draw one line

The five C++ examples share the includes below. Call them after the game [loads the atlas at startup](../../wfsource/source/game/main.cc). In an existing UI painter, append to its glyph vector and reuse its transform. A new overlay can pass its own vector to `wfui::Draw(glyphs, width, height)` once, after drawing the background. Clear the vector before building a fresh frame.

```cpp
#include <game/ui_font.hp>
#include <algorithm>

void addHeading(std::vector<bitmaptext::Quad>& glyphs, int width, int height)
{
    if (width <= 0 || height <= 0 || !wfui::Loaded()) return;
    wfui::Transform t;
    t.s = std::min(width / 1920.f, height / 1080.f);
    t.ox = (width  - 1920.f * t.s) / 2;
    t.oy = (height - 1080.f * t.s) / 2;

    wfui::Text(glyphs, 960, 120, wfui::Title, 0xF1F2E4FFu,
               "Cloudgate Gompa", wfui::Middle, wfui::Centre, t);
}
```

The two anchors answer different questions. `Middle` puts the vertical middle of the font’s line box at y = 120. `Centre` puts the horizontal centre of the text’s advance at x = 960. The argument order is **vertical first, horizontal second**. Colours use `0xRRGGBBAA`, with alpha in the low byte.

| Placement | Vertical anchor | Horizontal alignment |
|---|---|---|
| Start at a panel’s top left | `Top` (ascender line) | `Left` |
| Centre a button label | `Middle` | `Centre` |
| Mix two sizes on one line | Same `Baseline` for both | `Left`, then advance x |
| Align a column of numbers | `Baseline` | `Right` |

`wfui::Width` measures a string. `wfui::Text` appends a quad for each visible glyph and returns the same advance. Both return **canvas units**, even when the output quads are scaled to surface pixels. A space advances the pen without drawing a quad. For a tight background around the ink, inspect the quad bounds too.

### Keep a title and description together

For a short line that fits, use the returned advance and add a measured space. Both runs share the same baseline.

```cpp
void addIntro(std::vector<bitmaptext::Quad>& glyphs, const wfui::Transform& t)
{
    float x = 72;
    constexpr float baseline = 180;
    x += wfui::Text(glyphs, x, baseline, wfui::Title, 0xF1F2E4FFu,
                    "Tide Harbour", wfui::Baseline, wfui::Left, t);
    x += wfui::Width(wfui::Small, " ");
    wfui::Text(glyphs, x, baseline, wfui::Small, 0xF1F2E4FFu,
               "Watch the tide rise.", wfui::Baseline, wfui::Left, t);
}
```

The Cloudgate Gompa preview shows how this works on a full About page. Measure each word in its own style and continue the description on the title’s last row when space permits. Let long cards scroll so the final technique stays accessible.

[![Cloudgate Gompa TV About layout showing a bold inline title, description, engine credit, techniques and artwork](../diagnostics/about-pages-2026-12-21/monastery_village-tv.png)](../diagnostics/about-pages-2026-12-21/monastery_village-tv.png)

Compare the TV layout above with the [portrait](../diagnostics/about-pages-2026-12-21/monastery_village-mobile.png) and [landscape](../diagnostics/about-pages-2026-12-21/monastery_village-landscape.png) phone layouts. These previews use the native draw lists. The browser review gallery uses CSS fonts and can wrap at different words.

## Fit a label or wrap a paragraph

**One line.** `wfui::Fit` preserves whole UTF-8 code points and adds `...` by default when it cuts the text. It measures proportional text. If the suffix alone is too wide, it can still return that suffix. Handle very narrow slots explicitly.

```cpp
std::string fitLabel(const std::string& label, float room)
{
    if (room <= 0) return {};
    const auto v = wfui::Body;
    const char* suffix = wfui::Width(v, "…") <= room ? "…" : "";
    return wfui::Fit(v, label, room, suffix);
}
```

**Several lines.** `wfui::Text` lays out a single run. For plain proportional paragraphs, use [`bitmaptext::Layout::Wrap`](../../wfsource/source/game/bitmap_text.cc) and draw its byte ranges. It handles spaces and explicit newlines. Each line’s `begin` and `end` are UTF-8 byte offsets. `TextBytes` takes a byte **count**.

```cpp
bool addParagraph(std::vector<bitmaptext::Quad>& glyphs,
                  const std::string& text, int room, int visibleRows,
                  const wfui::Transform& t, const char*& error)
{
    const auto v = wfui::Small;
    bitmaptext::Layout lines;
    if (!lines.Wrap(wfui::Catalog(), v, text.data(), int(text.size()),
                    room, error)) return false;
    for (int i = 0; i < std::min(visibleRows, lines.LineCount()); ++i) {
        const auto& line = lines.GetLine(i);
        wfui::TextBytes(glyphs, 72, 220 + i * wfui::LineHeight(v),
                        v, 0xF1F2E4FFu, text.data() + line.begin,
                        line.end - line.begin, wfui::Top, wfui::Left, t);
    }
    return true;
}
```

This example displays the first rows of a short paragraph. For longer text, keep the layout and vary the first visible row, or use `PageCount` and `PageForAnchor`. `Wrap` reports an error on invalid UTF-8, missing glyphs, a glyph wider than the row or a paragraph exceeding 1,024 lines. Check its return value before reading any ranges.

## Keep numbers steady

Use proportional spacing for prose. It applies the font’s advances and pair kerning. For a clock, score or FPS readout, pass `Pitch::Fixed` to both measurement and drawing. In the specimen, `11:11` and `08:48` measure 91 and 128 px proportionally, then 151 px each in fixed pitch, rounded to the nearest pixel.

```cpp
float addTime(std::vector<bitmaptext::Quad>& glyphs,
              const std::string& time, const wfui::Transform& t)
{
    constexpr auto pitch = wfui::Pitch::Fixed;
    const float width = wfui::Width(wfui::Title, time, pitch);
    wfui::Text(glyphs, 1848, 180, wfui::Title, 0xFFD28FFFu, time,
               wfui::Baseline, wfui::Right, t, pitch);
    return width;
}
```

Each code point gets one cell as wide as the widest digit, including punctuation. `CellWidth(v)` gives that width. Kerning is off. Use leading zeros for constant length or right-align values whose digit count changes. Wide letters can extend outside a digit cell. The [FPS overlay](../../wfsource/source/game/fps_overlay.cc) also caches the quads until the value or surface size changes.

![Fixed-pitch FPS counter showing 20.4](../diagnostics/ui-font/desktop/fps-fixed/fps-corner-after.png)

## Scale for the target surface

The [level menu](../../wfsource/source/game/level_menu.cc) uses a **1920 × 1080** canvas. The heading example above follows it. At 1280 × 720 the uniform scale is 2/3, so `Body` scales from 36 to 24 px. At 3840 × 2160 it scales to 72 px. Centring offsets absorb unused space on other aspect ratios.

| Where the text appears | Which units to use |
|---|---|
| New menu or overlay | Place text in canvas units. `Transform` scales both axes by `s`, then adds `ox` and `oy` in surface pixels. To fit a surface width, divide it by `s` first. |
| [TV and desktop settings](../../wfsource/source/game/runtime_property_ui.cc) | The form scales positions separately on x and y. Its `drawText` uses the smaller scale for the glyphs. Reuse that helper and measure with the same variant. |
| [Native touch settings](../../wfsource/source/game/runtime_property_touch.cc) | `Canvas::label` scales `Body` or `BodyBold` by `size * d / 36`. Here `d` is the effective layout density, reduced on short screens. A slot of `w` layout units allows `w * 36 / size` atlas units. |
| [Phone browser controller](../../wfsource/source/hal/phonepad/controller.html) | The page embeds two WOFF2 subsets at CSS weights 400 and 600. Browser layout is independent of the native atlas. |

For example, the About title is `Title` at 46 logical pixels on TV. Touch uses `BodyBold` at 22 layout units, with `Body` at 16 for the description. Test portrait and landscape separately. Keep the same transform for text and its hit area, including safe insets.

## Check character coverage

The committed atlas has **198 code points per variant**. It includes printable ASCII (U+0020–U+007E), U+00A0–U+00FF except soft hyphen (U+00AD) and micro sign (U+00B5), plus `– — ‘ ’ “ ” • … −`. For example, `Færy Garden` and `Café` work. A decomposed `e` followed by U+0301 falls outside the set. Prefer precomposed characters where available.

A single line drawn with `wfui::Text` substitutes `?` for a missing glyph. `Wrap` rejects it. Menu labels face an earlier check during packing. Each menu title, prompt, level name and optional screensaver label must fit **1–60 UTF-8 bytes** and use the allowed characters. A string can be narrow enough to fit visually and still exceed the byte limit.

Check a proposed label against the current bake inputs from the repository root. This uses the same coverage function as the baker. The C++ test below checks the actual atlas.

```sh
python3 - 'Færy Garden' <<'PY'
import runpy, sys
bake = runpy.run_path('scripts/bake-ui-font.py')
have = set(bake['coverage'](bake['FONTS']))
label = sys.argv[1]
size = len(label.encode('utf-8'))
missing = sorted({f'U+{ord(c):04X}' for c in label if ord(c) not in have})
print(size, 'UTF-8 bytes, missing', missing)
sys.exit(0 if 1 <= size <= 60 and not missing else 1)
PY
```

For an icon such as the TV Back arrow, follow [`remoteui::BackArrowMiddle`](../../wfsource/source/hal/remote_back_arrow.h). The menu reserves the arrow’s advance and draws the shape separately. Adding glyphs alone also cannot supply shaping for complex scripts. The native path positions one glyph per code point with pair kerning.

## Update the atlas and the consumers

Ordinary copy changes within the supported set need no font bake. When a character is missing, work outward from the source fonts.

1. **Check both faces.** [The font README](../../wfsource/fonts/atkinson-hyperlegible-next/README.md) records the pinned Regular and SemiBold files, licence and hashes. [The baker](../../scripts/bake-ui-font.py) intersects their character maps. Adding a code point to `WANT` only works if both files contain it.
2. **Extend coverage.** Keep `WANT` unique, preserve `?`, and check `missing` in the JSON summary below. Keep the seven entries in `VARIANTS` in their existing order. A new variant also needs coordinated changes to the [variant enum](../../wfsource/source/game/ui_font.hp), loader tables and tests.
3. **Keep menu readers in sync.** For characters used in menus, update `check_name` in [cdpack](../../wftools/cdpack-rs/src/main.rs), `Drawable` in [the engine](../../wfsource/source/game/level_menu.cc) and the Android [LevelCatalog](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LevelCatalog.java). Update both [coverage tests](../../tests/ui_font_test.cc) and [bake expectations](../../tests/test_ui_font_bake.py), including counts and dimensions if they change. Add a menu example that exercises the new character.
4. **Rebuild the shared assets.** Run the commands below. Engine changes require explicit approval under the [project instructions](../../AGENTS.md).

### Verify the current bake

Run from the repository root. The Linux test container supplies the rasterizer and font tools. It maps `/build` to the checkout’s `build-docker/` directory. This trial leaves the committed font untouched.

```sh
scripts/in-linux-container.sh python3 scripts/bake-ui-font.py \
  --out /build/ui-font-howto.wfga --json /build/ui-font-howto.json
cmp build-docker/ui-font-howto.wfga wfsource/source/game/ui-font.wfga
scripts/in-linux-container.sh python3 scripts/subset-phone-font.py --check
```

A matching `cmp` is silent. The current result is 1,386 glyph records, 38,947 kerning pairs and a 1024 × 2048 single-channel coverage texture. The full WFGA file occupies 2,770,432 bytes. An intentional coverage change will cause a difference. Inspect the JSON before replacing the committed files.

### Write the new assets and repack

Only run these two commands when you intend to update the tracked atlas and the controller’s embedded font block.

```sh
scripts/in-linux-container.sh python3 scripts/bake-ui-font.py
scripts/in-linux-container.sh python3 scripts/subset-phone-font.py
```

The controller subset omits kerning to fit the self-contained page’s 64 KiB limit. Run the controller size test below after changing coverage. Rebuild the host that serves the page when its HTML changes.

[cdpack](../../wftools/cdpack-rs/src/main.rs) stores the atlas once in the `UIFT` chunk of each `cd.iff`. Repack the affected bundles. Select the command for your target.

| Target | From the repository root |
|---|---|
| Desktop Clocks / Aquarium menus | `task clocks-update` / `task aquarium-update` |
| Android combined launcher and screensaver | `task build-clocks-apk` / `task build-aquarium-screensaver-apk` |
| SMB game and world chooser | `task build-cd-iff-smb`, then `task build-cd-iff-smb-menu` |
| Web build using the bare atlas | Rebuild the web assets and verify the preloaded `ui-font.wfga`. |

Gradle can package a stale bundle if invoked directly. The [bundle rebuild HOWTO](rebuilding-screensaver-bundles.md) explains which tasks repack the generated files. For a content check, compare the packed `UIFT` payload with the atlas, as [the menu test](../../tests/test_level_menu.py) does.

After rebuilding both SMB bundles, run `python3 -m pytest -q tests/test_level_menu.py::test_menu_bundle_is_current_and_keeps_the_smb_indices`. It checks the chooser bundle against a fresh pack and compares the level indices with the game bundle.

## Test and troubleshoot

Run the portable layout test with a C++17 compiler. It needs neither a display nor the full game. The bytes passed to `wfui::Load` must remain alive while the catalogue uses them.

```sh
c++ -std=c++17 -Iwfsource/source tests/ui_font_test.cc \
  wfsource/source/game/ui_font.cc wfsource/source/game/bitmap_text.cc \
  -o /tmp/wf-ui-font-test
/tmp/wf-ui-font-test wfsource/source/game/ui-font.wfga
```

For a configured CMake build, the equivalent test is `ctest --test-dir build -R '^ui_font$' --output-on-failure` after building the `ui_font_test` target. Also check the bake, controller and menu rules. Run the controller test on a host with the Python Playwright package installed.

```sh
scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider tests/test_ui_font_bake.py
python3 -m pytest -q tests/test_phone_controller_page.py::test_page_is_one_self_contained_file
python3 -m pytest -q tests/test_level_menu.py::test_utf8_menu \
  tests/test_level_menu.py::test_refuses_bad_manifests
```

| Symptom | What to check |
|---|---|
| `UI_FONT unavailable` at startup | Check [the loader](../../wfsource/source/game/ui_font_engine.cc). A normal run rejects a bundle missing `UIFT`. A Linux desktop `-L` run can use a bare or source-tree atlas, so check the packaged app too. |
| Old glyphs survive a rebake | Check which `cd.iff` the process opened. A usable bundled atlas takes precedence over a loose file. Repack and restart. |
| The label shifts or clips on selection | Measure both weights. Reserve the larger advance and account for any icon or padding before fitting. |
| Text overflows on touch only | Check layout density, safe insets and the conversion from layout width to atlas units. |
| A form shows `?` or the packer rejects a name | Check for combining marks, nonbreaking hyphens or pasted symbols. Compare the baker’s coverage with the menu allowlists. |

### Reproduce the specimen

The [standalone example](ui-font/specimen.cc) calls `wfui::Load` and `wfui::Text`, then composites the emitted quads from the atlas coverage bytes. It writes a PPM to standard output. Use ImageMagick to save the PNG.

```sh
c++ -std=c++17 -Iwfsource/source docs/howto/ui-font/specimen.cc \
  wfsource/source/game/ui_font.cc wfsource/source/game/bitmap_text.cc \
  -o /tmp/wf-font-sheet
/tmp/wf-font-sheet wfsource/source/game/ui-font.wfga > /tmp/wf-font-sheet.ppm
convert /tmp/wf-font-sheet.ppm -strip docs/howto/ui-font/specimen.png
```

See the [API reference](../../wfsource/source/game/ui_font.hp), [original design and verification](../plans/2026-10-17-settings-editor-font.md) and [desktop screenshot harness](../../tests/ui_font_screenshots.py).
