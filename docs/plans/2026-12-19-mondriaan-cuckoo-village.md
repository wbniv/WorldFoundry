# Pier Boogie · a Mondriaan cuckoo clock village

**3D Clocks · clock 20 · deployed 20 December 2026** · Level id `mondriaan_cuckoo_village` · Display name **Pier Boogie** · [Compare the paintings](2026-12-19-mondriaan-cuckoo-village/concept.html) · [Study the dial](2026-12-19-mondriaan-cuckoo-village/numerals.html) · [Explore the model](2026-12-19-mondriaan-cuckoo-village/show.html)

**Current release · 21 clocks.** Pier Boogie uses solid materials throughout, including the sky. Hemisphere fill defaults to 50%. [Compare the lighting](../diagnostics/mondriaan-2026-12-20/fill/index.html) · [Cast1 measurements and platform checks](../diagnostics/mondriaan-2026-12-20/fill/README.md)

[Browse the original 18 engine frames](../diagnostics/mondriaan-2026-12-20/index.html) · [Run the level](../../wflevels/mondriaan_cuckoo_village/README.md) · [Camera checks](../diagnostics/mondriaan-2026-12-20/summary.json)

![The hour parade with 50 workshops in the desktop engine](../diagnostics/mondriaan-2026-12-20/fill/half/FullFront.png)

Pier Boogie uses the Interrupted pier design. The default is 30 workshops. The [full island](../diagnostics/mondriaan-2026-12-20/Full.png) has 50. The [night show](../diagnostics/mondriaan-2026-12-20/hour.png) keeps the dial, bird and props bright. The following sections preserve the design targets. Runtime changes are detailed under Build and gates.

![The two concepts](2026-12-19-mondriaan-cuckoo-village/concept.png)

## The idea

Will’s brief was “Mondriaan”. From the end of a yellow pier, you watch four wooden signal keepers lift coloured shapes over the water. For one beat each hour, their props line up with the lighthouse ribs and the pier becomes a picture. An oystercatcher leans out to count the hour.

## Artist research and catalogue

[Search the catalogue and compare 13 works](../investigations/mondriaan-reference/index.html) · [Download the entries](../investigations/mondriaan-reference/works.csv) · [Source chapters](../investigations/mondriaan-reference/urls)

