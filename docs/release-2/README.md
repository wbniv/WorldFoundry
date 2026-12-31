# World Foundry 2.0 release preview

Open [index.html](index.html) directly. The preview has no server or build dependency at viewing time. [Palette](palette.html) shows the CSS swatches.

## Replacing artwork

1. Find the key in [sources.json](sources.json). Demo keys match the level IDs in [demos.js](demos.js). A [feature](features.js) can use the same key as its fourth field. The hero uses three of these keys in [gallery.js](gallery.js).
2. Refresh the referenced capture or change its repository-relative source. A width and quality request a WebP thumbnail from ImageMagick’s `convert`. A WebP source without those options is copied as supplied.
3. Run `python3 docs/release-2/media.py` from the repository root. It checks the source bytes, conversion settings and thumbnail bytes against [media-lock.json](media-lock.json). It rebuilds only changed or missing files. Commit the source, recipe, generated WebP and lock changes together.
4. Run `python3 docs/release-2/media.py --check` for a read-only check. Run `python3 -m pytest -q tests/test_release_gallery.py` to check the cards and dependencies too. Review both card and expanded views for cropping and any visible FPS overlay before publishing.

The dependency starts at the approved picture. Rebuilding a level does not automatically take another screenshot. Most sources are existing captures in docs or previews from the Android scene picker. The two local captures come from the desktop walkthrough camera check (`runtime-640.png`) and the Crab Choir check (`loud.png`). Replace these after reviewing new runs.

## Cards without screenshots

The Languages filter compares snippets that copy one mailbox to another. The WebAssembly excerpt assumes the host function imports in the [language guide](../scripting-languages.md#reference-scripts-snowgoons-player--director). Features without a screenshot or code sample use an illustration from [symbols.js](symbols.js). Assign a motif by title when adding a card. Remove its motif when adding a screenshot. Keep the category labels readable without relying on colour.
