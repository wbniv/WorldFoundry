# World Foundry 2.0 release page

Build a local, standalone [preview](../release-2/index.html) in this checkout. Keep the production site and engine untouched.

1. Start with the [December 18 inventory](../investigations/2026-12-18-world-foundry-2026-new-features.md). Check later plans against implementation commits through December 31. Include working features, keep platform limits in the copy and omit proposals, retired experiments and unfinished claims. Give each independent capability or upgrade one card. Use levels, clocks and tanks only as illustrations of what changed. Exclude individual scenes from the feature count and category filters. Keep source references beside the copy for review.
2. Follow [Homeboard](https://biohack.net/homeboard/) with a browsable collection of illustrated cards. Use the worldfoundry.org design system, logo, Anton and Space Grotesk. Lead with a scene from the project. Give readers a short path to the browser player and a way to find a particular change by category or keyword.
3. List the examples in a separate Demos section with independent navigation, search, filters and count. Check the Clocks, Aquarium, Advent, main CD and platform game menus against the level IDs in [demos.js](../release-2/demos.js). Include standalone scenes, studies and distinct authoring variants. Present the condo once under Condo walkthrough. Keep alternate controls, recording builds and the balcony inspection study out of the public list. Omit duplicate screensaver packages, benchmarks, regression fixtures and asset-only projects.
4. Test the local file at desktop and phone widths. Check images for FPS overlays, exercise filtering and keyboard navigation, check links and open the preview in Chrome.
5. Before publication, reconcile cards with the final release tag and supported builds, confirm image rights and public links, then integrate into the worldfoundry.org Astro site. The preview makes no release date or download availability commitment.

## Language cards

Give **each scripting language its own card** in a Languages filter on the [v2 release page](../release-2/index.html#features). Preserve the separate Scripting filter for shared features such as debugging and mailbox access. Check the [language guide](../scripting-languages.md), [build options](../../CMakeLists.txt) and [desktop development preset](../../cmake/wf-game-dev.cmake) whenever this list changes.

| Card | What to show |
|---|---|
| Forth | zForth for shipped levels on desktop, mobile and web. Name the optional Forth interpreters on the same card. |
| Lua 5.4 | Per-actor environments in the desktop development build. |
| PILOT | Built-in desktop interpreter and a link to the PILOT demo. |
| Fennel | Optional Lisp syntax compiled to Lua. |
| JavaScript | Optional QuickJS and JerryScript choices with their different language capabilities. |
| Wren | Optional actor scripting with Wren. |
| WebAssembly | Optional WAMR module target. Distinguish loading a script module from running the browser player. |

Keep one card per language even if several interpreters implement it. Give each a short code example or a distinctive visual. Confirm that searching by interpreter name finds the language and that the cards state build availability.

## Artwork and maintenance

Use a named image source for each demo and share it by name wherever the feature grid or hero uses that scene. Track approved captures and thumbnail settings in the repository. Provide a command to refresh changed sources and a check for stale or missing outputs. Improving a level may require a fresh capture before the gallery reflects it.

Use category-specific background colours and relevant artwork on every card. For abstract features, use purpose-drawn symbols or code examples. Keep the brand red for primary actions. Check contrast, image crops, palette swatches and filters in the rendered page.