On 19 December 2026 I indexed the [RKD catalogue raisonné](https://pietmondrian.rkdstudies.nl/contents/) before preparing the concepts. It follows [Welsh and Joosten’s numbering](https://pietmondrian.rkdstudies.nl/foreword/notes-to-readers/). All 53 populated chapters including additions yield 1,450 entries with 1,449 distinct record links. This includes two unnumbered cards and 79 unresolved U/UA references. Preserve named versions, versos, uncertain dates, the attribution qualifier at A59a and other makers at A33, A133, C33 and B126a. Some dates remain embedded in titles. The index omits most media. Three museum cross-checks supply oil on canvas, leaving the rest for individual record review. The study links to RKD images for comparison only.

| Works inspected | What changes across them | Design consequence |
|---|---|---|
| [A495](https://rkd.nl/images/267834) and [A700](https://rkd.nl/images/68791) | A thin band of light escapes between dark reflected trees. At Domburg the bands spread across the water. | Keep dusk light low. Break reflections into short marks. |
| [A682](https://rkd.nl/images/269788), [A683](https://rkd.nl/images/269791), [A684](https://rkd.nl/images/269794), [A687](https://rkd.nl/images/269801) | The Westkapelle tower ranges from brown masonry with paired openings to pink verticals dissolving into blue. A bright rib survives almost the full height in A687. | Retain the strong upright silhouette and one blue vertical reveal. Use A684 pink in the alternative. |
| [A709](https://rkd.nl/images/269992) | A few pale strokes crest a low blue mound. | Step workshop roofs below the clock. Leave the horizon open. |
| [B67](https://rkd.nl/images/271402), [B70](https://rkd.nl/images/271434), [B78](https://rkd.nl/images/271458) | A heavy central stem meets broken bars, then fine crosses with more air between. The later sheet clusters marks in the middle. | The pier anchors the composition. Put the piles close to it and leave the outer water still. |
| [B220](https://rkd.nl/images/253681) | One yellow corner balances a much larger unbroken field. | Reserve one big wall for red. Avoid outlining every house. |
| [B323](https://www.moma.org/collection/works/78682), [B324](https://rkd.nl/images/245372) | Yellow runs break into coloured beats. The tipped, unfinished work becomes denser in the centre. | Run a light along the pier. Crowd the signals together in projection for one beat only. The timing is our invention. |

## Region and cultural care

The setting borrows [the groynes between Domburg and Westkapelle](https://www.zeeland.com/en/visit/things-to-do/beaches/the-finest-beaches-in-zeeland) and [Westkapelle’s painted tower](https://www.kunstmuseum.nl/en/collection/lighthouse-westkapelle-1). The island, clock, costumes, shorebird mechanism and signals are invented. The signals have no navigational meaning. The New York painting supplies the beat. No historical parade is implied. Avoid portraits, religious iconography, national emblems, brands and reproductions. Arrange a Dutch reviewer familiar with Walcheren and Mondriaan to check names, associations and event wording before release.

## Visual target

| Painting | Clock and layout | Assessment |
|---|---|---|
| [Interrupted pier](2026-12-19-mondriaan-cuckoo-village/beat.png) · [prompt](2026-12-19-mondriaan-cuckoo-village/prompts/beat.txt) | Stepped island, square face, offset red mass, yellow pier | Recommended. The bird and hand silhouettes read immediately. Add contrasting bays and allow more headroom. |
| [Painted light](2026-12-19-mondriaan-cuckoo-village/shore.png) · [prompt](2026-12-19-mondriaan-cuckoo-village/prompts/shore.txt) | Coral lantern tower, round dial, timber approach, four recesses | Closest to the early lighthouse paintings. Keep the recesses. The lantern almost touches the frame. |

These are original targets made with the built-in Codex image generator using the [mass study](2026-12-19-mondriaan-cuckoo-village/sketch.svg). The project’s named CLI model and effort were unavailable as controls in this tool. Day keeps the pale sky, dusk borrows the fine A700 horizon and night reduces the buildings to dark shapes with lit openings. Exclude decorative grids on the face, coloured hands, extra boats and glass covers.

### Palette study

[Measured study](2026-12-19-mondriaan-cuckoo-village/palette-study/palette-study.html) · [JSON](2026-12-19-mondriaan-cuckoo-village/palette-study/palette.json) · [GIMP / Blender](2026-12-19-mondriaan-cuckoo-village/palette-study/palette.gpl). The shared study ran on the full daylight painting before texture work. Its automatic grades are illustrative. Use the sky strips for the actual transitions.

| Colour | Coverage | Colour | Coverage |
|---|---:|---|---:|
| Sky #91bdf0 | 32.9% | Air #9ac4f2 | 16.6% |
| Sea #c8d6e5 | 15.5% | Ivory #fbe7cd | 11.4% |
| Limestone #e9dac9 | 6.2% | Sand #bca796 | 3.9% |
| Signal yellow #fcd047 | 3.1% | Charcoal #211e1f | 2.8% |
| Vermilion #e72913 | 2.3% | Timber #968376 | 2.2% |
| Ultramarine #113aa9 | 1.6% | Umber #5f463d | 1.5% |

Use the measured warm yellow and off-white instead of assumed pure primaries and white. Only 7% is vivid signal colour. Dial exception per Will: neutralize the ivory grain to #eeeeee and use #202020 for all hands, marks and digits (14.0:1). Check 4.5:1 minimum on the finished dial. Elsewhere require 3:1. Lit yellow windows on charcoal give 11.22:1. Yellow against ivory gives 1.22:1 and against sky 1.33:1, so back it with charcoal. Blue on charcoal gives 1.73:1, so use ivory (7.91:1). Red reads on ivory (3.69:1) but needs a pale edge against sky (2.27:1). No flag bank. Prelight the signals and their backings together.

## Shape and camera

![Thirty houses from the pier](2026-12-19-mondriaan-cuckoo-village/day.png)

[Explore both quays](2026-12-19-mondriaan-cuckoo-village/district-high.html) · [View from the pier](2026-12-19-mondriaan-cuckoo-village/day.html). Press **D** for 30, **M** for 50, **0** to clear the houses, or **+** and **−** to change the count one at a time. Drag to orbit.

![Fifty houses from above](2026-12-19-mondriaan-cuckoo-village/grey-high.png)

[Layout source](2026-12-19-mondriaan-cuckoo-village/layout_data.py) · [Coordinates and sites in placement order](2026-12-19-mondriaan-cuckoo-village/layout.json) · [Plan](2026-12-19-mondriaan-cuckoo-village/sites-50.html) · [Elevation](2026-12-19-mondriaan-cuckoo-village/front.html)

The 48 × 32 m island has a 4 × 3.8 m tower with a 10.66 m crest. Its 12.4 m stage projects over a central inlet. The pier starts at the outer edge of the stage and runs 14 m towards the camera. Two low stepped quays carry the workshops. Straight rows are intentional for B220’s rectangular fields, hence `rows_max=None`. Houses adds the first N of 50 sites. The default 30 puts 15 on each quay. Each has two continuous waterfront streets and five houses farther inland. The next 20 fill out the cross streets. Shorter houses face the open sea, with taller workshops behind them and side windows overlooking the pier. The clock, apron, water and bays survive at zero.

| Journey second | Eye in metres | Look towards |
|---|---|---|
| 0 and 240 | (0,-14,6.6) | (0,0,4), also Still and performance hold |
| 40 | (-17,-13,8.5) | (-11,1,2), west façades |
| 80 | (-18,6,10) | (-13,-4,1), looking out to sea |
| 120 | (0,12,12) | (0,0,4), back of lantern |
| 160 | (17,6,10) | (12,0,2), roof steps |
| 200 | (17,-13,8.5) | (8,0,3), return along pier |

The separate inspection tour follows `tour` in the JSON above the outer quay. Use a level horizon, ease along the route and return via the seaward arc before events. Test the actual blends, including interrupted returns, at least 3 m clear outside the show. Never interpolate through the tower. The held eye sees a 3 m face at (0,-0.15,5.3), **18.68%** at 60° vertical against a 10% minimum. Shared site, lane, mark and sight checks pass. Whole-hour swept clearance still needs the director.

## The cast

The four visible bays are centred at y = −0.88. Each keeper rolls out on a concealed track to its own mark at y = −3, z = 0.45, 3 m apart. At full extension they march in step 0.4 m right and back. Retract down the original tracks in reverse cue order.

| Left to right | Bay x | Signature movement | Return |
|---|---:|---|---|
| Mast | −4.5 | Shoulder lifts a vermilion upright, head tilts up | Lower against ivory |
| Tide | −1.5 | Elbows slide a yellow crossbar sideways, knees dip | Centre against charcoal |
| Window | 1.5 | Blue square turns from edge to broad face on a wrist pin | Turn back above ivory |
| Beat | 4.5 | Twin ivory batons open, cross and stop together | Fold to charcoal bay |
| Oystercatcher | 0, z = 7.94 | Blue door hinges outward, sled advances, body rocks at ankles, bill opens | Bill shuts, sled withdraws, door closes |

## The show

```mermaid
sequenceDiagram
    participant T as Local clock
    participant C as Camera
    participant P as Keepers
    participant B as Bird
    T->>C: Settle front before event
    alt Quarter past, half past, quarter to
        T->>P: Mast, Tide or Window alone
        P->>P: Out 2 s, gesture 4 s, home 2 s
    else Hour
        T->>P: Beat leads at zero, others join by 4 s
        T->>B: Open and call from second 1 every 1.4 s
        P->>P: March, align on second 12, break formation
        B->>B: Last possible call at 16.4 s, close by 19 s
        P->>P: Retract from 18 s to 24 s
    end
    T->>C: Rejoin Journey
```

```mermaid
stateDiagram-v2
    [*] --> Bay
    Bay --> Solo: quarter cue
    Solo --> Bay: second 8
    Bay --> March: hour
    March --> Align: second 12
    Align --> Return: second 18
    Return --> Bay: second 24
```

Modes describe sampled poses. Each frame derives every joint and visibility bit from the same wall time, including entry mid-show, resume, DST and backward jumps. The bird bobs 1–12 times even when muted. Noon and midnight give twelve. Never replay a missed call.

## Time, dial and numerals

**Decisions (Will, 2026‑12‑19)** · Neutral face, **None** by default. Only Roman and Arabic are global. The [comparison](2026-12-19-mondriaan-cuckoo-village/numerals.html) shows both halves of the day.

![Neutral dial with the three settings](2026-12-19-mondriaan-cuckoo-village/numerals.png)

None hides all label meshes and keeps twelve dark marks. Roman uses I–XII with IV throughout. Arabic switches between 00–11 and 12–23 at noon and midnight. One ring at most. Build the local mapping explicitly and pin each value in a test. Use [shared strokes and segments](../howto/cuckoo-clock-village/numerals-and-dial.md) at radius 0.91 m, height 0.26 m Roman and 0.25 m Arabic. Estimate 11.7 and 11.2 pixels at 720p. Test 4 cm clearances, 0/8 distinction, stroke contrast and the hands crossing XII. Keep both hands moving continuously via `hand_revs`, minute longer and forward. Prelight the neutral face at night. Sky and windows indicate day or night in every mode. Write `timeline.py` first and compare every pose with zForth running in the VM.


## Lessons reused

| Precedent and guide | Reuse here | Still to measure |
|---|---|---|
| Dutch village and [Lantern Bridge](2026-12-04-lantern-bridge-water-from-dutch-village.md) · [water](../howto/cuckoo-clock-village/water.md) | One convex sea board, grouped marks 3 cm above it. Test unintended contacts. | Glint draw count and flicker |
| [Yule Lads’ Cove](2026-12-02-icelandic-cuckoo-village.md) · [dial](../howto/cuckoo-clock-village/numerals-and-dial.md) | Shared geometry, ring visibility cells and virtual clock entry tests | Local label sizes and sofa readability |
| [German day and night](2026-11-24-german-cuckoo-village-day-night.md) · [sky](../howto/cuckoo-clock-village/day-night-and-sky.md) | Import `day_night.py` and call `sky_dome.build`. Keep local light colours and window order. | Dome seam, far clip, sky draws |
| [Cloudgate Gompa](2026-12-02-himalayan-monastery-cuckoo-village.md) · [cloth](../howto/cuckoo-clock-village/cloth-and-flags.md) and [translucency](../howto/cuckoo-clock-village/smoke-and-translucency.md) | Whole-hour camera checks, coplanar and stacked-face tests. Rigid panels remove any need for fabric, steam or translucent beams. | Clearance over the near roofs |
| [Season calendar](2026-12-18-season-calendar-adoption.md) · [events](../howto/cuckoo-clock-village/seasonal-events.md) | Visibility swap from `season_calendar.active` | Peak occupied roofs |
| [About](2026-12-12-gompa-about-sheet.md) and [loading](../howto/cuckoo-clock-village/loading-and-load-time.md) | Embed originals, derive 1280 × 720 title with `loading_art.py`, upper left over sky, Night halo, no Dream overlay. Audit stored bundle. | Two cold launches with `load_timeline.py` |
| [Cast1 procedure](../howto/cuckoo-clock-village/measuring-on-cast1.md) | Engine windows plus presented frames | All Pier Boogie performance figures remain open |

## World and life

The land steps down in two hard-edged terraces in place of a hillside. Keep the sea opaque. Twenty timber crosses stay fixed, with short horizontal glints swaying over a 6 s period. A separate 4 s wave of prelit squares runs from the outer pier to the stage. On the hour the pulse reaches Beat’s feet as the batons meet. Use colour cells on the existing deck. No stacked transparent highlights.

With local dawn 05:30–06:30 and dusk 17:30–18:30 the shared light table blends the three skies. Use a dome enclosing both paths, inside the far clip, with clean joins at every angle. Stagger windows by site order. Keep the lantern, signal props and dial legible through transitions. A time preview affects lighting alone.

## Settings

[Level Settings](2026-12-19-mondriaan-cuckoo-village/settings.html) · [Display](2026-12-19-mondriaan-cuckoo-village/display.html) · [About](2026-12-19-mondriaan-cuckoo-village/about.html)

| Field | Default | Range and purpose |
|---|---|---|
| Camera motion | Journey | Journey / Still, four-minute circuit or fixed front |
| Time of day | Local clock | Local / Dawn / Day / Dusk / Night for light and sky |
| Parade | On | On / Off, keepers march or remain in their bays. Bird still counts. |
| Window lights | On | On / Off, staggered evening windows |
| Water glints | On | On / Off, moving bright strokes |
| Pier lights | On | On / Off, moving signal inlay |
| Seasonal events | On | On / Off, calendar-controlled roofs |
| Houses | 30 | 0–50 in plan order |
| Numerals | None | 0 None, 1 Roman, 2 Arabic |
| Display · Show framerate | On | On / Off, global |
| Display · Mipmapping | On | On / Off, global |
| About | Read-only | Name Pier Boogie, Version `1.0.0` from `VERSION`, Artwork from [Interrupted pier](2026-12-19-mondriaan-cuckoo-village/beat.png) |

Sound stays off and absent until original or licensed calls exist. No sampled music. The 256 × 144 About card opens the full painting fitted without cropping, Back returns. Embed both in the level after the global settings, with no padlock.

| Seasonal event | Local window | Swap | Evidence and status |
|---|---|---|---|
| Birthday blocks | 7 March 00:00 to 8 March 00:00 exclusive | Four stepped red blocks on workshop roofs in place of plain caps, only on visible houses | [Mondriaanhuis](https://www.mondriaanhuis.nl/nl/over/monument-mondriaan/) gives 7 March 1872. Date checked, invented decoration awaiting review. |

Test both boundaries, enabled and disabled, year crossings, entry inside the event and time jumps. No extra holiday claims.

## Models and texture maps

The texture inventory below documents the original painted version. The [original PERM pages](2026-12-20-pier-boogie-zero-textures.md#original-release-perm-texture-map) remain available for comparison. The current generator assigns colours directly and keeps the dial marks as geometry.

[Provenance](../../wflevels/mondriaan_cuckoo_village/textures/PROVENANCE.md) · 2.86 MiB of original texture PNGs. Triangle estimates are per instance before batching. P denotes the paint sheet, H the horizon sheet.

| Part | Triangles | Material and construction |
|---|---:|---|
| Quay slabs, stair and dune substitutes | 12 per cuboid | P limestone, sand |
| Loft / studio / shed shells | 72 / 96 / 48 | P ivory, one accent per elevation |
| Flat roof, door, sill, pane (street and pier), festival block | 12 / 12 / 12 / 2 / 12 | P charcoal, blue, ivory, dark or lit yellow, red |
| Tower shaft, reveal, wing, cap | 48 / 12 / 12 / 12 | P limestone, blue, red, charcoal |
| Lantern box and mullions | 84 | P prelit gold and charcoal |
| Apron, bay kit, pier segment, post and crosspiece | 12 / 48 / 12 / 24 | P dark/light backs, yellow, umber |
| Square blank, rim, marks, two hands and boss | 12 / 48 / 24 / 24 / 48 | P neutral ivory crop, charcoal converted to grey |
| Optional labels | 0 / about 70 / under 350 | None / Roman strokes / front-only Arabic segments, verify cooked counts |
| Door, runner, oystercatcher body, wings, head, bill | 12 / 24 / 192 / 96 / 128 / 24 | P blue, charcoal, ivory, red and yellow |
| Mast, Tide, Window, Beat | 420 / 444 / 420 / 468 | Shared jointed figure with cap, timber limbs, colour-coded jackets |
| Plank, bar, square, baton pair | 12 / 12 / 12 / 24 | P red, yellow, blue, ivory |
| Sea, glint, deck light | 2 / 2 / 2 | P sea and ivory, prelit inlay |
| Dome per sky | 1,024 | H wrap horizontally, omit invisible layers |

| Preview | Source and prompt | Layout and use |
|---|---|---|
| ![Paint](2026-12-19-mondriaan-cuckoo-village/paint-thumb.png) | [1254 × 1254](../../wflevels/mondriaan_cuckoo_village/textures/src/paint.png) · [prompt](../../wflevels/mondriaan_cuckoo_village/textures/prompts/paint.txt) | Nine non-tiling 418 px cells, top row ivory, limestone, sea. Middle red, yellow, blue. Bottom charcoal, sand, umber. Inset by 12 px and extrude gutters. |
| ![Sky](2026-12-19-mondriaan-cuckoo-village/horizon-thumb.png) | [1774 × 887](../../wflevels/mondriaan_cuckoo_village/textures/src/horizon.png) · [prompt](../../wflevels/mondriaan_cuckoo_village/textures/prompts/horizon.txt) | Three horizontal strips. Crop inside y = 0–294, 296–587 and 593–886. Day, dusk, night. Test wrap and pole. |

Visual checks found clean paint cells and the intended fine dusk strokes. Shared `--check` reported mean / p95 / maximum OKLab distance of 0.019 / 0.033 / 0.127 for paint and 0.035 / 0.099 / 0.139 for sky. The night gradient includes intermediate dark blues. Keep those away from labels. Use procedural marks on the neutralized blank. No protected asset, portrait or museum scan enters the game.

## Mockups

[Regenerate pages](2026-12-19-mondriaan-cuckoo-village/review.py) from [layout](2026-12-19-mondriaan-cuckoo-village/layout.json) and [projection code](2026-12-19-mondriaan-cuckoo-village/scene.js). Run `python3 layout_data.py` then `python3 review.py` in this directory, then the shared `render_pngs.sh` with the bundle path. Quantize the concept comparison PNG to 224 colours. Standalone HTML pages have matching PNGs. These are drawings and visual targets. Drag the perspective pages to orbit.

| Review | What to inspect |
|---|---|
| [0](2026-12-19-mondriaan-cuckoo-village/sites-0.html) · [30](2026-12-19-mondriaan-cuckoo-village/sites-30.html) · [50](2026-12-19-mondriaan-cuckoo-village/sites-50.html) · [front](2026-12-19-mondriaan-cuckoo-village/front.html) | The stepped shoreline stays legible without houses. Numbered sites leave a central slot like B67. |
| [Held](2026-12-19-mondriaan-cuckoo-village/grey-held.html) · [west](2026-12-19-mondriaan-cuckoo-village/grey-west.html) · [high](2026-12-19-mondriaan-cuckoo-village/grey-high.html) | Maximum settings with seasonal roof markers. Test sightline, street depth and the whole footprint. More regular than A700, deliberately following B220. |
| [Held wire](2026-12-19-mondriaan-cuckoo-village/wire-held.html) · [high wire](2026-12-19-mondriaan-cuckoo-village/wire-high.html) | Trace stage depth, deck end and roof separations. |
| [Day](2026-12-19-mondriaan-cuckoo-village/day.html) · [dusk](2026-12-19-mondriaan-cuckoo-village/dusk.html) · [night](2026-12-19-mondriaan-cuckoo-village/night.html) · [performance](2026-12-19-mondriaan-cuckoo-village/show.html) | The day view needs more of B323’s broken path. Dusk stands in for A700 until the layered sky lands. Night keeps A495’s bright breaks. The signal drawing freezes the alignment. |
| [Settings](2026-12-19-mondriaan-cuckoo-village/settings.html) · [display](2026-12-19-mondriaan-cuckoo-village/display.html) · [About](2026-12-19-mondriaan-cuckoo-village/about.html) · [dial](2026-12-19-mondriaan-cuckoo-village/numerals.html) | Check the ordinary TV form, neutral face and single optional ring. |

**Defects found.** At the old eye height the front row concealed the new houses. Raising the eye to 6.6 m and stepping the roofs exposes several rows while keeping all four signals clear. At the west key a near workshop masks a performer. Only the held view hosts a show. The first held framing hid both coloured inlays, so the first interruptions moved closer to the stage. The front view needs alternating bay values to separate the square and the bar. In the wireframe the nearest camera route crosses roof footprints in plan. Verify height throughout the turn before signing off. The software study uses proxy solids, a flat sky fill and subdivided water for near clipping. Evaluate the actual single board, sky joins and moving poses in the engine.

## How it fits together

```mermaid
flowchart LR
    Wall[Local wall clock] --> Model[Python reference]
    Wall --> VM[zForth director]
    Model --> Test[Pose comparison]
    VM --> Test
    VM --> Hands[Hands and labels]
    VM --> Show[Keepers and bird]
    VM --> Light[Sky and windows]
```

```mermaid
flowchart LR
    TV[TV form] --> Holder[Level settings]
    Phone[Phone capabilities] --> Holder
    Holder --> Read[Director property read]
    Read --> Cells[Visibility and movement]
    Read --> Fill[Normalized hemisphere fill]
    Fill --> Mailbox[Mailbox 579]
    Mailbox --> Lighting[Standard material ambient light]
```

```mermaid
flowchart LR
    Art[Solid palette and prelit sky] --> Cook[Blender export]
    Layout[Layout and shared modules] --> Cook
    Cook --> Level[Standalone]
    Scripts[Scripts and settings] --> Level
    About[Concept and thumbnail] --> Level
    Level --> Bundle[Stored bundle]
    Bundle --> APK[Clocks APK]
```

## Cost and budget

**30 FPS minimum in every steady default Journey window on cast1, 60 FPS target.** The [Still, Day comparison](../diagnostics/mondriaan-2026-12-20/fill/README.md#cast1--live-comparison) measured 59.33 → 59.24 → 59.62 engine FPS at 0% → 100% → 0% fill with 30 houses. These fixed-camera results do not establish a minimum for Journey. Start with planning budgets of 25,000 visible triangles and 150 draws. Count actual submitted triangles and draws with `frame_profile.py`, inspect overlapping layers and compare the same view with each effect disabled. No direct GPU timing claim.

Use the [measurement log](../howto/cuckoo-clock-village/measuring-on-cast1/measurement-log.md) per switch. Record frozen APK hash, build options, local windows, read-back settings, device, resolution and jobs. Run Still at 1080p, FPS visible. Hold all else constant. For each window lights, water glints, pier lights, seasonal blocks, parade, houses and numeral comparison, run A/B/A with at least three steady five-second windows per leg. Match the event phase on repeated hours when required. Drop warm-up, form and transition windows. Compare drift, medians, range and worst window. Report presented FPS from `presented.py` alongside engine FPS, PSS and GL mtrack. Repeat full Journey under default settings, then worst date at maximum density. Restore and verify settings.

### Original texture budget

The following budget and minification checks apply only to the painted version. Solid colours have no image to downsample.

Start with a 2048 × 2048 permanent page (16 MiB before mips), 1024 square paint plus three 1024 × 256 sky strips. Check room slots, padding and the 64 MiB engine arena separately. Probe 4096 square (64 MiB before mips) for finer grain and horizon detail. Textile can grow to 4096. The engine ceiling is 8192. Measure the largest stable cook with sustained runs, memory and GL errors. Page capacity trials require separate cooks. Make visual feature comparisons live within each cook.

### Minified surfaces

| Surface | View and risk | Phase 0 comparison |
|---|---|---|
| Quays and pier | Held and keys 1, 5, distant grain and colour bleed | Global mipmapping Off / On / Off, inspect edges |
| Workshop walls and roofs | Keys 1–5, last row loses thin mullions | Same comparison, inspect gutter bleed |
| Sea and glints | Held and west, distant strokes shimmer | Same comparison, inspect oblique horizon |
| Dome | All views, strip boundaries can leak | Same comparison, inspect dusk transitions |

Record actual `MIPMAP_TEXTURES` inputs, inspect generated levels and verify the active backend samples them. Record presented FPS, pacing and GPU memory in every leg. No distance-based geometry LOD planned. Check near and far silhouettes for popping. Any later geometry variant needs a live switch.

## Build and gates

The [standalone generator](../../wflevels/mondriaan_cuckoo_village/README.md) exported 154 actors and 19,702 model triangles before shared sky geometry. Only the original painted atlas used three cooked mip levels. The actual route runs four eased laps per quarter, about 219–223 seconds per lap, and returns to the front for the show. The blue shutters slide apart. The birthday blocks appear beside the usual caps. All 18 desktop captures matched the reference camera within 1 cm. The 2,001-point route check measured 3.81 m minimum clearance against the model envelopes. The generated settings, clock VM, geometry and embedded About image passed their checks. The [geometry review](../diagnostics/mondriaan-2026-12-20/deployment.md#geometry-correction) covers the tower trim, pier joints, workshop sills and plaza.

Map inputs and independently test no-op and selective rebuilds. Keep all poses, parked parts and camera extents in room bounds. Follow the [level guide](../level-building.md), [FAQ](../level-design-troubleshooting.md) and [pack procedure](../howto/combine-levels-chooser-and-screensaver-launch.md). Require “layout holds together”, timeline self-test, real VM parity and PC captures. The settings holder is pre-approved. Discuss any other engine change first.

The rotation-enabled level remains at index 19 in the [21-clock roster](../../wflevels/clocks-menu.manifest). The [deployment report](../diagnostics/mondriaan-2026-12-20/deployment.md) separates the release checks from the original 20-clock preview and Dream runs.

## Implementation phases

Each arrow requires Will’s review of the preceding gate. Runs are estimates.

```mermaid
flowchart LR
    A[0 Approval and probes] --> B[1 Grey-box]
    B --> C[2 Clock]
    C --> D[3 Troupe]
    D --> E[4 Village]
    E --> F[5 Life]
    F --> G[6 Settings]
    G --> H[7 Release review]
```

| Phase and deliverable | Gate and Will’s review | Cast1 evidence | Tier, reason and runs | Parallel work |
|---|---|---|---|---|
| 0 Direction and probes | Approve id, art, reviewer and page size | Mips, memory, sightline | T4 cross-device design, 2 | Source audit |
| 1 Grey-box | Site tests and uninterrupted camera sweep | Maximum layout FPS | T3 spatial checks, 2 | Dial fit |
| 2 Clock | VM parity, jumps, 1 and 12 calls | Face readability, ring cost | T4 clock semantics, 2 | Rig sketches |
| 3 Troupe | Review all solos and return paths | Parade A/B/A | T3 articulation, 3 | Workshop UVs |
| 4 Village | Compare both densities with B220 and B323 | Draws and page fit | T3 batching, 2 | About preparation |
| 5 Life | Review lighting and event boundaries | Every effect A/B/A | T3 shared modules, 2 | Calendar tests |
| 6 Settings | TV and phone parity, About and Back | Live field read-back | T2 established holder, 2 | Packaging audit |
| 7 Pack and devices | Sustained run, cultural review and release decision | Journey, two launches, restore | T4 integration, 3 | PC captures and phone review |

## Acceptance

**Will completed the following reviews and closed them after testing.**

- [x] Check the tower, piers and plaza for flicker in motion.
- [x] Complete device verification.
- [x] Review dial readability, nighttime lighting and the hourly performance.

The original test checklist below records the proposed checks. The [deployment report](../diagnostics/mondriaan-2026-12-20/deployment.md) lists the evidence from the automated runs.

### Original test checklist


- [ ] If an artist inspired the village, the plan links the catalogue and selected works, and the review compares the result with those references.
- [ ] 10:08 reads correctly by day and at dusk.
- [x] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance.
- [ ] Every setting visibly changes the running level.
- [ ] Every texture page, flag bank and effect colour keeps to the measured palette (`palette_study.py --check`), and no pair the level has to read is under its contrast target.
- [ ] The About sheet shows the name, version (equal to `VERSION`) and concept thumbnail on TV and phone; selecting it opens the full original artwork, fitted without cropping, and Back returns to About.
- [ ] The source artwork and About exporter are build dependencies; the rebuilt level contains both the thumbnail and the original image. Verify source dimensions and pixels, including for artwork that is not 16:9.
- [ ] Every independently measured effect has a live setting, and the cast1 comparisons followed the pack HOWTO's procedure.
- [ ] The day, night and sky come from the shared module and builder: `timeline.py` (or the director) imports `day_night.py`, the generator calls `sky_dome.build`, and nothing re-implements `daylight`, `warmth`, `sky`, `light_writes` or `window_lit`; anything kept local is named in the plan with its reason.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded.

- [ ] None draws no labels. Roman and Arabic are the only numbered choices. Check the neutral face at noon, midnight and in both preview grades.

### General verification

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [x] **Tests.** The [container test run](../diagnostics/mondriaan-2026-12-20/deployment.md#geometry-correction) passed the shared checks, village and dependency suites.
- [x] **Regression guard.** The [pier test](../../tests/test_mondriaan_cuckoo_village.py) restores the old crossbar depth and checks that the export fails.
- [ ] **Baseline failures.** Name any failure that already existed before the change, so nobody takes it for a new one.
- [ ] **Generated files fresh.** Run the generator's `--check` or rebuild from a clean tree. Any drift is recorded and its cause is either explained or filed.
- [x] **Real target.** Cast1 launched the corrected village in J‑8c3a767b08f9 and previewed it in J‑44449003bd76.
- [ ] **Before and after evidence.** Anything visible has saved captures from both sides, with their paths.
- [ ] **Shared state restored.** Anything changed for the test (settings, selections, a device's mode, test data) is put back and confirmed by reading it back.
- [ ] **Docs.** Every document that describes the changed behaviour is updated in the same change: HOWTO, README, CLAUDE.md, script headers.
- [ ] **TODO.** The item is moved to Done, or marked `[verify T<n>]`, and links this plan. Related items it settles are updated.
- [x] **Commits.** Pushed [implementation](https://github.com/wbniv/WorldFoundry/commit/5c733a456) and [Cast1 results](https://github.com/wbniv/WorldFoundry/commit/d64ccc433).
- [ ] **Cleanup.** Worktrees, branches, scratch files and test builds are removed, or kept with a reason.

## Risks and open questions

- [Matched painted and solid views](2026-12-20-pier-boogie-zero-textures.md#desktop-reference-before-integration) document the visual change. Separate performance costs for the old paint and sky remain unmeasured.
- The Dutch cultural reviewer is still to be arranged. Verify event terminology and shorebird design.
- Confirm source distribution terms before release. Add an original bird call only after audio review.
