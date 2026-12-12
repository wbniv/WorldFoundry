# Cloudgate Gompa: an About sheet in the level's settings

**Status:** plan awaiting review · **Decisions so far:** Will (2026‑12‑12): add an About page to the mountain village's settings with its name, its version number and a small version of some concept artwork; the TV form gets an image row (an engine change, approved), and the artwork is **not an independent file**: it lives in the level's own chunks · **Level:** `monastery_village` (Cloudgate Gompa; "the mountain village" in Will's words, the prayer-flag village) · **Mockups:** [TV](2026-12-12-gompa-about-sheet/about-tv.html) · [phone](2026-12-12-gompa-about-sheet/about-phone.html)

[![The real About sheet, captured from the engine](2026-12-12-gompa-about-sheet/about-real.png)](2026-12-12-gompa-about-sheet/about-real.png)
The capture above is the real engine on the built Gompa (`tests/capture_gompa_about_sheet.py`, 1920 × 1080, Xvfb in the container); the mockups below were the target.

[![About sheet on the TV, mockup](2026-12-12-gompa-about-sheet/about-tv.png)](2026-12-12-gompa-about-sheet/about-tv.html)
[![About sheet on the phone](2026-12-12-gompa-about-sheet/about-phone.png)](2026-12-12-gompa-about-sheet/about-phone.html)

## What the sheet shows

A last sheet, **About**, after Display, in the TV form's rail and the phone form's tabs. Three read-only rows, drawn dimmed with a padlock like every read-only row:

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
2. ~~**Forms:**~~ engine side done 2026‑12‑12: `engine/about_card.h` (parse, the active card, the picture as runs of one colour); `level.cc` reads the `ABUT` locator beside `IPLT`; a new `Control::About` in `runtime_property_presentation.hpp`; the TV form draws Name, Version and a 384 × 216 picture (128 × 72 cells, one rectangle a run); the touch form draws name, version and a 96 × 54 picture in its one row. A damaged card logs `ABOUT_CARD invalid …` and the sheet shows without it. Tests: `tests/test_about_card_cpp.py` (C++ reads what `about_art.py` writes) and the About case in `tests/test_runtime_property_presentation.py`; the engine builds in the container. **Still to do:** a desktop capture of the real sheet, once phase 3 gives the Gompa its field, replaces the mockup here.
3. ~~**Gompa:**~~ done 2026‑12‑12: `wfsource/source/oas/about_settings.inc` (the About sheet, last, `SHOW_AS_ABOUT`, never live) included by `monasterysettings.oas`; `monasterysettings.oad` and `.ht` regenerated; `wflevels/monastery_village/about.py` holds `NAME`, `VERSION = '1.0.0'` and the art and attaches the card; `build.sh` runs it after the palette table; the level was rebuilt in the Blender container and carries one `IPLT` and one `ABUT`; the phone asset lists `About` (id 153) as a read-only `about` entry; `tests/test_gompa_about.py`. The capture shows Name, Version and the thumbnail on the real sheet, with the padlock and the form paused. **Found, not mine:** the rebuild shifted three existing phone-asset ids (`Waterfall streaks` 147 to 146, `Show framerate` 150 to 149, `Mipmapping` now 151) because the committed `.oas` already lacked the old *Mipmapping test* field while the committed `actor-map.json` and asset were stale; and the Gompa has no phone asset in the clocks APK assets yet (`audit-level-settings.py` lists it as MISSING).
4. **Pack and device:** build the clocks pack, cast1 check that the form opens and the About sheet shows (a look, not a measurement), and that load time and level size are unchanged within noise.

## Tests

Field order unchanged for every existing id; the version string equals `VERSION`; the thumbnail chunk decodes to 256 × 144 and matches the source art; an unrelated level without the chunk opens its form with no About sheet; the sheet is read-only on both forms.

## Risks and open questions

- Which chunk, and whether it belongs in PERM or beside the settings object (phase 1).
- 110 kB is small beside Gompa's permanent page; it is counted in the perm budget.
- Whether other villages get an About sheet at once; the HOWTO now makes it standard for new villages, existing ones adopt it when next rebuilt.
