# Advent calendar: 24 Buildings, a World Foundry level

**Status: accepted 2026‑12‑02 (Will: "approved all with your recommendations"; D6 "yes"). Phase 0 done 2026‑12‑02 ([result](#phase-0-result-2026-12-02)); texture budget settled (D13).** This is the first style of the [Advent Calendar plan](2026-11-21-advent-calendar.md) to be made, from its [24 Buildings concept](2026-11-21-advent-calendar.md#24-buildings). The calendar rules come from that plan: local date, December only, door *n* opens when *n* ≤ today's date, and the shared 24 surprises. This plan covers the **World Foundry level**: the 3D set, the 24 doors, the director script, the Dream mode and the textures. The Advent package (menu, chooser, December gate in Java, Dream service) is the umbrella plan's Phase 3 and is not part of this plan.

**Who does what** (Will, 2026‑12‑01: "you do the modeling and have codex render the texture maps"): Claude writes the Blender generator, the 24 buildings, the 24 surprises, the director and the tests. **Codex makes every texture map** with its built-in image generator, from prompts this plan's Phase 2 writes. Claude checks each map in an engine capture before using it.

[![The concept the level is built from](2026-11-21-advent-calendar/24-buildings.png)](2026-11-21-advent-calendar/24-buildings.png)

*The concept image (Codex, 2026‑11‑21): three snowy terraces of eight buildings, a frozen river, a bridge, a castle on the far hill. It is the visual target, not an engine capture; the level keeps its layout, its numbering and its building types.*

## Launcher artwork

![Proposed Advent launcher icon: snowy village and a golden reveal door](2026-12-01-advent-24-buildings/advent-icon-concept.png)

Generated icon concept, 2026‑12‑02. The preview APK still has the temporary spike artwork; this image is not installed or integrated into the future Advent package. Check legibility and TV launcher cropping at final icon sizes before shipping.

## What Will sees

Each mockup is a **live 3D page**. A small inline renderer (`scene3d.js`) draws the 24 buildings as solid flat-shaded models through the level's camera, so the camera motion and the 3D look show for real. Colours are placeholders; the textured look comes from Codex's maps. Click a thumbnail to open its page. In the wide and demo pages, the arrow keys move focus and Enter opens an eligible door.

| | |
|---|---|
| [![1 December at launch](2026-12-01-advent-24-buildings/wide-dec01.png)](2026-12-01-advent-24-buildings/wide-dec01.html) **1 December, launch.** The camera looks down at a three-quarter angle and drifts slowly, so roofs, side walls and the depth between terraces all show. Focus starts on today's door with a warm halo and a chevron. | [![Camera and door demo, 25 s loop](2026-12-01-advent-24-buildings/camera-demo.png)](2026-12-01-advent-24-buildings/camera-demo.html) **Camera and door (12 December, 25 s loop).** The camera drifts, then arcs round to a three-quarter close-up. The plaque swings open, the camera holds, then swings back out. Door 12 stays open and the station's windows light up. |
| [![Focus on a future door](2026-12-01-advent-24-buildings/focus-locked.png)](2026-12-01-advent-24-buildings/focus-locked.html) **A future door (7 on 1 December).** The plaque is dimmed and shows a padlock glyph. Select shakes it and nothing opens. There is no text. | [![Close-up of door 12](2026-12-01-advent-24-buildings/reveal-closeup.png)](2026-12-01-advent-24-buildings/reveal-closeup.html) **Close-up, 12 December.** The station is seen at a three-quarter angle, so its glass vault and depth show. The plaque has swung open on its left hinge and the star turns in a lit niche. |
| [![24 December finale](2026-12-01-advent-24-buildings/finale-dec24.png)](2026-12-01-advent-24-buildings/finale-dec24.html) **24 December finale.** All 24 doors are open and every window is lit. A tall tree on the riverbank glows and casts a shared light. This holds through 31 December. | [![Dream storyboard](2026-12-01-advent-24-buildings/dream-storyboard.png)](2026-12-01-advent-24-buildings/dream-storyboard.html) **Dream storyboard (9 December).** One reveal slot, shown as six live 3D panels: drift, arcing fly-in, swing, hold, fly-out, drift with the door open. |
| [![Outside December](2026-12-01-advent-24-buildings/outside-december.png)](2026-12-01-advent-24-buildings/outside-december.html) **Outside December.** Every plaque is shut, the scene is dimmed, and one card says "Available in December". | [![Level Settings form](2026-12-01-advent-24-buildings/settings.png)](2026-12-01-advent-24-buildings/settings.html) **Level Settings.** The standard form, with Ambient motion, Camera drift, Snowfall, Window lights and Reveal pace. |

The mockups are regenerated with `python3 build_mockups.py && ./render_pngs.sh` in the bundle directory.

## Decisions for Will

Each decision has a recommendation, marked ✓. **Will accepted every ✓ on 2026‑12‑02**, D6 explicitly.

| # | Question | Recommendation | Alternative |
|--:|---|---|---|
| D1 | Door order | ✓ **As in the concept:** back terrace 1–8, middle 9–16, front 17–24, left to right. Anyone can find today's door. | Scattered numbers, like a paper calendar. This is more of a hunt, but the focus graph is less obvious. |
| D2 | What opens | ✓ **A numbered plaque on each façade swings open on a hinge** and shows a lit niche holding the day's surprise as a small turning 3D model. The building's windows then light. | Each building's front doors open onto a lit interior. That means 24 interiors, at roughly four times the modelling work and triangle count. |
| D3 | Surprises | ✓ **The shared list of 24 objects** from the umbrella plan (1 Candle … 24 Glowing tree), each modelled once. The 24th also adds the riverbank tree and a scene-wide glow. | A "daily architectural discovery" per building, which is what the concept's caption suggests. That would depart from the list every style shares. |
| D4 | Camera | ✓ **An elevated three-quarter wide shot that drifts slowly**: about ±7 m sideways and ±1.5 m in height over 30 s or so, always keeping all 24 plaques in frame. Each reveal is a 2.5 s fly-in that **arcs round** to a three-quarter close-up and orbits gently while the surprise turns, then arcs back out the other way. **Camera drift: Still** in settings holds the wide shot fixed. | A slow tour like the cuckoo villages. At TV size it hides where today's door is. A fixed front-on shot makes the set read as flat cut-outs. |
| D5 | App and Dream | ✓ **Two levels built by one generator:** `advent_24_buildings` (remote-driven) and `advent_24_buildings_screensaver` (automatic). This follows the aquarium precedent. | One level with a hidden Mode setting. That needs the host to set the setting at launch, which is not possible today. |
| D6 | Remembering opened doors | ✓ **Until saved settings exist:** at launch, doors before today are already open and today's door is shut, waiting to be opened. A door opened during a run stays open while the level stays loaded. Full persistence follows the [persist-settings plan](2026-11-27-persist-level-settings.md), as a hidden 24-bit field. | Wait for persistence before shipping. Or start every launch with all doors shut. |
| D7 | Back button | ✓ **Leave Back to the host** (it returns to the chooser). Select opens a door and Select again closes the close-up, which also closes itself after 12 s. No Java change is needed. | Forward Back into the level, so it closes the vignette as the umbrella plan says. That is a host change in `LauncherActivity`. |
| D8 | Door numerals | ✓ **Drawn by script, not by Codex:** OFL DejaVu Serif Bold numerals are composited onto Codex's plaque artwork. Image generators misdraw digits, and a "13" that reads "18" is a defect. | Ask Codex for numbered plaques and reject bad ones. That takes more rounds and is never certain. |
| D9 | Time of day | ✓ **Fixed blue-hour dusk**, as in the concept, with window lights following the doors. | Follow the local clock (day, dusk, night) like the villages. That needs two sets of façade maps or a lit/unlit pair. |
| D10 | Outside December | ✓ **The level draws its closed state** (dimmed, every plaque shut, one card). The package's Java gate stops the app and Dream from starting at all. The level's own state covers a run that crosses 1 January. | The level does nothing outside December and relies on the host. |
| D11 | Orientation | ✓ **Landscape only, forced** (Will, 2026‑12‑01: "just force landscape"). The level ignores the orientation setting. | — |
| D12 | Engine changes | ✓ **None.** Everything below uses mailboxes and words that exist today. The settings holder is pre-approved by the [cuckoo HOWTO](../howto/cuckoo-clock-village.md#assets-and-care). | — |
| D13 | Texture budget | ✓ **One 2048² room page plus the 1024² perm page, `'SLOT' 1`** (Will, 2026‑12‑02: "as big as can handle. it's the only thing in the level. it is the level"; the [texture probe](#texture-budget-probe-2026-12-02) found 2048² the largest that holds 60 fps on cast1). Opt-in mipmaps, which would allow 4096², are parked (Will: "no … not now, anyway"). No engine changes. | Stock 2 × 1024². |

## The set

There are three terraces of eight, stepped up the hill as in the concept, with snow on every ledge, lamps and firs between buildings, the river and bridge in front, and the castle behind on a ridge of low snowy hills. The hills are irregular low-poly terrain, never a single dome, and the Codex skydome painting continues them into the distance. Each building has its own silhouette at thumbnail size, and its ambient motion is a pure function of the clock (see [Time](#time)).

| Door | Building | Ambient motion | Surprise |
|--:|---|---|---|
| 1 | Alpine chalet | chimney smoke | Candle |
| 2 | Baroque palace | — | Robin |
| 3 | Dutch canal house | — | Holly |
| 4 | Paris townhouse | — | Rocking horse |
| 5 | Round tower | pennant flutters | Mitten |
| 6 | Golden-dome palace | dome glints | St Nicholas |
| 7 | Tudor house | chimney smoke | Wrapped present |
| 8 | Greek temple | — | Candy cane |
| 9 | Castle keep | banner sways | Drum |
| 10 | Patisserie | awning flaps | Bell |
| 11 | Ivy bookshop | — | Snowman |
| 12 | Railway station | train steams in and out; the clock shows local time | Star |
| 13 | Gothic hall (no religious symbols) | rose window shimmers | Train |
| 14 | Pagoda | lanterns sway | Music box |
| 15 | Observatory | dome turns, telescope sweeps | Squirrel |
| 16 | Watermill | wheel turns, water falls | Stocking |
| 17 | Glasshouse | — | Gingerbread house |
| 18 | Timbered cottage | chimney smoke | Lantern |
| 19 | Library | — | Skates |
| 20 | Windmill | sails turn | Wreath |
| 21 | Theatre | curtain stirs | Toy soldier |
| 22 | Blue-dome pavilion | — | Sleigh |
| 23 | Lighthouse | beam sweeps | Angel |
| 24 | Log lodge | chimney smoke | Glowing Christmas tree |

Each door is one actor built from three parts. The **plaque** is pivoted on its left edge, so the director turns it from 0 to −0.31 rev. The **niche** is a lit box behind the plaque. The **surprise** sits in the niche, hidden until the plaque passes 45°, then turning at 0.1 rev/s. Window lights per building are a visibility switch over an emissive window mesh, as in the cuckoo village.

### Budget

These are starting targets; Phase 0 measures the real limits on cast1 and the tablet before any dressing.

| Item | Target |
|---|---|
| Triangles, whole set | ≤ 60 000 (24 buildings × ~1 500, surprises × ~300, terrain, river, castle, trees) |
| Draw calls | ≤ 150 (shared atlas pages, one material per page) |
| Texture pages | ~~≤ 10 at 1024²~~ **one 2048² room page + one 1024² perm page** (D13): `textile.flags` `PAGEX=PAGEY=2048`, `'SLOT' 1` in the level's RAM chunk, and `--vram-slot-width/height=2048`, `--vram-width=4096`, `--vram-height=2048` in the Advent flavour's `wf_args.txt` |
| Frame rate | ≥ 30 fps sustained on cast1 in the wide shot with all 24 open and snow falling; 60 fps desirable |

## Modelling (Claude)

The Blender generator `blender_create_advent_24_buildings.py` builds everything in Python, like the cuckoo village. It runs headless in the `blender` container. Every building is a function of shared parts: walls, gables, domes, turrets, columns, windows and the plaque assembly. That keeps triangles and atlas use shared, and keeps the 24 distinct.

- **Mesh origins:** every building and surprise has its base at local z = 0 (the repo convention). Plaques pivot on their hinge edge.
- **Coordinates:** WF and Blender share axes. The camera sits at −Y looking toward +Y, as in the side-scroller recipe in the project CLAUDE.md, and the terraces step up in +Y and +Z.
- **UVs:** every face maps into one of the atlas pages, with `v` measured from the atlas's top edge. The texture FAQ's preview-only flip applies.
- **Reads as 3D, not cut-outs:** every building is a closed solid at least 4.4 m deep, with modelled side walls, roofs, eaves, chimneys, domes and columns. There are no façade cards. The wide camera is about 18° above the set and drifts sideways, so roofs and one side wall of every building are always in view.
- **Shading:** the renderer only Gouraud-shades prelit materials (found in the [lava lamp plan](2026-11-26-lava-lamp.md), D4), so the generator bakes a key light (front left, warm, from above) and a cool fill into the vertex colours. Fronts, sides and roofs then differ in brightness, as they do in the mockup, and the Codex maps multiply over that. The first engine capture in Phase 0 checks this.
- **Build checks:** the generator asserts that the plaques are where `timeline.py` expects them, that the near plane clears geometry at every camera pose, that every plaque is unobstructed in the wide shot, and that the triangle and draw-call counts are within budget.

## Textures (by Codex)

Codex generates source images from prompts kept in `wflevels/advent_24_buildings/textures/prompts/*.txt`. Each prompt states the image size, whether it tiles, the layout grid, the palette (the concept's dusk tones), "no text, no numbers, no logos", and the face it maps onto. A pack script slices and packs the sources into engine pages, composites the numerals (D8), and writes `textures/PROVENANCE.md`, which records the model, date, prompt and SHA‑256 of every source. Sources are PNG.

| Page (1024²) | Contents | From Codex |
|---|---|---|
| `facades_a` … `facades_f` | 24 buildings, four per page: the front elevation at 512 × 384 and a side-wall strip at 512 × 128. Lit and unlit window variants are flipped by UV offset | 24 images, each a front elevation and a side elevation on one 1024² sheet, downsampled by the pack script |
| `roofs_trim` | slate, tile, thatch-snow, copper, gold leaf, timber, ivy, glass, stone courses (tiling strips) | 1 tiling sheet |
| `plaques` | plaque face, brass ring, hinge, niche interior; numerals 1–24 composited on top | 1 sheet without numerals |
| `surprises` | 24 small object textures in a 6 × 4 grid | 1 sheet |
| `ground_sky` | snow, terrace stone, ice and river, bridge stone; the dusk skydome panorama is a separate 2048 × 1024 page if VRAM allows | 2 images |

```mermaid
flowchart LR
    P["prompts/*.txt<br/>(Claude writes)"] --> C["codex exec<br/>image generator"]
    C --> S["textures/src/*.png<br/>+ PROVENANCE.md"]
    S --> K["pack_textures.py<br/>slice, pack, numerals"]
    K --> T["atlas pages<br/>1024² PNG"]
    B["blender_create_advent_24_buildings.py<br/>(Claude models)"] --> L[".lev"]
    T --> L
    L --> V["levcomp-rs → .lvl"] --> I["iffcomp-rs → .iff"]
    I --> D["desktop capture<br/>check-advent-24-buildings.py"]
    I --> A["APK / Dream<br/>cast1, tablet"]
    D -.->|"wrong colours or UVs"| P
```

A map is accepted only after a cooked engine capture shows it on the right faces in the right orientation. A Blender preview is not enough (see the [atlas notes](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)).

## Time

All dates come from the engine's `WALL_DAY` mailbox, which counts whole local days since 2000‑01‑01 and is sampled once per frame together with the hour, minute and second. On the desktop, `WF_WALL_CLOCK=2026-12-12T18:00:00` starts the clock on any date. The director converts the day number to a year, month and day with the civil-from-days algorithm (the inverse of the engine's `DaysFromCivil`). `timeline.py` holds the same arithmetic, and the VM test compares the two.

```mermaid
flowchart TD
    W["WALL_DAY, WALL_HOUR,<br/>WALL_MINUTE, WALL_SECOND"] --> Y["civil date:<br/>year, month, day"]
    Y --> G{"month = 12?"}
    G -- no --> X["closed state:<br/>dim, all shut, card"]
    G -- yes --> N["eligible N = min(day, 24)"]
    N --> M{"level"}
    M -- app --> AP["focus graph,<br/>Select, close-up"]
    M -- screensaver --> DR["Dream cycle<br/>(pure function of clock)"]
    N --> F{"day ≥ 24?"}
    F -- yes --> FI["finale: tree, glow,<br/>all windows lit"]
```

Ambient motion (smoke, sails, waterwheel, train, beam, snow) and the camera drift are functions of seconds since local midnight, so a resume or clock change is right immediately. With **Ambient motion: Still**, everything freezes at a fixed pose.

## App mode

The level starts in the wide shot with focus on door `min(day, 24)`. Left and Right move to *n* − 1 and *n* + 1. Up and Down move ±8, between terraces. Moves stop at the edges and do not wrap. Every door can receive focus, including future ones, which show the padlock.

```mermaid
stateDiagram-v2
    [*] --> Wide
    Wide --> Wide: D-pad moves focus
    Wide --> Shake: Select on a future door
    Shake --> Wide: 0.4 s
    Wide --> FlyIn: Select on an eligible door
    FlyIn --> Open: 2.5 s
    Open --> FlyOut: Select, or 12 s
    FlyOut --> Wide: 2.5 s, door stays open
    Wide --> Closed: date leaves December
    Closed --> Wide: date returns to December
```

The app keeps a small amount of state: the focused door, the animation phase, and the doors opened this run (D6). Every input is edge-triggered on `HARDWARE_JOYSTICK1_RAW`, using the existing bits: `EJ_BUTTONF_UP/DOWN/LEFT/RIGHT`, and `EJ_BUTTONF_A`, which the Android key map gives the TV remote's OK. Desktop arrow keys and Enter map to the same bits.

## Dream mode

Android remote input wakes the Dream, so it takes no input. The whole show is a pure function of the local clock, anchored at local midnight:

- **Cycle length:** `C = N × pace + 60 s`, where *pace* is the Reveal pace setting (20 s by default). On 9 December that is 240 s; on 24–31 December it is 540 s.
- **Phase:** `p = (seconds since midnight) mod C`.
- **Each slot of length *pace*:** 2 s for the open doors to close together (first slot only), 2.5 s to fly in, 1.5 s for the plaque to swing, a hold with the surprise turning, and 2.5 s to fly out. The door stays open.
- **After the last slot:** hold the completed-to-date scene for 60 s.
- **Midnight:** the phase starts again at 0 with *N* one higher, so the new door is revealed in the very next cycle. Nothing needs reconciling, and a future door can never appear.
- **Finale:** from 24 December the last slot ends on the tree lighting and the glow, and the hold keeps it.

```mermaid
sequenceDiagram
    participant Clock as Local clock
    participant Dir as Dream director
    participant Set as Doors and camera
    Clock->>Dir: 23:59:50, 8 Dec (N = 8)
    Dir->>Set: pose for phase p in cycle C(8)
    Clock->>Dir: 00:00:00, 9 Dec (N = 9)
    Dir->>Set: p = 0: doors close together
    Dir->>Set: reveal 1 … 8 as before
    Dir->>Set: reveal 9 (new today)
    Dir->>Set: hold 60 s
```

Dream reveals never mark doors as opened (umbrella plan rule). The screensaver level shares the app's set and director words; only the top-level loop differs.

## Settings

The settings holder adds four fields to the standard Level Settings form (mockup above). Changes apply at once while the level runs.

| Setting | Values | Default |
|---|---|---|
| Ambient motion | On / Still | On |
| Snowfall | On / Off | On |
| Camera drift | On / Still | On |
| Window lights | On / Off | On |
| Reveal pace | 12–40 s, slider | 20 s |
| Show framerate | On / Off | Off (the global sheet) |

There is no Sound setting until there is sound. Opened doors are deliberately not a visible setting. When persistence lands they become a hidden field (D6).

## Files

All files live in `wflevels/advent_24_buildings/`. The screensaver level is a sibling directory holding only its build entry point.

| File | What |
|---|---|
| `README.md` | What the level is, how to build and check it, what is verified |
| `build.sh` | Blender in the container, then `build_level_binary.sh`; writes `wflevels/advent_24_buildings{,-standalone}.iff` |
| `timeline.py` | Reference model: civil date, eligibility, every door, camera and ambient pose as a function of the clock (Dream) and of the input sequence (app) |
| `forth.py` | Generates the zForth director from the same formulas |
| `blender_create_advent_24_buildings.py` | The set, the 24 buildings, plaques, niches, surprises, camera, settings holder; writes the `.lev` |
| `buildings.py`, `surprises.py` | Pure-Python geometry for the 24 buildings and the 24 objects |
| `textures/prompts/*.txt`, `textures/src/`, `textures/PROVENANCE.md` | Codex prompts, the images it returned, and their provenance |
| `pack_textures.py` | Slices and packs pages and composites numerals |
| `../../scripts/check-advent-24-buildings.py` | Desktop engine check: `--compare` against `timeline.py` on chosen dates, `--capture` PNGs |
| `../advent_24_buildings_screensaver/build.sh` | Same generator, `--mode=dream` |

## Phases

Work happens in a sparse worktree (about 720 MB) on a branch from `2026-new-level`. Pushing to `2026-new-level` is the finish line.

0. **Grey box and contract.** Build 24 boxes on three terraces with plaques and a camera. The director reads `WALL_DAY` and computes the civil date. Prove on the desktop that focus, Select, the camera drift and the arcing close-up work, and that `WF_WALL_CLOCK` dates of 30 Nov, 1, 12, 24 and 31 Dec and 1 Jan give the right state. On cast1 and the tablet, measure texture-page VRAM, the frame rate with 24 boxes plus snow, and that the TV remote's OK reaches the level as `EJ_BUTTONF_A`. Then fix the budget.
1. **Model.** Build the 24 buildings, terraces, river, bridge, castle, firs and lamps, plus the 24 surprises and the riverbank tree, all with flat placeholder colours. Make Cycles review renders of the wide shot and three close-ups, and compare them with the concept.
2. **Textures.** Write the prompts and run Codex. Pack the pages and composite the numerals. Check the cooked engine capture against named test colours first, then against the real maps. Redo any map that fails, with a corrected prompt.
3. **Director.** Write `timeline.py` and `forth.py` for the app and the Dream, run the VM comparison, and build the screensaver level.
4. **Life and finale.** Add ambient motion, snow, window lights, the settings holder, the finale glow, the camera drift and the closed state.
5. **Verify** on the PC, then on cast1 and the tablet through the coordinator, and record the evidence in this plan.

### Phase 1 first pass (2026‑12‑02)

**In progress; not accepted.** First-pass roof features, facade trim, additional window rows, 24 simple surprise meshes, a bridge, firs, lanterns, ridge and castle are built in both modes. A generated [winter panorama](../../wflevels/advent_24_buildings/textures/src/winter-sky.png) renders in the engine, using a 512 × 128 texture on a 1024² room page; provenance is [recorded](../../wflevels/advent_24_buildings/textures/PROVENANCE.md). The latest [desktop capture](../diagnostics/advent-windows-2026-12-02/app-dec12-wide.png) still looks like a grey box. Both builds pass the desktop date, door and remote capture set; timeline self-test and real VM comparison passed before these visual changes. No Phase 1 visual acceptance is claimed. The updated preview APK is built but has not been installed: another owned Advent benchmark is using cast1. Remaining: refine buildings, surprises and scenery, review close-ups and plaque sightlines, add facade textures and life, implement the full settings and Advent package, and finish device tests.

### Chalet texture trial (2026‑12‑02)

An **isolated trial**, not the finished level: Codex generated [unlit](../../wflevels/advent_24_buildings/textures/src/chalet-facade-unlit-concept.png) and [lit](../../wflevels/advent_24_buildings/textures/src/chalet-facade-concept.png) chalet references. The build script `texture_probe_build.sh` creates two 256² texture layers plus the winter sky on a 1024² room page; `texture_probe_capture.py` freezes the local clock and checks the director's window visibility before [unlit](../diagnostics/advent-texture-probe-2026-12-02/unlit-view.png) and [lit](../diagnostics/advent-texture-probe-2026-12-02/lit-view.png) desktop captures. The first trial exposed a vertical UV flip; the corrected version is upright. Its texture layer sits behind the plaque and niche. The images are independently generated variants: compare their alignment and pop before considering this a final asset. The corrected two-layer trial, with FPS visible, ran on cast1 in J‑62bf9f7ed8e2 at **59.58 fps** over 30 s, 0.60% missed refreshes ([summary](../diagnostics/advent-chalet-corrected-profile-2026-12-02/summary.json), [screen](../diagnostics/advent-chalet-corrected-profile-2026-12-02/screenshot.png)); that build predates the final curved-window fit. This is one building and does not establish performance or texture memory for all 24. A later desktop capture [shows](../diagnostics/advent-tower-fit-2026-12-02/app-dec12-wide.png) round towers, curved-wall window placement and round niches in the normal untextured level. Both normal levels rebuilt and passed the date, reveal and input capture suite. More Codex-generated facade references and their exact prompts and hashes are in the [provenance record](../../wflevels/advent_24_buildings/textures/PROVENANCE.md); they still need lit versions and engine mapping. The art and full level remain unfinished.

### Camera review with FPS (2026‑12‑02)

Will saw jerky movement during cast1 job J‑371c5f84e8a1 and asked that these tests show FPS. A separate review build (`bash wflevels/advent_24_buildings/fps_build.sh`, then `device_test_apk.sh fps`) enables the existing global Show framerate setting without changing the normal default. During cast1 job J‑7dbfd4c50ded Will observed that the camera was smooth. The [screenshot](../diagnostics/advent-camera-fps-2026-12-02/screenshot.png) shows 58.7 fps; it is a single reading, not a complete performance profile. The first saved recording contains 313 frames over 57.39 s (5.45 fps); the second contains 668 over 117.49 s (5.69 fps). Thus the saved video is insufficient to judge camera smoothness, and the cause of the earlier jerk remains unproven. Leave the camera path unchanged for now. Future visual camera/device tests show FPS and obtain frame-time measurements; distinguish screen recording cadence from rendered frame rate.

### Phase 0 result (2026‑12‑02)

**Done**, in commits `fe9b21fb6`, `94aa3ca8d` and `d25081343` on `2026-new-level`, plus this record. There are no engine changes. Everything below ran in containers; the device run went through the coordinator.

| Check | Result |
|---|---|
| `timeline.py --selftest`: civil dates, eligibility, the Dream's 8 → 9 Dec midnight, app focus, Select, shake, auto-close, long OK press, framing | **PASS** (0 failures) |
| zForth VM vs `timeline.py` (`tests/verify_advent_24_buildings_forth.py`) | **PASS**: 1 044 Dream frames, worst 1.8 mm and 1.8×10⁻⁵ rev; 2 244 app frames, worst 6 µm; stacks balanced |
| Desktop engine (`scripts/check-advent-24-buildings.py --capture-set --app`): dates 1, 12 and 24 Dec and 15 Nov, the Dream's hold and a mid-reveal frame, and a scripted remote (open 12, close it, shake on future 13) | **PASS**: every cell check ([captures](2026-12-01-advent-24-buildings/evidence-phase0/)) |
| cast1, the grey-box Dream (coordinator job J‑dccd5a64fcf1, `profile`, 2 × 30 s) | **59.7 fps median** (59.8 and 59.6), 0.3 % and 0.5 % of refreshes missed, worst frame 33 ms |
| Budget | 105 actors, 96 meshes, 2 604 triangles |

[![1 December](2026-12-01-advent-24-buildings/evidence-phase0/app-dec01-wide.png)](2026-12-01-advent-24-buildings/evidence-phase0/app-dec01-wide.png) [![12 December, door 12 open](2026-12-01-advent-24-buildings/evidence-phase0/app-keys-1-door12-open.png)](2026-12-01-advent-24-buildings/evidence-phase0/app-keys-1-door12-open.png) [![24 December finale](2026-12-01-advent-24-buildings/evidence-phase0/app-dec24-wide.png)](2026-12-01-advent-24-buildings/evidence-phase0/app-dec24-wide.png)

**What Phase 0 found:**

1. **The engine's view is always 60° vertical** (91.5° across at 16:9, the same on cast1). The wide camera stands 46 m in front of the front row at (0, −46, 30), looking at (0, 12, 5), with a ±4 m drift. The self-test checks that every building corner stays inside the frame over the whole drift cycle; the worst case is 0.87.
2. **Select acts on the release of a press shorter than 1 s.** Holding OK for 1 s opens the engine's Level Settings form (`Host::gesture`), and acting on press-down would also open a door.
3. **The remote reaches a level only in menu mode.** In `dream_host.cc`, keys are injected only when the app was started from its launcher and chooser. A single-level APK plays the Dream but takes no input, so Select can't be tested on the device until the Advent package exists. On the desktop, the bridge injects the same joystick bits and the full app flow passes.
4. **Texture budget.** The host's page is 2048², with a 1024² room slot and a 1024² perm slot, so a single-room level has 2 × 1024² of texture. The Codex plan above assumed ten 1024² pages. **Open question for Will:** keep within 2 × 1024², with façades at about 256² each, sharp in the wide shot and soft in close-ups; or raise the room slot to 2048² in the flavour's `wf_args.txt` (configuration, not engine code) and measure memory and fps on cast1 first. My recommendation is to measure the 2048² slot on cast1 before Phase 2, because the close-ups would show 256² façades as blurry.
5. **The background colour does not draw**: the sky is black in every capture. Phase 2's skydome replaces it; the cause has not been investigated.
6. **Back-row numerals are small**, about 14–16 px tall at 1080p against the 22 px target. Phase 1 enlarges the back-row plaques, and the build will check the numeral height.
7. **Device test APK:** `device_test_apk.sh` reuses the lava lamp spike APK with its package renamed in place to `org.worldfoundry.adventspk`, because the coordinator retired `tidespike` and `lavaspike` is registered to the lava lamp. It is registered as `advent-spike` and is still installed on cast1. The Dream selection on cast1 was not touched.

### Texture-budget probe (2026‑12‑02)

Will, on the budget: "as big as can handle. it's the only thing in the level. it is the level" (D13). `probe_build.sh N` builds the grey-box Dream with one N × N test card behind the set (a colour grid, N in block digits and 1‑pixel line patterns) into its own level. `device_test_apk.sh probeN` adds the matching `wf_args.txt` slot sizes, and `check-advent-24-buildings.py --probe N` captures it on the desktop.

| Room page | Desktop | cast1 (2 × 30 s `profile`) |
|---|---|---|
| 1024² (stock, grey box) | renders | 59.7 fps, 0.3–0.5 % missed, PSS 45 MB, graphics 16 MB (J‑dccd5a64fcf1) |
| **2048²** | **renders**: full card, correct way round, line patterns sharp ([capture](2026-12-01-advent-24-buildings/evidence-phase0/probe2048-wide.png)) | **59.6 fps, 0.6 % missed, PSS 105 MB, graphics 45 MB**; the card shows on the TV (J‑e2d6af048d1f) |
| 4096² | **renders** with the level's `'SLOT' 1` ([capture](2026-12-01-advent-24-buildings/evidence-phase0/probe4096-wide.png)) | Dream (camera moving): 38.5 and 59.6 fps, PSS 203 MB, graphics 75 MB (J‑ea2b2d48397c) |
| **Held wide shot** (the app level, so every run sees the same picture) | | **2048²: 59.4 and 59.5 fps** (J‑e5fd455e4f18). **4096²: 30.0 and 30.0 fps**, every refresh missed (J‑2acad24c660a) |

**Result: 2048² is the largest page that holds 60 fps on cast1.** A 4096² page loads, draws correctly, and costs 203 MB, but halves the frame rate whenever it covers part of the wide shot. The engine samples level textures with `GL_LINEAR` and **no mipmaps** (`backend_modern.cc`, `CreateTexture`), so a page shown smaller than its size is read at full resolution: the frame costs bandwidth in proportion to the page, and fine detail shimmers as the camera drifts (the moiré in the desktop capture). The cause is a strong inference, not yet proven: proving it needs a build with mipmaps, which is an engine change.

**Where the memory goes (corrected 2026‑12‑02, after Will asked "why does texture memory come out of the heap at all?").** It doesn't stay there. `AssetManager::LoadRoomSlot` (`wfsource/source/asset/assets.cc`) reads a whole room chunk from the level file into one temporary buffer on the engine heap (64 MB on Android). `AssetSlot` then sends the texture page from that buffer straight to its video slot (`LoadTexture` → `GetSlotTexturePixelMap`), copies only meshes and other assets into the level's ROOM block, and the buffer is freed. My first 4096² failures were self-inflicted:

1. I sized the probe's ROOM block to hold the texture, which it never does.
2. The level kept the default of three room slots, so the engine reserved PERM + 3 × ROOM up front (138 663 296 = 3 × 45 554 432 + 2 000 000).

A single-room level declares `'SLOT' 1` in its RAM chunk, as `filesys` and the aquarium tanks already do (Will: "some levels only have 1 or 2 rooms"). With that and the stock 12 MB ROOM block, the 33.7 MB read buffer fits and 4096² loads, with no engine change. The Advent levels take `'SLOT' 1`.


## Verification

1. The level builds from clean in the container and both bundles exist.
   `bash wflevels/advent_24_buildings/build.sh && bash wflevels/advent_24_buildings_screensaver/build.sh && ls -la wflevels/advent_24_buildings*.iff`
2. The reference model's date and eligibility cases pass: 30 Nov → closed; 1 Dec → N = 1; 23 → 24 Dec; 24 → 25 Dec; 31 Dec → 1 Jan closed; a leap year (2028‑02‑29 → closed); and a time-zone shift across midnight.
   `python3 wflevels/advent_24_buildings/timeline.py --selftest`
3. The zForth director matches `timeline.py` within 0.01 m and 0.01° for every door, the camera and the ambient actors, on 1 Dec 18:00:00, 12 Dec 00:00:05, 24 Dec 23:59:59 and 31 Dec 12:00:00, in both levels.
   `python3 scripts/check-advent-24-buildings.py --compare --dates 2026-12-01T18:00:00,2026-12-12T00:00:05,2026-12-24T23:59:59,2026-12-31T12:00:00`
4. In the Dream there is no future door at any second across the 8 → 9 December midnight. The new door is revealed in the first cycle after midnight.
   `python3 scripts/check-advent-24-buildings.py --dream --scan 2026-12-08T23:55:00/2026-12-09T00:10:00`
5. The app accepts a scripted input sequence (move to 12, Select, wait, Select; move to 13, Select) on 12 Dec. Door 12 opens and closes, door 13 shakes, and a capture is saved at each step.
   `python3 scripts/check-advent-24-buildings.py --app --date 2026-12-12T18:00:00 --keys right*11,ok,wait12,ok,right,ok --capture docs/plans/2026-12-01-advent-24-buildings/evidence/`
6. Captures of the wide shot on 1, 12 and 24 Dec, the close-up of every door, the closed state on 15 Nov, and a 30 s drift clip that shows the side walls reading. All 24 numerals must be readable at 1080p.
   `python3 scripts/check-advent-24-buildings.py --capture-set docs/plans/2026-12-01-advent-24-buildings/evidence/`
7. The build passes its triangle, draw-call, near-plane and plaque-visibility checks, and records their counts.
   `grep -E 'triangles|draw calls|near plane|plaque' wflevels/advent_24_buildings/build.log`
8. Every texture page has a provenance row with model, date, prompt and SHA‑256, and the hashes match.
   `python3 wflevels/advent_24_buildings/pack_textures.py --verify`
9. On cast1 (a short run) and the tablet (a 30‑minute Dream), through the coordinator: the frame rate is recorded on cast1, the remote OK opens a door, the Dream runs a full cycle, and nothing appears in logcat on exit.
   `task chromecast:record` on cast1 with the advent APK staged, and a coordinator Dream job on the tablet

## Risks

- **VRAM on cast1.** Ten 1024² pages may not fit next to the engine's other slots. Phase 0 measures this first. The fallbacks, in order, are 512² façades, merging the roof and ground pages, and dropping the skydome page in favour of a gradient.
- **Codex image fidelity.** Façades may come back in perspective rather than flat, or with stray text. The prompts ask for orthographic, front-on, text-free sheets, and every map is checked in an engine capture. A failed map is regenerated, never hand-painted.
- **Legibility of the back row.** The back terrace is about 80 % of front-row scale. Plaques on that row get a slightly larger ring, and the build checks the numeral height in pixels at 1080p (≥ 22 px).
- **Back on the remote.** D7 avoids the problem. If Will wants Back to close the vignette, that is a host change to be planned separately.

## Cost

No AWS or paid services are involved. Codex image generations use Will's existing Codex plan: about 30 images for one full pass (24 façades and six sheets), plus regenerations.

## Not in this plan

These belong to the umbrella plan: the Advent package's manifest, chooser and Dream service; the Java December gate; the persistence engine work; and the other styles.

## Work in progress, 2 December

The interactive and automatic levels now build with 24 Codex-generated facade pairs, roof, side, stone, snow and ice materials, and moving snowfall. Lit facade images are composited into the dark window regions to keep the surrounding masonry stable. The station has a separate clock whose hands are driven by local time; the VM comparison checks its angles. The watermill and windmill turn, chimney smoke rises and a train passes the station. Further visual review and device acceptance remain.

The first 20-facade Dream trial measured **58.7 fps** on cast1 over 30 seconds, before snowfall (J‑b1e50f038af4, [profile](../diagnostics/advent-atlas20-profile-2026-12-02/run-1/summary.json)). With 24 facades and snow, the trial measured **59.3 fps** without textured ground and roofs (J‑175b8005117e) and **43.7 fps** with them overlaid (J‑66543db03bcc). Replacing the covered solid faces instead of drawing both improved the textured trial to **56.2 fps** (J‑f0959aba45be, [profile](../diagnostics/advent-atlas24-reduced-overdraw-profile-2026-12-02/run-1/summary.json)); it still needs a full-device acceptance run after the latest details. The separate grey-box interactive test showed 58.8 fps with snowfall in one frame ([capture](../diagnostics/input-frame-J-56535562859e-002.png)).

The flakes reuse Cloudgate Gompa's eight drifting groups. Advent's live Snowfall setting is a checkbox, default on; its Android screensaver settings also offers an on/off switch shared by app and Dream at launch. Both choices and movement are covered by the director VM test; the on and off authored variants were also captured in the desktop renderer. The final scene and settings still need full device acceptance.

On cast1, a snow-enabled grey-box interactive build displayed 58.8 fps with falling flakes ([frame](../diagnostics/input-frame-J-56535562859e-002.png)). Holding Select opened the setting; switching Snowfall off and closing the form removed the flakes, with the overlay reading 60.3 fps in the resulting frame ([frame](../diagnostics/input-frame-J-69150b743a15-005.png)). These are sampled overlay readings, not sustained measurements of the final textured scene.

A dedicated Advent APK with icon and TV banner has compiled. A grey-box snow-enabled preflight has been installed on cast1, Pixel and tablet; it is not the finished release. The textured levels passed the desktop date and remote-interaction capture set. Rebuild the final APK and complete device acceptance and deployment to all three devices.

### Desktop recheck (2026‑12‑03)

The container engine at `/build/wf-game` predated `adventsettings.cc`, so every Advent level aborted at load with "Missing editable descriptors for actor 152" (`AdventSettings`) and `check-advent-24-buildings.py` failed with "could not connect to 127.0.0.1:17821". Rebuilding it (`scripts/in-linux-container.sh scripts/build-wf-game-container.sh`) fixed this: `--capture-set --app` now prints PASS (dates 1, 12 and 24 Dec and 15 Nov, Dream hold and reveal, door 12 open, padlock on 13). The [12 December wide shot](../../build-docker/advent-24/captures/app-dec12-wide.png) is no longer a grey box: textured facades, round towers, stone terraces, snow, river and bridge all render. Visible faults still open: the open plaques on doors 1 to 11 read as gold discs floating off the walls; the castle behind the top terrace is a bare grey block; the bottom third of the frame is empty white snow. Phase 1 stays unaccepted.

### Castle and foreground (2026‑12‑03)

The back-terrace castle is now crenellated walls round a gate, four slate-coned corner towers, a keep with a gable roof, lit windows and banners; the near bank, which filled the foot of the wide shot as flat white, is textured with the terrace snow and carries a packed path from the bridge, lanterns, ten firs, nine low drifts and a snowman ([capture](../diagnostics/advent-castle-foreground-2026-12-03/app-dec12-wide.png)). It reuses the existing 256² snow texture, so the texture budget is unchanged. The open plaques are left as they are (Will, 2026‑12‑03: "leave"). The capture set still prints PASS; a cast1 frame-rate run of this build is still to do.

### Release APK install (2026‑12‑03)

`task build-advent-apk` built `org.worldfoundry.game.advent` 0.1 from the tree with the castle and foreground (sha256 `e7e2a1fb4123d1ccc44a1c96d41aa8eb61481076407fc3dfbdc9d479c54ccd6c`; its bundle check and both ABI checks passed). The coordinator app `advent-calendar` was re-registered to it (it had held last night's preflight APK), and batch B‑2c0eec3ddf63 installed it on cast1 (`chromecast-test-01`), the Pixel 8 Pro and the Lenovo tablet: 3 of 3 installed. The launcher check passed on cast1 (J‑a53580e728df); on the Pixel (J‑5364fd9c7590) and the tablet (J‑c12f3b751208) it first failed with `device-locked`; after the screens were unlocked it passed on both (Pixel J‑f50acedc3574, tablet J‑f974c7dc59d1), so all three devices are installed and launch-verified. Not yet done: a cast1 frame-rate run of this build, and a look at the app on the TV. The Project Room Chromecast was skipped: it is under a personal-use pause.

### cast1 frame rate of the release build (2026‑12‑03)

J‑ca712f9d460f, the interactive release APK `e7e2a1fb4123…` on cast1, 30 s after a 10 s warm-up: **39.7 fps**, p50 and p99 frame time 33.4 ms, 51% of refreshes missed ([summary](../diagnostics/advent-release-profile-2026-12-03/summary.json), [screen](../diagnostics/advent-release-profile-2026-12-03/screenshot.png)). Frames sit at a steady 33 ms, every second refresh, so this is below the 60 fps ideal and above the 30 fps floor, and below the earlier readings (the textured Dream trial 56.2 fps, J‑f0959aba45be; the grey-box app 58.8 fps in one frame). The cause is not established: this build changed three things at once against those readings (interactive app rather than the Dream, the castle and the textured foreground bank) and was not run with the on-screen counter, which the release build leaves off (`Show framerate` defaults to 0 unless `ADVENT_SHOW_FPS=1`). Next: profile the commit before the castle and foreground (`4a91eb433`) in the same mode, then bisect the castle against the bank texture.

### cast1 baseline, the build before the castle and foreground (2026‑12‑03)

J‑bca5f86045cc: the same interactive app and the same 30 s profile (10 s warm-up) on cast1, with `assets/cd.iff` and `menu-cd.iff` built from the generator at `4a91eb433`, the commit before the castle and foreground, in an otherwise identical APK (`6c0a5f0465e3…`, assets checked equal to the baseline build before install). Result: **43.5 fps**, p50 16.7 ms, 37.8% of refreshes missed ([summary](../diagnostics/advent-baseline-profile-2026-12-03/summary.json), [screen](../diagnostics/advent-baseline-profile-2026-12-03/screenshot.png)), against 39.7 fps and 51.0% missed for the build with the castle and foreground (J‑ca712f9d460f). So the castle and the textured bank cost about 4 fps (about 9%) in this pair of runs, and most of the gap from the earlier 56.2 and 58.8 fps readings was already present before them. Each figure is one run: the 4 fps difference has not been shown to exceed run-to-run variation, and the earlier readings were a different mode (the Dream) or a single frame. Next: repeat both builds to measure the spread, then find what slowed the interactive app between the grey-box and `4a91eb433` (the facade textures and window layers are the obvious suspects, but unmeasured), and profile the Dream with this build.

### Repeats: the castle and foreground cost about 4 fps (2026‑12‑03)

Two more 30 s runs of each build on cast1 (J‑b446e36d61ca for the current build, [summary](../diagnostics/advent-release-profile-2026-12-03/summary-repeat.json); J‑fc8bc0ab0748 for the baseline `4a91eb433`, [summary](../diagnostics/advent-baseline-profile-2026-12-03/summary-repeat.json)). Three runs each:

| Build | Runs (fps) | Mean | p50 frame | Missed refreshes |
| --- | --- | --- | --- | --- |
| Baseline `4a91eb433` | 43.5, 42.3, 43.7 | 43.2 | 16.7 ms | 37 to 42% |
| With castle and foreground | 39.7, 38.3, 39.3 | 39.1 | 33.4 ms | 51 to 57% |

The spread within a build is about 1.4 fps and the two ranges do not overlap, so the castle and the textured bank cost about 4 fps (about 9%) on cast1. The larger shortfall is older: the baseline is itself about 13 fps under the earlier 56.2 fps Dream reading. That reading and this one differ in mode (Dream against interactive app), so the shortfall is not yet attributed. A Dream-mode run of this build was attempted with `device_test_apk.sh dream` (APK built, sha256 `a95c523fa00e…`), but the coordinator would not register its throwaway package `org.worldfoundry.adventspk`, which is registered under an id that could not be looked up, so it was not run. Open: Dream-mode profile of this build; what slowed the interactive app between the grey-box and `4a91eb433`; whether the castle and bank can regain the 4 fps.

### What costs the frames: the textured ground (2026‑12‑03)

The generator's own knobs, set one at a time on the current tree and profiled on cast1 (two 30 s runs each, 10 s warm-up, interactive app; the knob builds are the release APK with only `assets/menu-cd.iff` changed, via `ADVENT_NO_SURFACES=1` and `ADVENT_SURFACE_MODE=ground|roof`):

| Build | Runs (fps) | Mean | Job |
| --- | --- | --- | --- |
| No textured surfaces | 56.8, 58.4 | 57.6 | J‑4132810002cd, [data](../diagnostics/advent-surface-experiments-2026-12-03/no-surfaces.json) |
| Roofs and walls textured only | 55.0, 56.6 | 55.8 | J‑cd5f042e6456, [data](../diagnostics/advent-surface-experiments-2026-12-03/roof-only.json) |
| Ground textured only | 42.2, 43.0 | 42.6 | J‑6f323ee2916d, [data](../diagnostics/advent-surface-experiments-2026-12-03/ground-only.json) |
| Everything textured (the release build) | 39.7, 38.3, 39.3 | 39.1 | J‑ca712f9d460f, J‑b446e36d61ca |

The textured ground (terrace tops and stone fronts, the river ice and the near bank) costs about 15 fps; the roofs and walls cost about 2. This agrees with the Dream probes of 2026‑12‑02 (43.7 fps with textured ground and roofs drawn over the solid faces, 59.3 without). The ground is a few large quads covering much of the screen, so a fill-rate cost on this GPU is the likely mechanism, but that was not measured. Next: which ground part matters (terrace tops, stone fronts, ice, bank), and cheaper ways to keep the look (a smaller or shared texture, flat colour for the parts that read least, or fewer covered pixels).

### Which ground part costs the frames: the stone fronts (2026‑12‑03)

A generator knob, `ADVENT_GROUND_PARTS` (any of `snow`, `stone`, `ice`, `bank`; default all four), textures only the named ground parts; the terrace geometry is the same in every variant. Each build is the release APK with only `assets/menu-cd.iff` changed; roofs and walls stay textured. cast1, interactive app, two 30 s runs after a 10 s warm-up:

| Ground textured | Runs (fps) | Mean | Data |
| --- | --- | --- | --- |
| none (the roof-only build above) | 55.0, 56.6 | 55.8 | [data](../diagnostics/advent-surface-experiments-2026-12-03/roof-only.json) |
| bank only | 54.9, 55.0 | 54.9 | [data](../diagnostics/advent-ground-parts-2026-12-03/bank-only.json) |
| ice only | 52.5, 54.2 | 53.4 | [data](../diagnostics/advent-ground-parts-2026-12-03/ice-only.json) |
| snow (terrace tops) only | 48.8, 51.3 | 50.0 | [data](../diagnostics/advent-ground-parts-2026-12-03/snow-only.json) |
| **stone (terrace fronts) only** | **30.0, 30.0** | **30.0** | [data](../diagnostics/advent-ground-parts-2026-12-03/stone-only.json) |
| snow, ice and bank (all but stone) | 46.2, 47.7 | 46.9 | [data](../diagnostics/advent-ground-parts-2026-12-03/all-but-stone.json), [screen](../diagnostics/advent-ground-parts-2026-12-03/all-but-stone-screenshot.png) |
| all four (the release build) | 39.7, 38.3, 39.3 | 39.1 | J‑ca712f9d460f, J‑b446e36d61ca |

Textured stone fronts alone hold the app at exactly 30.0 fps (every frame 33.4 ms, 100% of refreshes missed), although the fronts cover only a thin band of the screen, so fill rate does not explain it and the mechanism is unknown. The costs are not additive: all-but-stone (46.9) is the sum of the other three (55.8 − 5.8 − 2.4 − 0.9), but stone alone (−25.8) is far more than its share of the full build (39.1 against 46.9, −7.8). Leaving the stone fronts untextured returns about 8 fps and keeps the stepped terraces; the fronts then show as plain lavender-grey walls ([screen](../diagnostics/advent-ground-parts-2026-12-03/all-but-stone-screenshot.png)). Not tried: stone relief as geometry (small coloured blocks), a smaller or different stone texture, and untextured snow tops (about +6 fps).

### Decision: plain stone fronts (2026‑12‑03)

Will, 2026‑12‑03: "#1 now", with stone relief as geometry and the cause of the 30 fps as TODO items (see `TODO.md`). `ADVENT_GROUND_PARTS` now defaults to `snow,ice,bank`, so the terrace stone fronts are plain in the app and the Dream. The stepped terraces are unchanged. Release APK `599e68213e6d…` (J‑df3950f2a81e on cast1, two 30 s runs): **47.6 and 47.5 fps**, p50 16.7 ms, 26% of refreshes missed ([summary](../diagnostics/advent-plain-stone-release-2026-12-03/summary.json), [screen](../diagnostics/advent-plain-stone-release-2026-12-03/screenshot.png)), up from 39.1 and close to the 46.9 the experiment predicted. Installed on cast1, and on the Pixel (launch verified, J‑ba784229888d); installed on the tablet, whose launch check failed with `device-locked` (J‑10b202825788), so launch there is unverified until its screen is unlocked. The Dream-mode run is still not done.

### Dependency builder (2026‑12‑03)

`task advent-update` (`scripts/advent-levels.sh`, inputs from `scripts/advent_dependencies.py`) now builds the interactive and Dream levels and `android/screensaver/build/advent-assets/` as content-based nodes, the way Clocks and Aquarium do ([how-to](../howto/rebuild-aquarium-and-clocks.md)). Evidence: a clean first run built both levels and the bundles in 55 s; an unchanged second run printed `up to date` for `advent-app`, `advent-dream` and `advent-assets` in 10 s; a comment added to `layout.py`, which both levels import, rebuilt both levels in 59 s and left the bundle node up to date because the rebuilt levels were byte-identical. `tests/test_advent_dependencies.py` (17 cases) covers the discovered inputs and the refusals: an unaudited import, a missing texture and a texture name built at run time. `package_assets.sh release` now calls it; `task build-advent-apk` and the `advent` entry in `scripts/check-screensaver-apk-assets.py` are new. The `ADVENT_*` FPS and probe knobs are refused by `update`; they keep their own scripts.

### Texture settings (2026‑12‑03)

Will, 2026‑12‑03: "make all of the things we want to test turn on/off in the settings dialog box". Every textured surface is now a live checkbox in the **Advent Calendar** sheet of the Level Settings form (hold OK for 1 s), next to Snowfall and Show framerate, and the build-time knobs `ADVENT_NO_SURFACES`, `ADVENT_SURFACE_MODE` and `ADVENT_GROUND_PARTS` are gone.

| Checkbox (key in `adventsettings.oas`) | What it switches | Default |
|---|---|---|
| Terrace snow texture | the snow on the three terrace tops | on |
| Terrace stone texture | the stone on the terrace fronts (30 fps alone on cast1) | **off** |
| River ice texture | the frozen river | on |
| Bank snow texture | the near bank | on |
| Roof texture | the snowy roof tiles | on |
| Wood side texture | timber sides of the chalet, cottage and lodge | on |
| Plaster side texture | plaster sides of nine buildings | on |
| Painted facades | the 24 painted fronts and their lit-window layers; off draws plain dark and lit window panes | on |

How it works: each surface is built twice, a textured actor and a plain twin (`Plain_<key>`), both in the level. The director (`forth.look_words`, called last in `av-tick`) reads each checkbox with `property@` and writes the textured actor's `Visibility Mailbox` cell and its twin's opposite cell every frame (`layout.LOOKS`, cells 380 to 397; the painted lit layers and plain lit windows follow each door's window light through cells 400 to 453). A hidden actor is not drawn, so the default costs what the plain build did, while every texture can be tried on the TV without a rebuild. Both variants share one material per source image, so the near bank and the terrace tops share one snow texture.

The probe builds (`ADVENT_TEXTURE_PROBE`, `ADVENT_PROBE_TEX`) keep plain geometry only. `ADVENT_LOOKS=all=0|1` (or `key=0|1,...`) sets the checkboxes' starting values of a separate review level, `wflevels/advent_24_buildings_looks` (`looks_build.sh 0|1`).

Verification: `scripts/check-advent-24-buildings.py --capture-set --app` PASS on the default level; `--looks 0` and `--looks 1` on the review levels PASS (every textured cell equals the checkbox and every twin its opposite, the lit windows swap with Painted facades; screenshots [all off](../diagnostics/advent-texture-settings-2026-12-03/looks-0-wide.png) and [all on](../diagnostics/advent-texture-settings-2026-12-03/looks-1-wide.png)). `tests/test_advent_settings.py` checks the eight fields (Bool, live, defaults, ids), that the new cells collide with no other mailbox, and that each look has a textured actor and a twin in the built level. The desktop bridge cannot change a Level Settings field (`scene:set_prop` knows only the fixed OAD blocks), so the live flip itself is checked on the TV.

Frame rate on cast1 with the default settings (release APK `551afe34ba90…`, J‑b098e84fff9e, two 30 s runs): **47.3 and 47.4 fps**, against 47.6 and 47.5 before the twins, so the hidden twins cost about 0.3 fps ([summary](../diagnostics/advent-texture-settings-2026-12-03/cast1-summary.json), [screen](../diagnostics/advent-texture-settings-2026-12-03/cast1-screenshot.png)). Each checkbox's cost on the Chromecast can now be measured by flipping it on the TV and reading the Show framerate overlay.
