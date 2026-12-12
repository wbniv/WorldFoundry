# How to build a cuckoo clock village

**Draft, 2026‑12‑01, for Will’s review.** A cuckoo clock village is a model village around a clock, where a troupe parades on the interval and an animal calls the count. Two exist: [German](../plans/2026-11-21-cuckoo-village.md) and [Dutch](../plans/2026-11-24-dutch-cuckoo-village.md).

**Standards** are required; a plan that departs from one says so and why. **Guidelines** are defaults to change freely. Rows marked **new** are proposals that neither existing village established.

## Read these first

This page is the village-specific layer. It assumes the general level guides below, and a village plan that skips them repeats mistakes they already record (Will, 2026‑12‑09: the room-bounds pitfall "should be in the level guide / FAQ").

| Read | Before | Why |
|---|---|---|
| [Level building and engine knowledge](../level-building.md) (start with its "Start here" and "Authoring conventions") | Planning, and again when you add the settings object | Actor types, materials and Cast1 performance, mesh origin and winding, lighting, the camera system, the **room-bounds convention** and the step-by-step recipe for [adding a settings object](../level-building.md#adding-a-settings-object-to-a-level) |
| [Level design troubleshooting (the FAQ)](../level-design-troubleshooting.md) | Writing the generator, and whenever the engine misbehaves with no message | Room bounds ([parked actors abort silently](../level-design-troubleshooting.md#parked-actor-outside-room)), triangles too small, mesh names over 31 bytes, zForth `and`/`or`, texture and palette traps |
| [OAS actor types](../2026-05-03-oas-actor-types.md) | Planning the cast and effects | What the engine already has: `Generator`, `Meter`, activation boxes and the rest, so a plan does not invent what exists |
| [Forth math words](../forth-math-words.md) and [Forth script loading](../forth-script-loading.md) | Writing `forth.py` and the director | The real libm words (`sin-rev`, `atan2-rev`), and how a level's scripts load |
| [Pack and settings HOWTO](combine-levels-chooser-and-screensaver-launch.md) | Settings, the chooser and packaging | The settings holder, the capabilities asset, the 3D Clocks batch workflow, device testing |
| [Build HOWTO](rebuild-aquarium-and-clocks.md) | Wiring `build.sh` | Incremental builds, container image and generated outputs |

**Rule for the FAQ:** when a village build finds an engine pitfall that cost time, add it to the [troubleshooting FAQ](../level-design-troubleshooting.md) (and a one-line convention to [level-building.md](../level-building.md) if every level needs it) in the same commit, then link to it from here. This page keeps only a short pointer, so there is one place to fix.

Packaging, settings plumbing and device testing are not repeated here: follow the [pack and settings HOWTO](combine-levels-chooser-and-screensaver-launch.md), including its 3D Clocks batch workflow.

## The cast

Will, 2026‑12‑01: one of the most important things is a collection of people or things that can parade on the interval, usually hourly, as well as a cuckoo or other animal.

| # | Standard |
|--:|---|
| C1 | A **troupe** of at least four performers that belong to the place, each with a prop or shape that reads in silhouette. Four stays the minimum (Will, 2026‑12‑09: "unless you have some exceptionally clever and/or comical reason otherwise"); a plan that departs from it states the reason. |
| C2 | One **hour animal** with a door, hatch or hiding place it emerges from. **Prefer a bird**: this is a cuckoo clock (Will, 2026‑12‑12). Another animal needs a very clever or iconic reason, which the plan states (the Moon's robot dog, a place's emblematic creature). |
| C3 | The troupe stays visible between performances, each in its own bay. |
| C5 | The hour animal (a bird unless C2's reason is given) is chosen per village. No real dogs on the Moon (Will, 2026‑12‑01); robot ones are allowed, not required. |
| C4 (new) | The troupe and animal are chosen and mocked up before the scenery. A village idea without a good parade is dropped. |

Guidelines: give the performers different kinds of movement, not four copies of one walk; give the parade one thing only this place could do (low-gravity bounds on the Moon, a lifting bridge on the Dutch canal).

## The show

| Local time | Standard |
|---|---|
| `:15`, `:30`, `:45` | Performers 1, 2 and 3 take an 8 s solo and return. |
| `:00` | Performer 4 steps out, all parade, everything settles by `:24`. |
| `:00` | The animal calls the hour, 1 to 12 (noon and midnight give 12): first at `:01`, then every 1.4 s. It visibly bobs on each call, muted or not. |

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: before a quarter or the hour
    Hold --> Solo: 15, 30, 45 past
    Hold --> Parade: on the hour
    Solo --> Journey: 8 s
    Parade --> Journey: 24 s
```

## Time

| # | Standard |
|--:|---|
| T1 | Everything comes from the device’s local wall clock, never the level’s elapsed time. |
| T2 | Every pose is a pure function of the clock sample. No accumulated state and no physics. A start mid-parade, a resume or a clock correction is right at once. |
| T3 | Missed calls are never replayed. |
| T4 | A `timeline.py` reference model is written first; the zForth director is tested against it in the real VM. |

```mermaid
flowchart LR
    W[Local wall clock] --> M[timeline.py reference]
    W --> F[zForth director]
    M -.->|VM test compares| F
    F --> D[Dial]
    F --> P[Troupe and animal]
    F --> C[Camera]
    F --> L[Lights]
```

## Dial and camera

| # | Standard |
|--:|---|
| D1 | The dial is at least 10% of picture height in the performance view, with high contrast and both hands moving continuously. |
| D2 | The camera is in the front view **before** each event and holds until it ends. |
| D3 | Nothing covers the dial, the troupe or the animal’s door in that view, including moving scenery. |
| D4 | **Journey** (a closed, level tour of about four minutes) and **Still** (one wide view) are both offered; Journey is the default. |
| D5 | The camera and its near plane clear all geometry along the whole route, checked by the build. |
| D6 | The dial says which half of the day it is. With **Arabic numerals**, use the German village's 24-hour labels (`00`–`11` on the outer ring, `12`–`23` inside, or the village's equivalent two-ring layout). With **Roman numerals** (I–XII), keep them and add one or more **night-time visual cues** that change between the AM and PM halves (a moon or sun disc, a dark or lit dial face, a star ring, a lamp that comes on); say in the plan which. (Will, 2026‑12‑09.) |

Guideline: let the tour reveal several districts with something happening in each, and let the tower go out of sight once.

## Size

- **Standard:** at least as large as the existing villages, and larger is welcome, because the camera pans and tours through it (Will, 2026‑12‑01). The German village’s terrain is about 38 × 24 units. A first Moon layout at 16.4 × 13.4 was rejected as too small.
- **Guideline:** let the ground run out to the skydome, with several districts and height changes for the camera to reveal.

## World and light

- **Standard:** day, dusk, night and dawn on local time, with dusk 17:30–18:30 and dawn 05:30–06:30. Windows come on with a fixed stagger.
- **Standard:** the dial and performers stay readable at night.
- **Standard:** every village has a **skydome** that says where it is, as the German village’s [Alpine dome](../plans/2026-11-24-german-cuckoo-village-alpine-hills.md) does (Will, 2026‑12‑01).
    - It surrounds every camera position along the whole route, inside the far clip, without touching village geometry.
    - It changes with day, dusk, night and dawn in step with the village.
    - It has no other buildings or villages, no obvious mirroring or seams and no black gaps, and it never competes with the dial.
    - Its texture pages and memory are counted in the village’s budget.

### Day and night recipe

Compute two numbers from the local second of the day, with the usual smooth step:

- **daylight** rises 0 to 1 over 05:30–06:30 and falls over 17:30–18:30;
- **warmth** = 4 × daylight × (1 − daylight), so it peaks half way through dawn and dusk.

| Written every frame | Night | Day adds | Warmth adds |
|---|---|---|---|
| Day dome opacity (mailbox 3051) | 0 | 1 | none |
| Twilight dome opacity (3051) | 0 | none | 0.45 |
| Sun colour (3048–3050) | 0.20, 0.24, 0.36 | up to 0.78, 0.76, 0.69 | 0.14, 0.04, 0 |
| Ambient colour (3048–3050) | 0.28, 0.31, 0.42 | up to 0.64, 0.63, 0.62 | 0.04, 0.01, 0 |

These are the Dutch village’s values (`LIGHTS` in its [director.py](../../wflevels/dutch_cuckoo_village/director.py)); tune them per village. “Day adds” gives the value reached at full daylight. Night and twilight sky textures are tints of the day panorama (night: × 0.14, 0.20, 0.36), set in the sky builder.

### Building a skydome

1. **Paint one daylight panorama**, about 3:1 (2172 × 724), with no buildings, people, animals, vehicles or text, and plain ground along the bottom. Save it as `<name>-panorama-source.png` in the level directory.
2. **Note where its horizon is**, as a fraction from the top (`horizon_v`: 0.83 for the Dutch polder).
3. **Call the shared builder**, [sky_dome.py](../../wflevels/clock_common/sky_dome.py). It joins the seam, tints night and twilight from the same panorama so the three stay aligned, and adds the three domes. Give it three free visibility mailboxes and a radius and height that keep every camera position inside.
4. **Make room for the textures:** in `textile.flags` a 1024 × 1024 page and permanent page at least, and in the standalone wrapper a 48 MB `ROOM`. On the desktop, pass the matching `--vram-*` sizes, as the Dutch [capture.py](../../wflevels/dutch_cuckoo_village/capture.py) does.
5. **Drive it from the director:** the day and twilight layers take opacity mailbox 3051, and light actors take RGB mailboxes 3048 to 3050. The Dutch [director.py](../../wflevels/dutch_cuckoo_village/director.py) `sky_words` is the example.
6. **Keep lights lit:** give windows and lamps a `wf_prelit` material, or they darken with the night.
7. **Check the real engine** at 06:00, 12:00, 18:00 and 23:00, and along the whole camera route.

The German village still uses its own [alpine_sky.py](../../wflevels/cuckoo_village/alpine_sky.py).
- **Guideline:** add continuous life between performances (mills, water, smoke, weather), as a function of the clock.

### Cloth, flags and other flexible things

Cloth on strings (prayer flags, papel picado, bunting, washing) has its own standard: [Cloth on strings](cuckoo-clock-village/cloth-and-flags.md), with attached resources in [`cloth/`](cuckoo-clock-village/cloth/README.md).

- **One coarse mesh per string, moved by the engine’s fin deformer; never one actor per flag:** on cast1, 240 flags cost about 0.3 ms a frame as 12 deformed strings and about 10 ms as 240 actors.
- **The mesh’s one UV belongs to the deformer** (`v` 0 at the cord, 1 at the tip), so a strip’s design is chosen by `u`; spacing is seeded and capped at 4 % to 30 % of a piece’s width.
- **Every cloth effect has a live On/Off setting** and is measured A/B/A on cast1; mix shapes (square cloths on strings, triangular pennants as bunting).

### Minified surfaces: terraces, hillsides, ground

**Standard:** a large tiled surface seen at a grazing angle (terraces, a hillside, the ground, roofs, long plaster walls, water) is drawn with **mip levels**, and the plan proves it on cast1. Sampling such a surface's full-size texture without mips capped Cloudgate Gompa's fixed view at three refreshes a frame: in A/B/A runs on cast1, mipmaps off, on, off gave 19.98, 29.74 and 19.97 fps. Geometry was not the cause: hiding faces, a pre-tiled atlas and repeat in the shader all stayed near 20 fps, so do not try to fix a slow terrace by cutting polygons first. The hardware mechanism (GPU execution, texture cache or scheduling) was not measured. The engine now has a global **Mipmapping** setting, on by default; a plan still checks that the backend it runs on actually samples mips, compares presented FPS and frame pacing rather than looks alone, checks a packed atlas for neighbouring images bleeding into each other at the lower mips (edges, alpha cutouts, indexed palettes, anything updated live), and reads GPU memory separately from the level's engine arena (Gompa's mipmapped atlas cost about 18 MiB of GPU memory). The plan lists its big tiled surfaces and measures Mipmapping off and on, A/B/A in the same build, before dressing them.

## Settings and sound

| Setting | Values | Default | Status |
|---|---|---|---|
| Sound | On / Off | On | Standard once a village has audio |
| Window lights | On / Off | On | Standard |
| Camera motion | Journey / Still | Journey | Standard |
| Show framerate | On / Off | On | Standard: the global sheet |
| Houses | slider, 0 to the number of sites designed (no fixed cap) | about half | Standard for every village (Will, 2026‑12‑03) |
| Seasonal events | On / Off | On | Standard for a village of a real place (Will, 2026‑12‑09) |

**Houses.** Design as many house sites as the place calls for, from the start: there is no cap and no minimum number (Will, 2026‑12‑12: "no reason to cap at 24"; "24 isn't a minimum, either"). Judge "enough" by the grey-box rendering at maximum settings, not by a count. Expose the count as a live slider whose maximum is the number of sites designed (`TYPEENTRYINT32(Houses,,0,<sites>,<default>,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,…)`; the German village's happens to be 24). More houses cost triangles and draws, so measure the full count on cast1 and say so in the plan. Sites have a **fixed placement order**: a change adds or removes the next whole house and never reshuffles the rest; doors, lights and any villager homes follow the count. The first sites in the order are the ones the Still view sees. A handful of houses is not a village, and by default houses in straight rows on straight terraces do not read as one: scatter them organically, with terraces at many heights, bending lanes, several kinds of house each turned to its own lane, and varied set-backs. **Some places are properly laid out in rows** (an arcaded street, terraced houses along a canal, a plaza framed by a continuous frontage): there the plan says why and may use rows, as part of a varied layout, not as a grid (Will, 2026‑12‑12); it passes `rows_max=None` to the layout checks. The troupe's bays are not houses and never depend on the count. Adding the field is a settings-holder change, which is pre-approved.

**Seasonal events.** Expected by default (Will, 2026‑12‑09), and not only December and Christmas: a village that represents an **actual physical place** carries the events that place is known for, drawn from its own calendar by the local date, including its big holidays and festivals (Tide Harbour's Loy Krathong, the German village's Nikolaus and Krampus, a Dutch King's Day, a Chinese water town's Lantern Festival). One **Seasonal events** On/Off setting, default On, lets the date decide; Off shows the plain village. A village of an invented or abstract place (the Moon colony) has no obligation, and says so. Each event is named in the plan with its date window and its source (research and cite the custom; no caricature, no sacred objects used as toys), is a pure function of the local date and clock, and fits the budget. Entry mid-event or a date jump shows the right scene at once.

Weather has a standard shape: **Winter months / On / Off** (or the village’s season), defaulting to the local date, so a snow village snows only in winter unless the setting forces it. Village-specific settings are welcome (Moon Colony plans **Sky: Staged / Real**, for art-directed or true Sun and Earth positions). Counts use sliders. Cues are short, original or licensed; no looped music or speech; system volume and audio focus are respected.

## Concept art

- Codex paints it, with `gpt-6.1-terra` at high effort (Will, 2026‑12‑01). Pass the model and effort on the command line.
- Give it a layout drawing to follow, run it in a scratch directory, and keep the prompts beside the plan.
- Offer several options (layouts, clocks) as separate images, beside the tables they illustrate.
- To revise an image, give Codex the original too and name exactly what to change and what to keep. Check every result by eye: Codex may not be able to inspect its own output.
- A remark such as “robot dogs are fine” permits something; it does not require it everywhere.
- Say what must **not** appear. A “skydome” in a prompt can come back as a glass bell jar: ask for an open sky.
- Ask for the look explicitly (handcrafted, or realistic materials), and label results as visual targets, not captures.
- **Running `codex exec` from a script (seen 2026‑12‑12, Marigold Plaza):** pass `stdin=subprocess.DEVNULL`. Inside the tool shell its stdin is an inherited socket that never closes, and `codex exec` waits on it (a test hung for 10 minutes; with it closed the same job took 63 seconds). Run one job at a time, or compare hashes afterwards: with four parallel jobs one result was a copy of another job's image. [`run_codex.py`](../../wflevels/mexican_cuckoo_village/textures/run_codex.py) does both and skips a prompt whose image already exists.

## Assets and care

- **Standard:** original or licensed assets with the licence recorded; no brands, logos or protected designs.
- **Standard:** no engine changes without Will’s permission, apart from the pre-approved settings holder.
- **Guideline (new):** for a real culture, research the customs and cite them, and avoid caricature and sacred objects used as toys.
- **Guideline:** share meshes and the texture atlas, record triangle and texture counts, and set the budget from device measurements.
- **Standard: reuse what earlier villages learned, and cite it** (Will, 2026‑12‑12: "i expect you to reuse lessons from the flags for mountain village. we even wrote up a whole doc about it"). Before planning any element an earlier village already solved, read its write-up and use its mechanism and code, and say in the plan what was reused. Cloth on strings (prayer flags, papel picado, bunting): the [cloth sub-HOWTO](cuckoo-clock-village/cloth-and-flags.md) and its [attached resources](cuckoo-clock-village/cloth/README.md) (the string builder, the strip texture helpers, a worked example and tests). Water: the Dutch village's water and [Lantern Bridge's](../plans/2026-12-04-lantern-bridge-water-from-dutch-village.md). Smoke, chimneys and loading: the [Yule Lads' Cove plan](../plans/2026-12-02-icelandic-cuckoo-village.md). Grep `docs/plans/` and `docs/investigations/` for the element before designing it.
- **Texture budget:** 2048 × 2048 is the engine's *default* perm page limit and cast1's measured 16 MiB per-level budget, not a cap on the cook: textile-rs grows a one-room level's perm page up to 4096 × 4096 (see [level-building.md](../level-building.md), "Texture pages come from the cook"). **Use all the VRAM that still fits on cast1** (Will, 2026‑12‑12: "this would be the only thing running. we should use all vram we can but still fit on cast1"): a screensaver level is the only thing running, so the 16 MiB figure is a policy, not a device limit. The [perm-vram plan](../plans/2026-12-04-single-room-levels-use-perm-vram.md) measured four 2048 × 2048 pages on cast1 with no GL error, no kill and about 370 MB still available, and chose half the ceiling as policy. A plan starts within 2048 × 2048, says what a bigger page would buy and cost (4096 × 4096 is four times the memory), and finds the largest page that still fits by measurement on cast1 (frame rate, `dumpsys meminfo`, no GL errors, a sustained run); the TODO to re-measure the ceiling is open.

## Process

1. **Plan** with mockups (day, night, performance, settings form), grey-box and wireframe views, the generated and catalogued texture maps, and diagrams. Start from the [attached files](#starting-a-village-the-attached-files), including the [plan template](cuckoo-clock-village/plan-template.md). The plan stops at "awaiting review"; the level is built after approval.
2. **Spike what is risky first**, on a device (many animated cloths, translucent steam, a very tall layout), before committing the design to it. **Grey-box** the sightlines and camera route.
3. **Clock first:** `timeline.py`, director and VM test.
4. **Dress** the troupe and animal, then the village.
5. **Verify on the PC**, then batch to devices and the pack.

The plan divides the build into **implementation phases**, each ending at a gate that Will reviews before the next starts ([plan template](cuckoo-clock-village/plan-template.md), "Implementation phases"): approval and risk spikes, grey-box, the clock, the troupe, the village, life and effects, settings, then verification, the pack and devices, with the cultural review as the release gate.

Each village lives in `wflevels/<name>/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a `README.md`.

## Starting a village: the attached files

A new village starts from this page and the files in [`cuckoo-clock-village/`](cuckoo-clock-village/), not from a copy of an older village's plan (Will, 2026‑12‑09). Copying a plan carries over its theme's numbers and its mistakes; the attached files carry only what every village needs.

| File | What it gives a plan |
|---|---|
| [village_layout_checks.py](cuckoo-clock-village/village_layout_checks.py) | The layout checks: dial at least 10 % of picture height from the front eye (D1), house sites (any number) that do not overlap, keep out of the clock building, bank and lane, and by default do not sit in rows (a village that is properly laid out in rows passes `rows_max=None` and says why), nothing standing in front of the dial, procession marks spaced. |
| [render_pngs.sh](cuckoo-clock-village/render_pngs.sh) | Renders every mockup `.html` in a plan's bundle directory to a same-basename 1440 × 900 PNG with headless Chrome. |
| [plan-template.md](cuckoo-clock-village/plan-template.md) | The plan's outline: every section a village plan must have, in order, with what each must say. Copy it to `docs/plans/`, fill it in, and keep every heading (Will, 2026‑12‑12). |
| [cloth-and-flags.md](cuckoo-clock-village/cloth-and-flags.md) | The sub-HOWTO for cloth on strings: the standard, measured cast1 costs, the recipe, texture and UV rules, placement, verification and pitfalls. |
| [cloth/cloth_strings.py](cuckoo-clock-village/cloth/cloth_strings.py) | Builds a string of cloths or pennants (cord, sag, capped organic spacing, UVs for the fin deformer and a design strip), poses it as the engine does, checks its clearance with flutter, and writes the wave into a clockexpr director. |
| [cloth/cloth_texture.py](cuckoo-clock-village/cloth/cloth_texture.py) | The strip: index encoding, torn edges, strip checks, colour banks and the DPLT payload, and a UV-layout drawing. |
| [cloth/example_string.py](cuckoo-clock-village/cloth/example_string.py) | The worked example (eight printed cloths) and its picture; [test_cloth.py](cuckoo-clock-village/cloth/test_cloth.py) is the test pattern, run in the Linux container. |

**Plan mockups** live in the plan's co-named bundle directory, as self-contained 1440 × 900 pages:

1. **Layout data first.** One `layout_data.py` holds the village's numbers (footprint, bays, marks, clock, house sites in placement order (as many as the place calls for), front eye, Journey keyframes) and calls the checks; it also writes `layout.json`. The drawings read it, so the plan and the numbers cannot drift.
2. **Drawings:** an overhead plan, a front elevation, a Houses drawing (the same plan at three counts with the sites numbered, to show the order and that nothing reshuffles) and the concept art.
3. **Grey-box and wireframe views** (Will, 2026‑12‑12): live 3D pages of flat-shaded blocks and of wireframe, seen through the level's own cameras, **at maximum settings** (Houses at its maximum, every density and effect switch fullest), from **2 to 4 camera angles**: the held performance view, a Journey keyframe, a high oblique view of the whole footprint, and a street level or hillside view. They read `layout.json`, so they show the same numbers as the drawings. Building the level is still a later step. The Advent plan's `scene3d.js` mockups are the worked example of the technique.
4. **The settings form**, as a replica of the level's own Level Settings form (sheets rail, focused row, ◀ ▶), never page widgets, with the Houses slider and every other field from the table above.
5. Run `python3 layout_data.py` (it must print “layout holds together”), build the pages, then `cuckoo-clock-village/render_pngs.sh <bundle dir>`, and look at each PNG.

**Texture maps are part of the plan** (Will, 2026‑12‑12): the plan lists every model and kit piece, assigns each to a texture page (size, tiling, UV layout, palette from the concept art), generates every page, and catalogues them with thumbnails, prompts and provenance. Claude writes the prompts and Codex's image generator renders the maps (never painted by hand or procedurally); check each result by eye and redo failures; composite any text or numerals by script, because image generators misdraw them. Prompts and full-resolution PNGs live in `wflevels/<id>/textures/` so the level can use them later; the plan bundle holds only small thumbnails. The worked example is the [Advent plan's "Textures (by Codex)"](../plans/2026-12-01-advent-24-buildings.md) section.

Worked example: [Yule Lads' Cove](../plans/2026-12-02-icelandic-cuckoo-village.md).

## Adding a village to the 3D Clocks package

The package is `org.worldfoundry.game.clocks`. General packaging is in the [pack and settings HOWTO](combine-levels-chooser-and-screensaver-launch.md); these are the village’s steps. In Will’s clock batches, do steps 5 to 8 only when he says to deploy.

```mermaid
flowchart LR
    L["build.sh<br/>id-standalone.iff"] --> M[clocks-menu.manifest]
    M --> B["task clocks-bundle<br/>clocks-cd.iff"]
    B --> A["task build-clocks-apk"]
    A --> D[Install through the coordinator]
```

1. **Level.** `wflevels/<id>/build.sh` produces `wflevels/<id>-standalone.iff`. The id is the file name without `-standalone.iff`, and saved Dream choices use it, so never rename it.
2. **Settings.** Add the `<Name>Settings` holder, ending in `@include global_settings.inc`, and its capabilities asset: follow the [recipe in the level guide](../level-building.md#adding-a-settings-object-to-a-level) (the [six pieces](combine-levels-chooser-and-screensaver-launch.md#5-give-every-level-settings-and-a-way-to-open-them) are its checklist), then run `python3 scripts/audit-level-settings.py --roster clocks`.
3. **Roster.** Append one line to [clocks-menu.manifest](../../wflevels/clocks-menu.manifest): `level <id>-standalone.iff | <menu name> | <Dream label>`. Append at the **end**: the position is the level’s index.
4. **Fit the video memory.** The package’s [wf_args.txt](../../android/screensaver/src/clocks/assets/wf_args.txt) gives 2048 × 1024 slots, with a 1024 × 1024 permanent slot by default. A village whose textures exceed that needs the file changed and every clock rechecked. Check the standalone’s `ROOM` allocation too.
5. **Bundle.** `task clocks-bundle` packs the committed standalones into `wflevels/clocks-cd.iff`. After changing a level’s inputs, rebuild its standalone first (or `task clocks-regenerate` for all). Commit the standalone and the bundle together.
6. **APK.** In a clean worktree, `ANDROID_HOME=/home/will/android-sdk-local task build-clocks-apk`; copy `android/local.properties` into it first. It builds `android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk` for both Chromecast and phone ABIs. It builds the engine from the working tree: if another session has uncommitted engine or schema changes, build from a clean worktree of `HEAD`.
7. **Check the bytes.** Confirm the APK’s `assets/cd.iff` is the bundle you just packed, and that it is *stored*: `python3 scripts/check-screensaver-apk-assets.py clocks <apk>` checks both. A successful build can still carry an old bundle, and a deflated one makes a late village load in seconds ([load time](#load-time-and-the-pack)).
8. **Devices.** Install through the coordinator on every available device, then test the launcher, chooser and Dream, and record frame rate and memory ([device testing](combine-levels-chooser-and-screensaver-launch.md#6-test-it-on-a-real-chromecast-through-the-coordinator)). Install on the Pixel without asking; give a heads-up only before a job that records or injects touches. Record devices that were unavailable.

### Load time and the pack

A new village is appended at the end of the roster, so it sits at the end of the biggest bundle the project ships (the Clocks `cd.iff`, 79&nbsp;MB in `lavahalo1`). The mechanism and the rule are in the level guide's [Load time on Android](../level-building.md#load-time-on-android-bundle-compression-and-level-position); this is what it means for a village.

- **While a bundle is deflated, a level's position sets its load time, not its content.** Android re-inflates a deflated asset from byte 0 on every backward seek. Loading the permanent assets (`ReadCompactMipAssets`) made about 12 backward seeks for a 7-asset PERM chunk, each costing the level's offset in the bundle; since A2 (2026‑12‑12) the chunk is one forward read and makes none. Yule Lads' Cove, the last of 19 levels, spent 11.5&nbsp;s of a 14&nbsp;s launch on cast1 there. The same level alone in a one-level bundle took 0.165&nbsp;s.
- **Growth while deflated** (last level, about 73&nbsp;MB in): about **+1.9&nbsp;s per extra PERM asset**, about **+0.15&nbsp;s per MB of PERM**, about +0.17&nbsp;s per MB added to any level ahead of it, and +0.013&nbsp;s per MB anywhere in the bundle (the UI font read, paid by every level).
- **With the bundle stored** (A1, approved by Will on 2026‑12‑11; `androidResources.noCompress += ".iff"`), the cost drops to reading the level's own content: on cast1 with the stored pack, `loading: start` → `assets=0/7` took 0.016 to 0.049&nbsp;s for Yule Lads' Cove (was 11.4 to 11.6&nbsp;s) and launch to first frame 0.5 to 0.8&nbsp;s (was about 14&nbsp;s). The UI font's 1.0&nbsp;s and the seek's 0.9&nbsp;s go away too. Adding assets then costs roughly their bytes and their GPU upload, not a multiple of the bundle.
- **The loading screen's progress indicator counts only the permanent assets** (`assets=0/N` to `N/N`). With stored bundles that phase and the gap before it are each well under a second, so the Night halo or the prayer flags will barely move before the first frame. That is expected, not a broken indicator.
- **Check a new village before deploying.** Either run the replay on the pack, `python3 docs/plans/2026-12-02-icelandic-cuckoo-village/load_seek_replay.py <pack.apk> <index>` (it reports the stages, and `--sweep <pack.apk>` gives every level), or compare a one-level probe with the pack on cast1: the `check` logcat's `loading: start` → `assets=0/N` should be about the same in both. A large gap between them means the bundle is deflated again.

**Known gap:** `task clocks-check` archives only the inputs listed in [clocks-levels.sh](../../scripts/clocks-levels.sh), which names the older clocks. A new village’s directory and outputs need adding there (Cloudgate Gompa’s were added 2026‑12‑02; the Dutch village’s are still missing).

### Pitfalls the engine does not explain

- **Keep every actor inside its room, even when hidden.** A director that parks an actor outside the room's bounds makes the engine abort with no message, only at the clock times when it does so. Clamp parked positions, and make the reference model's self-test assert every position lies in the room. Full entry in the [troubleshooting FAQ](../level-design-troubleshooting.md#parked-actor-outside-room); [Cloudgate Gompa's](../../wflevels/monastery_village/timeline.py) and [Yule Lads' Cove's](../../wflevels/iceland_cuckoo_village/timeline.py) self-tests do it.
- **Repeating patterns, not unbounded counters.** Anything that cycles (vultures, smoke, a waterfall's streaks) should use a period that divides 3600 s and `t` (seconds since the hour), not seconds since midnight: a 32-bit float second of the day is only good to 8 ms, which is centimetres of a circling bird. A sawtooth that wraps by exactly one pattern period is not a jump; compare it modulo the period in the VM test.
- **Frame budget on cast1 (Lantern Bridge's pass).** Draw only the sky layers each moment needs (night alone, day alone, all three only while crossfading), make solid models single-sided, and keep models built from loose flat faces (wings, wheels, leaves) on a double-sided material.
- **A deflated bundle makes a late village load in seconds.** The APK must store `assets/cd.iff`; `check-screensaver-apk-assets.py` fails otherwise. See [load time and the pack](#load-time-and-the-pack) and the [FAQ entry](../level-design-troubleshooting.md#android-slow-load-deflated-bundle).
- **Capture needs an engine that knows your settings type.** Rebuild it with `scripts/in-linux-container.sh scripts/build-wf-game-container.sh` after adding a `<Name>Settings` holder, or the engine stops at "Missing editable descriptors". Full entry in the [troubleshooting FAQ](../level-design-troubleshooting.md#missing-editable-descriptors); the steps are in the [level guide](../level-building.md#adding-a-settings-object-to-a-level).

## Acceptance checklist

- [ ] 10:08 reads correctly by day and at dusk.
- [ ] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance.
- [ ] Every setting visibly changes the running level.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded.

## Known gaps

- `wflevels/cuckoo_village/timeline.py` embeds the German tower’s coordinates and figure names. Supplying them per village would give one implementation of the clock maths.
- Neither existing village has finished audio.
- The German village has not moved to the shared sky builder.
- A village that goes up rather than out (Cloudgate Gompa) puts its cloud sea in the lower half of the dome; the shared builder’s dusk panorama and nadir flattening are not yet separate options.

## To decide

1. ~~Should the troupe minimum stay at four?~~ Yes, unless a plan has an exceptionally clever or comical reason to depart from it (Will, 2026‑12‑09); see C1.
2. ~~Should every village have the German dial’s 24-hour labels (`00`–`11` / `12`–`23`)?~~ If Arabic numerals, yes; if Roman (I–XII), keep them and add night-time visual cues (Will, 2026‑12‑09); see D6.
3. ~~Should seasonal events be expected of each village, or stay optional?~~ Expected by default, and not only December: big holidays and festivals too, for a village of an actual physical place (Will, 2026‑12‑09); see "Seasonal events" under Settings.
