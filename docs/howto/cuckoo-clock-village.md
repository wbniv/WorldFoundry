# How to build a cuckoo clock village

**Draft, 2026‑12‑01, for Will’s review.** A cuckoo clock village is a model village around a clock, where a troupe parades on the interval and an animal calls the count. Five are in WF Clocks: [German](../plans/2026-11-21-cuckoo-village.md), [Dutch](../plans/2026-11-24-dutch-cuckoo-village.md), [Cloudgate Gompa](../plans/2026-12-02-himalayan-monastery-cuckoo-village.md), [Lantern Bridge](../plans/2026-12-02-chinese-water-town-cuckoo-village.md) and [Yule Lads' Cove](../plans/2026-12-02-icelandic-cuckoo-village.md).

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
| [Watercolor materials and controls](shaders.md#camera-styles-and-watercolor) | Before texturing a painted village | Enable the camera, choose participating material slots and include the reusable live controls once. Keep hands and precise marks on Standard. |
| [Build HOWTO](rebuild-aquarium-and-clocks.md) | Wiring `build.sh` | Incremental builds, container image and generated outputs |

**Rule for the FAQ:** when a village build finds an engine pitfall that cost time, add it to the [troubleshooting FAQ](../level-design-troubleshooting.md) (and a one-line convention to [level-building.md](../level-building.md) if every level needs it) in the same commit, then link to it from here. This page keeps only a short pointer, so there is one place to fix.

Packaging, settings plumbing and device testing are not repeated here: follow the [pack and settings HOWTO](combine-levels-chooser-and-screensaver-launch.md), including its 3D Clocks batch workflow.

## The cast

Use [POSE](pose-rigging.md) for connected limbs. Record the forward and up axes, bone roll, pivot and expected tip displacement. Verify one signed joint pulse at four headings before building the choreography.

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
| `:15`, `:30`, `:45` | Performers 1, 2 and 3 take an 8 s solo and return. |
| `:00` | Performer 4 steps out, all parade, everything settles by `:24`. |
| `:00` | The animal calls the hour, 1 to 12 (noon and midnight give 12): first at `:01`, then every 1.4 s. It visibly bobs on each call, muted or not. |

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

**Testing flags in the VM.** A true zForth comparison returns −1. Test a predicate with `!= 0`. For numeric 0/1 outputs, normalize with `if 1 else 0 then` before multiplying or writing the value and assert the exact result. See [zForth flags and bit masks](../level-design-troubleshooting.md#zforth-flags).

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

For a fixed view with persistent bright markers, add [screen drift](../level-building.md#screen-drift-for-fixed-views) to the level settings. Keep the entire dial inside the safe area and review it at maximum pan and zoom.

| # | Standard |
|--:|---|
| D1 | The dial is at least 10% of picture height in the performance view, with high contrast and both hands moving continuously. |
| D2 | The camera is in the front view **before** each event and holds until it ends. |
| D3 | Nothing covers the dial, the troupe or the animal’s door in that view, including moving scenery. |
| D4 | **Journey** (a closed, level tour of about four minutes) and **Still** (one wide view) are both offered; Journey is the default. |
| D5 | The camera and its near plane clear all geometry along the whole route, checked by the build. |
| D6 | **Make day and night apparent in the clock scene.** Will accepts the changing sky and time-of-day appearance as sufficient; the cue need not be on the dial or switch at fixed hours. Complementary cues are desirable: for villages, include the nighttime appearance of window lights where appropriate, and consider lanterns, a lit face or a sun/moon aperture as part of the design. Readable 24-hour Arabic `00`–`23` labels also communicate the half of the day; runes do not reliably do so. Roman labels are **I–XII only** (Will, 2026‑12‑13); Arabic and runic 24-hour labels use one ring of twelve at a time. Describe the scene's cues and check their appearance at day and night. |

The dial has its own standard: [Numerals and the dial](cuckoo-clock-village/numerals-and-dial.md), with attached resources in [`numerals-and-dial/`](cuckoo-clock-village/numerals-and-dial/README.md): one ring of labels at a time, scene-level day/night cues, numerals drawn or composited by script, and labels sized to read at the target resolution. `unambiguous` can check a fixed-hour dial cue when the design uses one; it does not judge the sky.

Guideline: let the tour reveal several districts with something happening in each, and let the tower go out of sight once.

## Size

- **Standard:** at least as large as the existing villages, and larger is welcome, because the camera pans and tours through it (Will, 2026‑12‑01). The German village’s terrain is about 38 × 24 units. A first Moon layout at 16.4 × 13.4 was rejected as too small.
- **Guideline:** let the ground run out to the skydome, with several districts and height changes for the camera to reveal.

## Distributing flowers, trees and other groups

**Guideline.** Start with the [area placement guide](area-placement.md).
Show the placement areas on the overhead map alongside the camera path.
Use the [Blender wireframe palette](blender-volume-colours.md) to distinguish
planting areas, exclusions and active triggers.
A rectangular bed and circular grove can each include groups. A path or
tree trunk can exclude them. Reserve door approaches, clock markers and
performer routes before filling the remaining space.

For a designer-editable example see [the Crabs Blender file](../../wflevels/crabs/placement.blend).
Adapting its level script requires a pool and bindings for the village’s
own models. For fixed sites or irregular outlines the offline Python
helper can generate the layout during export. Record which source the
build uses, how to replay the seed and what happens at zero population.

## World and light

Use [Lighting a World Foundry scene](lighting.md) when the design calls for a lantern, lit doorway, hearth or reflection. Sketch where the light should land and which part should move. For a distant window, a prelit pane may suffice. Give a close window a Point when the doorstep should brighten. A fire can have many animated tongues sharing one point. Keep the hands and numerals readable as the carrier passes.

- **Standard:** day, dusk, night and dawn on local time, with dusk 17:30–18:30 and dawn 05:30–06:30. Windows come on with a fixed stagger.
- **Standard:** the dial and performers stay readable at night.
- **Standard:** every village has a **skydome** that says where it is, as the German village’s [Alpine dome](../plans/2026-11-24-german-cuckoo-village-alpine-hills.md) does (Will, 2026‑12‑01).
    - It surrounds every camera position along the whole route, inside the far clip, without touching village geometry.
    - It changes with day, dusk, night and dawn in step with the village.
    - It has no other buildings or villages, no obvious mirroring or seams and no black gaps, and it never competes with the dial.
    - Its texture pages and memory are counted in the village’s budget.

### Prevent flicker before export

Run [`zfight.check_scene`](cuckoo-clock-village/smoke-and-translucency/zfight.py) on the opaque scenery in the generator before exporting to Blender. Include the tower, dial, trim, paving, piers, houses and sills together so intersections between actors are visible to the check. Two parts can use the same colour and still sample different texture coordinates. A material-only village needs the same check.

- Supply one simultaneously visible pose at a time. Include closed and open shutters in separate runs. Bake rotation and scale into the vertices first. See the [example and tolerances](cuckoo-clock-village/smoke-and-translucency.md#6-coplanar-faces-and-stacked-layers).
- End a panel at its frame, split a crossing strip at the uprights, or recess a rail inside its post. Check closely stacked paving and water effects separately with `stacked_problems`.
- Include the checker in [build dependencies](../../scripts/clock_dependencies.py) and [clean build inputs](../../scripts/clocks-levels.sh). Test the production build path by deliberately restoring a bad joint and expecting the check to fail. [Pier Boogie’s regression test](../../tests/test_mondriaan_cuckoo_village.py) does this for the pier crossbars.
- Inspect a moving daylight camera on cast1, including distant and grazing views of both sides of the tower and the ground. A still can hide alternating pixels. Repeat at night for lit geometry.

### Day, night and the skydome

Day, night and the skydome have their own standard: [Day, night and the sky](cuckoo-clock-village/day-night-and-sky.md), with attached resources in [`day-night-and-sky/`](cuckoo-clock-village/day-night-and-sky/README.md): the daylight and warmth recipe and light tables, the shared sky builder `wflevels/clock_common/sky_dome.py` and its parameters per village, drawing only the domes a moment needs, a painted dusk, prelit windows and lamps, and the Time of day preview override.

**Standard: every village uses the shared module and builder** (Will, 2026‑12‑18: "this should be standard for all villages"). A village's `timeline.py` (and a Forth director that does not compile the timeline) calls [`day_night.py`](cuckoo-clock-village/day-night-and-sky/day_night.py) for daylight and warmth, the sky layers' opacity and cells, the Sun and Ambient light table and the lit windows' stagger, and its generator builds the skydome with [`sky_dome.py`](../../wflevels/clock_common/sky_dome.py). It does not copy the formulas. What stays local is the place's own: its light table's numbers (kept in `layout.py`, passed in, pinned by a test), lamps, candles and flames with their own hours, a dial or aperture switched by the clock, and a village-specific stagger. Who uses it today, and what each keeps local, is in [the sub-HOWTO](cuckoo-clock-village/day-night-and-sky.md#who-uses-the-module): the German village, the Dutch village, Yule Lads' Cove, Lantern Bridge and Cloudgate Gompa; Marigold Plaza is planned on it.

### Cloth, flags and other flexible things

Cloth on strings (prayer flags, papel picado, bunting, washing) has its own standard: [Cloth on strings](cuckoo-clock-village/cloth-and-flags.md), with attached resources in [`cloth/`](cuckoo-clock-village/cloth/README.md).

- **One coarse mesh per string, moved by the engine’s fin deformer; never one actor per flag:** on cast1, 240 flags cost about 0.3 ms a frame as 12 deformed strings and about 10 ms as 240 actors.
- **The mesh’s one UV belongs to the deformer** (`v` 0 at the cord, 1 at the tip), so a strip’s design is chosen by `u`; spacing is seeded and capped at 4 % to 30 % of a piece’s width.
- **Every cloth effect has a live On/Off setting** and is measured A/B/A on cast1; mix shapes (square cloths on strings, triangular pennants as bunting).

### Water, smoke, cloud and translucency

Water has its own standard: [Water](cuckoo-clock-village/water.md), with attached resources in [`water/`](cuckoo-clock-village/water/README.md). The water is one face under the land, never a grid of quads (a grid cracked on cast1); glints, wakes, rain rings and painted reflections stand 3 to 4.5 cm above it; a waterfall or fountain is layers that slide one spacing per period and wrap behind an opaque brink, with fixed opacity (the engine has no UV-scroll mailbox); every water effect with a cost has a live On/Off setting.

Smoke, steam, cloud seas, snow and translucent sheets follow [Smoke, steam, cloud and translucency](cuckoo-clock-village/smoke-and-translucency.md), with attached resources in [`smoke-and-translucency/`](cuckoo-clock-village/smoke-and-translucency/README.md). Smoke is light and translucent, moved a whole actor at a time by the clock; a cloud sea is translucent layers over a deeper opaque floor, never an opaque disc; no two differently coloured faces share a plane and no flat layer lies less than 3 cm over another (both checked by `zfight.py`); solid models are single-sided.

### Solid colours and texture maps

When a surface needs one uniform colour, assign it directly to the material. A solid colour has no image detail to filter, so it needs no texture page or mip levels. Check the cooked material records for texture references, including the sky and dial. Count UI and About artwork separately. [Pier Boogie’s packed test](../../tests/test_mondriaan_cuckoo_village.py) checks all 423 material records across 144 meshes.

To measure lighting, keep the material inputs fixed and vary the live lighting control. The [Pier Boogie comparison](../diagnostics/mondriaan-2026-12-20/fill/README.md#cast1--live-comparison) holds the camera, time of day and house count fixed. Measuring the cost of removing textures requires a separate comparison with lighting held fixed.

### Minified surfaces: terraces, hillsides, ground

**Standard:** a large tiled surface seen at a grazing angle (terraces, a hillside, the ground, roofs, long plaster walls, water) is drawn with **mip levels**, and the plan proves it on cast1. Sampling such a surface's full-size texture without mips capped Cloudgate Gompa's fixed view at three refreshes a frame: in A/B/A runs on cast1, mipmaps off, on, off gave 19.98, 29.74 and 19.97 fps. Geometry was not the cause: hiding faces, a pre-tiled atlas and repeat in the shader all stayed near 20 fps, so do not try to fix a slow terrace by cutting polygons first. The hardware mechanism (GPU execution, texture cache or scheduling) was not measured. The engine now has a global **Mipmapping** setting, on by default; a plan still checks that the backend it runs on actually samples mips, compares presented FPS and frame pacing rather than looks alone, checks a packed atlas for neighbouring images bleeding into each other at the lower mips (edges, alpha cutouts, indexed palettes, anything updated live), and reads GPU memory separately from the level's engine arena (Gompa's mipmapped atlas cost about 18 MiB of GPU memory). The plan lists its big tiled surfaces and measures Mipmapping off and on, A/B/A in the same build, before dressing them. **A layout change reopens this check:** mip levels belong to the images named in the level's `textile.flags`, not to the meshes, so a surface that changes image can lose them without any error. Gompa's layout 3 dressed its lane in `flagstones` and its banks in `granite`, neither of them listed, and kept the old terraces' mesh names and settings, which made it look covered (2026‑12‑15). Adding them back sharpened the dial and stone but did not raise its frame rate, then near 12 fps: check mips first, then profile rather than assume. After any retexturing, compare the images on the large surfaces with `MIPMAP_TEXTURES`.

## Verify the village defaults

Follow the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level) for village-specific defaults. Compare the generated menu with the exported settings actor, including inherited lighting fields. Under the Beech has a regression check for this.

```sh
bash scripts/clocks-levels.sh update gnome_cuckoo_village
pytest -q tests/test_gnome_cuckoo_village.py::test_reset_values_match_the_exported_beech_settings
task clocks-rotation-check
task build-clocks-apk
```

On device, compare a clean launch with changing a value, resetting it, relaunching and rotating back into the village. Check the applied values. For scene resolution use the `Scene lighting` log entry because the TV can upscale a smaller buffer.

## Settings and sound

| Setting | Values | Default | Status |
|---|---|---|---|
| Sound | On / Off | On | Standard once a village has audio |
| Window lights | On / Off | On | Standard |
| Camera motion | Journey / Still | Journey | Standard |
| Show framerate | On / Off | On | Standard: the global sheet |
| Mipmapping | On / Off | On | Standard: the global sheet |
| Time of day | Local / Dawn / Day / Dusk / Night | Local | Standard for clocks since 2026‑12‑15 ([Day, night and the sky](cuckoo-clock-village/day-night-and-sky.md#settings)) |
| Houses | slider, 0 to the number of sites designed (no fixed cap) | about half | Standard for every village (Will, 2026‑12‑03) |
| About | read-only sheet: Name, Version, Artwork | n/a | Standard for every new village (Will, 2026‑12‑12); see below |
| Seasonal events | On / Off | On | Standard for a village of a real place (Will, 2026‑12‑09) |

**About sheet.** Every village's settings end with a read-only **About** sheet: **Name** (the holder's `Editor Label`), **Version** (a `VERSION` constant in the level's generator, starting at `1.0.0`, bumped whenever the level changes) and **Artwork** (a 256 × 144 thumbnail). Selecting the card opens the original artwork, fitted to the screen without cropping or changing its proportions; Back returns to the sheet. The card is information, with **no padlock**. Both the thumbnail and original image live **inside the level's own chunks**, never as loose files. The sheet is appended after `global_settings.inc` so no field id moves. See the [Gompa plan](../plans/2026-12-12-gompa-about-sheet.md) and [artwork viewer plan](../plans/2026-12-15-about-artwork-viewer.md). A new village's plan shows the About sheet and names its source image.

**The camera's side trips.** Check the camera the director really flies, not only its loop: run `timeline.frame` through whole hours, day and night, and require that it crosses no surface and keeps 3 m from all of them outside the hour show (the near plane is 1 m away, 1.5 m at the picture's corners). A blend from the loop to an aside is a straight line, and goes through whatever stands between; bow it out. [`clearance.whole_hours`](../../wflevels/monastery_village/clearance.py) does this in each Gompa build.

**Ground and paths on a slope.** A village can stand along one climbing lane instead of on terraces joined by stairs; Cloudgate Gompa's [layout 3](../plans/2026-12-15-gompa-village-climb.md) is the model. What it taught: make the hillside one closed mesh that follows the lane's and the house pads' edges exactly, and read every height from that mesh, for walkers, wheels, walls and props alike. Enter a courtyard straight through one side, under a roof, never at a corner. Check the result by casting rays at the drawn meshes (every walker on the ground and through nothing, the gate without a gap, the show in clear sight), as [`test_monastery_layout.py`](../../tests/test_monastery_layout.py) does: footprint boxes missed two grazing yaks standing against house walls. Check flag strings against the hill as well as the roofs: a sagging string between two points on a convex slope runs underground. Read a test run's **skipped** count too; in a fresh worktree the checks that need `catalog`, `oas2oad` and `prep` skip silently until those are built.

**Houses.** Design as many house sites as the place calls for, from the start: there is no cap and no minimum number (Will, 2026‑12‑12: "no reason to cap at 24"; "24 isn't a minimum, either"). Judge "enough" by the grey-box rendering at maximum settings, not by a count. Expose the count as a live slider whose maximum is the number of sites designed (`TYPEENTRYINT32(Houses,,0,<sites>,<default>,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,…)`; the German village's happens to be 24). More houses cost triangles and draws, so measure the full count on cast1 and say so in the plan. Sites have a **fixed placement order**: a change adds or removes the next whole house and never reshuffles the rest; doors, lights and any villager homes follow the count. The first sites in the order are the ones the Still view sees. A handful of houses is not a village, and by default houses in straight rows on straight terraces do not read as one: scatter them organically, with terraces at many heights, bending lanes, several kinds of house each turned to its own lane, and varied set-backs. **Some places are properly laid out in rows** (an arcaded street, terraced houses along a canal, a plaza framed by a continuous frontage): there the plan says why and may use rows, as part of a varied layout, not as a grid (Will, 2026‑12‑12); it passes `rows_max=None` to the layout checks. The troupe's bays are not houses and never depend on the count. Adding the field is a settings-holder change, which is pre-approved.

**Seasonal events.** Expected by default (Will, 2026‑12‑09), and not only December and Christmas: a village set in a **real place or region**, including an invented village there, carries appropriate events drawn from the local calendar, including its big holidays and festivals (Tide Harbour's Loy Krathong; planned, not yet built: the German village's Nikolaus and Krampus, a Dutch King's Day, a Chinese water town's Lantern Festival). Yule Lads' Cove is invented but set in Iceland, so Icelandic traditions are relevant (Will, 2026‑12‑12). One **Seasonal events** On/Off setting, default On, lets the date decide; Off shows the plain village. An abstract setting with no real-world location (the Moon colony) has no such local-calendar obligation, and says so. Each event is a row in the plan's table with its window, source and status (candidate, unverified until the source is read), is a pure function of the local date and clock, and fits the budget; see [Seasonal events](cuckoo-clock-village/seasonal-events.md) and its [season calendar](cuckoo-clock-village/seasonal-events/README.md). Entry mid-event or a date jump shows the right scene at once.

Weather has a standard shape: **Winter months / On / Off** (or the village’s season), defaulting to the local date, so a snow village snows only in winter unless the setting forces it. Village-specific settings are welcome (Moon Colony plans **Sky: Staged / Real**, for art-directed or true Sun and Earth positions). Counts use sliders. Cues are short, original or licensed; no looped music or speech; system volume and audio focus are respected.

For performance work, every independently investigated effect gets a live level setting and is measured A/B/A on cast1: on, off, on again, in one APK, with the camera, clock window and other settings held. It counts only if it is larger than the drift between the two A runs. The floor is 30 fps in every steady window and 60 the aim. Report five-second windows and memory with every run, and name the counter: engine windows (`--frame-profile`) or presented frames (`profile` jobs). The method, the readers (`frame_profile.py`, `presented.py`) and the measurement log are in the [measuring on cast1](cuckoo-clock-village/measuring-on-cast1.md) sub-HOWTO. Keep normal scene defaults; discuss any required engine change before implementing it.

For performance work, give each independently investigated effect a live level setting so it can be compared in the same running build with FPS visible and the camera and other settings held constant. See the [pack HOWTO's profiling guidance](combine-levels-chooser-and-screensaver-launch.md#2-use-the-same-list-in-a-screensaver). Keep normal scene defaults; discuss any required engine change before implementing it.

For heavily minified textures, check whether the level actually builds mip assets and the target backend samples them; the global switch alone is not evidence. Compare presented FPS and frame pacing as well as close and distant appearance. A packed atlas can bleed neighbouring images into one another at lower mip levels; verify edges, alpha cutouts, indexed palettes and dynamic updates, and measure GPU memory separately from the level's engine arena. Production mipmaps and their limitations are documented in the [level-building guide](../level-building.md#materials-and-cast1-performance) and [production plan](../plans/2026-12-06-production-mipmapping.md).

Mipmaps do not provide geometry LOD. Record whether distance-based mesh variants actually exist for the level; do not assume they are enabled. If variants are proposed, compare close and distant views for popping and visual loss, and measure the independently switchable feature with the same camera and settings. An engine change requires separate permission.

**Plan ground cuts with the lights.** On the overhead map, draw the reach of lanterns, doorways and hearths along their paths. Where a small pool of light touches a large surface, try smaller independent meshes along that path. Keep distant ground coarse. Under the Beech gained 2.06 FPS on Cast1 with a fixed adaptive grid and local lighting preserved. See [how to place and test the cuts](../level-building.md#subdivide-large-surfaces-around-local-lights).

For scenery changes, compare original and optimized geometry from both the Still view and the Journey, including close views. Verify that a reduction in hidden faces preserves the visible cliff profile, stone scale, paths, building foundations and walker clearance; measure the device memory cost of keeping both versions available for live comparison.

## Artist research and catalogue

**Standard (Will, 2026‑12‑19).** When an artist inspires a village, research the artist and build a catalogue of their work **before the first concept or prompt**. This applies to every medium, including painting, sculpture, architecture, music and performance.

1. Start with a catalogue raisonné, artist archive, museum collection or equivalent primary source. Aim to cover the artist's full body of work. Save a searchable list alongside the research or plan and link it from the plan. Record titles, dates, medium, place where relevant, identifiers and source links. State the sources, access date, coverage, gaps and disputed attributions. Distinguish versions, casts, performances or impressions where the source does.
2. Inspect the works themselves. Pull together a small selection with linked images, recordings, scores or other evidence appropriate to the medium. Compare several treatments of the same subject and identify the period and place that fit the brief. Separate observed details from the village's inventions.
3. Carry those references forward. Cite specific works in the brief, prompts and modelling or sound notes. Explain what each contributes to the layout, silhouettes, materials, colour, movement or timing. Compare each mockup with the selected works and record what needs to change. Check rights separately before using any source material as an asset.

For example, the [Van Gogh catalogue and visual study](../investigations/van-gogh-reference/index.html) compares wheat stacks in Arles, Saint-Rémy and Auvers. The changing contours, fields of colour and direction of the marks guide the shape of each stack and the spacing of the landscape layers.

## Concept art

- Codex paints it, with `gpt-6.1-terra` at high effort (Will, 2026‑12‑01). Pass the model and effort on the command line.
- Give it a layout drawing to follow, run it in a scratch directory, and keep the prompts beside the plan.
- Offer several options (layouts, clocks) as separate images, beside the tables they illustrate.
- To revise an image, give Codex the original too and name exactly what to change and what to keep. Check every result by eye: Codex may not be able to inspect its own output.
- A remark such as “robot dogs are fine” permits something; it does not require it everywhere.
- Say what must **not** appear. A “skydome” in a prompt can come back as a glass bell jar: ask for an open sky.
- Ask for the look explicitly (handcrafted, or realistic materials), and label results as visual targets, not captures.
- **Running `codex exec` from a script (seen 2026‑12‑12, Marigold Plaza):** pass `stdin=subprocess.DEVNULL`. Inside the tool shell its stdin is an inherited socket that never closes, and `codex exec` waits on it (a test hung for 10 minutes; with it closed the same job took 63 seconds). Run one job at a time, or compare hashes afterwards: with four parallel jobs one result was a copy of another job's image. [`run_codex.py`](../../wflevels/mexican_cuckoo_village/textures/run_codex.py) does both and skips a prompt whose image already exists.

## Palette study

**Do it right after the concept art and before any texture map, flag or mockup** (Will, 2026‑12‑13: "update process and template so that the palette study is done as part of the initial planning"; the first one, [Marigold Plaza's](../plans/2026-12-12-mexican-cuckoo-village/palette-study/palette-study.html), came from "i super like its colors"). The concept painting is the village's visual target, so its colours are measured, not eyeballed:

1. Run [`palette_study.py`](cuckoo-clock-village/palette-study/palette_study.py) on the painting (see its [README](cuckoo-clock-village/palette-study/README.md)). It writes a one-page study (12 colours by coverage, three bands, hue and value histograms, WCAG contrast for the pairs a clock has to read, ramps for the hero hues, illustrative day and night grades), `palette.json` and a GIMP/Blender `palette.gpl`.
2. **The plan states the palette** from `palette.json`, with names, and says where an earlier guess differs from the measurement and which wins (Marigold Plaza had guessed marigold, magenta and turquoise more saturated than the painting holds; the painting has almost no turquoise at all).
3. **Everything coloured reads that one palette:** the Codex texture prompts (name the measured hex colours), the flag, pennant and string colour banks (choose them against the sky and wall tones they hang in front of, using the study's contrast numbers), the mockups' stand-in colours, and the day and night grades. Check a finished texture page with `palette_study.py --check page.png palette.json`.
4. **Fix weak pairs on paper**, not after the build: a pair under 3:1 (an accent on its wall, flags on the sky) gets a darker value, an outline or a different colour. The dial's numerals and hands need 4.5:1 or better.
5. Pure black is the engine's transparent key, so no palette colour is black; the study lifts any to near-black.
6. The day and night grades on the page are proposals computed from the dusk colours, not art; the plan labels them so.

## Assets and care

- **Standard:** original or licensed assets with the licence recorded; no brands, logos or protected designs.
- **Standard:** no engine changes without Will’s permission, apart from the pre-approved settings holder.
- **Guideline (new):** for a real culture, research the customs and cite them, and avoid caricature and sacred objects used as toys.
- **Guideline:** share meshes and the texture atlas, record triangle and texture counts, and set the budget from device measurements.
- **Standard: reuse what earlier villages learned, and cite it** (Will, 2026‑12‑12: "i expect you to reuse lessons from the flags for mountain village. we even wrote up a whole doc about it"). Before planning any element an earlier village already solved, read its write-up and use its mechanism and code, and say in the plan what was reused. Cloth on strings (prayer flags, papel picado, bunting): the [cloth sub-HOWTO](cuckoo-clock-village/cloth-and-flags.md) and its [attached resources](cuckoo-clock-village/cloth/README.md) (the string builder, the strip texture helpers, a worked example and tests). Water: the Dutch village's water and [Lantern Bridge's](../plans/2026-12-04-lantern-bridge-water-from-dutch-village.md). Smoke, chimneys and loading: the [Yule Lads' Cove plan](../plans/2026-12-02-icelandic-cuckoo-village.md). Grep `docs/plans/` and `docs/investigations/` for the element before designing it.
- **Texture budget:** 2048 × 2048 (16 MiB) is the per-level *art budget* chosen on cast1's measurements, not an engine limit: the engine's perm-page limit is 8192 × 8192 (`--vram-perm-width/height`; Will approved it on 2026‑12‑05), and textile-rs grows a one-room level's perm page up to 4096 × 4096 (see [level-building.md](../level-building.md), "Texture pages come from the cook"). **Use all the VRAM that still fits on cast1** (Will, 2026‑12‑12: "this would be the only thing running. we should use all vram we can but still fit on cast1"): a screensaver level is the only thing running, so the budget is a policy, not a device limit. The [perm-vram plan](../plans/2026-12-04-single-room-levels-use-perm-vram.md) measured four 2048 × 2048 pages on cast1 with no GL error, no kill and about 370 MB still available. A plan starts within 2048 × 2048, says what a bigger page would buy and cost (4096 × 4096 is four times the memory), and finds the largest page that still fits by measurement on cast1 (frame rate, `dumpsys meminfo`, no GL errors, a sustained run); the TODO to re-measure the ceiling is open.

## Process

1. **Plan.** For a village inspired by an artist, start with the [artist research and catalogue](#artist-research-and-catalogue). Make the concept art and its **[palette study](#palette-study)**, then mockups (day, night, performance, settings form), grey-box and wireframe views, the generated and catalogued texture maps, and diagrams. Start from the [attached files](#starting-a-village-the-attached-files), including the [plan template](cuckoo-clock-village/plan-template.md). The plan stops at "awaiting review"; the level is built after approval.
2. **Spike what is risky first**, on a device (many animated cloths, translucent steam, a very tall layout), before committing the design to it. **Grey-box** the sightlines and camera route.
3. **Clock first:** `timeline.py`, director and VM test; the day and night through the shared [`day_night.py`](cuckoo-clock-village/day-night-and-sky/day_night.py), never a copy.
4. **Dress** the troupe and animal, then the village.
5. **Verify on the PC**, then batch to devices and the pack.

The plan divides the build into **implementation phases**, each ending at a gate that Will reviews before the next starts ([plan template](cuckoo-clock-village/plan-template.md), "Implementation phases"): approval and risk spikes, grey-box, the clock, the troupe, the village, life and effects, settings, then verification, the pack and devices, with the cultural review as the release gate.

Each village lives in `wflevels/<name>/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a `README.md`.

## Starting a village: the attached files

A new village starts from this page and the files in [`cuckoo-clock-village/`](cuckoo-clock-village/), not from a copy of an older village's plan (Will, 2026‑12‑09). Copying a plan carries over its theme's numbers and its mistakes; the attached files carry only what every village needs.

| File | What it gives a plan |
|---|---|
| [village_layout_checks.py](cuckoo-clock-village/village_layout_checks.py) | The layout checks: dial at least 10 % of picture height from the front eye (D1), house sites (any number) that do not overlap, keep out of the clock building, bank and lane, and by default do not sit in rows (a village that is properly laid out in rows passes `rows_max=None` and says why), nothing standing in front of the dial, procession marks spaced. |
| [palette-study/palette_study.py](cuckoo-clock-village/palette-study/palette_study.py) | The palette study: measures the concept painting into one palette (`palette.json`, `palette.gpl`) and a one-page study with contrast numbers; `--check` rates a texture page against it. [README](cuckoo-clock-village/palette-study/README.md) and [tests](cuckoo-clock-village/palette-study/test_palette_study.py). |
| [render_pngs.sh](cuckoo-clock-village/render_pngs.sh) | Renders every mockup `.html` in a plan's bundle directory to a same-basename 1440 × 900 PNG with headless Chrome. |
| [outline-template.md](cuckoo-clock-village/outline-template.md) | Start here for a short proposal. Adapt the skating village’s ten-step flowchart and review points to the new brief. |
| [plan-template.md](cuckoo-clock-village/plan-template.md) | The plan's outline: every section a village plan must have, in order, with what each must say. Copy it to `docs/plans/`, fill it in, and keep every heading (Will, 2026‑12‑12). |
| [cloth-and-flags.md](cuckoo-clock-village/cloth-and-flags.md) | The sub-HOWTO for cloth on strings: the standard, measured cast1 costs, the recipe, texture and UV rules, placement, verification and pitfalls. |
| [cloth/cloth_strings.py](cuckoo-clock-village/cloth/cloth_strings.py) | Builds a string of cloths or pennants (cord, sag, capped organic spacing, UVs for the fin deformer and a design strip), poses it as the engine does, checks its clearance with flutter, and writes the wave into a clockexpr director. |
| [cloth/cloth_texture.py](cuckoo-clock-village/cloth/cloth_texture.py) | The strip: index encoding, torn edges, strip checks, colour banks and the DPLT payload, and a UV-layout drawing. |
| [cloth/example_string.py](cuckoo-clock-village/cloth/example_string.py) | The worked example (eight printed cloths) and its picture; [test_cloth.py](cuckoo-clock-village/cloth/test_cloth.py) is the test pattern, run in the Linux container. |
| [water.md](cuckoo-clock-village/water.md) | The sub-HOWTO for water: one water face, decals 3 to 4.5 cm up, boats, waterfalls and fountains that slide and wrap behind an opaque brink, measured cast1 costs, settings, verification and pitfalls. |
| [water/water.py](cuckoo-clock-village/water/water.py) | Builds the water as one face, glints and rain-ring frames, and the streak layers of a falling sheet with their fall; the sway and bob formulas; the height constants. |
| [water/example_water.py](cuckoo-clock-village/water/example_water.py) | The worked example (a canal with glints and rain, a simplified waterfall) and its picture; [test_water.py](cuckoo-clock-village/water/test_water.py) proves the module rebuilds Lantern Bridge, the Dutch village and Gompa exactly. |
| [smoke-and-translucency.md](cuckoo-clock-village/smoke-and-translucency.md) | The sub-HOWTO for smoke, steam, cloud seas, snow and translucent sheets: how the engine sorts and draws translucency, the four material properties, coplanar and stacked-layer rules, measured costs, settings and pitfalls. |
| [smoke-and-translucency/zfight.py](cuckoo-clock-village/smoke-and-translucency/zfight.py) | Depth checks for coplanar faces within and across models and flat layers less than 3 cm apart. |
| [smoke-and-translucency/translucency.py](cuckoo-clock-village/smoke-and-translucency/translucency.py) | Smoke (puff column or crossed cards, rise and fade), cloud sea, snow groups and their motion, and how stacked translucent layers add up; [test_translucency.py](cuckoo-clock-village/smoke-and-translucency/test_translucency.py) proves them against Yule Lads' Cove and Gompa. |
| [numerals-and-dial.md](cuckoo-clock-village/numerals-and-dial.md) | The sub-HOWTO for the dial: D1, scene-level day/night cues, 24-hour Arabic and runic rings, Roman I–XII, label styles and the Numerals setting, legibility, numerals composited by script, hands. |
| [numerals-and-dial/dial_numerals.py](cuckoo-clock-village/numerals-and-dial/dial_numerals.py) | Hour labels, runes and Roman strokes, seven-segment digits, fit checks, ring cells, an optional day-night aperture, continuous hands, a pixel-height estimate and compositing. [Tests](cuckoo-clock-village/numerals-and-dial/README.md) cover the helpers; the Yule comparison covers its Roman I–XII ring. |
| [seasonal-events.md](cuckoo-clock-village/seasonal-events.md) | The sub-HOWTO for seasonal events: the Seasonal events setting, the event table with statuses (candidate, unverified until the source is read), window shapes, swaps, year-round versus windowed props, Forth patterns, cultural care. |
| [seasonal-events/season_calendar.py](cuckoo-clock-village/seasonal-events/season_calendar.py) | Date windows as pure functions of WALL_DAY and the second of the day (annual, movable, listed nights), Easter and weekday rules, the event table, visibility cells, boundary instants for tests, and the German village's day-of-year Forth; [event_tables.py](cuckoo-clock-village/seasonal-events/event_tables.py) is the table template. The German village and Tide Harbour call it (2026‑12‑18). |
| [moon-phase-and-glow.md](cuckoo-clock-village/moon-phase-and-glow.md) | The reusable lunar phase calculation, disc shapes, glow and real-VM checks. |
| [day-night-and-sky.md](cuckoo-clock-village/day-night-and-sky.md) | The sub-HOWTO for day, night and the skydome: the daylight and warmth recipe, the shared sky builder and its parameters, a painted dusk, nadir flattening, lights, windows and prelit materials, the Time of day override. |
| [day-night-and-sky/day_night.py](cuckoo-clock-village/day-night-and-sky/day_night.py) | The recipe in plain Python (daylight, warmth, light colours, dome opacity and cells, window stagger, the Dutch sky Forth), copies of sky_dome.py's pixel steps and dome with an enclosure check; [check_sky_dome.py](cuckoo-clock-village/day-night-and-sky/check_sky_dome.py) proves the copies in the Blender container. |
| [loading-and-load-time.md](cuckoo-clock-village/loading-and-load-time.md) | The sub-HOWTO for the loading screen and load time: stored bundles, the forward PERM read, measured cast1 launch phases, what a new asset costs, measuring a launch, the loading art and indicator, the capture-only hold, verification and pitfalls. |
| [loading-and-load-time/load_timeline.py](cuckoo-clock-village/loading-and-load-time/load_timeline.py) | Load phases from a `check` job's logcat (host start to presented, and the overlay's draw rate), as a table with one column per launch. |
| [loading-and-load-time/load_seek_replay.py](cuckoo-clock-village/loading-and-load-time/load_seek_replay.py) | Replays the engine's bundle reads against an APK and prices them as a deflated asset would cost; `--sweep` for every level of every bundle. Current A2 reader by default. |
| [loading-and-load-time/loading_art.py](cuckoo-clock-village/loading-and-load-time/loading_art.py) | Makes, checks (size, bytes, memory, title contrast) and mocks a level's loading art with the plain bar; [test_loading.py](cuckoo-clock-village/loading-and-load-time/test_loading.py) is the pattern. |
| [measuring-on-cast1.md](cuckoo-clock-village/measuring-on-cast1.md) | The sub-HOWTO for measuring a village on cast1: the 30 fps floor and 60 fps aim, engine windows against presented frames, the A/B/A method with live settings, what to record, memory and texture-page readings, pitfalls. |
| [measuring-on-cast1/frame_profile.py](cuckoo-clock-village/measuring-on-cast1/frame_profile.py) | Reads `--frame-profile` windows into the row a plan reports; `--compare A=… B=… A=…` gives each effect against the A-to-A drift; `--paired LAP` pairs Journey windows by lap phase. |
| [measuring-on-cast1/presented.py](cuckoo-clock-village/measuring-on-cast1/presented.py) | Presented frames from `profile` jobs: fps, frame times, refresh cadence, PSS and GL mtrack, and the A/B/A gate (PASS, FAIL, DRIFT). |
| [measuring-on-cast1/measurement-log.md](cuckoo-clock-village/measuring-on-cast1/measurement-log.md) | The template a plan fills in for each measured effect; [test_measuring.py](cuckoo-clock-village/measuring-on-cast1/test_measuring.py) is the test pattern. |

**Plan mockups** live in the plan's co-named bundle directory, as self-contained 1440 × 900 pages:

1. **Layout data first.** One `layout_data.py` holds the village's numbers (footprint, bays, marks, clock, house sites in placement order (as many as the place calls for), front eye, Journey keyframes) and calls the checks; it also writes `layout.json`. The drawings read it, so the plan and the numbers cannot drift.
2. **Drawings:** an overhead plan, a front elevation, a Houses drawing (the same plan at three counts with the sites numbered, to show the order and that nothing reshuffles) and the concept art.
3. **Grey-box and wireframe views** (Will, 2026‑12‑12): live 3D pages of flat-shaded blocks and of wireframe, seen through the level's own cameras, **at maximum settings** (Houses at its maximum, every density and effect switch fullest), from **2 to 4 camera angles**: the held performance view, a Journey keyframe, a high oblique view of the whole footprint, and a street level or hillside view. They read `layout.json`, so they show the same numbers as the drawings. Building the level is still a later step. The Advent plan's `scene3d.js` mockups are the worked example of the technique.
4. **The settings form**, as a replica of the level's own Level Settings form (sheets rail, focused row, ◀ ▶), never page widgets, with the Houses slider and every other field from the table above, **including the About sheet** (name, version, the concept thumbnail; the [Gompa's](../plans/2026-12-12-gompa-about-sheet.md) is the worked example, and its `build_mockups.py` the starting point).
5. Run `task village:mockups -- docs/plans/<plan>` (it runs `layout_data.py`, which must print “layout holds together”, then `build_mockups.py`, then `cuckoo-clock-village/render_pngs.sh`), and look at each PNG.

**Codex renders every raster 2D image** (Will, 2026‑12‑12): texture maps above all, and also the concept art, the sky panorama, the loading art, the dial's blank face and any other painted image, from prompts Claude writes (never painted by hand or procedurally). Text and numerals are composited by script, and a crop, resize or re-cut of a rendered image (the About thumbnail, a UV-correct papel picado strip) is done by script from the Codex original. **Plan drawings and mockups are not Codex's:** the overhead plan, elevations, Houses drawings, grey-box views and settings-form replicas are drawn by script from `layout.json`, because they must carry the exact numbers.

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
4. **Fit the video memory.** The package’s [wf_args.txt](../../android/screensaver/src/clocks/assets/wf_args.txt) gives 2048 × 1024 room slots; the permanent page's default limit is 8192 × 8192 (a ceiling in the Dream host, `dream_host.cc`, not an allocation). A village whose textures exceed that needs the file changed and every clock rechecked. Check the standalone’s `ROOM` allocation too.
5. **Bundle.** Give the village [a rotating direct build](../level-building.md#rotation-in-wf-clocks-builds). Run `task clocks-rotation-check` after a plain build, then run `task clocks-bundle` to update changed clocks and pack `wflevels/clocks-cd.iff`. All roster clocks default to rotation. Reserve `WF_ROTATION_TIMER=0` for standalone testing. Use `bash scripts/clocks-levels.sh update <id>` for a targeted rotating rebuild. [Verify rotation in the APK](rebuild-aquarium-and-clocks.md#verify-clock-rotation) before deployment. Commit the source and changed tracked level outputs. The bundle is generated locally and ignored.
6. **APK.** In a clean worktree, `task build-clocks-apk`. It builds, in the Android build container, `android/screensaver/build/outputs/apk/clocks/release/screensaver-clocks-release.apk` for both Chromecast and phone ABIs. **After any engine change, run this build before pushing:** Android’s C++ library differs from Linux’s, and `3e70d2b52` compiled on Linux but not here. It builds the engine from the working tree: if another session has uncommitted engine or schema changes, build from a clean worktree of `HEAD`.
7. **Check the bytes.** Confirm the APK’s `assets/cd.iff` is the bundle you just packed, and that it is *stored*: `WF_CONTAINER_IMAGE=android-build scripts/in-linux-container.sh python3 scripts/check-screensaver-apk-assets.py clocks <apk>` checks both. A successful build can still carry an old bundle, and a deflated one makes a late village load in seconds ([load time](#load-time-and-the-pack)).
8. **Devices.** Install through the coordinator on every available device, then test the launcher, chooser and Dream, and record frame rate and memory ([device testing](combine-levels-chooser-and-screensaver-launch.md#6-test-it-on-a-real-chromecast-through-the-coordinator)). Install on the Pixel without asking; give a heads-up only before a job that records or injects touches. Record devices that were unavailable.

### Load time and the pack

A new village joins the end of the roster, so it sits at the end of the biggest bundle the project ships. With stored bundles and the engine's single forward read of the permanent chunk, its place costs nothing. Its load is its own bytes: about 0.5 s plus its PERM megabytes over roughly 65 MB/s, plus converting and uploading its texture pages. Before deploying, check the APK with `check-screensaver-apk-assets.py`, launch the village twice on cast1 by id and read both logcats with `load_timeline.py`. The standard is the [loading screen and load time](cuckoo-clock-village/loading-and-load-time.md) sub-HOWTO, with the measured launch phases, the replay for a deflated bundle, the loading-art checks and the indicator rules; the mechanism is in the level guide's [Load time on Android](../level-building.md#load-time-on-android-bundle-compression-and-level-position).

`task clocks-check` derives level directories from the checked revision's roster and includes About artwork from that revision's clock-art mapping. Add a new clock's artwork to its dependency discovery and clean-build inputs, and verify a clean rebuild before relying on it.

### Pitfalls the engine does not explain

Check the [last sector of the level](../level-design-troubleshooting.md#lvl-sector) if an unrelated script change breaks settings at load time.

- **Keep every actor inside its room, even when hidden.** A director that parks an actor outside the room's bounds makes the engine abort with no message, only at the clock times when it does so. Clamp parked positions, and make the reference model's self-test assert every position lies in the room. Full entry in the [troubleshooting FAQ](../level-design-troubleshooting.md#parked-actor-outside-room); [Cloudgate Gompa's](../../wflevels/monastery_village/timeline.py) and [Yule Lads' Cove's](../../wflevels/iceland_cuckoo_village/timeline.py) self-tests do it.
- **Repeating patterns, not unbounded counters.** Anything that cycles (vultures, smoke, a waterfall's streaks) should use a period that divides 3600 s and `t` (seconds since the hour), not seconds since midnight: a 32-bit float second of the day is only good to 8 ms, which is centimetres of a circling bird. A sawtooth that wraps by exactly one pattern period is not a jump; compare it modulo the period in the VM test.
- **Frame budget on cast1 (Lantern Bridge's pass).** Draw only the sky layers each moment needs (night alone, day alone, all three only while crossfading), make solid models single-sided, and keep models built from loose flat faces (wings, wheels, leaves) on a double-sided material.
- **A deflated bundle makes a late village load in seconds.** The APK must store `assets/cd.iff`; `check-screensaver-apk-assets.py` fails otherwise. See [load time and the pack](#load-time-and-the-pack) and the [FAQ entry](../level-design-troubleshooting.md#android-slow-load-deflated-bundle).
- **Capture needs an engine that knows your settings type.** Rebuild it with `scripts/in-linux-container.sh scripts/build-wf-game-container.sh` after adding a `<Name>Settings` holder, or the engine stops at "Missing editable descriptors". Full entry in the [troubleshooting FAQ](../level-design-troubleshooting.md#missing-editable-descriptors); the steps are in the [level guide](../level-building.md#adding-a-settings-object-to-a-level).

## Acceptance checklist

- [ ] If an artist inspired the village, the plan links the catalogue and selected works, and the review compares the result with those references.
- [ ] 10:08 reads correctly by day and at dusk.
- [ ] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance.
- [ ] Every setting visibly changes the running level.
- [ ] Every texture page, flag bank and effect colour keeps to the measured palette (`palette_study.py --check`), and no pair the level has to read is under its contrast target.
- [ ] The About sheet shows the name, version (equal to `VERSION`) and concept thumbnail on TV and phone; selecting it opens the full original artwork, fitted without cropping, and Back returns to About.
- [ ] The source artwork and About exporter are build dependencies; the rebuilt level contains both the thumbnail and the original image. Verify source dimensions and pixels, including for artwork that is not 16:9.
- [ ] Every independently measured effect has a live setting, and the cast1 comparisons followed the pack HOWTO's procedure.
- [ ] For subdivided surfaces, check seams, texture continuity and light transitions on the camera route. Compare against the original surface with the same lights and resolution on Cast1.
- [ ] For each luminous prop, check the visible surface, halo and nearby light independently. Test covered and uncovered views, dusk, midnight and minimum and maximum house counts. Check the fixture budget and record FPS for each live comparison with the camera held.
- [ ] The day, night and sky come from the shared module and builder: `timeline.py` (or the director) imports `day_night.py`, the generator calls `sky_dome.build`, and nothing re-implements `daylight`, `warmth`, `sky`, `light_writes` or `window_lit`; anything kept local is named in the plan with its reason.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded.

## Known gaps

- `wflevels/cuckoo_village/timeline.py` embeds the German tower’s coordinates and figure names. Supplying them per village would give one implementation of the clock maths.
- No village has finished audio.
- The German village's sky is still its own `alpine_sky.py` (its envelope, lights and windows are on the shared module since 2026‑12‑18): moving it to the shared builder changes how it looks ([why](cuckoo-clock-village/day-night-and-sky.md#who-uses-the-module)).
- A village that goes up rather than out (Cloudgate Gompa) puts its cloud sea in the lower half of the dome; the shared builder has a separate `dusk_source` (Gompa uses it), and its nadir flattening is optional since 2026‑12‑18 (`flat_nadir=False`), though Gompa still ships with it on until Will decides.

## To decide

1. ~~Should the troupe minimum stay at four?~~ Yes, unless a plan has an exceptionally clever or comical reason to depart from it (Will, 2026‑12‑09); see C1.
2. ~~Should every village have the German dial’s 24-hour labels (`00`–`11` / `12`–`23`)?~~ Arabic may use those rings; Roman is I–XII. Day/night cues can be in the scene, including its sky and nighttime windows; see D6.
3. ~~Should seasonal events be expected of each village, or stay optional?~~ Expected by default, and not only December: big holidays and festivals too, for a village of an actual physical place (Will, 2026‑12‑09); see "Seasonal events" under Settings.
