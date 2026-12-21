# About pages in Aquarium and Clocks

The [review gallery](../../investigations/2026-12-21-aquarium-clocks-about.html) shows the copy for 14 playable tanks and 24 clocks. The [shared catalogue](../../../wflevels/about_copy.inc) supplies the native forms. Each title must match the name embedded in the level’s About card, including case and punctuation. Run `python3 -m pytest -q tests/test_bundle_about_copy.py` after a rename or a menu change.

## Cloudgate Gompa

These images show the native forms’ rectangle and glyph draw lists using the built Gompa card and the bundled UI font. They are layout previews. The TV and portrait previews are reduced for review.

![TV layout with the About row focused](monastery_village-tv.png)

![Portrait phone layout showing the scroll controls](monastery_village-mobile.png)

![Landscape phone layout](monastery_village-landscape.png)

## Navigation checks

- On TV, move right from the About tab. Tide Harbour has enough text to scroll. Press Down to reach the final technique, open the artwork with OK, then press Back. The text should retain its position. Up returns to the title, then to the tab list.
- On a phone, swipe or use the arrow buttons when text extends beyond the panel. Tap the thumbnail to open the original image. Close and Back both return to the card.
- Seahorse Grid uses the global settings holder. It gains a display-only About tab from the embedded picture. No new editable setting is stored.

## Android deployment on December 21

| Device | Aquarium (14 cards) | 3D Clocks (24 cards) |
|---|---|---|
| Cast1 | Installed and launcher verified, J‑b2cb3b014acb | In-place update and launcher verified, J‑131d74d3c2cf |
| Pixel 8 Pro | Installed APK hash verified, J‑00e4c7ca3671. The foreground changed during the job, so launcher verification remains open. | Installed and launcher verified, J‑7a4fb8a5c3fa |
| Cast2 | Pending | Pending |

Cast2 ended the wireless debugging handshake during J‑069d0b00623c. Cast1 needed space for the update. J‑6fca7e3456bd verified Advent Calendar absent for users 0 and 10. On December 21, J‑a99f8895f22b reinstalled Advent Calendar and verified the APK hash and [launcher tile](advent-cast1-tile.png). The all-profile inventories before and after installation (J‑651dbcf5f0d8 and J‑120873252214) showed Advent Calendar on users 0 and 10 as the only package added. Free space went from 1.37 GiB to 1.33 GiB. No additional removals were needed.

The APKs passed asset checks for both menus and contain the shared copy on both ARM architectures. The launcher checks do not exercise individual About pages.

| Release | SHA-256 |
|---|---|
| Aquarium | `77877a13430501accaffb664ce36aefc760a5f51fd62f74bd7ef915db2821d97` |
| 3D Clocks | `5ec4f136e1563265b0288b11bc729866c9fddf21e951b103d6409a775b8c705e` |
