# Shared TV picker · 22 December 2026

The [design trial](../../plans/2026-12-22-shared-tv-picker.md) runs from the normal launcher in the Android screensaver APKs. The TV view draws engine captures supplied by each pack. The native selector owns input. Entry settings use the registered editor for the exported settings schema. Resolve it on demand. Changing the bound registry on every focus change had caused the settings host to swallow the held direction until release.

## Navigation run

The [Clocks](clocks.json) and [Aquarium](aquarium.json) coordinator scripts began by holding Up to reset the cursor. Both devices traversed all 25 clocks and all 14 tanks in order and in reverse. Each released frame matched its settled frame three seconds later byte for byte. Right paged six entries including when starting from Planted Tank. Holding OK opened its settings. Back closed them.

| App | Cast1 | Cast2 |
|---|---|---|
| Aquarium | [J‑32525876319a](cast1-aquarium/navigation.log) · [form](cast1-aquarium/settings.png) | [J‑9d60b05fc4ad](cast2-aquarium/navigation.log) · [form](cast2-aquarium/settings.png) |
| Clocks | [J‑854eefd20e15](cast1-clocks/navigation.log) · [released](cast1-clocks/released.png) | [J‑24d84ca09e4c](cast2-clocks/navigation.log) · [released](cast2-clocks/released.png) |

These first builds left the Android picker visible over a launched level. The engine log recorded the level starting and the capture still showed the list. The fix dismisses the view on exit from the native selector.

## Deployment verification

The [launch script](launch.json) records the initial focus, holds Up, pages to item seven, starts that scene and returns with Back. Compare the playing and returned captures. Each log uses zero-based level indices. Another session can change a saved position between jobs.

| App | Cast1 | Cast2 |
|---|---|---|
| Aquarium | J‑6d2b520d9256 · [playing](cast1-aquarium/playing.png) · [returned](cast1-aquarium/returned.png) | J‑3523003c9c40 · [playing](cast2-aquarium/playing.png) · [returned](cast2-aquarium/returned.png) |
| Clocks | J‑ce2113676b38 · [playing](cast1-clocks/playing.png) · [returned](cast1-clocks/returned.png) | J‑b4ef0c58c9ff · [playing](cast2-clocks/playing.png) · [returned](cast2-clocks/returned.png) |

| Release APK | SHA-256 |
|---|---|
| Aquarium | `72b532b6fff06d81309f7b25108c9b56225c0e6070f88b706bc3b54944dd63e1` |
| Clocks | `a0362a647075069f5056c7c8ce5a5547e4559896a447ef0f75678a148e18732b` |

All four coordinator receipts verified the installed hashes. On both TVs, Asian Arowana and Moon Lantern filled the screen and Back restored item seven. The first Aquarium run after updating opened on Crabs despite the previous script ending on Discus. A separate cold launch on cast2 with no input (J‑eb99d5fe3e84) restored Asian Arowana and matched the [returned frame](cast2-aquarium/returned.png) byte for byte.

## Scope and follow-up

The 39 thumbnails come from existing engine captures. Some still have a small FPS counter. Use HUD-free captures before public distribution. Only the Android launcher currently supplies the settings schema list. A desktop bundle without that metadata no longer has the old hard-coded Planted Tank shortcut.

The separate freshwater fixture check in `tests/test_aquarium_screensaver_catalog.py` fails on the integration checkout too. It reports a mismatch between the committed stand-alone level descriptor and the OAD. The APK asset checks verify the packaged level bytes against the stand-alone files.
