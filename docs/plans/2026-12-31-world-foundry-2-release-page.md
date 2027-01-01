# World Foundry 2.0 release page

**Private preview · 1 January 2027.** The [release page](https://preview.worldfoundry.org/v2/) shows 92 features. Select a screenshot to enlarge it. The **Demos** navigation link and **Play in browser** open the [separate playable gallery](https://preview.worldfoundry.org/v2/play/), with 72 demos followed by 34 playable feature examples. Both pages use the same shared password. The [playback plan](2027-01-01-release-card-to-live-level.md) records the deployed transition and test results.

**Next step · 2 January.** [One study per playable feature](2027-01-02-feature-studies.md) gives each card in **Features in action** its own level. Keep the 72 regular demos separate.

Keep the [standalone file preview](../release-2/index.html) available for offline review. The public site remains unchanged.

1. Start with the [December 18 inventory](../investigations/2026-12-18-world-foundry-2026-new-features.md). Check later plans against implementation commits through December 31. Include working features, keep platform limits in the copy and omit proposals, retired experiments and unfinished claims. Give each independent capability or upgrade one card. Use levels, clocks and tanks only as illustrations of what changed. Exclude individual scenes from the feature count and category filters. Keep source references beside the copy for review.
2. Follow [Homeboard](https://biohack.net/homeboard/) with a browsable collection of illustrated cards. Use the worldfoundry.org design system, logo, Anton and Space Grotesk. Lead with a scene from the project. Give readers a short path to the browser player and a way to find a particular change by category or keyword.
3. Keep the entire demo grid, search, filters and count on the [Demos page](../release-2/play/index.html). Link directly to the [PILOT demo](https://preview.worldfoundry.org/v2/play/?demo=pilot_demo) from its language card. Check the Clocks, Aquarium, Advent, main CD and platform game menus against the level IDs in [demos.js](../release-2/demos.js). Include standalone scenes, studies and distinct authoring variants. Present the condo once under Condo walkthrough. Keep alternate controls, recording builds and the balcony inspection study out of the public list. Omit duplicate screensaver packages, benchmarks, regression fixtures and asset-only projects.
4. Test the local file at desktop and phone widths. Check that the subject stays clear at card size. FPS counters are acceptable. Exercise filtering and keyboard navigation, check links and open the preview in Chrome.
5. Before publication, reconcile cards with the final release tag and supported builds, confirm image rights and public links, then integrate into the worldfoundry.org Astro site. The preview makes no release date or download availability commitment.

## Editorial decisions

Use [02 · Virtual gamepad](2026-12-31-world-foundry-2-card-artwork.md#touch-controls-alternatives) for Touch controls. Keep the Android capture available through **Engine view**.

Use [10 · Scene to screen](2026-12-31-world-foundry-2-card-artwork.md#automatic-tv-resolution-alternatives) for Automatic TV resolution and [18 · Watch the landing](2026-12-31-world-foundry-2-card-artwork.md#scene-debugging-alternatives-1120) for Scene debugging. Use [17 · Unpin the source](2026-12-31-world-foundry-2-card-artwork.md#texture-memory-alternatives-1130) for Texture memory and [22 · Texture outlives its owner](2026-12-31-world-foundry-2-card-artwork.md#resource-diagnostics-alternatives-1130) for Resource diagnostics. Show Ember selected in the browser editor for Actor editing. Lead Live object changes with a position diagram and keep the editor capture available. Use the Blender logo with a plus badge for Blender add-ons. Describe static mesh batching as a runtime OpenGL optimization.

Lead with **Real-time collaboration** in the introduction and first card. Show two people changing the same level at once. Give shared selections, voice and video, and Markdown chat distinct examples. Show Markdown source alongside the formatted result. Keep the approved [editor artwork](2026-12-31-world-foundry-2-card-artwork.md#editor-artwork).

Use one **Level picker** for choosing levels within a bundle on TV. Keep the separate menu and editor picker disabled. Retain hidden entries and artwork using `"enabled": false` in [sources.json](../release-2/sources.json). Keep Packed audio, Local CI and Blender test matrix off the release page.

Give Linux, macOS, iOS, Android, Chromecast with Google TV and the browser player a card each. Use icons for the native platforms. Show the browser player in context with its controls visible. Name and show both iPhone and iPad on the iOS card and label it as Simulator-tested. Cover individual apps in Android, including launcher icons and TV banners. Use the 4K Ultra HD badge for display support and distinguish output resolution from scene resolution.

Show Video capture with filmstrip 06 and the continuous arc from 05. Keep a recorded frame as the alternate view. Show Incremental builds with one changed level and two reused levels feeding a complete `cd.iff`.

## Settings and debugging audit

**Per-object settings** replaces the Property catalog heading. The [RP02 proposal](2026-10-11-rp02-property-catalog.md) was superseded before implementation. [Runtime object editing](2026-10-16-runtime-object-editing.md) uses the existing object definitions. The [level compiler](../../wftools/levcomp-rs/src/editable.rs) writes one editable descriptor per type. The [runtime](../../wfsource/source/game/level.cc#L1043) looks it up by type and reads and writes the selected actor’s data. The Runtime object picker card explains how to choose the object.

The [export test](../../tests/test_editable_objects_export.py#L148) compiled three settings actors with a single descriptor. The first two objects stored hold times of 600 and 120 seconds. The [native adapter test](../../tests/runtime_oad_adapter_test.cc#L152) verified that changing a shared Seed value from 11 to 42 and then 73 left the other actor at 11. Both tests passed on December 31. The diagram uses the two hold times as an example.

**Scene debugging** includes [mailbox writes](../../engine/stubs/debug_server.cc#L420). Keep the separate Mailbox writes card disabled. Actor mailboxes covers the scripting API.

## Inventory review

**1 January 2027 · 92 visible features and 72 visible demos.** Reviewed changes from `467a18309` through `aba0e0759`. All five menus and the build registry are unchanged.

* **Blender scenes on demand** shows [Hour Tree in Blender](2027-01-01-blend-on-demand.md). The new command generates the working scene from a level script. The round trip card covers importing an exported level.
* **Phone controller** covers [local browser controls](../../wfsource/source/hal/phonepad/phonepad.h) missing from the earlier inventory. Pair the [field choices diagram](2026-11-01-field-presentations.md) with the cast1 connected screen from [the Home and resume tests](2027-01-01-phone-resume.md), job J‑d8d052b058e4. Port reuse improves reconnect reliability without guaranteeing that a previous session survives Home.
* The Crab Tanks tablet and phone benchmarks and loading indicator checks exercise existing cards. Keep them out of the feature count.

**1 January 2027 · 90 visible features and 72 visible demos.** Reviewed changes from the December 31 settings audit (`a5dc48b94`) through `467a18309`. The review also caught two capabilities implemented before the audit.

* **Skeletal rigging** arrived on December 21 in `ec7ce6d44`. [POSE](2026-12-21-unified-animation.md) combines Blender shape keys, weighted joints and procedural displacement on the CPU. [Earlier deformers](../investigations/2026-10-16-mesh-deformers-vs-joint-rigs.md) handled specialized motion. The card shows the desktop ray fixture. [Walden Ducks](../../wflevels/walden_ducks/README.md) and [Crabs](../../wflevels/crabs/) show rigs in playable scenes. Deformed surfaces still covers the distinct lighting update.
* **Audio-reactive screensavers** share a [Homeboard receiver](../howto/audio-reactive-screensavers.md) documented on December 22 in `591304ba4`. The card uses [actual playback on cast1](../diagnostics/2026-12-31-crab-tanks/README.md). Crab Choir, Signal Cathedral and Crab Tanks remain separate demos.
* **Demo changes** include [Crab Tanks](../../wflevels/crab_tanks/README.md), already listed by `b287c0d8c`. Its Android Dream and lighter distance geometry belong to that entry. [Signal Cathedral](2026-12-31-signal-cathedral-clearer-spectrum.md) now shows the stereo wall meters. The [RP01 cleanup](../investigations/2026-12-31-rp01-cleanup.md) preserves existing settings behavior.
* **Coverage** includes all five menu manifests checked by the [gallery tests](../../tests/test_release_gallery.py). Of 72 primary [build entries](../../wflevels/build-levels.json), 70 have gallery records and two are Cuckoo Village asset and layout helpers. The 22 optional entries include three gallery records and 19 package variants, probes and benchmarks. Keep disabled records in the inventory. The ray stays a test fixture.

The December 18 inventory lists the 32-bit ARM build and field presentations separately. The Chromecast and Live level settings cards already cover them. [Advent distance detail](2026-12-03-advent-building-detail.md) belongs to its level script. Keep [material animation mailboxes](2026-12-12-material-animation-mailboxes.md), [persistent settings](2026-11-27-persist-level-settings.md) and [glTF import and export](2026-07-05-gltf-import-export.md) off the page while they remain proposals.

## Language cards

Give **each scripting language its own card** in a Languages filter on the [v2 release page](../release-2/index.html#features). Preserve the separate Scripting filter for shared features such as debugging and mailbox access. Check the [language guide](../scripting-languages.md), [build options](../../CMakeLists.txt) and [desktop development preset](../../cmake/wf-game-dev.cmake) whenever this list changes.

| Card | What to show |
|---|---|
| Forth | zForth and the other Forth interpreters on one card. |
| Lua 5.4 | Per-actor environments. |
| PILOT | Line-oriented instructions and a link to the PILOT demo. |
| Fennel | Lisp syntax compiled to Lua. |
| JavaScript | QuickJS and JerryScript on one card. |
| Wren | Classes and fibers for actor behaviour. |
| WebAssembly | WAMR module target. Distinguish loading a script module from running the browser player. |

Give all languages equal treatment. Leave build configuration in the technical docs. Show the same mailbox operation in each language and make each interpreter name searchable.

Give [neural-forth](../../engine/neural-forth/) a separate Scripting card. Illustrate the package’s fuzzy rules and trainable decisions without implying a shipped level uses them.

## Artwork and maintenance

Use a named image source for each demo and share it by name wherever the feature grid or hero uses that scene. Track approved captures and thumbnail settings in the repository. Provide a command to refresh changed sources and a check for stale or missing outputs. Improving a level may require a fresh capture before the gallery reflects it.

Follow the [card artwork plan](2026-12-31-world-foundry-2-card-artwork.md) for a dedicated graphic on every card. Use engine captures for lighting, renderers, simulation and other visible runtime features. Pair them with diagrams when geometry or direction matters. Use renders and wireframes for authoring concepts. Keep language examples alongside their graphics. Use category-specific background colours and keep the brand red for primary actions. Check contrast, image crops, palette swatches and filters in the rendered page.
