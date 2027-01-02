# Marigold Plaza: a Mexican cuckoo clock village

**Status (2027‑01‑02):** version A is built: Phases 0 to 6 are done ([pictures and results](#phases-a-i-4-5-and-6-results-2027-01-02)). Phase 7 started 2027‑01‑02, when Will said to put it in the Clocks pack and deploy it ([Next step](#next-step)). The clock is in [Phase 2 results](#phase-2-results-2027-01-02), the show in [Phase 3](#phase-3-part-2-the-show-2027-01-02). Phase 1 built 2026‑12‑12: the grey-box level in `wflevels/mexican_cuckoo_village/` (`6c3c31df1`, gates in [Phase 1 results](#phase-1-results-2026-12-12)); not in the WF Clocks pack. Phase 0 (every open question decided, desktop risk spikes, cast1 runs) is in [Phase 0 results](#phase-0-results-2026-12-12) · **Proposed level id:** `mexican_cuckoo_village` (a proposal: ids are permanent, so Will decides) · **Display name:** Marigold Plaza · **Two versions** (Will, 2026‑12‑13): A, this shore plaza with an island landmark in its lake, and B, the whole village on an island (proposed `mexican_island_cuckoo_village`, Marigold Island), one kit for both, B awaiting Will's answers to questions 19 to 28 ([Two versions, one kit](#two-versions-one-kit)) · **Concept art:** [concept page](2026-12-12-mexican-cuckoo-village/concept.html)

Idea 35 in the [village ideas](../investigations/2026-12-01-cuckoo-village-ideas.md), started from the [village HOWTO](../howto/cuckoo-clock-village.md), its [attached files](../howto/cuckoo-clock-village/) and its [plan template](../howto/cuckoo-clock-village/plan-template.md), not from an older village's plan. The numbers are in [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py) (version B's in [layout_data_island.py](2026-12-12-mexican-cuckoo-village/layout_data_island.py), which imports them), which runs the HOWTO's [layout checks](../howto/cuckoo-clock-village/village_layout_checks.py) and prints "layout holds together"; every drawing and 3D view reads its `layout.json`. TODO entry: "Mexican cuckoo village (Marigold Plaza)" in [TODO.md](../../TODO.md).

**Revised 2026‑12‑12 against the updated HOWTO and its checklists.** What changed: the **About sheet** is now a standard for every new village (Settings, the form mockup, Phase 6, Acceptance); the performance work follows the pack HOWTO's rules for live comparison settings (Cost and budget); the mipmap check adds frame pacing and memory measured apart from the engine arena (Minified surfaces); the Acceptance section adds the shared plan template's Verification checklist. Seasonal events already meet the widened rule (a village set in a real region: Lake Pátzcuaro). Nothing else in the plan moved.

Facts about Mexican places, customs and dates here are **candidates found in public sources, not verified**. Each is cited where it is used, and the cultural review is where they get checked.

## The idea

A fictional pueblo by a lake celebrates remembrance in a candlelit square. Four skeleton performers (guitarist, violinist, trumpeter and a catrina dancer) rest in the arches of a civic clock house and parade on the hour, while an animal comes out of a hatch above the dial and calls the count. The concept page's own words: "The square is festive and affectionate, with room for quiet remembrance as well as music."

Will's brief is the concept page [Marigold Plaza: a Día de Muertos cuckoo village](2026-12-12-mexican-cuckoo-village/concept.html) (copied into the bundle, its links fixed). In short: use the painting for colour, silhouette and atmosphere and expand it into several streets and a hillside; grey-box at least as large as the German village; dial, hands, animal, hatch doors and performers as separate movable parts; four performers in visible resting bays with readable arm pivots, the dancer with a turn and skirt silhouette, and clear return routes; the dial, hatch and parade clear in the held view with the dial at least 10 % of frame height; a foreground route and a separate hillside path for the camera; a reusable kit of plaster façades, tile roofs, arches, steps and flower clusters; papel picado and marigolds mostly as texture; candles and water as optional effects tested on target hardware; original, respectful details, a regional inspiration, and informed cultural review before release; and live settings for Camera, Time of day, Parade, Marigold density, Candle glow, Fountain, and Sound once audio exists.

**What is invented and what is real:** the pueblo, its buildings and its people are invented. The customs it draws on (Día de Muertos, papel picado, cempasúchil, the calavera and catrina traditions, mariachi) are real and living, and the region is a candidate below.

### Level id and name (Will's decision)

| | Proposal | Why |
|---|---|---|
| **Level id** | `mexican_cuckoo_village` | Matches `iceland_cuckoo_village` and `dutch_cuckoo_village`; names the kind of village, not a region or a display name that may still change. |
| Display and menu name | **Marigold Plaza** | From the concept page. No apostrophe, so the settings holder's strings are safe (the trap in the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level)). |
| Settings holder | `MexicanVillageSettings` | Appended at the end of `objects.mac`, as the recipe requires. |
| Directory | `wflevels/mexican_cuckoo_village/` | It already holds the texture prompts and maps (below); a different id is a `git mv`. |

The id is permanent once it ships: saved Dream choices and the phone settings keys use it ([HOWTO, step 1](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package)). Alternatives: `marigold_plaza`, or a region id such as `patzcuaro_cuckoo_village`.

## Two versions, one kit

**Will, 2026‑12‑13:** asked why the village is not on the island in the lake, he chose option 1 "for now" (he "may choose #2 later"), then: "actually, i want you to do 2 versions using the same resources", "sharing the same models and textures, that is". So the plan now describes two villages built from one kit. **Version A** is Marigold Plaza as it stands (the shore plaza, the portales, the hillside east of the square, the lake in the front-left corner), plus a small candlelit **island landmark** in its lake. **Version B** puts the **whole village on an island in the lake**: an invented pueblo on an island in a lake in Michoacán. Janitzio is the real island in Lake Pátzcuaro that Día de Muertos is known for; B is not Janitzio and copies nothing from it (see [Region and cultural care](#region-and-cultural-care)).

| | Version A | Version B |
|---|---|---|
| **Level id** | `mexican_cuckoo_village` (decided 2026‑12‑12; the Phase 1 grey-box uses it) | **proposed** `mexican_island_cuckoo_village` (Will decides, question 19; alternatives `marigold_island`, `mexican_cuckoo_village_island`) |
| **Display name** | Marigold Plaza | **proposed** Marigold Island, a working name (alternatives: Isla Cempasúchil, Marigold Plaza on the Lake; not "Janitzio", which is a real community's name) |
| **Layout** | The shore plaza, 50 × 40 m: the square, the portales, the east hillside with the lookout, the lake in the front-left corner with the island landmark ([layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py)) | An island, 64 × 49 m (about 2 700 m² of land) in open water: the same square on a quay 1.2 m over the lake, a hill rising to 20 m behind and west of the clock house, A's east hillside, two stairs, four lanes, two lookouts, two docks ([layout_data_island.py](2026-12-12-mexican-cuckoo-village/layout_data_island.py)) |
| **House sites** | 35, default 18 | 35, default 18; sites 1 to 8 are A's (the casonas by the clock house and the six tiendas), 9 to 35 step up the hill, along the harbour and the east hillside |
| **Held view** | Dial 12.9 %; sees no water (the lake is outside the frame) | The same eye and look, so the same 12.9 % and the same show; the hill and its houses rise left of the clock house, the lake shows at both edges |
| **Journey** | 14 stops, 118 m of keyframes | 14 stops, 175 m: needs 3 laps a quarter at A's pace, or 4 laps faster (question 24) |
| **Shared, unchanged** | Both versions: every kit piece and texture page; the cast (four skeleton performers, the Xoloitzcuintli); the clock house, dial, hatch, day-night aperture and bays; the square, its marks, loop, fountain, ofrendas, portales and strings; the show and its timing; the effects; the settings | The same, imported from A's numbers and modules |
| **Differs** | Only the layout and cameras: the ground and water, house sites 9 to 35, stairs, lanes, lookouts, docks and canoes, the Journey and the laps per quarter, the level id and name, the About sheet's name, version and artwork | See [Version B: the village on an island](#version-b-the-village-on-an-island) |

**One catalogue.** [Models and texture maps](#models-and-texture-maps) stays one catalogue for both versions: B needs no texture page A does not have, and no kit piece of a new kind. What B adds is geometry: its island ground (the `earth` and `hill-grass` pages), the quay wall and terrace walls (`stone-cantera`), the lake (`water`), its docks (`timber`). A's island landmark uses the same casa, candles, canoe and `timber` landing.

**What the split means for the build.** The kit becomes a shared module, so the second level adds a layout, not a second pipeline:

```mermaid
flowchart LR
    K["wflevels/marigold_common/ (proposed)<br/>kit meshes, materials, texture pack,<br/>cast, clock house and dial,<br/>show timeline and director words"] --> A["wflevels/mexican_cuckoo_village/<br/>layout A, Journey A, build.sh"]
    K --> B["wflevels/(B's id)/<br/>layout B, Journey B, build.sh"]
    PA["layout_data.py"] --> A
    PB["layout_data_island.py<br/>imports layout_data.py"] --> B
    A --> SA["A-standalone.iff"]
    B --> SB["B-standalone.iff"]
    SA --> M["clocks-menu.manifest:<br/>two lines, appended"]
    SB --> M
```

- **Shared module** (proposed `wflevels/marigold_common/`, beside the existing [`clock_common/`](../../wflevels/clock_common/)): the kit's mesh builders and materials, `textures/` (a `git mv` from A's directory, with its prompts, maps, provenance and catalogue) and the pack script, the cast, the clock house with its dial, hatch and aperture, and the show half of the timeline and director (the hour, the solos, the promenade, the animal's calls). Each level keeps only its layout, its camera route and its `build.sh`. It is proved the way the cloth module was: A's grey-box rebuilt byte-identical after the split.
- **Two standalone levels**, two roster lines in the Clocks pack, two settings-holder instances of one type (see [Settings](#settings)).

**One level with a layout setting, against two levels.** The numbers known now (2026‑12‑13): A's Phase 1 grey-box standalone is 638 KB (1 808 triangles in 51 models; cast1 59.24 fps presented, 1 107 triangles and 50 draws in view, PSS 46.2 MB, GL mtrack 14.0 MB). The recommended texture page (4096 × 4096 plan, `GL_RGB5_A1`) is about 47 MB of GPU memory by the Phase 0 re-cook (23.7 M texels); a cooked page's bytes in a standalone should be of that order (an estimate: Cloudgate Gompa's standalone, with its large page, is 54.6 MB). The Clocks bundle is 95.6 MB today and is stored, not compressed, in the APK.

| | Two levels (recommended) | One level with a Layout setting |
|---|---|---|
| Pack size | Each standalone carries its own page: about 47 MB more for B (estimate; measured when B's page is cooked) | The page once: B adds only its geometry |
| GPU memory and frame cost | Unchanged: only one level runs, each within its own 64 MiB budget | Unchanged: the hidden layout costs no draws; its meshes cost arena memory and load time (not measured) |
| Release | A ships through its own gates; B follows when Will chooses ("for now") | A waits for B's gates, or ships with B hidden |
| Roster and Dream | Two clocks; a saved Dream choice can be either | One clock; the version is a setting, not a Dream choice |
| Build and test | One kit module, two thin levels; each level's clearance, VM test and captures stay as they are | One level with two Journeys, two rooms' worth of scenery and a live switch of camera route and scenery to test both ways |

**Recommendation: two levels.** B is Will's "maybe later", so A must not wait for it; A already exists as a standalone level; and a per-level runtime cost is unchanged. The price is pack bytes, about 47 MB (an estimate). Whether the bundle could store one page for two levels was not checked; I know of no mechanism for it. If pack size matters more than two roster entries, one level with a Layout setting is the alternative (question 21).

## Region and cultural care

- **Inspiration, two candidates** (not verified):

    | | A. Lake Pátzcuaro, Michoacán (recommended for the look) | B. Valles Centrales of Oaxaca |
    |---|---|---|
    | Architecture | Portales (arcades) round [Plaza Vasco de Quiroga](https://www.mexicodesconocido.com.mx/plaza-vasco-de-quiroga-patzcuaro.html), adobe houses with red tile roofs ([INAH visitor guide, PDF](https://www.difusion.inah.gob.mx/images/guias/patzcuaro.pdf)); [Lonely Planet](https://www.lonelyplanet.com/mexico/patzcuaro/attractions/plaza-vasco-de-quiroga/a/poi-sig/433878/361677) says the plaza has no church on it, which suits a civic clock house. | Plaster and stone towns in a valley ringed by hills. |
    | Día de Muertos | The Noche de Muertos round the lake on 1 and 2 November, with a candlelit family vigil in the cemetery on the island of Janitzio ([México Desconocido: Pátzcuaro](https://www.mexicodesconocido.com.mx/dia-de-muertos-patzcuaro.html), [Janitzio](https://www.mexicodesconocido.com.mx/dia-de-muertos-en-janitzio-michoacan.html)). | Street **comparsas** (parades): the 2026 programme ran 26 October to 3 November with a Gran Comparsa on 31 October ([México Desconocido: Oaxaca 2026](https://www.mexicodesconocido.com.mx/oaxaca-fiesta-dia-de-muertos.html)). The Muerteada of San Agustín Etla appears only in travel blogs I found. |
    | What it gives the level | The painting's tile roofs, portales and hillside; a lake as a Journey district no other village has. | The strongest real parade tradition behind a parade village. |

    The two are close: A matches the picture, B the parade. **My recommendation is A**, with the village fictional ("a pueblo by a lake in Michoacán"). The house colours I expected for Pátzcuaro were **not** confirmed by my searches, so the palette stays the painting's until the review says otherwise. The layout draws A's lake; B replaces it with maize fields and agave and changes nothing else.

- **Customs, researched:** Día de Muertos is on UNESCO's list (inscribed 2008), observed "at the end of October to the beginning of November", with petals, candles and offerings laid from the cemetery to the home and an altar of favourite foods and paper cut-outs ([UNESCO](https://ich.unesco.org/en/RL/indigenous-festivity-dedicated-to-the-dead-00054)). Mariachi is on the same list (2011), the ensemble it describes playing trumpets, violins, the vihuela and the guitarrón ([UNESCO](https://ich.unesco.org/en/RL/mariachi-string-music-song-and-trumpet-00575)). La Catrina began as José Guadalupe Posada's *Calavera Garbancera* (about 1910 to 1913) and was given a body and her name in Diego Rivera's 1946–47 mural ([Gobierno de México](https://www.gob.mx/epn/en/articulos/la-catrina-a-living-feature-of-mexico), [Wikipedia](https://en.wikipedia.org/wiki/La_Calavera_Catrina)). **Not certain:** whether the troupe's guitarist should be a vihuela or guitarrón player; the region's palette; whether sugar skulls and a piñata belong in the village (see the review).
- **Avoid:** caricature; skeletons played as horror; sacred objects used as toys or props; real family portraits; religious artwork (no crosses, saints or images of the Virgin; the painting's bell-tower crosses and hillside chapel are dropped, the clock house is civic); brands and logos; the national flag or coat of arms as decoration. The ofrendas commemorate and are never part of a gag. No cemetery in the village (open question).
- **The island versions and Janitzio** (researched 2026‑12‑13; every fact a candidate, unverified, until Will's review). "Version B" means the island village, not the Oaxaca region option above, which was set aside. Janitzio (Purépecha *Janitsïo*, which [Spanish Wikipedia](https://es.wikipedia.org/wiki/Janitzio) glosses as "lugar de unos cuantos", a place of a few) is an island in Lake Pátzcuaro with 2 352 people at the 2020 census ([Spanish Wikipedia](https://es.wikipedia.org/wiki/Janitzio), from INEGI), some of them Purépecha, where regional handicrafts and textiles are sold ([English Wikipedia](https://en.wikipedia.org/wiki/Janitzio)). A statue of José María Morelos stands on its highest point, visible from the boats as they arrive, with murals inside by Ramón Alva de la Canal; [English Wikipedia](https://en.wikipedia.org/wiki/Janitzio) gives it 40 m and says it was started in 1933, [Spanish Wikipedia](https://es.wikipedia.org/wiki/Janitzio) 47.6 m (the sources disagree; not settled). Its fishermen lower butterfly-shaped nets for *pescado blanco* ([English Wikipedia](https://en.wikipedia.org/wiki/Janitzio); [México Desconocido](https://www.mexicodesconocido.com.mx/dia-de-muertos-en-janitzio-michoacan.html) calls them "redes de mariposa"). Visitors cross from Pátzcuaro's main dock in shared launches; the island is steep and its streets cobbled; on the night of 1 November families walk in silence to the cemetery at the island's edge and keep vigil there till dawn, the graves dressed with cempasúchil arches and embroidered cloths, and a Purépecha belief tells of souls returning as monarch butterflies ([México Desconocido](https://www.mexicodesconocido.com.mx/dia-de-muertos-en-janitzio-michoacan.html)); [English Wikipedia](https://en.wikipedia.org/wiki/Janitzio) adds candle-lit boat processions to the island, its church and graveyard. **Not known, not looked for further:** the island's size and height, the real layout of its lanes and landings, its house colours. B invents its own island, shaped by the show's needs (the square, the held view, the Journey), not by Janitzio's map.
- **What the island versions keep out, and the new risks for Will's review.** Every Avoid rule above holds for both versions: no cemetery or vigil, no real portraits, no religious artwork (no church on B's island either), no caricature. The island brings four risks of its own:
    1. **A monument on the summit would read as Janitzio's statue.** B's summit carries only A's open lookout pavilion (the kit piece, 4 m high), no statue, figure or tower; the summit was moved west of the clock house partly so that nothing stands centred above the dial (question 25).
    2. **Candles on an island, or candlelit boats crossing to it, are the image of Janitzio's vigil.** A's island landmark has candles at its doors and landing all year (Candle glow); in the Día de Muertos window A's set adds lake candles. Proposed: no lake candles and no candlelit boats in B, and B's canoes stay moored; Will decides whether A's island candles and the lake candles read as the vigil (question 26).
    3. **The butterfly nets** are a real, living practice and an icon of the place; static nets on B's canoes would be an honest regional detail or a tourist cliché (question 27). Not modelled until Will says.
    4. **The name.** Neither version is named after Janitzio or Pátzcuaro; whether the About sheet should name the lake as the inspiration is question 28.
- **Review:** Will is the reviewer (2026‑12‑12: he lived in Mexico for many years, and there will be no second, independent reviewer). He reviews at the two checkpoints below: review 1 when the layout and cast are drawn (before the troupe is built) and review 2 as the release gate. What he checks: the rules in this section (no caricature, no sacred objects used as props, no real portraits or religious artwork, ofrendas shown only in their window, the candidate events' accuracy) and that nothing reads as a mockery of the place. The plan's earlier proposal of outside reviewers of Mexican heritage is dropped by his decision.

```mermaid
flowchart LR
    P[This plan] --> Wv[Will's review]
    Wv --> G[Grey-box level and figure designs]
    G --> R1[Cultural review 1]
    R1 --> Dr[Dressing, settings, seasonal events]
    Dr --> R2[Cultural review 2]
    R2 --> Pk[Packaging and devices]
```

## Visual target

[![The concept painting: generated art, a visual target, not a capture or a layout](2026-12-12-mexican-cuckoo-village/concept-painting.png)](2026-12-12-mexican-cuckoo-village/concept.html)

The painting (from the concept page, as a 224-colour PNG) is a **visual target, not a capture**: a dusk look with a violet sky, warm candlelight, marigold masses and saturated plaster. Day and night are drawn as elevations under [Mockups](#mockups) and are plan drawings, not art. **What must not appear**, from the painting: the crosses on the towers, the hillside chapel, the ofrenda portraits, the crowd of figures, and the baton dial (it becomes Roman numerals). No new concept art was painted for this plan; whether Codex should paint the expanded village by day and night (the HOWTO's recipe: `gpt-6.1-terra`, high effort, a layout drawing to follow, prompts kept beside the plan) is open question 11.

### Palette study

[![Colour and palette study of the concept painting](2026-12-12-mexican-cuckoo-village/palette-study/palette-study.png)](2026-12-12-mexican-cuckoo-village/palette-study/palette-study.html)

Done right after the concept art, as the [village HOWTO](../howto/cuckoo-clock-village.md#palette-study) now requires (Will, 2026‑12‑13: "i super like its colors", then "use measured colors"): 12 measured colours with coverage, three bands, hue and value histograms, contrast for the pairs the level has to read, ramps, and illustrative day and night grades (proposals, not art). The measured palette is listed under [Models and texture maps](#models-and-texture-maps), together with the weak pairs and the off-palette texture pages. Files: [palette.json](2026-12-12-mexican-cuckoo-village/palette-study/palette.json), [palette.gpl](2026-12-12-mexican-cuckoo-village/palette-study/palette.gpl), [build_palette_study.py](2026-12-12-mexican-cuckoo-village/palette-study/build_palette_study.py). **Flags reconsidered against it** (Will, 2026‑12‑13): the shipped papel picado strip came out of Codex in magenta-pink, orange, turquoise, violet, lime, yellow, red and pink, none of lime, yellow, red or turquoise being in the painting. The [flag colour page](2026-12-12-mexican-cuckoo-village/palette-study/flag-colours.html) shows the same cut-outs recoloured with a **measured bank** (marigold `#eb8739`, magenta `#b96eba`, cream `#facaa1`, dusk blue `#82a0a4`, violet, sand `#df9d8d`, coral and a light marigold, the violet, coral and second marigold lifted in value so they read on the sky and walls), by script from the existing strip (`flag_colours.py`), with no Codex re-render. **Decided: keep the original flag colours** (Will, 2026‑12‑13: "go with the original flag colors you chose. those are truer to reality", real papel picado being strung in many bright colours): the shipped strip stays as it is, so the papel picado keeps its festive multicolour set (magenta-pink, orange, turquoise, violet, lime, yellow, red, pink) even though the painting holds no lime, yellow, red or turquoise. This is a deliberate exception to the measured palette, limited to the papel picado and its Independence pennants; everything else follows the palette. The measured bank stays on file as a preview that was not applied (it was softer and closer to the painting, with mean contrast against the sky and wall tones 3.19 against the shipped 2.96), in case Will wants it later.

## Shape and camera

- **Footprint 50 × 40 m**, against the German village's 38 × 24. The square is 25 × 10.8 m in front of the clock house (13 m wide, 11 m to the eaves). The hillside is **east of the square** (open question 13, decided): it rises from x = 18 at 1.2 m a metre to 8.4 m at the east edge, with a candle-lined stair climbing from the fountain corner to a lookout above the east frontage that sees the square, the promenade and the dial. The lake (option A) fills the front-left corner. The first proposal, the hillside behind the clock house, is kept only as the comparison variant in the [Phase 0 results](#5-the-lookout-open-question-13-proposed-against-the-alternative).
- **The square's two side frontages are deliberate rows** (Will, 2026‑12‑12: "some places rows are appropriate"): a Mexican plaza is framed by portales, a continuous arcade in front of a row of shops, as round Plaza Vasco de Quiroga. Each frontage is three tiendas behind one portal of stone piers. Every other house is scattered. The checks' row test measures rows across the view (constant y), so these rows along y pass it with the default `rows_max`; nothing was arranged to pass it.
- **Dial 12.9 % of picture height** from the held performance view (the check wants at least 10 %): radius 1.6 m at 7.6 m up, from the front eye at (0, −15.5, 6.0). The grey-box view below measures 12.9 % the same way. Nothing stands in the strip between the eye and the dial (`sight_problems`); the fountain is right of the promenade loop.
- **Journey** (default): a closed tour of about four minutes and 118 m of keyframes (14): front, lakeshore, market street (under the west portal), the portal corner, the back lane, behind the clock house, down the clock house's east side, across the east of the square under its strings and along the south end of the east portal, then the **separate hillside path** up the east hill lane to the lookout over the square, and down past the candle stair to the fountain corner and back. It glides to the front view before each quarter and holds until the event ends. **Still** holds the front view.
- **Clearance:** `layout_data.py` samples the straight segments between keyframes every 0.25 m against every house, the clock house and the lookout (0.6 m pad). It caught a first route that went through five houses. The director's spline and the near plane are checked by the build at grey-box time.
- **Houses: 35 sites, default 18, no fixed count.** 35 is what the footprint holds with the square, lanes, stair and Journey clear and the foreground under the front view empty: a search for further sites that pass every check found only foreground positions that would hide the near half of the square from the front eye. The grey-box at maximum (below) is the judge of "enough". The first twelve sites frame the front view (the two casonas beside the clock house and the six frontage tiendas first); later ones fill the back streets, climb the east hillside and reach the corners (site 28 moved from the stair's path to the east hill lane when the hillside moved). A change of count adds or removes the next whole house and never moves the rest.

[![Overhead plan: clock house and four bays, the square's portal frontages, promenade loop, fountain, lake, candle stair, lookout, 35 house sites, the Journey](2026-12-12-mexican-cuckoo-village/layout.png)](2026-12-12-mexican-cuckoo-village/layout.html)

[![The Houses slider at 12, 18 and 35: same order, nothing reshuffles](2026-12-12-mexican-cuckoo-village/houses.png)](2026-12-12-mexican-cuckoo-village/houses.html)

```mermaid
flowchart LR
    F[Front view<br/>Still and every hold] --> L[Lakeshore and dock]
    L --> M[Market street<br/>under the west portal]
    M --> B[Back lane<br/>behind the clock house]
    B --> E[East lane and<br/>the east of the square]
    E --> H[East hill lane<br/>the hillside path]
    H --> K[Lookout<br/>over the square]
    K --> C[Fountain corner<br/>past the candle stair]
    C --> F
```

### Version A: the island landmark

A small island in A's lake (`ISLAND` in [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py)): centre (−20.7, −12.4), radius 3.3 m, a mound 0.9 m high, **three casas** from the kit at its smallest size (2.4 × 2.0 m, 2.4 to 3.0 m to the eaves, each turned to face outward), **20 candles** (four at each house door, four pairs along its landing), a 1.6 m landing toward the north-east, and **three canoes** (one at the landing, one by the dock, one drifting south of the island). It is a landmark, not a Houses site: it shows at every count, and its candles follow Candle glow. No cemetery, no vigil, no portraits.

- **Checks** (`island_problems()`, run by `checks()`, so the Phase 1 build runs them too): the island inside the lake with at least 1 m of water on every side and a 1 m channel to the dock; each house on the island and none over the water or overlapping; every canoe on open water, off the island and the dock; nothing of it in the strip between the front eye and the dial; and each house seen, by a sight line to its roof clear of every solid, from at least one Journey stop in `ISLAND_VIEWS`. All pass.
- **What the cameras see.** **The held view cannot see the island, or any of the lake:** the lake's nearest corner is 52.1° off the view's axis, outside the frame's 45.75° half-width, and the frame's lower edge meets the ground at y = −4.65, north of the whole lake. So the island is a Journey landmark, not the held view's. The **lookout** sees all three houses across the square, 42 m away, at the left of its frame (its existing look); the **lakeshore** stop sees two of the three at 9 m once its look turns west to the island (the grey-box's lakeshore look runs north along the shore, so the island phase changes that look; the western house hides behind the other two from there). Making it a held-view landmark would mean moving or growing the lake into the view, which changes A's layout of record (question 20).

[![Version A grey-box: the lakeshore stop looking west to the island landmark](2026-12-12-mexican-cuckoo-village/greybox-island.png)](2026-12-12-mexican-cuckoo-village/greybox-island.html)

### Version B: the village on an island

The numbers are in [layout_data_island.py](2026-12-12-mexican-cuckoo-village/layout_data_island.py), which imports every shared number from `layout_data.py` (never copies it), runs the same HOWTO checks and A's camera, string and sight checks on B's world, and prints "layout holds together"; it writes `layout_island.json`, which B's drawings and 3D pages read.

- **The island:** a superellipse of land round (0, 11), 64 m across and 49 m deep, about 2 700 m² (A's footprint is 2 000 m²), in open water. The square, the clock house, the portales and their six tiendas stand exactly where they stand in A, on the flat at z = 0; a stone **quay** (malecón) 3.5 m deep runs along the front of the square, 1.2 m over the lake. Behind and west of the clock house a **hill** rises to a 20 m summit at (−18, 27), about 1.3 m a metre on its steep side; east of the square **A's east hillside** rises at A's 1.2 m a metre (`A.HILL_X0`, `A.HILL_SLOPE`) and is capped at 10.5 m where it meets the east shore; the north side drops to the water as a bank.
- **Why the summit is west of the clock house** (a defect the grey-box found): centred behind the clock house, its lookout stood directly above the clock house's roof in the held view and read as a lantern on it, and the summit's tip poked over the ridge. Moved to x = −18, it stands left of the clock house in the held view (about 23° off the axis; the clock house's roof ends at about 17°), with the hill and its houses climbing to it.
- **Stairs and lanes:** the **east stair** climbs from the quay's east end to the **east lookout** (23.4, −0.4) on the hillside, as A's stair climbs to its lookout; the **summit stair** zigzags from the back lane up to the **summit lookout**; the **west lane** runs from the quay's west end past the harbour to the back lane, the **back lane** behind the clock house, the **east lane** down the hillside to the east lookout, and the **north lane** up the hill's east flank. Houses keep off every lane and stair (the check cuts each segment into 1.5 m pieces so a diagonal lane keeps out only its own strip). Both stairs are candle-lined, as A's is.
- **Water, docks and boats:** the **landing** (embarcadero) runs 6 m out from the quay west of the front eye's line, the **harbour dock** from the west shore; six canoes of A's kit, two at the landing, two at the harbour dock, one off the east cliff and one under the north shore.
- **Houses:** 35 sites, default 18, the same setting and range as A. Sites 1 to 8 are A's sites 1 to 8 unchanged (the check asserts it), so both versions frame the square the same way; 9 to 16 climb either side of the clock house, the hill the held view adds over A; then the west harbour, the east hillside, the upper terraces and the north slope. Each house is turned along the hill's contour, so its long side follows the slope. On the hill a house stands on a plinth down to its lowest corner: the check caps that at 4.5 m (the most is 4.0 m, house 9; eleven houses have more than 3 m), so the Phase B4 terraces need retaining walls under them.
- **The held view:** the same eye (0, −15.5, 6.0) and look as A, so the dial is the same **12.9 %** of the picture, the hatch, bays, marks and loop are the same, and nothing stands in the strip in front of the dial (the eye is over the water, 7.2 m above it). What it adds: the hill rising left of the clock house with the summit lookout on it, houses stepping up both flanks (a sight line reaches the roofs of 12 houses, against 7 in A's held view), and the lake at both edges of the frame. It sees no water in front: as in A, the frame's lower edge meets the square.
- **The east lookout sees the show:** 86 % of the square at a performer's torso, all 16 points of the loop, and the dial's face (`square_seen`), against A's lookout's 81 % in Phase 0.

**Where B must differ from A, and where it need not.** The bays, the hatch, the marks, the promenade loop, the show's timing and the strings are A's, unchanged: the square and the clock house did not move. B differs in: the ground and water (a heightfield and a lake face instead of A's tiles and lake rectangle); the room (larger, to hold the island and its lake out to the horizon); the Journey (14 stops, 175 m against A's 118 m: at A's four laps a quarter its camera would average about 0.8 m/s against A's 0.54 m/s, so B takes three laps a quarter at A's pace, or four faster, question 24); and, if Will agrees, no lake candles in the Día de Muertos set (question 26).

**Journey (B),** a closed tour; it glides to the front view before each quarter and holds, as A does. Still holds the front view.

| Stop | Eye (x, y, z) | What it shows |
|---|---|---|
| front | (0.0, −15.5, 6.0) | The held view, over the water |
| landing | (−13.0, −17.6, 2.6) | From the water: the landing, the quay wall, the square and the clock house |
| harbour | (−20.2, −10.4, 2.2) | Over the water by the harbour dock, along the west shore |
| west lane | (−20.2, 4.0, 3.2) | Behind the west portal frontage |
| west corner | (−17.6, 11.2, 3.6) | Where the west lane meets the back lane, the hill rising ahead |
| back lane | (−4.0, 12.3, 4.2) | Behind the clock house, up the summit stair |
| summit stair | (−10.6, 18.8, 10.2) | On the stair, houses stepping up either side |
| summit | (−15.2, 24.4, 18.8) | The roofs, the square past the clock house, and the lake all round |
| north lane | (1.6, 25.4, 7.6) | Down the hill's east flank |
| north-east | (16.6, 25.0, 3.4) | The flat north-east and the east hillside |
| east lane | (19.8, 8.0, 5.0) | Down the east hillside |
| east lookout | (21.2, −2.6, 9.6) | The square, the loop and the dial (the show's second view) |
| east stair | (20.0, −7.0, 5.0) | Down the stair toward the quay |
| quay east | (14.0, −9.6, 3.0) | Along the quay, before the glide to the front |

[![Version B overhead plan: the island, the square and clock house as in A, the hill, stairs, lanes, lookouts, docks, 35 sites and the Journey](2026-12-12-mexican-cuckoo-village/island-layout.png)](2026-12-12-mexican-cuckoo-village/island-layout.html)

[![Version B Houses slider at 12, 18 and 35](2026-12-12-mexican-cuckoo-village/island-houses.png)](2026-12-12-mexican-cuckoo-village/island-houses.html)

[![Version B front elevation by day: the island's hill and lookouts behind the same clock house and troupe, the quay over the lake](2026-12-12-mexican-cuckoo-village/island-elevation.png)](2026-12-12-mexican-cuckoo-village/island-elevation.html)

```mermaid
flowchart LR
    F[Front view over the water<br/>Still and every hold] --> L[Landing<br/>from the water]
    L --> H[Harbour dock] --> W[West lane] --> C[West corner]
    C --> B[Back lane] --> S[Summit stair] --> T[Summit lookout<br/>the lake all round]
    T --> N[North lane] --> NE[North-east] --> E[East lane]
    E --> K[East lookout<br/>over the square] --> ES[East stair] --> Q[Quay east] --> F
```

## The cast

| Bay | Performer | Prop and silhouette | Pivots | Movement (each different) | Return route | Plays at |
|--:|---|---|---|---|---|---|
| 1 | Guitarist | Guitar (or vihuela), charro suit with silver buttons, wide sombrero | elbow and wrist (strum), head | Strums, sways side to side as it steps | Straight back from its mark to its arch | `:15` solo |
| 2 | Violinist | Violin and long bow | shoulder and elbow (bow), head tilt | Long bowing strokes, rises on its toes | The same | `:30` solo |
| 3 | Trumpeter | Trumpet | shoulder (raise), waist (lean) | Raises the bell skyward on a long note, leans back | The same | `:45` solo |
| 4 | Catrina dancer | Wide flowered hat, flared skirt, fan | whole-body yaw (turns), arm sweep, skirt (two shapes swapped, as the German candles do) | Full turns with the skirt flaring; leads the promenade | Last back into her arch | `:00`, leads |

The bays are four arches of the clock house's portal, two either side of the central door (the door is not a bay); each performer stands in its arch between shows and is lit at night. All figures start at 1.5× scale (as Yule Lads' Cove's did), so thin skeleton limbs stay above the small-triangle threshold ([FAQ](../level-design-troubleshooting.md#probably-have-a-polygon-which-is-too-small--sub-threshold-triangles-abort-the-level)). Original designs in the calavera tradition, copied from no painting or print. **The thing only this place does:** as the catrina leads the promenade, the papel picado along the square's sides ripples in a wave that follows her, one string mesh per string on the engine's fin deformer (the [prayer-flag spike](../investigations/2026-12-02-prayer-flag-spike.md): about 0.3 ms for 240 flags).

### The hour animal: the concept's dog, or a bird (Will's decision)

Will, 2026‑12‑12: prefer a bird, because it is a cuckoo clock, unless there is a very clever or iconic reason for another animal. Both are drawn and both have texture maps, so either can go ahead.

| | **Xoloitzcuintli** (the concept's choice; the default in this plan) | **Hummingbird** (the bird alternative) |
|---|---|---|
| Why it belongs | In Mexica belief as popular sources tell it, the dog guides the souls of the dead across a river of the underworld to Mictlán, which ties it to the festival itself ([AKC breed history](https://www.akc.org/expert-advice/dog-breeds/xoloitzcuintli-history/), [El Universal](https://www.eluniversal.com.mx/english/xoloitzcuintle-mexican-hairless-dog-who-will-guide-you-underworld/)). Candidate, not verified. | In Nahua thought the hummingbird (*huitzilin*) embodied the souls of fallen warriors, and a popular belief holds that hummingbirds carry visits from the dead ([World History Encyclopedia](https://www.worldhistory.org/trans/es/2-2809/colibries-en-la-cultura-azteca/), [México Desconocido](https://www.mexicodesconocido.com.mx/leyenda-del-colibri-cultura-mexica-dia-de-muertos.html)); the Xóchitl and Huitzilin legend that links it to cempasúchil is modern, not pre-Hispanic. Candidates, not verified. |
| As a clock animal | Slate grey, upright ears, marigold garland; comes out, bobs its head on each call. | Darts out of the same hatch and hovers, dipping on each call: a bird popping out, as a cuckoo does. |
| Drawn | [day elevation](2026-12-12-mexican-cuckoo-village/elevation.html), grey-box stand-in | [bird elevation](2026-12-12-mexican-cuckoo-village/elevation-hummingbird.html) |
| Texture map | `xolo` | `hummingbird` (takes the same cell) |

**My recommendation: keep the Xoloitzcuintli**, because its link is to Día de Muertos itself (the guide of souls), which is the "iconic reason" the rule allows; the hummingbird's link is to warriors' souls and to a popular belief. If Will wants the rule's default, the hummingbird is ready and changes nothing else. Also considered and set aside: an owl (in popular belief an omen of death, which reads wrong for an affectionate square; not researched further) and a roadrunner (no Día de Muertos link found). Open question 2.

[![Bird alternative: the hummingbird out of the hatch at 10:00:05](2026-12-12-mexican-cuckoo-village/elevation-hummingbird.png)](2026-12-12-mexican-cuckoo-village/elevation-hummingbird.html)

## The show

| Local time | Action |
|---|---|
| `:15`, `:30`, `:45` | Performer 1, 2 or 3 steps from its arch straight out to its mark, plays an 8 s solo, steps straight back: 14 s in all. |
| `:00` | The catrina steps out, the others just behind; each walks straight to its place on the promenade loop by `:03.6`. One lap in single file behind her, `:03.7` to `:18.4` (27 m, about 2.0 m/s for figures at 1.5× scale), she turning with her skirt flaring; then each steps straight back, she last, in by `:23.6`. |
| `:00` | The hatch opens; the hour animal calls 1 to 12 times (12 at noon and midnight), first at `:01` then every 1.4 s, bobbing on each call, muted or not. After the last call (`:16.4` for twelve) it goes back in; the hatch closes by `:24`. |

```mermaid
sequenceDiagram
    participant W as Local wall clock
    participant D as Director (zForth)
    participant Cam as Camera
    participant X as Hour animal and hatch
    participant T as Troupe
    W->>D: second of the hour
    D->>Cam: glide to the front view before :00, :15, :30, :45
    D->>X: hatch opens at :00
    D->>T: catrina out, all four to the loop (:00 to :03)
    D->>X: call and bob from :01, every 1.4 s, 1 to 12 times
    D->>T: promenade lap, papel picado wave follows the catrina (:03 to :18)
    D->>T: straight back to the arches (:18 to :23)
    D->>X: back in after the last call, hatch shut by :24
    D->>Cam: rejoin the Journey
```

```mermaid
stateDiagram-v2
    [*] --> Between
    Between --> Hold: camera reaches the front view
    Hold --> Solo: 15, 30, 45 past
    Hold --> Hour: on the hour
    Solo --> Between: 14 s
    Hour --> Between: 24 s
    Between --> Between: any settings change, Journey or Still
```

**Entry mid-show and clock jumps:** every pose, light and camera position is a pure function of the local wall clock (HOWTO T1, T2), so a start at `10:00:10` shows the procession in progress and the animal at its right call at once; a forward or backward correction never replays missed calls (T3). Parked figures stay inside the room bounds ([FAQ](../level-design-troubleshooting.md#parked-actor-outside-room)); the reference model's self-test asserts it.

## Time, dial and numerals

- **Numerals: a live setting, Roman (default) or Arabic** (Will, 2026‑12‑12: "dunno, make it a level setting"; open question 18 decided). Roman, I to XII, as a hand-painted civic clock would carry; Arabic, the 24-hour rings `00` to `23` (the level checklist's rule for hour numbers, with `00` to `11` and `12` to `23` as the German dial's two rings). Both are drawn by script as flat stroke geometry over Codex's blank dial (generators misdraw numerals; the Yule Lads' Cove technique, which has no texture at all), through the shared numerals module's `fit`, which checks legibility from the held view for each style. The sub-HOWTO's "Numerals on a texture" route (compositing onto the dial page) is what the plan used before the setting, and stays the fallback.
- **Which half of the day (D6):** a **day-night aperture** above VI shows a sun from 06:00 to 18:00 and a moon from 18:00 to 06:00, and the **dial face is lit** after dusk. Because the switch is at exactly 06:00 and 18:00, every reading is unambiguous: of 10:08 and 22:08, one shows the sun and the other the moon, and so for every hour. With the Arabic style the numerals already say which half of the day it is, but the aperture and the lit face stay in both styles (proposed: one look, and nothing to switch).
- **Night:** the dial face is prelit and stays readable; the arches are lit; the performers' bone-white skulls read against them.
- **Source of truth:** `timeline.py` first, then the zForth director, tested against it in the real VM (T4), including the seasonal windows' edges.

[![Front elevation by day at 10:00:05: the Xolo calling, four performers in their arches, Roman numerals, sun in the aperture](2026-12-12-mexican-cuckoo-village/elevation.png)](2026-12-12-mexican-cuckoo-village/elevation.html)

[![Front elevation at night, 21:40: candles, window lights, lit dial, moon in the aperture, hatch closed](2026-12-12-mexican-cuckoo-village/elevation-night.png)](2026-12-12-mexican-cuckoo-village/elevation-night.html)

## World and life

- **Ground and hillside:** cobbled square, earth lanes, dry grass on the hillside, all tiling maps; the ground runs out to the skydome.
- **Sky:** the shared sky builder, [sky_dome.py](../../wflevels/clock_common/sky_dome.py) `build(…)`, on three free visibility cells, with Codex's daylight panorama of a lake basin, pine hills and distant volcanic cones (no buildings); night and twilight tinted from it; the default nadir flattening (the plaza's lower half is ground). Draw only the layers each moment needs, with the module's `sky` (below).
- **Day and night** on the shared day-night module, [day_night.py](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py), the [standard for every village](../howto/cuckoo-clock-village/day-night-and-sky.md) since 2026‑12‑18. `timeline.py` imports it as `DNS` and calls, each frame from `<p>-look-sod` (the Time of day setting's second): `DNS.daylight(sod)` (dawn 05:30–06:30, dusk 17:30–18:30) and `DNS.warmth(day)`; `DNS.sky(day, warm, 'MarigoldSky', SKY_CELLS)` for the day and twilight domes' opacity (mailbox 3051) and which of the three domes to draw; `DNS.light_writes(LIGHTS, day, warm)` for the Sun and Ambient colours (3048–3050), with `LIGHTS` in `layout.py` starting from `DNS.LIGHTS_DUTCH` and tuned by eye in the engine, then pinned by a test as the module's tests pin the other villages' tables; `DNS.window_lit(i, hour, minute, shown, lights)` for each house's lit windows, a fixed stagger, with the Houses count and Window lights. The director's Forth comes from `DNS.sky_forth('plaza-sky', <p>, ix, 'MarigoldSky', LIGHTS, SKY_CELLS)` after `time_of_day.choice_word` and `seconds_word`, and the real-VM test compares it with `timeline.py`.
- **What stays local, and why:** the clock house's day-night aperture (sun 06:00–18:00, moon 18:00–06:00: a switch at the hour, not the envelope) and its lit dial face; the place's own lights, the stair, lookout and ofrenda candles, the arches behind the performers and the papel picado's lamps, gated by the same `daylight` but each with its own on and off times; the candle flicker (the German village's Option A). A **deeper violet night** toward the painting is not in the builder: its night tint is fixed (0.14, 0.20, 0.36). Phase 5 either adds an optional night tint to `sky_dome.build` (default unchanged, `check_sky_dome.py` extended), or paints a night panorama as Gompa paints its dusk; that choice is Will's, from captures.
- **Candle glow** (a setting): candles on the stair, at the lookout, on sills and, in the Día de Muertos window, on the ofrendas. One mesh per cluster, prelit flames that flicker by the German village's [Option A](2026-11-22-cuckoo-village-candle-flicker.md) (two shapes swapped by visibility at 2.3 and 3.7 revolutions a second), so a pure function of the clock; a glow halo card goes with the flames in one setting.
- **Marigolds** (a setting): opaque textured mounds on the fast opaque path, not alpha-cut cards; a few modelled heads in the foreground. Reduced keeps the foreground and planters; Off removes them.
- **Papel picado** (a setting): cloth on strings, built with what Cloudgate Gompa learned from its prayer flags; see [Papel picado: cloth on strings](#papel-picado-cloth-on-strings) below.
- **Fountain** (a setting): opaque stone basin, two or three water sheets that **move as geometry**, not scrolled UVs: the engine has no UV-scroll mailbox (checked against the source by the [water sub-HOWTO](../howto/cuckoo-clock-village/water.md)'s tests), so each sheet is a set of layers that slide down one spacing per period as a function of the clock and wrap behind an opaque brink, at a fixed opacity: build each sheet's layers with the shared module's `streak_layer`, move them with `scroll_offset` in `timeline.py` (passing clockexpr's `frac`, as Gompa's does) and check the bowl edge hides the wrap with `wrap_is_hidden` ([`water/water.py`](../howto/cuckoo-clock-village/water/water.py)). The lake is one face under the land (water standard 1), built with `water_disc` (the Phase 1 grey-box still draws it as tiled cells; Phase 4 replaces them), its glints from `scatter_glints` 3 to 4.5 cm above it.
- **Life between shows:** the papel picado stirs, lake water glints, a canoe drifts at the dock, candles flicker; repeating patterns use periods that divide 3600 s and seconds since the hour.
- **Kit:** plaster wall panels in five colours, tile roofs, cantera arches, piers and steps, doors and windows (lit and unlit by UV swap), balconies, lanterns, planters, flower cards. Bases at local z = 0, solid models single-sided, loose flat faces (petals, papel picado) double-sided.

### Papel picado: cloth on strings

Papel picado on a cord is the same problem as Cloudgate Gompa's prayer flags, so this village reuses that work rather than starting again: the HOWTO's [Cloth, flags and other flexible things](../howto/cuckoo-clock-village.md#cloth-flags-and-other-flexible-things), the [prayer-flag spike](../investigations/2026-12-02-prayer-flag-spike.md), the [flag jitter and texture plan](2026-12-03-prayer-flag-jitter-and-texture.md), the [Gompa texture review](2026-12-05-gompa-texture-review-and-flags.md), and the code, now the shared [cloth module](../howto/cuckoo-clock-village/cloth/README.md) (`cloth_strings.py`, `cloth_texture.py`, which Gompa's [flags.py](../../wflevels/monastery_village/flags.py) also calls) and the wave in Gompa's [timeline.py](../../wflevels/monastery_village/timeline.py).

| Lesson from the flag work | How Marigold Plaza uses it |
|---|---|
| **One coarse mesh per string, moved by the engine's fin deformer; never one actor per flag.** On cast1, 240 flags as 240 actors cost about 10 ms a frame; as 12 deformed strings of 1 × 2 quads a flag, about 0.33 ms more than static (the spike). Pivoted segments cost as much and swing stiffly. | Five strings all year (two more swap in for the Independence set), each one actor, one mesh, one material and one `fin-deform` call a frame; each papel picado sheet is 1 × 2 quads, each pennant one triangle. 126 sheets at maximum, against the spike's 240 flags. |
| **The deformer reads the mesh's one UV:** `v` is 0 on the cord and 1 at the tip (its weight), and `u` delays the wave: `delay = 2.4·v + 3π·u` ([fin_deform.h](../../wfsource/source/renderassets/fin_deform.h)). | Each sheet's `v` runs from 0 at the cord to 1 at its scalloped edge; `u` is the place along the string. |
| **It bends in the mesh's own Y:** [mesh_deformer.cc](../../wfsource/source/renderassets/mesh_deformer.cc) poses the mesh-space vertices before the actor's transform. Gompa's strings are authored in world space with the actor at the origin, so their flutter is always along world Y, which suits strings across the view. | The square's strings run front to back, along world Y, so each is authored along its **local X** and its actor turned a quarter turn to the string's heading. Not done before in this project; **checked in Phase 0**: a turned actor flutters across its cord, in Python and in an engine capture ([results](#phase-0-results-2026-12-12)). |
| **Organic, not sloppy:** Gompa's first jitter let gaps open to 73 % of a flag width. The fix caps each gap, at the cord and at the tip, between 4 % and a maximum share of the narrower flag's width; sizes vary ±6 % and lean ±3°, neighbours' leans are kept close, and one shared shift found by bisection makes the gaps fill the cord exactly. All seeded, so every build gives the same strings. A live spacing morph was too costly on cast1, so Gompa bakes a fixed 30 % maximum (the review, item 2). | The same rules, baked at Will's 30 %, seed `20261212`. A string carries round(length / (width × 1.17)) sheets. No live spacing setting. |
| **One texture, designs chosen by `u`:** `v` belongs to the deformer, so it cannot pick a row; the renderer drops each triangle's whole part of `u` (`Material::InitPrimitive`), so flag *f* shows design *f* mod *N* when its `u` runs (*f* + *t*) / *N* for *t* from 0.06 to 0.94; every other round is mirrored, so a design repeats only every 2*N* flags. | Codex's papel picado sheet came as a 4 × 2 grid, which that rule cannot use. [slice_papel_picado.py](../../wflevels/marigold_common/textures/slice_papel_picado.py) re-cuts it (no new image) into one row of **eight designs, each full height**, the folded band at the top (the cord) and the scalloped edge at the bottom (the tip): a design repeats every 16 sheets. |
| **Holes through `wf_alpha_cutout`:** a black texel cooks to the zero texel and is discarded (the tatters), on a double-sided material. The cutout is a fragment `discard`, which on a tiled mobile GPU can cost early depth rejection; Gompa's tatters are at most 12 % of a flag. | The cut-outs are real holes, made the same way: black in the strip, `wf_alpha_cutout`, `wf_double_sided`, prelit. But **29 % of a papel picado sheet is hole** (measured on the strip), far more than a tatter, so Gompa's measurement does not cover its fragment cost (see [Cost and budget](#cost-and-budget)). |
| **Pennants need textured cloth too, readable from both sides** (the review, item 3: the flat-coloured pennants were rejected). | The Independence set's triangular pennants have their own cloth strip, `pennants-tricolour` (green, white and red; the panel chosen by `u`; `v` 0 at the stitched hem), double-sided. |
| **A string's flags and flutter must clear what they hang near** (the review, item 4: a bridge string ran through two portal roofs, and the fix was a clearance check with flag height and flutter). | `string_problems()` in `layout_data.py` hangs each sheet its height plus 0.25 m of flutter below the sagging cord. It checks that the sheets clear every house, the clock house and the lookout, keep 0.3 m over the performers' heads above the square, and keep 0.6 m from the Journey camera's segments. It removed two strings across the market street and one over the back lane, which ran through the frontage tiendas, a patio house and the Journey. |
| **Flutter is a function of the clock, harder on the hour:** amplitude 0.16 + 0.10 × gust while the event runs. Gompa later added a speed slider whose phase accumulates elapsed time, so that a speed change does not jump. | Phase from the wall clock (HOWTO T2: no accumulated state), amplitude 0.16 at rest. **The wave follows the catrina:** during the promenade each string's amplitude rises by up to 0.10 with her nearness to it, and each string's `u` runs in the direction she walks past it, so the wave travels with her. Both are pure functions of the clock. A speed slider would need Gompa's accumulated phase, so it is not proposed (open question 15). |

**The shape mix.** All year: square papel picado sheets, eight designs, on five strings. In the Independence window (15 Sep 18:00 to 16 Sep 23:59, a candidate), the outer pair along the square swaps to **triangular pennants as bunting** in green, white and red (Gompa's pennant shape: one triangle a flag); the inner pair and the portal string stay papel picado. The "no strings across the held view" decision stands: the flag work offers no cheaper way to cross the view without covering the arches.

**Reusing code.** The string builder (cord and sag, jitter with its bounds and bisection, the UVs for the deformer and the texture, pennants) and the strip helpers (tatters, index encoding, colour banks, the DPLT table) are the shared cloth module, [`docs/howto/cuckoo-clock-village/cloth/`](../howto/cuckoo-clock-village/cloth/README.md): `cloth_strings.py` and `cloth_texture.py`, with every level number a parameter. This level imports it (the spikes' [scene.py](../../wflevels/mexican_cuckoo_village/spikes/scene.py) already does) and never copies it or imports from Gompa's directory. Gompa's `flags.py` and `flagtex.py` call the same module, proved by a byte-identical rebuild of its standalone level (2026‑12‑12; open question 16).

## Settings

One `MexicanVillageSettings` holder on the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level) (pre-approved), ending with `@include global_settings.inc`, opened by holding OK for one second.

**Both versions share it (2026‑12‑13).** One holder type, one field list, one set of defaults: each level places its own instance, and the instance's `Editor Label` (an object property, not part of the type, per the [level guide](../level-building.md#labels-for-runtime-editable-objects)) names the version, so the About sheet's **Name** reads Marigold Plaza in A and B's display name in B. Each level keeps its own `VERSION` constant and its own About artwork (each version's own dusk image when Codex paints them), and its own phone capabilities asset, which the recipe keys by level id. **No field differs:** B was designed to 35 sites so the Houses slider's range (0 to 35, default 18, part of the type) serves both; Fountain, Papel picado and the rest act on the shared square. Two things differ in what a field does, not in the field: Seasonal events in B leaves out the lake candles if Will agrees (question 26), and A's island candles follow Candle glow. The laps per quarter (B's longer Journey, question 24) is a level constant, not a setting. The form replicas below hold for both versions.

| Setting | Values | Default | Purpose |
|---|---|---|---|
| Camera motion | Journey / Still | Journey | HOWTO standard |
| Time of day | Local clock / Dawn / Day / Dusk / Night | Local clock | Concept's preview override; the light only, never the hands or the show (the one departure from T1) |
| Parade | On / Off | On | Off keeps the troupe resting and the animal still calling the count, so the hour stays readable |
| Marigold density | Full / Reduced / Off | Full | Concept; its own cost |
| Candle glow | On / Off | On | Concept: glow and flicker together |
| Window lights | On / Off | On | HOWTO standard |
| Fountain | On / Off | On | Concept |
| Papel picado | On / Off | On | Proposed here, so the deformer's cost can be measured on its own |
| Houses | slider 0 to 35, live | 18 | HOWTO standard; the maximum is every designed site |
| Seasonal events | On / Off | On | HOWTO standard for a village of a real place |
| Numerals | Roman / Arabic | Roman | Live radio setting after the [Yule Lads' Cove pattern](../howto/cuckoo-clock-village/numerals-and-dial.md#the-numerals-setting-optional), so the Roman against 24-hour question costs nothing to leave open (Will, 2026‑12‑12: "dunno, make it a level setting"). Arabic is the 24-hour rings `00` to `23`; the field is appended after the existing ones, its radio order equals the module's `STYLES` order, and the director reads it with `property@`. **The numerals become geometry, not texture:** Yule Lads' Cove has no dial texture, its labels are flat stroke meshes (two triangles a stroke, no font), and each style has its own ring actors, one ring of one style showing, so draws do not change. A live switch cannot work on numerals baked into the Codex dial page, so the dial page stays **blank** and both styles are stroke rings over it (the sub-HOWTO's geometry route, the German village's 00–11 and 12–23 rings for Arabic). This replaces the composited-numerals plan; the baked variant is kept only if the strokes read badly at dial size |
| Sound | On / Off | not in the holder until original or licensed audio exists | Off until then; no looped music or speech; short original cues only (a call per count, at most a short phrase per solo); mariachi tunes only with a recorded licence |
| Show framerate | On / Off | the global Display sheet | global |
| About | read-only sheet, last after Display: Name, Version, Artwork | n/a | HOWTO standard for every new village (Will, 2026‑12‑12). **Name** is the holder's `Editor Label` (Marigold Plaza); **Version** is a `VERSION` constant in the level's generator, `1.0.0` to start and bumped whenever the level changes; **Artwork** is a 256 × 144 thumbnail of the concept art, cut by `scripts/about_art.py` and stored in the level's own chunks, never as a loose file. Appended after `global_settings.inc`, so no field id moves. Worked example: [Cloudgate Gompa's About sheet](2026-12-12-gompa-about-sheet.md) |

[![Level Settings form replica, Houses focused](2026-12-12-mexican-cuckoo-village/settings.png)](2026-12-12-mexican-cuckoo-village/settings.html)

[![Level Settings form replica, Seasonal events focused](2026-12-12-mexican-cuckoo-village/settings-seasonal.png)](2026-12-12-mexican-cuckoo-village/settings-seasonal.html)

[![Level Settings form replica, About sheet](2026-12-12-mexican-cuckoo-village/settings-about.png)](2026-12-12-mexican-cuckoo-village/settings-about.html)

**The About artwork.** The thumbnail above is cut from the [dusk concept painting](2026-12-12-mexican-cuckoo-village/concept.html), the only art that exists. That painting shows things this village must not (crosses on the towers, the hillside chapel, the crowd), so it is a stand-in: when Codex paints the settled-layout dusk image (open question 11, decided), that image replaces it and the mockup is rebuilt. Like Gompa's card, the rows are plain read-only rows with no padlock (the HOWTO now says so too). Open question 17, decided.

**Seasonal events** (the three that are built: sources read 2027‑01‑02; the other two candidates, unverified), each a pure function of the local date and clock. The table is in the shared season calendar's form ([Seasonal events](../howto/cuckoo-clock-village/seasonal-events.md#the-event-table), module [`season_calendar.py`](../howto/cuckoo-clock-village/seasonal-events/season_calendar.py), 2026‑12‑18): each window is half-open in local time, from its start up to, not including, its end, so "2 Nov 23:59" is written as up to 3 Nov 00:00. **Status** stays `candidate, unverified` until someone reads the source and records what it says. Read 2027‑01‑02: UNESCO puts Día de Muertos at the end of October to the beginning of November, and México Desconocido puts Pátzcuaro’s on 1 and 2 November; México Desconocido has the 16 September parade following the ceremony of the Grito; Mexico News Daily gives the posadas as 16 to 24 December, with seven-pointed star piñatas. Expansión’s two pages did not load and are not used. **Cells** are the visibility mailboxes each event shows (and, for a swap, hides); the level has none for seasonal sets yet, so they are assigned when Phase 5 builds the sets.

| Event | Window, local date (half-open) | What the village shows | Source | Status | Cells | Region |
|---|---|---|---|---|---|---|
| Día de Muertos | `Annual((10, 31), (11, 3))`: 31 Oct 00:00 up to 3 Nov 00:00 | Ofrenda tables beside the square (patterned frames, no faces, no religious images), a marigold-petal path from the stair to the square, more candles, lake candles at night | [UNESCO](https://ich.unesco.org/en/RL/indigenous-festivity-dedicated-to-the-dead-00054); Michoacán 1 and 2 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/dia-de-muertos-patzcuaro.html)); Oaxaca's 2026 programme 26 Oct to 3 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/oaxaca-fiesta-dia-de-muertos.html)) | source read | 754 shows the ofrendas and the petal path | both |
| Independence (the Grito) | `Annual((9, 15, 18, 0), (9, 17))`: 15 Sep 18:00 up to 17 Sep 00:00 | Green, white and red bunting and lanterns; no flag or coat of arms | [México Desconocido](https://www.mexicodesconocido.com.mx/desfile-del-16-de-septiembre-2025.html) | source read | 750 shows the bunting, 749 hides the outer strings | both |
| The posadas season | `Annual((12, 16), (12, 25))`: 16 Dec 00:00 up to 25 Dec 00:00 | Paper lanterns and one piñata over the square; no procession, no nativity figures (a religious observance) | [Mexico News Daily](https://mexiconewsdaily.com/culture/primer-why-do-mexicans-celebrate-posadas), [Expansión](https://expansion.mx/tendencias/2024/12/06/cuando-inician-las-posadas-navidenas-en-mexico) | source read | 755 shows the lanterns and the piñata | both |
| Noche de Rábanos | `Annual((12, 23), (12, 24))`: 23 Dec | Carved-radish stalls on the square | [México Desconocido](https://www.mexicodesconocido.com.mx/noche-de-rabanos-oaxaca-tradicion-diciembre.html), [Visit Mexico](https://visitmexico.com/en/actividad/832/-) | candidate, unverified; not built (Oaxaca only, question 9) | none | B only |
| Guelaguetza | `Movable(guelaguetza)`: the two Mondays after 16 July (a week later when the first falls on 18 July), each a whole day | Banners and garlands; no dancers copied without the review's advice | [Mexican embassy to the Holy See](https://embamex.sre.gob.mx/vaticano/index.php/noticias/771-la-guelaguetza) | candidate, unverified; not built (Oaxaca only, question 9) | none | B only |

The level's own table is `SEASONAL_EVENTS` in [marigold_life.py](../../wflevels/marigold_common/marigold_life.py), in the module's `Event` form. The VM test runs the director on every day of a common and of a leap year and round each window's edges.

`hides=` makes the bunting a swap for the outer papel picado strings, as the [module's example](../howto/cuckoo-clock-village/seasonal-events/event_tables.py) has it; if the bunting is hung beside the strings instead, drop `hides`. Noche de Rábanos and the Guelaguetza are not in the level's table: they belong to region B, which was set aside.

**The year-round question.** The concept makes the village a Día de Muertos scene every day. My proposal: the troupe, the hour animal, marigold planters, papel picado and candles are the look all year (clockwork figures in a folk-art tradition), but the **ofrendas appear only in the Día de Muertos window**, because an ofrenda commemorates real people at a particular time. With Seasonal events Off they never appear. Open question 3.

```mermaid
flowchart TD
    S{Seasonal events} -->|Off| P[Plain village:<br/>troupe, hour animal, marigolds,<br/>papel picado, candles]
    S -->|On| Dt[Local date]
    Dt -->|31 Oct to 2 Nov| M[Día de Muertos set:<br/>ofrendas, petal path, more candles]
    Dt -->|15 to 16 Sep| I[Independence bunting]
    Dt -->|16 to 24 Dec| Po[Lanterns and a piñata]
    Dt -->|any other day| P
```

## Models and texture maps

**Scope of Codex (HOWTO, "Codex renders every raster 2D image").** Every raster image in this village is rendered by Codex from prompts Claude writes: the 28 texture maps below, the concept painting and the three images still to paint (question 11), the sky panorama, the dial's blank face, the loading art, and the About thumbnail's source image. Numerals and other text are composited by script, and the About thumbnail, the re-cut papel picado strip and any resize are scripted crops of Codex's originals. The plan's drawings and 3D mockups are scripted from `layout.json`, not Codex's.

**1. Model catalogue.** Triangle counts are **estimates for planning, not measurements**; the grey-box level's export counts them.

| Model or kit piece | Count at maximum | Triangles each (estimate) | Texture pages |
|---|---|---|---|
| House (casa, casona, tienda, patio house): walls, gable roof with eaves, door, windows, sills | 35 | about 120 | `plaster-*`, `roof-tiles`, `doors-windows`, `stone-cantera`, `timber` |
| Portal frontage: piers and roof | 2 | about 90 | `stone-cantera`, `roof-tiles` |
| Clock house: walls, gable, two cupolas, portal of five arches, door | 1 | about 600 | `plaster-terracotta`, `stone-cantera`, `roof-tiles`, `timber` |
| Dial, ring, two hands, day-night aperture | 1 | about 150 | `dial-face` (a blank dial; the numerals are stroke geometry, see Settings), `clock-parts` |
| Hatch doors | 2 leaves | 12 | `timber` |
| Xoloitzcuintli (or the hummingbird) | 1 | about 400 (250) | `xolo` (`hummingbird`) |
| Guitarist, violinist, trumpeter | 3 | about 700 | `mariachi`, `instruments` |
| Catrina dancer, two skirt shapes | 1 | about 900 | `catrina` |
| Fountain: basin, column, bowl, water sheets | 1 | about 200 | `stone-cantera`, `water` |
| Ground, square and hillside tiles | 1 | about 800 | `cobbles`, `earth`, `hill-grass` |
| Lake, dock, canoe | 1 | about 70 | `water`, `timber` |
| Candle stair | 1 | about 240 | `stone-cantera` |
| Lookout and bandstand | 1 | about 200 | `stone-cantera`, `roof-tiles` |
| Marigold mounds and planters | about 12 | about 40 | `marigold-mass`, `flowers` |
| Flower cards (bougainvillea, pots) | about 20 | 4 | `flowers` |
| Papel picado strings (the fin deformer, one mesh a string) | 5 all year (126 sheets); 2 pennant strings swap in for the Independence set (58 pennants) | 4 a sheet (1 × 2 quads), 1 a pennant, double-sided | `papel-picado-strip`, `pennants-tricolour` |
| Candles, two flame shapes, halos | about 60 | 18 | `candles` |
| Ofrendas (seasonal) | 2 | about 150 | `ofrenda`, `candles`, `marigold-mass` |
| Skydome (day, twilight, night) | 3 | about 256 | `sky-panorama` |
| Lanterns and balconies (flat colour) | about 30 | about 20 | none |
| *A only:* island landmark: mound, landing, 3 casas (the house kit), 2 more canoes | 1 | about 460 | `earth`, `hill-grass`, `timber`, the house pages |
| *A only:* island candles, one cluster (one mesh per role, so 4 draws) | 20 | 18 | `candles` |
| *B only:* island ground on a 2 m grid, the quay wall and the terrace walls under the hill houses | 1 | about 1 800 (replaces A's ground, about 800) | `earth`, `hill-grass`, `cobbles`, `stone-cantera` |
| *B only:* the lake (one face, water standard 1), two docks, six canoes | 1 | about 120 | `water`, `timber` |
| *B only:* a second candle stair and a second lookout (the same kit pieces) | 1 each | about 240 and 200 | `stone-cantera`, `roof-tiles` |

The estimates add to about 14 100 triangles at maximum (the strings now count their 126 sheets), inside the starting cap under [Cost and budget](#cost-and-budget). **With the two versions (estimates, 2026‑12‑13):** A with its island about 14 900; B about 15 600 (its ground and second stair and lookout, without A's lake corner and island). Both are just over the starting cap of about 14 000, which Phase 1's baseline (1 107 triangles in view at 59.24 fps) suggests is not the limit; each version's grey-box measures its own.

**2. Texture pages.** A one-room level keeps every texture in its perm page. textile-rs doubles that page from its starting size up to 4096 × 4096 until everything fits, and a level may ask for more within the device's limit ([textile-rs](../../wftools/textile-rs/src/main.rs)); the engine's default perm slot is 2048 × 2048, the 16 MiB per-level budget chosen on 2026‑12‑04 ([level guide](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)). Will, 2026‑12‑12: "this would be the only thing running. we should use all vram we can but still fit on cast1". So **the budget is the largest page that still fits on cast1, found by measurement**, and 2048 × 2048 is the starting point, not a limit. Measured so far: cast1 reports `GL_MAX_TEXTURE_SIZE` 16383 and kept four 2048 × 2048 pages with no GL error, stopped by the probe's own memory cap rather than the GPU ([perm-vram plan](2026-12-04-single-room-levels-use-perm-vram.md#measured-on-cast1-2026-12-04)). Nothing here claims more than that. The allocation below starts inside 2048 × 2048 (59 of 64 cells of 256 × 256; the hummingbird takes the xolo's cell if chosen), and is planned so that the same maps re-cook into a larger page without any change of UVs or names: materials name their source maps, and only the pack script's cell sizes change.

| Perm page | GPU memory (RGBA8) | Cells of 256 × 256 | What this village's maps get |
|---|---|---|---|
| **2048 × 2048** (start) | 16 MiB | 64 (59 used) | tiling maps 256²; the nine 2 × 2 sheets 512² (each part 256²); dial 512²; sky 768 × 256; papel picado strip 1024 × 128 (128² a design); pennants 512 × 128 |
| 2048 × 4096 | 32 MiB | 128 (125 used) | tiling maps 512², so plaster, tile and stone at twice the detail; dial 1024²; sky 1536 × 512; papel picado 2048 × 256 (256² a design); the sheets unchanged |
| 4096 × 4096 | 64 MiB | 256 (240 used) | as above, plus the sheets at 1024² (each part 512², near the generated 627 px) and pennants 1024 × 256; room for more unique plaster and tile variants, which would need more Codex maps |

The palette comes from the concept painting, **measured by the [palette study](2026-12-12-mexican-cuckoo-village/palette-study/palette-study.html)** (weighted k-means in OKLab; `palette.json` and `palette.gpl` in the bundle): terracotta `#9a4532` (15.0 %), coral `#bf6958` (15.0 %), oxblood `#643633` (14.8 %), deep brown `#411f16` (11.3 %), marigold `#eb8739` (7.9 %), cream `#facaa1` (7.1 %), sand `#df9d8d` (7.0 %), mauve `#76656c` (6.5 %), magenta `#b96eba` (5.9 %), violet `#7058c4` (4.9 %), ink brown `#1a0808` (3.6 %) and dusk blue `#82a0a4` (0.9 %). **Will, 2026‑12‑13: "use measured colors".** This replaces the first guesses (marigold `#f29a1d`, magenta `#c2337a`, turquoise `#3aa0c8`, plum `#453943`): the painting's marigold is a hotter orange, its magenta lighter and pinker, it holds almost no turquoise (only the pale dusk blue) and its darkest tones are browns, not plum. Contrast for what the level must read, on the measured colours: dial ink on cream 9.79, hands on cream 6.63, marigold on ink brown 7.45, cream on ink brown 12.98; **weak pairs to fix on paper**: violet on cream 3.61 (papel picado on plaster), marigold on violet 2.08 (mounds against the dusk sky) and dusk blue on terracotta 2.30 (door and shutter accents). Checked against the generated texture pages (`palette_study.py --check`, mean OKLab distance to the nearest measured colour): most sit at 0.03 to 0.07; the **off-palette pages are `plaster-cobalt` (0.109), `sky-panorama` (0.112), `flowers`, `hummingbird`, `xolo`, `clock-parts` and `candles` (0.10 to 0.14, mostly the black transparent key)**, and `plaster-cobalt` is the clearest: the painting has no cobalt. Pure black is the engine's transparent key ([FAQ](../level-design-troubleshooting.md#texture-colour-disappears-in-game-transparent-key-0x0000)): cutout sheets use it deliberately, and the pack script lifts it to near-black on opaque maps.

| Map | Page | Source size (px) | Engine cell (px) | Tiles | UV grid | Palette | Used by | Prompt |
|---|---|---|---|---|---|---|---|---|
| ![plaster-terracotta](2026-12-12-mexican-cuckoo-village/tex/plaster-terracotta.png) | `plaster-terracotta` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | terracotta #a44834 | houses (casa, casona), clock house walls | [prompt](../../wflevels/marigold_common/textures/prompts/plaster-terracotta.txt) |
| ![plaster-ochre](2026-12-12-mexican-cuckoo-village/tex/plaster-ochre.png) | `plaster-ochre` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | ochre, sand #d99b76 | houses, tiendas | [prompt](../../wflevels/marigold_common/textures/prompts/plaster-ochre.txt) |
| ![plaster-cobalt](2026-12-12-mexican-cuckoo-village/tex/plaster-cobalt.png) | `plaster-cobalt` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cobalt, violet #635a94 | houses | [prompt](../../wflevels/marigold_common/textures/prompts/plaster-cobalt.txt) |
| ![plaster-rose](2026-12-12-mexican-cuckoo-village/tex/plaster-rose.png) | `plaster-rose` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | rose, coral #e18058 | houses, tiendas | [prompt](../../wflevels/marigold_common/textures/prompts/plaster-rose.txt) |
| ![plaster-turquoise](2026-12-12-mexican-cuckoo-village/tex/plaster-turquoise.png) | `plaster-turquoise` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | turquoise #3aa0c8 | houses, lookout | [prompt](../../wflevels/marigold_common/textures/prompts/plaster-turquoise.txt) |
| ![stone-cantera](2026-12-12-mexican-cuckoo-village/tex/stone-cantera.png) | `stone-cantera` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cream #f1c397 | arches, piers, portales, steps, stair, fountain, lookout, window surrounds | [prompt](../../wflevels/marigold_common/textures/prompts/stone-cantera.txt) |
| ![roof-tiles](2026-12-12-mexican-cuckoo-village/tex/roof-tiles.png) | `roof-tiles` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | terracotta, oxblood #6f3228 | every roof, cupolas, portal roofs | [prompt](../../wflevels/marigold_common/textures/prompts/roof-tiles.txt) |
| ![cobbles](2026-12-12-mexican-cuckoo-village/tex/cobbles.png) | `cobbles` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cream, sand | the square | [prompt](../../wflevels/marigold_common/textures/prompts/cobbles.txt) |
| ![earth](2026-12-12-mexican-cuckoo-village/tex/earth.png) | `earth` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | oxblood, sand | lanes, ground | [prompt](../../wflevels/marigold_common/textures/prompts/earth.txt) |
| ![hill-grass](2026-12-12-mexican-cuckoo-village/tex/hill-grass.png) | `hill-grass` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | dry gold-green | the hillside | [prompt](../../wflevels/marigold_common/textures/prompts/hill-grass.txt) |
| ![timber](2026-12-12-mexican-cuckoo-village/tex/timber.png) | `timber` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | brown, faded turquoise | doors, hatch doors, dock, canoe, balconies | [prompt](../../wflevels/marigold_common/textures/prompts/timber.txt) |
| ![marigold-mass](2026-12-12-mexican-cuckoo-village/tex/marigold-mass.png) | `marigold-mass` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | marigold #f29a1d | marigold mounds and planters, ofrenda arches, petal path | [prompt](../../wflevels/marigold_common/textures/prompts/marigold-mass.txt) |
| ![water](2026-12-12-mexican-cuckoo-village/tex/water.png) | `water` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | violet, teal | lake (one face), fountain sheets (moving layers, not scrolled UVs) | [prompt](../../wflevels/marigold_common/textures/prompts/water.txt) |
| ![doors-windows](2026-12-12-mexican-cuckoo-village/tex/doors-windows.png) | `doors-windows` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | timber, cream | every house: door, window unlit and lit (UV swap), shop window | [prompt](../../wflevels/marigold_common/textures/prompts/doors-windows.txt) |
| ![flowers](2026-12-12-mexican-cuckoo-village/tex/flowers.png) | `flowers` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | magenta #c2337a, marigold | flower clusters on walls, balconies and pots (cutout cards) | [prompt](../../wflevels/marigold_common/textures/prompts/flowers.txt) |
| ![papel-picado](2026-12-12-mexican-cuckoo-village/tex/papel-picado.png) | `papel-picado` | 1254 × 1254 | source only | no | 4 x 2 sheet, black key (source only) | all accents | source of papel-picado-strip; not packed itself | [prompt](../../wflevels/marigold_common/textures/prompts/papel-picado.txt) |
| ![papel-picado-strip](2026-12-12-mexican-cuckoo-village/tex/papel-picado-strip.png) | `papel-picado-strip` | 2400 × 330 | 1024 × 128 | no | 1 x 8 strip: design by u, v = 0 cord to 1 tip; black = holes (alpha cutout) | all accents | papel picado strings: 5 strings, one coarse mesh each on the fin deformer (re-cut by slice_papel_picado.py) | re-cut from `papel-picado` by [slice_papel_picado.py](../../wflevels/marigold_common/textures/slice_papel_picado.py) |
| ![pennants-tricolour](2026-12-12-mexican-cuckoo-village/tex/pennants-tricolour.png) | `pennants-tricolour` | 2172 × 724 | 512 × 128 | no | 1 x 3 strip: panel by u, v = 0 hem (cord) to 1 tip | green, white, red | Independence bunting: 2 strings of triangular pennants (seasonal) | [prompt](../../wflevels/marigold_common/textures/prompts/pennants-tricolour.txt) |
| ![ofrenda](2026-12-12-mexican-cuckoo-village/tex/ofrenda.png) | `ofrenda` | 1024 × 1024 | 512 × 512 | no | 2 x 2 | cream, orange, purple | the seasonal ofrenda tables | [prompt](../../wflevels/marigold_common/textures/prompts/ofrenda.txt) |
| ![candles](2026-12-12-mexican-cuckoo-village/tex/candles.png) | `candles` | 1254 × 1254 | 512 × 512 | no | 2 x 2, black key | cream, gold | candles, the two flame shapes, glow halo | [prompt](../../wflevels/marigold_common/textures/prompts/candles.txt) |
| ![clock-parts](2026-12-12-mexican-cuckoo-village/tex/clock-parts.png) | `clock-parts` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | blue-black, gold | hour and minute hands, day-night aperture discs | [prompt](../../wflevels/marigold_common/textures/prompts/clock-parts.txt) |
| ![dial-face](2026-12-12-mexican-cuckoo-village/tex/dial-face.png) | `dial-face` | 1254 × 1254 | 512 × 512 | no | 1 x 1, numerals composited | cream, gold, marigold | the dial; Roman numerals composited by compose_dial.py are the fallback, the Numerals setting draws them as stroke geometry over the blank page | [prompt](../../wflevels/marigold_common/textures/prompts/dial-face.txt) |
| ![xolo](2026-12-12-mexican-cuckoo-village/tex/xolo.png) | `xolo` | 1254 × 1254 | 512 × 512 | no | 2 x 2, black key | slate grey, marigold | the Xoloitzcuintli (default hour animal) | [prompt](../../wflevels/marigold_common/textures/prompts/xolo.txt) |
| ![hummingbird](2026-12-12-mexican-cuckoo-village/tex/hummingbird.png) | `hummingbird` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | emerald, magenta | the hummingbird (bird alternative; takes the xolo cell if chosen) | [prompt](../../wflevels/marigold_common/textures/prompts/hummingbird.txt) |
| ![mariachi](2026-12-12-mexican-cuckoo-village/tex/mariachi.png) | `mariachi` | 1024 × 1024 | 512 × 512 | no | 2 x 2 | black, silver, bone | guitarist, violinist, trumpeter | [prompt](../../wflevels/marigold_common/textures/prompts/mariachi.txt) |
| ![catrina](2026-12-12-mexican-cuckoo-village/tex/catrina.png) | `catrina` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | magenta, purple, bone | the catrina dancer | [prompt](../../wflevels/marigold_common/textures/prompts/catrina.txt) |
| ![instruments](2026-12-12-mexican-cuckoo-village/tex/instruments.png) | `instruments` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | honey wood, brass | guitar, violin, trumpet | [prompt](../../wflevels/marigold_common/textures/prompts/instruments.txt) |
| ![sky-panorama](2026-12-12-mexican-cuckoo-village/tex/sky-panorama.png) | `sky-panorama` | 1536 × 1024 | 768 × 256 | no | panorama, 3:1 band | warm sky, pine, blue cones | the skydome (day; night and twilight tinted from it by sky_dome.py) | [prompt](../../wflevels/marigold_common/textures/prompts/sky-panorama.txt) |

**3. Generated.** Every map was rendered by Codex's built-in image generator (`codex exec -m gpt-6.1-terra`, high effort) from a prompt I wrote, by [run_codex.py](../../wflevels/marigold_common/textures/run_codex.py), with a crop of the concept painting that leaves out its crosses, portraits and dog attached as the palette reference. Prompts: [textures/prompts/](../../wflevels/marigold_common/textures/prompts/), one per page plus [_common.txt](../../wflevels/marigold_common/textures/prompts/_common.txt) (art direction only). Full-resolution PNGs: [textures/src/](../../wflevels/marigold_common/textures/src/). Provenance (tool, model, date, prompt, SHA-256 of the raw output and of the committed file): [PROVENANCE.md](../../wflevels/marigold_common/textures/PROVENANCE.md). The dial's numerals are composited by [compose_dial.py](../../wflevels/marigold_common/textures/compose_dial.py). The engine pages are packed later, by the level's pack script, from [catalogue.py](../../wflevels/marigold_common/textures/catalogue.py). A map is accepted for the level only after a cooked engine capture shows it on the right faces, the right way up ([atlas notes](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)).

**Checked by eye, and redone.** I looked at every map at full size, tiled each repeating map 2 × 2 to look at its seams, and measured each wrap edge against the image's own pixel-to-pixel change. Five failed and were redone the same day, one at a time:

- `plaster-rose` came back **byte-identical to `plaster-turquoise`**: with four Codex jobs in parallel, one job copied another job's image. `run_codex.py` now refuses an image identical to another map's and defaults to one job.
- `doors-windows`: the lit and unlit windows had different shapes (one arched, one rectangular), so a UV swap could not turn the lights on; the prompt now names one identical rectangular window.
- `sky-panorama`: a dusk sky, mirror-symmetric, where the skydome needs a daylight panorama to tint night and twilight from; redone in midday daylight.
- `marigold-mass` and `water`: visible wrap seams; redone with a stronger seamless-repeat instruction. The new marigold map tiles cleanly; the new water map still measures a faint vertical seam, which the pack script's tiling check (or a later redo) settles.

**After Will's flag review (2026‑12‑12):** `papel-picado` failed the Gompa UV rule (a 4 × 2 grid, where the deformer needs one row of full-height designs) and was **re-cut by script, not regenerated**; the pennants needed a textured cloth of their own under the Gompa review's rule, so **one new map**, `pennants-tricolour`, was generated (Codex's allowance was low, so no other map was redone). As a source image it is one strip of three colours, but each pennant samples one panel only, so no flag design appears in the level.

Accepted with notes: `plaster-terracotta` is busier than real lime plaster (grey blotches where it shows chips); `cobbles` and `earth` carry candy-coloured stones, in keeping with the painting's palette; the sky's left and right edges are joined by `sky_dome.py`, as for every village. The hummingbird and the Xoloitzcuintli are both original and friendly; the catrina and mariachi faces are original calavera designs; the ofrenda frames hold flowers. Committed size: 29 PNGs in `textures/src/`, 28.1 MB: 27 generated maps, the composited dial and the re-cut papel picado strip, each a 256-colour palettized PNG at its generated resolution (the sky full colour). They live with the level, not the plan, because the level's pack script reads them; the plan bundle holds only the 128-pixel thumbnails.

**4. Catalogue.** The thumbnails above are 128-pixel, 64-colour previews in the bundle's `tex/`; the contact sheet is [textures.html](2026-12-12-mexican-cuckoo-village/textures.html).

[![Contact sheet of every generated texture map](2026-12-12-mexican-cuckoo-village/textures.png)](2026-12-12-mexican-cuckoo-village/textures.html)

**5. Respect.** No map shows a real portrait, a photograph, religious artwork or a cross; the ofrenda frames hold flowers only; the calavera faces are original and friendly; nothing copies the painting's figures. Each was checked by eye (below the table).

## Mockups

All are self-contained 1440 × 900 pages with a same-basename PNG, rendered by `render_pngs.sh` and looked at. The 3D views are drawn live in the page by [scene3d.js](2026-12-12-mexican-cuckoo-village/scene3d.js) (after the Advent plan's renderer) from the inlined `layout.json`: flat blocks, 60° vertical field of view as the engine draws, **at maximum settings** (Houses 35, marigolds full, candles, papel picado, fountain, and the Día de Muertos ofrendas).

**Grey-box views**, each answering a different question:

| Angle | Camera | What to check | Found |
|---|---|---|---|
| [Held performance view](2026-12-12-mexican-cuckoo-village/greybox-performance.html) | the level's front eye (Still and every hold) | the dial at least 10 % (measured on the render: 12.9 %), the hatch, the four arches and the promenade loop all clear | papel picado strung across the square hid the arches and performers; the strings now run along its sides |
| [Market street](2026-12-12-mexican-cuckoo-village/greybox-market-street.html) | Journey keyframe under the west portal | the west frontage reads as one arcade, the square and fountain beyond, nothing at the near plane | reads as intended; the near string overhead is 2.4 m above the eye |
| [High oblique](2026-12-12-mexican-cuckoo-village/greybox-oblique.html) | a review camera outside the footprint, never used by the level | all 35 houses, scattered; the two frontages; the stair and lookout; no gap at the footprint's edge | the count reads as a village round the square and up the hill |
| [The lookout](2026-12-12-mexican-cuckoo-village/greybox-hillside.html) | Journey keyframe at the top of the hillside path, above the east frontage | the square, the promenade loop and the dial from the east hillside | 81 % of the square, the whole loop and the dial in view (question 13 decided for the hillside east of the square; the first proposal's lookout, behind the clock house, saw 6 % and the dial faced away: [Phase 0 results](#5-the-lookout-open-question-13-proposed-against-the-alternative)) |

[![Grey-box, held performance view](2026-12-12-mexican-cuckoo-village/greybox-performance.png)](2026-12-12-mexican-cuckoo-village/greybox-performance.html)

[![Grey-box, Journey keyframe: market street](2026-12-12-mexican-cuckoo-village/greybox-market-street.png)](2026-12-12-mexican-cuckoo-village/greybox-market-street.html)

[![Grey-box, high oblique of the whole footprint](2026-12-12-mexican-cuckoo-village/greybox-oblique.png)](2026-12-12-mexican-cuckoo-village/greybox-oblique.html)

[![Grey-box, the lookout on the hillside path](2026-12-12-mexican-cuckoo-village/greybox-hillside.png)](2026-12-12-mexican-cuckoo-village/greybox-hillside.html)

**Wireframe views** of the same scene: [performance view](2026-12-12-mexican-cuckoo-village/wireframe-performance.html) and [oblique](2026-12-12-mexican-cuckoo-village/wireframe-oblique.html) (dial in gold, figures and animal in pink, ground in blue).

[![Wireframe, held performance view](2026-12-12-mexican-cuckoo-village/wireframe-performance.png)](2026-12-12-mexican-cuckoo-village/wireframe-performance.html)

[![Wireframe, high oblique](2026-12-12-mexican-cuckoo-village/wireframe-oblique.png)](2026-12-12-mexican-cuckoo-village/wireframe-oblique.html)

**Version A's island landmark** (2026‑12‑13) shows in the overhead plan, the Houses drawing, the high oblique and the lookout (at the left, 42 m away), and in one more grey-box page, [the lakeshore looking west](2026-12-12-mexican-cuckoo-village/greybox-island.html) (under [Version A: the island landmark](#version-a-the-island-landmark)). The front elevations are unchanged: the island is outside the held view.

**Version B** (2026‑12‑13), the same renderer reading `layout_island.json` (the island's ground as a 2 m heightfield, the lake out to the horizon, the quay as a wall):

| Angle | Camera | What to check | Found |
|---|---|---|---|
| [Held performance view](2026-12-12-mexican-cuckoo-village/island-greybox-performance.html) ([wireframe](2026-12-12-mexican-cuckoo-village/island-wireframe-performance.html)) | the level's front eye, the same as A's | the dial 12.9 %, the hatch, arches and loop as in A; the hill behind; the lake | **Defect, fixed:** with the summit centred behind the clock house, its lookout stood on the clock house's roofline and read as a lantern on the clock house, and the summit's tip poked over the ridge; the summit moved west (x = −18). The lake shows only at the frame's two edges |
| [Landing](2026-12-12-mexican-cuckoo-village/island-greybox-landing.html) | Journey stop over the water south-west of the quay | the landing, the quay wall, the square and clock house from the water; nothing at the near plane | **Defect, fixed:** the first stop (2 m over the quay's edge) looked past the landing and showed no water; moved 4 m further out and turned |
| [High oblique](2026-12-12-mexican-cuckoo-village/island-greybox-oblique.html) ([wireframe](2026-12-12-mexican-cuckoo-village/island-wireframe-oblique.html)) | a review camera, never used by the level | all 35 houses, the hill, both stairs and lookouts, docks and boats, water all round | reads as a hill town on an island; the north-east is flat ground, the hill west and the hillside east, so the island reads as two rises with a saddle, not one cone (a choice for Will to see; a single cone would put the summit back behind the clock house) |
| [Back lane, up the summit stair](2026-12-12-mexican-cuckoo-village/island-greybox-stair.html) | Journey stop behind the clock house | the stair between the houses up to the summit lookout | the steps on the steep hill float as separate slabs in the mockup (a drawing limit; the level builds flights and landings); the two nearest houses fill both edges of the frame |

[![Version B grey-box, held performance view](2026-12-12-mexican-cuckoo-village/island-greybox-performance.png)](2026-12-12-mexican-cuckoo-village/island-greybox-performance.html)

[![Version B grey-box, the landing from the water](2026-12-12-mexican-cuckoo-village/island-greybox-landing.png)](2026-12-12-mexican-cuckoo-village/island-greybox-landing.html)

[![Version B grey-box, high oblique of the whole island](2026-12-12-mexican-cuckoo-village/island-greybox-oblique.png)](2026-12-12-mexican-cuckoo-village/island-greybox-oblique.html)

[![Version B grey-box, the back lane looking up the summit stair](2026-12-12-mexican-cuckoo-village/island-greybox-stair.png)](2026-12-12-mexican-cuckoo-village/island-greybox-stair.html)

[![Version B wireframe, held performance view](2026-12-12-mexican-cuckoo-village/island-wireframe-performance.png)](2026-12-12-mexican-cuckoo-village/island-wireframe-performance.html)

[![Version B wireframe, high oblique](2026-12-12-mexican-cuckoo-village/island-wireframe-oblique.png)](2026-12-12-mexican-cuckoo-village/island-wireframe-oblique.html)

**Mockup renderer, found while drawing B:** the painter's sort hid the dial behind its own wall in oblique views (the wall's face is larger, so its centroid can sort nearer); the dial's parts now sort 0.8 m ahead. A's held view renders the same as before.

**Flat drawings** are under [Shape and camera](#shape-and-camera) (overhead plan, Houses at 12, 18 and 35) and [Time, dial and numerals](#time-dial-and-numerals) (day and night elevations); the bird alternative under [The cast](#the-cast); the settings form replicas under [Settings](#settings). **Day, dusk, night and performance art:** only the concept painting (dusk, performance) exists; day and night are the elevations, which are drawings, not art (open question 11).

**The bundle:** [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py) (numbers and checks, writes [layout.json](2026-12-12-mexican-cuckoo-village/layout.json)); [layout_data_island.py](2026-12-12-mexican-cuckoo-village/layout_data_island.py) (version B, writes [layout_island.json](2026-12-12-mexican-cuckoo-village/layout_island.json)); [build_mockups.py](2026-12-12-mexican-cuckoo-village/build_mockups.py) (drawings, forms, 3D pages); [build_catalogue.py](2026-12-12-mexican-cuckoo-village/build_catalogue.py) (thumbnails, contact sheet, the texture table); [concept.html](2026-12-12-mexican-cuckoo-village/concept.html). Rebuild: `task village:mockups -- docs/plans/2026-12-12-mexican-cuckoo-village` (both layout files, the pages, the PNGs, then `--shrink`, which since 2026‑12‑13 makes each mockup PNG over 120 KB a 256-colour PNG so none is over 512 KB); `python3 build_catalogue.py` in the bundle rebuilds the texture catalogue. **Bundle size:** 8.7 MB with the two versions, down from 9.6 MB at the start of the day, but still over the 8 MB limit; the palette study (1.4 MB) and the Phase 1 evidence (1.2 MB) are most of the rest.

## How it fits together

```mermaid
flowchart LR
    W[Local wall clock and date] --> T["timeline.py<br/>reference model"]
    W --> D[zForth director]
    T -.->|real-VM test compares| D
    D --> Dl[Dial, hands, aperture]
    D --> X[Hour animal and hatch]
    D --> Tr[Troupe and promenade]
    D --> Cm[Camera: Journey or Still]
    D --> Lt[Sky opacity 3051<br/>light colour 3048 to 3050]
    D --> Se[Seasonal sets by date]
```

```mermaid
flowchart LR
    O["MexicanVillageSettings<br/>holder actor"] -->|"property@ at run time"| D[zForth director]
    F1[TV form<br/>hold OK 1 s] --> O
    F2[Phone form<br/>capabilities asset] --> O
    D --> V[Visibility mailboxes:<br/>marigolds, candles, fountain,<br/>papel picado, houses, seasonal sets]
```

```mermaid
flowchart LR
    L["layout_data.py<br/>numbers and checks"] --> Dw[Drawings and 3D mockups]
    L --> G["Blender generator<br/>wflevels/mexican_cuckoo_village/"]
    P["textures/prompts"] --> Cx["codex exec<br/>image generator"] --> S["textures/src<br/>PROVENANCE.md"]
    S --> K["pack script<br/>cells from catalogue.py, numerals"] --> G
    G --> B["build.sh<br/>mexican_cuckoo_village-standalone.iff"]
    B --> M["clocks-menu.manifest<br/>appended at the end"]
    M --> A["task clocks-bundle<br/>task build-clocks-apk<br/>check-screensaver-apk-assets.py"]
    A --> Dv[Coordinator install and device tests]
```

## Lessons reused

| Element | Earlier village and write-up | What is reused | Assumed to carry over, untested here |
|---|---|---|---|
| Cloth on strings (papel picado, pennants) | Cloudgate Gompa: [prayer-flag spike](../investigations/2026-12-02-prayer-flag-spike.md), [jitter and texture](2026-12-03-prayer-flag-jitter-and-texture.md), [texture review](2026-12-05-gompa-texture-review-and-flags.md), [flags.py](../../wflevels/monastery_village/flags.py) | The mechanism (one coarse mesh a string on the fin deformer), the UV rule (`v` the tip weight, designs by `u`), the bounded jitter at 30 %, alpha-cutout holes, textured double-sided pennants, the clearance check, the amplitude-on-the-hour rule; the code, as the shared [cloth module](../howto/cuckoo-clock-village/cloth/README.md) both levels import | The CPU cost scaled by vertex count; the cut-outs' GPU cost at 29 % hole (that a turned actor flutters across its cord was checked in Phase 0) (see [Papel picado](#papel-picado-cloth-on-strings)) |
| Candle flicker | German village: [candle flicker, Option A](2026-11-22-cuckoo-village-candle-flicker.md) | Two flame shapes swapped by visibility at 2.3 and 3.7 revolutions a second, whole cycles in a minute | Its cost with about 60 candles and their glow halos |
| An effect behind its own setting, measured A/B/A | German village: [window-box flowers](2026-11-22-cuckoo-village-flowers.md); Gompa's [texture review](2026-12-05-gompa-texture-review-and-flags.md) | The method, for Marigold density, Candle glow, Fountain, Papel picado and Parade | none (a method) |
| Day and night, the skydome | The shared [day-night module](../howto/cuckoo-clock-village/day-night-and-sky/README.md) (`day_night.py`, which the German and Dutch villages, Yule Lads' Cove, Lantern Bridge and Cloudgate Gompa call since 2026‑12‑18) and the shared [sky_dome.py](../../wflevels/clock_common/sky_dome.py) | The module as code, not copied numbers: `daylight`, `warmth`, `sky`, `light_writes`, `window_lit`, `sky_forth`; the builder; draw only the layers each moment needs (Lantern Bridge's lesson) | That a lake-basin panorama joins its seam as the polder did |
| The clock first | Yule Lads' Cove and Cloudgate Gompa: `timeline.py`, director, real-VM test, room-bounds self-test | The pattern and its tests | none |
| Settings holder and phone asset | German and Iceland holders, the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level) | The fifteen-file recipe, pre-approved | none |
| Houses setting | German and Icelandic villages | Fixed placement order, whole houses added or removed | none |
| Cost on cast1 | Yule Lads' Cove's [cost section](2026-12-02-icelandic-cuckoo-village.md#cost-on-cast1-2026-12-11) | The one-level probe method and its numbers as a scale | That this village's GPU-side limits look like Yule Lads' Cove's |
| Texture budget | [Perm-vram plan](2026-12-04-single-room-levels-use-perm-vram.md#measured-on-cast1-2026-12-04) | Four 2048 × 2048 pages kept on cast1; `GL_MAX_TEXTURE_SIZE` 16383 | Anything beyond that, which is measured in Phase 0 |
| Codex texture maps | Gompa's [run_codex.py](../../wflevels/monastery_village/textures/run_codex.py); the Advent plan's "Textures (by Codex)" | The runner, adapted (stdin closed, one job, duplicates refused) and the numerals-by-script rule | none |
| Live 3D mockups | Advent's [scene3d.js](2026-12-01-advent-24-buildings/scene3d.js) | The painter's-algorithm approach, rewritten for this layout | none |
| Minified surfaces | Cloudgate Gompa's [30 fps investigation](../investigations/2026-12-12-gompa-30-fps-and-snow-summary.md) | The A/B/A mipmap method; the lesson that geometry was not the limit (19.98 fps off, 29.74 on) | That the cobbles, hillside and lake behave like Gompa's terraces on cast1 (see [Minified surfaces](#minified-surfaces)) |
| Load time in the pack | Yule Lads' Cove, A1 stored bundles ([HOWTO](../howto/cuckoo-clock-village.md#load-time-and-the-pack)) | The check before deploying | none |

## Cost and budget

**Nothing is measured yet.** Other levels' measurements are quoted for scale only.

- **Reference:** Yule Lads' Cove on cast1 measured a median of 40.6 to 47.0 fps, 9.9 to 11.6 ms of CPU a frame, 12 100 to 13 951 triangles and 113 to 130 draws ([its cost section](2026-12-02-icelandic-cuckoo-village.md#cost-on-cast1-2026-12-11)); the limit was on the GPU or presentation side. This village's risks are on that side too: candle halos, marigold masses, fountain sheets and the sky; and the Advent village found its textured ground cost frames on cast1 ([its finding](2026-12-01-advent-24-buildings.md#what-costs-the-frames-the-textured-ground-2026-12-03)).
- **Starting caps** (proposals, to be replaced by measurement): about 14 000 triangles and about 130 draws in any view at maximum settings; textures in a 2048 × 2048 perm page to start, then the largest page cast1 holds (see [Models and texture maps](#models-and-texture-maps); one step up, 2048 × 4096, is measured at grey-box time, and 4096 × 4096 is four times the starting 16 MiB).
- **Papel picado, from Gompa's measurements.** Carried over as assumptions: the spike's CPU cost of deformed strings, about +0.33 ms a frame for 240 flags of 1 × 2 quads in 12 strings, scaling with vertex count (126 sheets in 5 strings, so about +0.2 ms, an estimate); one draw a string; and Gompa's printed, torn flags at +0.07 ms over plain ones (the jitter plan's round 2). **Not carried over:** GPU time (the spike measured CPU only); the fragment cost of the cut-outs, since a papel picado sheet is 29 % hole against a tatter's 12 % at most, and on a tiled GPU a `discard` can cost early depth rejection; and screen size, since the side strings pass close to the front view, where the spike's flags were small. So the Papel picado On/Off setting is measured A/B/A on cast1 like the other effects, and the mesh stays coarse (1 × 2 quads a sheet), because cost follows vertex count.
- **Fountain and lake, revised (Phase 0, from the water and translucency sub-HOWTOs).** The engine has no UV-scroll mailbox, so nothing "scrolls": the fountain's sheets are layers of translucent geometry that slide down one spacing per period and wrap behind an opaque brink, and the lake is one opaque face under the land with glints 3 to 4.5 cm above it. Translucent triangles are sorted one by one by centroid depth, drawn without depth writes and never baked (the queue holds 8192 triangles and 64 states a frame), and interleaved layers break into many small batches: Gompa's waterfall cost about 170 draws more than without it, and its simplified 3 × 3 layout about 55 fewer than the original ([water.md, What it costs](../howto/cuckoo-clock-village/water.md#what-it-costs)). So the fountain's estimate changes from "about 200 triangles" to **the simplified layout's shape: 3 layers of 3 sheets over a basin, perhaps 100 to 200 triangles but tens of draws**, measured A/B/A on its own Fountain setting in Phase 5; the lake stays one face plus glints. The fountain is small on screen in the held view (right of the loop), so its fill is not the risk; its draws are. The Gompa smoke cards' fade pattern (mailbox 3051 fades material slot 0 only) is not copied.
- **Gate:** no steady 5 s window below 30 fps at the defaults, **at maximum settings (Houses 35, every effect on)**, and through the hour's show; 60 fps is the aim.
- **Two versions, each measured on its own (2026‑12‑13).** The gate, the starting caps and every A/B/A comparison apply to each level separately, at its own grey-box (B's Phase B1) and again dressed. **Measured so far, A only:** the Phase 1 baseline on cast1 (59.24 fps presented, CPU p50 3.22 ms, 1 107 triangles and 50 draws in view, PSS 46.2 MB, GL mtrack 14.0 MB), before the island landmark. **Not measured:** A with its island (an estimated 460 triangles more and, as one candle cluster, about 4 draws, seen only from the lookout and the lakeshore); and anything of B. What B is expected to cost more (estimates): its held view sees more houses (a sight line reaches 12 roofs against A's 7), so more draws at the hold; its ground is larger and sloped (about 1 800 triangles against A's 800) and its lake runs to the horizon, which makes the [Minified surfaces](#minified-surfaces) check matter more (the lake is one face, so magnified, but the hill's `hill-grass` and `earth` fill much of the held view beside the clock house); and a second lookout and stair. Its texture page is A's, so its texture memory is the same (about 47 MB, the Phase 0 re-cook).
- **Live comparison switches, per the pack HOWTO** ([Make performance comparisons controllable in the level](../howto/combine-levels-chooser-and-screensaver-launch.md#2-use-the-same-list-in-a-screensaver)): each independently investigated effect has its own live setting (Marigold density, Candle glow, Fountain, Papel picado, Parade, Houses), so one running APK compares on and off at a repeatable camera with the FPS overlay visible. Each comparison freezes the APK, device and resolution; records the date, lighting, other settings and warm-up; takes several timed windows before and after, excluding windows with the settings form open or a transition in progress; and records frame counts, window durations, draw counts and uploads, with ranges and any uncertainty. A moving-camera comparison or CPU time alone does not establish GPU cost. No baked APK per feature, and defaults unchanged. If a switch cannot act live, the limit is written down and the smallest engine change proposed for Will's permission.
- **How it is measured, at grey-box time:** the one-level probe method of the Yule Lads' Cove and Gompa plans (`--frame-profile`, coordinator `check` jobs of 100 s), then A/B/A on each effect's own setting (Marigold density, Candle glow, Fountain, Papel picado, Parade) and on the perm page size (2048 × 2048 against one step up, with memory read from the device) and on Houses 18 against 35, with FPS visible and the camera and the other settings held. The frame profile has no GPU timer, so overdraw is inferred from the switches; a GPU-timed capture ranks causes if they do not explain a shortfall.

### Minified surfaces

It applies here. Cloudgate Gompa's fixed view sat at 19.98 fps until its terrace and earth textures were sampled with mip levels (19.98, 29.74 and 19.97 fps off, on, off on cast1), and cutting geometry did not help (HOWTO, "Minified surfaces"). This village has the same kind of surfaces. The estimate below compares texel density with screen density: a tiling cell of 256 texels repeated every 2 m is 128 texels a metre; at 1080p with the engine's 60° view, a surface 15 m away facing the camera gets about 62 pixels a metre, and about a third of that at a grazing angle. Doubling the cells for a larger perm page doubles the minification.

| Surface | Seen from | Minified there? (estimate) | Mip and atlas risk | Phase 0 measurement |
|---|---|---|---|---|
| The square's cobbles | Held view, 9 to 22 m away at a grazing angle; Journey keyframes on and beside it | Yes: about 3 to 6 texels a pixel in the held view; about 1 close to the market-street keyframe | The surface most in view; neighbouring cells in the atlas bleed at low mips | Mipmapping off, on, off at the held view: presented FPS, frame pacing, GPU memory |
| Hillside grass and the candle stair | Held view, at the right edge 20 to 30 m away, grazing; the east hill lane and lookout keyframes close up | Yes, strongly in the held view (about 5 to 10); close up on the stair, about 1 | As above | The same runs, and one from the lookout keyframe |
| Roofs (tile) and the portales' roofs | Held view and the oblique Journey views, at a slant | Yes, about 2 to 4 | Tile courses moiré without mips | Covered by the held-view runs |
| Plaster walls | Held view, facing the camera 10 to 25 m away; the market street close | Yes, about 2 to 3 in the held view; not close up | Low: the plaster has little contrast | Covered by the held-view runs |
| The lake | Held view at the left edge and the lakeshore keyframe, grazing | Yes, strongly (about 5 to 10) if tiled; but the water standard makes it **one face** under the land, so its map spans the lake once and is magnified, not minified (Phase 0 note) | The engine has no UV scroll; water moves as geometry (glints, sliding layers) | The lakeshore keyframe, off and on |
| Papel picado (alpha cutout) | Held view, 9 to 20 m | Yes, about 2 to 3 | **Alpha cutout at lower mips:** the black holes blend with the cloth, so holes shrink or fringe grey; check edges with Mipmapping on | Close crops off and on, at the held view |

The HOWTO's added checks apply: compare presented FPS and frame pacing, not only appearance, in close and distant views; check atlas edges, alpha cutouts (the papel picado), the indexed palette and dynamic updates for bleed at low mips; and measure GPU memory apart from the level's engine arena. The engine's global Mipmapping setting is on by default; Phase 0 first confirms the backend on cast1 actually samples mips for this level's page, then runs the A/B/A in one build, as Gompa did.

## Build and gates

- **Directory:** `wflevels/mexican_cuckoo_village/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a `README.md`; `textures/` already holds the prompts, source maps, provenance and catalogue.
- **Order:** the [Implementation phases](#implementation-phases) below, after the HOWTO's Process.
- **Gates:** `python3 layout_data.py` prints "layout holds together" (passes now); the timeline self-test (every actor inside the room at random times); the real-VM test against `timeline.py`; the build's near-plane clearance along the whole route; a PC run with captures at the acceptance times; the texture-map engine capture; then device checks and the [load-time check](../howto/cuckoo-clock-village.md#load-time-and-the-pack).
- No engine change beyond the pre-approved settings holder without Will's permission.

## Implementation phases

Will, 2026‑12‑12: "let's divide the implementation of the new level into phases". The phases follow the HOWTO's Process (plan, spike what is risky, clock first, dress, verify on the PC, then devices and the pack), adjusted for what this plan found: the papel picado reuses Gompa's flag mechanism, the perm page is to be measured rather than assumed, and the hillside lookout cannot see the square, and the big tiled surfaces are minified, as Gompa's terraces were. Each phase ends at a gate, and Will reviews before the next starts. Agent runs are estimates from the Icelandic and Gompa villages, which needed one or two runs a phase; device time goes through the coordinator.

```mermaid
flowchart TD
    P0["Phase 0<br/>approval and risk spikes"] --> G0{"Will's answers;<br/>spikes measured on cast1"}
    G0 --> P1["Phase 1<br/>grey-box level"]
    P1 --> G1{"layout checks in the engine;<br/>cast1 baseline"}
    G1 --> P2["Phase 2<br/>the clock first"]
    P2 --> G2{"VM test: 0 mismatches;<br/>entry and jump tests"}
    G2 --> R1["Cultural review 1"]
    R1 --> P3["Phase 3<br/>the troupe"]
    P3 --> G3{"show captured:<br/>solos and hours"}
    G3 --> P4["Phase 4<br/>the village"]
    P4 --> G4{"Houses order;<br/>maps right way up in the engine"}
    G4 --> P5["Phase 5<br/>life and effects"]
    P5 --> G5{"each effect A/B/A on cast1;<br/>seasonal sets by date"}
    G5 --> P6["Phase 6<br/>settings and phones"]
    P6 --> G6{"settings audit;<br/>every field changes the scene"}
    G6 --> P7["Phase 7<br/>verify, pack, devices"]
    P7 --> R2["Cultural review 2:<br/>release gate"]
    R2 --> D["Deploy when Will says so"]
```

| Phase | Deliverable | Gate (must pass) | Measured on cast1 | Tier and why | Agent runs | Will reviews | In parallel |
|---|---|---|---|---|---|---|---|
| **0. Approval and risk spikes** | Will's answers to the open questions (id, hour animal, region, numerals, cultural reviewer); spikes that could change the design | Answers recorded here under Decisions; each spike reported with its numbers; the mipmap A/B/A shows whether the level needs mips to hold 30 fps and what they cost in GPU memory | The papel picado strings on the fin deformer, authored along local X with a turned actor (Gompa's mechanism), On/Off; candle clusters with glow halos and marigold mounds, for overdraw; one step up the perm page (2048 × 4096) with memory read from the device (with the perm-ceiling TODO); Mipmapping off, on, off at the held view and the lakeshore and lookout keyframes, for the [minified surfaces](#minified-surfaces), with the papel picado's cut-out edges checked | **T4**: device measurements whose results can change the design, and one unproven engine use (a turned deforming actor) | 2 to 3 | The spike results, and the lookout decision (open question 13) | Arranging the cultural review; Codex concept art if wanted (question 11) |
| **1. Grey-box level** | `wflevels/mexican_cuckoo_village/` with `build.sh` and a generator for the layout, Still and Journey cameras, the clock house, dial and hatch, performer bays as boxes, every house site at the maximum, on the layout of record (the hillside east of the square); **a Phase 1 note, not a decision:** the held view lost the painting's hillside behind the clock house, so Phase 1 tries what stands in its place, a low far ridge or a gentle slope behind the north lanes (no house moved) and the sky panorama's pine hills and volcanic cones, and shows Will the captures | `layout_data.py` "layout holds together"; the build's near-plane clearance along the Journey; dial at least 10 % in an engine capture; the four grey-box views reproduced as engine captures | A baseline at maximum settings: frame time, triangles, draws, memory | **T3**: the design is settled; multi-file work on the Yule Lads' Cove pattern | 1 to 2 | Engine captures beside this plan's grey-box views | ~~The string-builder refactor into `clock_common/flag_strings.py`~~ done another way, 2026‑12‑12: Gompa calls the shared [cloth module](../howto/cuckoo-clock-village/cloth/README.md), proved by its byte-identical rebuild |
| **2. The clock first** | `timeline.py`, the zForth director, the real-VM test; hands, the day-night aperture, the hatch and the hour animal's calls; the dial with its numerals as stroke rings for both styles (Roman, Arabic) over the blank dial page | VM test 0 mismatches; entry at `09:59:59`, `10:00:10`, `10:30:04`, `23:59:59`, noon, midnight, jumps both ways; the sun at 06:00 and 17:59, the moon at 18:00 and 05:59; every actor inside the room | Director time a frame | **T3**: an established pattern (Yule Lads' Cove, Gompa) | 1 to 2 | Captures of a one-call and a twelve-call hour | Cultural review 1 (figure designs, maps, captures) |
| **3. The troupe** | Four performers with their pivots, the hourly promenade, the quarter solos, the return routes; the hour animal dressed | Each solo and the whole show captured; no figure crosses the dial or hatch; the exported-triangle-area check passes on the thin limbs | The show against the baseline | **T4**: figure design, silhouettes and cultural care, where a wrong turn shows in every frame | 2 | Close and wide captures of each figure; review 1's findings resolved | Phase 4's kit modelling |
| **4. The village** | The kit (plaster, tile roofs, cantera arches and piers, doors and windows), the portal frontages, the lake, hillside and stair, the Houses setting and its order; the texture maps cooked into the perm page by the pack script | Houses 0, 18 and 35 add and remove whole houses in order; every map on the right faces, the right way up, in a cooked engine capture; the perm page within the size Phase 0 chose | Houses 18 against 35; the page's memory | **T3**: modelling to a settled catalogue, UVs and the pack | 2 | Day and night captures of the dressed village | Phase 5's string meshes |
| **5. Life and effects** | Papel picado strings (and the Independence pennants), candles, marigolds, fountain, lake glints; the skydome and the day and night recipe; the seasonal sets by date | `string_problems()` in the engine scene; each effect behind its own live setting; each seasonal set shown from inside its window and after date jumps | Each effect A/B/A on its own setting: Papel picado, Candle glow, Marigold density, Fountain, Parade | **T3**: recipes exist (Gompa's flags, the German candles, the shared sky builder) | 2 | The effect costs, and whether any default changes | Phase 6 |
| **6. Settings and phones** | `MexicanVillageSettings` on the settings recipe, the Level Settings form, the phone capabilities asset, the settings tests; the **About sheet** (`about_settings.inc` included after `global_settings.inc`, a `VERSION` constant and the cut thumbnail attached to the level's chunks) | `audit-level-settings.py`; every field changes the running scene; the About sheet's version equals `VERSION`, its thumbnail chunk decodes to 256 × 144, and no existing field id moved; the real-VM test with the fields | The settings changing live | **T2**: a fixed recipe, pre-approved | 1 | The form on the TV and the phone | Phase 7's PC run |
| **7. Verify, pack, devices** | The acceptance checklist on the PC; the level in the Clocks pack; installs through the coordinator | Every acceptance item; the load-time check; cultural review 2 signed off, **the release gate** | A sustained run at the defaults and at maximum; quarter and hour captured | **T3**: a known batch workflow | 1 to 2 | The release; deploy only when Will says so | none |

### Phases for the two versions (2026‑12‑13)

Phases 0 and 1 above are done for version A and are not rewritten. The two versions add three strands: the **shared kit first** (so B adds a layout, not a pipeline), then **A's island**, then **B's own phases**. A's Phases 2 to 7 go on as planned; each builds its work into the shared module, so B's matching phase is the layout-specific remainder. Each phase ends at a gate Will reviews, as above.

```mermaid
flowchart TD
    P1["A: Phase 1 done"] --> S["S: shared kit module<br/>A rebuilt byte-identical"]
    S --> AI["A-I: A's island landmark"]
    S --> P2["A: Phases 2 to 7<br/>(work lands in the shared module)"]
    AI --> P2
    S --> B0["B0: Will's answers<br/>(id, name, questions 19 to 28)"]
    B0 --> B1["B1: B grey-box level<br/>and cast1 baseline"]
    B1 --> B4["B4: island ground, quay,<br/>terraces, docks"]
    P2 -.->|"clock, troupe, kit, effects<br/>already shared"| B4
    B4 --> B6["B6: settings instance,<br/>capabilities asset, About"]
    B6 --> B7["B7: verify, pack, devices;<br/>cultural review of B"]
```

| Phase | Deliverable | Gate (must pass) | Measured on cast1 | Tier and why | Agent runs | Will reviews |
|---|---|---|---|---|---|---|
| **S. Shared kit** | `wflevels/marigold_common/` (proposed name): the kit's mesh builders and materials, `textures/` moved with `git mv`, the cast, the clock house with dial, hatch and aperture, the show half of `timeline.py` and the director; A's level keeps its layout, camera route and `build.sh` | A's grey-box standalone and `.lvl` rebuilt **byte-identical**; `timeline.py` self-test and clearance gate pass; nothing under `wflevels/` imports from A's directory except A | none (no level changes) | **T3**: the design is settled here; a careful multi-file move with a byte-identical proof (the cloth module's precedent) | 1 | The module's file list |
| **A-I. A's island** | The island landmark in A's grey-box (mound, three casas, landing, canoes, one candle cluster), the lakeshore stop's look turned west to it (`ISLAND_VIEWS`) | `layout_data.py` "layout holds together" (the island checks); the clearance gate with the new look; an engine capture from the lakeshore and the lookout beside this plan's views | The island's triangles and draws against the Phase 1 baseline, at the lookout | **T2**: one level, a settled design | 1 | The captures; question 20 (the held view) |
| **B0. B's approval** | Will's answers to questions 19 to 28 (id and name, one level or two, the pack, the island's cultural details) | Answers recorded under Decisions | none | **T5**: Will's decisions | 0 | Everything in [Two versions, one kit](#two-versions-one-kit) |
| **B1. B grey-box** | `wflevels/<B's id>/`: layout from `layout_data_island.py` (imported), the island ground, quay and lake, Journey and Still, every site at the maximum, on the shared module | `layout_data_island.py` "layout holds together"; the clearance gate along B's Journey (its spline, with in-between points as A needed); dial at least 10 % in an engine capture; the four B views reproduced as engine captures; the laps per quarter set (question 24) | A baseline at maximum settings, as A's Phase 1 (frame time, triangles, draws, memory), at the hold and on the Journey | **T3**: A's Phase 1 pattern on a new layout | 1 to 2 | Engine captures beside this plan's B views |
| **B4. B's village** | Terraces and retaining walls under the hill houses, the quay wall, the stairs and lanes, the docks and canoes, the lake face and glints, from the shared kit and pages | Houses 0, 18 and 35 in order; every map right way up in a cooked capture (B's surfaces: hill, quay, terraces); the [Minified surfaces](#minified-surfaces) A/B/A at B's held view and summit | Houses 18 against 35 at B's hold; mips off, on, off at the hold and the summit | **T3**: modelling to a settled kit | 1 to 2 | Day and night captures of B |
| **B6. B's settings** | The holder instance with B's `Editor Label`, B's capabilities asset, B's `VERSION` and About artwork | `audit-level-settings.py`; every field changes B's running scene; the About sheet names B | The settings changing live | **T2**: the recipe, once more | 1 | B's form on the TV and phone |
| **B7. B: verify, pack, devices** | B's acceptance list; B in the Clocks pack (if Will wants it there, question 22); installs | Every item of [B's acceptance](#version-b); the load-time check with both versions in the bundle; cultural review of B signed off | A sustained run at defaults and maximum | **T3**: A's Phase 7 workflow | 1 | B's release |

B's Phases 2, 3 and 5 (the clock, the troupe, life and effects) have no B-only work beyond what B1 and B4 list: the clock, the performers, the hour animal and the effects are the shared module's, verified in A's phases, and B's gates re-run their checks in B's level (VM test, show captures, each effect's A/B/A).

### Phase 0 results (2026‑12‑12)

Spike code: [`wflevels/mexican_cuckoo_village/spikes/`](../../wflevels/mexican_cuckoo_village/spikes/) ([scene.py](../../wflevels/mexican_cuckoo_village/spikes/scene.py) builds the grey-box from `layout_data.py` with the real Codex maps; [generate.py](../../wflevels/mexican_cuckoo_village/spikes/generate.py) makes four device levels and one desktop-only layout variant; [build.sh](../../wflevels/mexican_cuckoo_village/spikes/build.sh), [capture.py](../../wflevels/mexican_cuckoo_village/spikes/capture.py), [pack_probe.sh](../../wflevels/mexican_cuckoo_village/spikes/pack_probe.sh), [test_spikes.py](../../wflevels/mexican_cuckoo_village/spikes/test_spikes.py)). Everything builds into `build-docker/mcv-spike/`, never `wflevels/`. The scene at maximum: 35 houses, the clock house, both portales, the stair and lookout, the five all-year papel picado strings (126 sheets), 15 candle clusters (60 candles, two flame shapes, one halo card each), 12 marigold mounds; about 5 400 triangles before double-siding. It has no sky dome, dial, figures or fountain yet, so it is lighter than the level will be.

```mermaid
flowchart LR
    L["layout_data.py<br/>the plan's numbers"] --> S["spikes/scene.py<br/>grey-box + real maps"]
    S --> G["generate.py<br/>mcvs_mip0 · mip1 · mip0b · fx<br/>(+ mcvs_alt, desktop)"]
    G --> B["build.sh<br/>Blender container"]
    B --> C["capture.py<br/>desktop, Mesa, debug bridge"]
    B --> P["pack_probe.sh<br/>newest Clocks pack + spike bundle"]
    P --> J["cast1: coordinator check jobs<br/>LEVEL=mcvs_mip0, then mcvs_fx"]
    S --> Q["string_check.py · lookout_compare.py<br/>zfight_check.py (plain Python)"]
```

The device levels switch each effect through its own visibility mailbox from the director (700 strings, 701 candle clusters, 702 halos, 703 marigolds; the B windows also stop the strings' `fin-deform` calls), on a fixed schedule of 25 s windows, and print `7700N` when window N starts. The three mip levels differ only in the `LevelSettings` holder's Mipmapping byte and chain into each other (front view 30 s, lakeshore 25 s, lookout 25 s each), so one install and one launch give the A/B/A.

#### 1. Papel picado on a turned deforming actor

**Result: it flutters across its cord, as intended.** Each front-to-back string is authored along its local +X from end *a*, and its actor turned to the cord's heading (WF Euler C = ±90°).

- **The pose, in Python** ([string_check.py](../../wflevels/mexican_cuckoo_village/spikes/string_check.py), the engine's deformer as `cloth_strings.fin_pose` copies it, 16 phases): every tip moves **0.160 m across the cord** at the resting amplitude and **0.250 m** at the deformer's clamp; **0.030 m along it** (the fixed sweep) and 0.040 to 0.062 m up and down. Gompa's way (world-space vertices, actor unturned) would move the same tips 0.160 to 0.250 m **along** the cord and 0.030 m across it: the wrong flutter. The portal string runs along X and is the same either way.
- **In the engine** (desktop build in the Linux test container, Mesa llvmpipe, debug-bridge screenshots): the turned string's sheets hang in the cord's own vertical plane along world Y, so the engine turns a deformed actor's mesh with the actor. Seen down the cord, the sheets fan out left and right and change between two frames 0.55 s apart (half a flutter cycle): across the cord. Seen from above its side, the holes see through to the cobbles.
- **Twist:** with eight designs a sheet's two edges are 1.04 rad apart in the wave (Gompa's fifteen: 0.55, reviewed). It reads as a lively twist in the captures; it has not been reviewed by Will.
- **Found: a filtered downscale eats the holes.** The strip has 29.0 % hole texels at 2400 × 330. Blender's (filtered) resize to the 1024 × 128 cell left **19.9 %** keyed and 9 % dark texels that draw as black fringes; a nearest-neighbour resize keeps **28.9 %**. The pack script must resize every black-keyed cutout map (strip, candles, flowers, clock parts, xolo) with nearest, never a filter; the spike's generator does.
- **Cost on cast1:** see [the cast1 runs](#cast1-runs) below.

[![The pose: tips of PapelW1 at four phases, turned actor against Gompa's way](2026-12-12-mexican-cuckoo-village/phase0/strings-pose.png)](2026-12-12-mexican-cuckoo-village/phase0/strings-pose.png)

[![Engine capture: PapelW1 down its cord at two phases, and its sheets with see-through holes](2026-12-12-mexican-cuckoo-village/phase0/strings-engine.png)](2026-12-12-mexican-cuckoo-village/phase0/strings-engine.png)

#### 2. Overdraw: candle clusters, glow halos, marigold mounds

**Desktop counters** (`--frame-profile`, the held view, each phase forced for 11 s through the debug bridge; medians of the 5 s windows wholly inside a phase; frame times on llvmpipe say nothing about cast1 and are left out):

| Window | Draws | Triangles | Render actors | Removed by the switch |
|---|--:|--:|--:|---|
| A: every effect on | 49 | 3 627 | 62 | |
| B: papel picado off | 44 | 3 123 | 57 | 5 draws, 504 triangles (every sheet is in view) |
| B: candle clusters off (bodies, flames, halos) | 18 | 3 237 | 17 | **31 draws**, 390 triangles |
| B: halos off | 48 | 3 597 | 47 | 1 draw, 30 triangles: the 15 halo cards are one translucent batch |
| B: marigolds off | 48 | 3 454 | 61 | 1 draw, 173 triangles |
| B: all four off | 12 | 2 560 | 11 | 37 draws, 1 067 triangles |

The A windows repeated exactly (49 draws, 3 627 triangles) between every B. **Reading:** the candles' cost on the CPU side is their draws, not their triangles: one mesh per cluster and role (15 × bodies, flame A, flame B, halo) puts 31 of the scene's 49 draws in the held view. The translucent queue holds the halos easily (30 triangles and one state a frame, against 8192 triangles and 64 states); the papel picado is alpha-cutout, drawn in the opaque pass with depth writes, so it never enters that queue. If cast1 shows the candle draws matter, merge the clusters (one mesh for all bodies, one per flame shape, one halo mesh), which keeps the flicker but makes every candle flicker together.

[![The held view with each effect switched off in turn](2026-12-12-mexican-cuckoo-village/phase0/fx-switches.png)](2026-12-12-mexican-cuckoo-village/phase0/fx-switches.png)

**Cost on cast1:** see [the cast1 runs](#cast1-runs).

#### 3. The perm page

**The measurement landed** ([cast1: the largest perm texture page](2026-12-12-cast1-largest-perm-page.md), commits `1c80961d9` and `c58896943`): an 8192 × 8192 `GL_RGB5_A1` perm page (128 MiB) held 600 s in Cloudgate Gompa with no error, kill or frame-rate change, and the proposed per-level art budget is **64 MiB of perm page** (8192 × 4096 `GL_RGB5_A1` with `COMPACT_BINARY_ALPHA=1`, or 4096 × 4096 `GL_RGBA8`), a proposal for Will.

**The scratch re-cook** (`MCV_PAGE=<plan> build.sh page`: every packed map of [catalogue.py](../../wflevels/marigold_common/textures/catalogue.py), 26 of its 28 entries, the papel picado source and the hummingbird alternative left out, at the cells of each of the plan's three page plans, names and UVs unchanged, the 13 tiling maps on the mip-safe page as production mipmapping puts them):

| Page plan (the plan's table) | Ordinary perm page | Mip-safe page (13 tiling maps) and its three mip levels | Texels in all | GPU memory at 2 to 4 bytes a texel |
|---|---|---|--:|---|
| 2048 × 2048: tiling 256², sheets 512² | 2048 × 1536 | 1024 × 2048; 512 × 1024, 256 × 512, 128 × 256 | 5.9 M | 12 to 24 MB |
| 2048 × 4096: tiling 512², dial 1024², sky 1536 × 512, strip 2048 × 256 | 4096 × 1280 | 2048 × 4096; 1024 × 2048, 512 × 1024, 256 × 512 | 16.4 M | 33 to 66 MB |
| 4096 × 4096: as above, sheets 1024², pennants 1024 × 256 | 4096 × 3072 | 2048 × 4096 and its levels, as above | 23.7 M | 47 to 95 MB |

Every map fitted at every plan, so **nothing needs resizing**. Two things the plan's table did not count: **the tiling maps leave the perm page** for a page of their own whenever they are mipmapped, and that page roughly doubles their footprint, because textile packs it into a power-of-two page with 8-texel wrapped gutters (13 maps of 528² fill 43 % of a 2048 × 4096 page) and adds a third more for the mip chain. So the "perm page" budget is two pages, and the larger plans cost more than the table's 32 and 64 MiB at four bytes a texel. The engine uploads 16-bit pages as `GL_RGB5_A1` or (on Android) `GL_RGB8`, so the device's `GL mtrack` decides between the two ends of the memory column. **Against the 64 MiB budget:** all three plans fit at two bytes a texel (`GL_RGB5_A1`, `COMPACT_BINARY_ALPHA=1`); at four bytes only the first two do. **Recommendation: the 4096 × 4096 plan, cooked `GL_RGB5_A1`**: about 47 MB with the mip-safe page and its chain, about 17 MB inside the budget, the sheets at 1024² (each part 512², near the generated 627 px) and the tiling maps at 512². The headroom could carry the extra plaster and tile variants the table mentions (new Codex maps). Its `GL mtrack` on cast1 is measured in Phase 1's baseline, since this spike's own probe carries only part of the maps.

#### 4. Mipmaps on the big tiled surfaces

- **The setting takes:** on the desktop, Mipmapping 1 against 0 changes 17 % of the held view's pixels, 15 % of the lakeshore view's and 11 % of the lookout's, all on the tiled surfaces (the square, ground, roofs, walls).
- **Cut-out holes and mips (verified in the source and in a scratch cook):** the renderer never samples mip levels for an alpha-cutout material (`backend_modern.cc`: the mip level is 0 when `_alphaCutout`), and textile's mip-safe page runs `make_black_opaque` on every map it takes: in a scratch cook with the papel picado strip added to `MIPMAP_TEXTURES`, **44 819 hole texels became opaque black** (0x8000; the strip's 38 207 holes plus its wrapped gutter), so **the holes do not survive a mip-safe page**. Rule: cutout maps stay off `MIPMAP_TEXTURES`, on the ordinary page, where they are sampled at full size; their edge fringe comes from the downscale (item 1), not from mips.
- **The lake:** the water standard makes the lake one face under the land, so its map spans the lake once and is magnified at the lakeshore, not minified; the spike tiled it at 2 m (the plan's original assumption), so its lake measures the worse case.
- **cast1 A/B/A:** see [the cast1 runs](#cast1-runs).

[![The square and the lake without and with mip levels, desktop](2026-12-12-mexican-cuckoo-village/phase0/mip-desktop.png)](2026-12-12-mexican-cuckoo-village/phase0/mip-desktop.png)

#### 5. The lookout (open question 13): proposed against the alternative

The alternative moves the hillside to the **east side of the square** (rising from x = 18 at 1.2 m a metre), with the stair climbing from the fountain corner to a lookout above the east frontage at (23.2, −6.9); the north becomes flat. [lookout_compare.py](../../wflevels/mexican_cuckoo_village/spikes/lookout_compare.py) casts a line from each lookout eye (5 m over the ground in both) to a 0.5 m grid over the square at 1 m (a performer's torso) and to the dial:

| | Proposed (hillside behind the clock house) | Alternative (hillside east of the square) |
|---|---|---|
| Lookout eye | (13.6, 19.2, 12.2), 27.6 m from the square's centre | (21.4, −8.6, 9.1), 23.8 m from it |
| Square seen | **6 %** (blocked by the clock house and houses) | **81 %** (the rest behind the east portal roof and a house) |
| Promenade loop seen | 1 of 16 points | 16 of 16 |
| Dial | faces away | visible |
| Held view | the hillside rises behind the clock house, as in the painting | no hillside behind the clock house: the north houses and the sky; the hill shows only at the right edge |

[![Held view and lookout, proposed against alternative, desktop engine grey-box](2026-12-12-mexican-cuckoo-village/phase0/lookout-compare.png)](2026-12-12-mexican-cuckoo-village/phase0/lookout-compare.png)

**Recommendation (Will decides):** the alternative, **if** the lookout is meant to watch the show: it is the only one of the two from which the camera sees the square, the whole promenade and the dial, which gives the Journey a second view of the performance. Keep the proposed layout if the painting's hillside behind the clock house matters more than a lookout over the square; the lookout then stays a roofscape view, and nothing else in the plan changes. A third shape, a hill wrapping the north-east corner (part of the backdrop kept, the lookout on the corner), was not built.

#### Plan checks made in Phase 0

- **Z-fighting** ([zfight_check.py](../../wflevels/mexican_cuckoo_village/spikes/zfight_check.py), the smoke-and-translucency sub-HOWTO's `coplanar_overlaps` and `stacked_problems` over the spike scene: 2 798 faces, 529 flat upward faces): **no** differently coloured faces in one plane and **no** flat layer within 3 cm of another. The square stands 2 cm over the ground only because the ground is cut out beneath it; Phase 1 keeps that cut, or raises the square to 3 cm. Decals the scene does not have yet (the petal path, ofrenda tables, glints) need the same check when they are built.
- **Translucency:** the halos and the fountain are the level's translucent users (the papel picado is cutout); see the fountain and lake revision under [Cost and budget](#cost-and-budget).

#### cast1 runs

Run 2027‑01‑01 on `chromecast-test-01` at 1920 × 1080, through the coordinator, from one probe app (`bab49c90…`: the Clocks pack `8af23968…` with the four spike levels swapped in and `--frame-profile`). The spike scene was first moved to the layout of record (the hillside east of the square); it had still been building the first proposal. Each figure is the median of the 5 s engine windows inside a phase, the first window of each phase dropped ([cast1_report.py](../../wflevels/mexican_cuckoo_village/spikes/cast1_report.py)). The idle time was raised from 1 to 30 minutes for the runs, because the screensaver ended the first attempt after 67 s.

**Mipmapping: needed.** Same camera, 49 draws and the same triangles in every row.

| View | Off (job J‑1337cad9e1c5) | On (job J‑e3a2a2f4a610) |
|---|--:|--:|
| Front (held) | 20.0 fps (four laps, each 20.0) | **58.7 fps** (worst window 57.7) |
| Lakeshore | 30.0 fps (three laps) | **58.3 fps** (57.9) |
| Lookout | 20.0 fps (three laps) | **58.5 fps** (58.4) |

GPU memory (`GL mtrack`) was 79.6 MB off and 77.3 MB on, single readings, so no extra cost shows. The engine's Mipmapping default is on, and it stays on.

[![The held view on cast1: Mipmapping off at 20 fps, on at 58 fps](2026-12-12-mexican-cuckoo-village/phase0/cast1-smoothing.png)](2026-12-12-mexican-cuckoo-village/phase0/cast1-smoothing.png)

**The effects: all fit.** One run (job J‑6044d697247e), Mipmapping on, the held view, each effect switched off between all-on windows.

| Window | fps | CPU ms a frame (p50) | Draws | Triangles |
|---|--:|--:|--:|--:|
| A: every effect on (six windows) | 58.8 to 59.5 | 5.00 to 5.07 | 49 | 3 720 |
| B: papel picado off | 59.9 | 4.20 | 44 | 3 216 |
| B: candle clusters off | 59.9 | 3.23 | 18 | 3 330 |
| B: halos off | 59.3 | 4.81 | 48 | 3 690 |
| B: marigolds off | 58.8 | 4.95 | 48 | 3 538 |
| B: all four off | 59.9 | 2.25 | 12 | 2 644 |

**Reading:** the four effects together cost 2.8 ms of CPU and about 1 fps. The candles are the dearest at 1.8 ms, almost all of it their 31 draws, so merging the clusters (item 2 above) is the first saving to take if the dressed village needs one. The papel picado costs 0.8 ms; the halos and marigolds cost next to nothing. No effect needs a design change.

**Found:** by day the halo cards draw as dark brown ovals instead of light (both pictures above). Phase 5 must fix it, by making the halo add light or by hiding it by day.

**Limits:** engine frames, not presented frames; no sky dome, dial, figures or fountain in the scene. Mipmapping off and on were separate jobs of the same app, not one on/off/on run: the second off run (`mcvs_mip0b`, job J‑c4665a8babc0) ended when the app's process exited 6 s after its start, for a reason not found; repeated (J‑ca1569eec802) it ran for a minute, with the overlay at 29.8 fps at the lakeshore, matching the other off laps, until the process went away at about the 1-minute idle time, so it gave no window data. The off figures repeat to 0.1 fps over four laps, so drift cannot explain a difference of 28 to 39 fps.

#### Not measured in Phase 0

- GPU time of any effect: the frame profile has no GPU timer, so overdraw is inferred from the switches.
- The papel picado's twist and look in review; the hour's gust and the wave following the catrina (Phase 5).
- The perm page's size and the 28 maps' re-cook (waiting on the measurement above).
- The sky dome, the dial, the figures and the fountain, none of which the spike scene has.

#### Phase 0 gate

- [x] Will's answers recorded under Decisions (all sixteen questions, 2026‑12‑12).
- [x] Spike 1: the turned string flutters across its cord (Python pose and engine capture).
- [x] Spike 1: its cost on cast1, A/B/A (0.8 ms, 2027‑01‑01).
- [x] Spike 2: desktop counters for each switch.
- [x] Spike 2: candles, halos and marigolds A/B/A on cast1 (1.8, 0.2 and about 0 ms, 2027‑01‑01).
- [x] Spike 3: the 26 packed maps re-cooked at all three page plans, names and UVs unchanged; nothing to resize.
- [x] Spike 3: the page plan recommended against the landed measurement (4096 × 4096, `GL_RGB5_A1`, about 47 MB of 64 MiB); Will accepts the budget.
- [x] Spike 4: cutout holes and the mip-safe page verified; mips switch on the desktop.
- [x] Spike 4: Mipmapping off and on, on cast1 at the held view, lakeshore and lookout, with GPU memory (2027‑01‑01: 20 to 59 fps at the held view).
- [x] Spike 5: the alternative lookout rendered and compared, with a recommendation.
- [x] Will's call on the lookout (question 13): the hillside east of the square, 2026‑12‑12. The spike results were reported to Will on 2027‑01‑01.

### Rebuilt against today's code (2027‑01‑01)

Will said to go ahead with bringing the grey-box up to date and the skipped cast1 measurements. `build.sh` passes every gate unchanged: "layout holds together", the timeline self-test, and the clearance gate at 0.61 m. The engine captures (today's desktop engine, built in the Linux test container) match `timeline.py` within 0.3 mm, with the dial at 93 px of 720, 12.9 %, as in December. Two things changed in the pictures, both engine fixes since: the sky shows the matte colour instead of black, and the dark gaps along the plaza's edge are gone. In the `.lev`, every object gained the Mesh page's three light fields at their defaults.

### Phase 1 results (2026‑12‑12)

The grey-box level: [`wflevels/mexican_cuckoo_village/`](../../wflevels/mexican_cuckoo_village/) ([README](../../wflevels/mexican_cuckoo_village/README.md)), built by `build.sh` in the Blender container, commit `6c3c31df1`. Flat-coloured blocks on the layout of record (imported from `layout_data.py`, not copied): ground, square, lake and east hillside; the clock house with portal, cupolas, dial, aperture and hatch; four bays with stand-in figures; all 35 house sites; both portal frontages; fountain, stair (as steps), lookout and dock. 1 808 triangles in 51 models. Journey and Still run from the zForth director (`director.py`, compiled from `timeline.py`); Still and the review views are reached through a desktop override mailbox until the settings arrive in Phase 6.

**One deviation:** the Journey keeps the plan's 14 stops and adds **5 in-between points** (`layout.VIA`, Yule Lads' Cove's precedent). With the stops alone the director's spline rounded its corners to 0.25 m from the clock house's west wall, 0.40 m from house 9, 0.51 m from house 10 and 0.54 m from the east portal's south pier; the plan's straight-segment check cannot see that. The grey-box also chose each stop's look point (the market street and lookout use the review views' looks). A lap is 219 to 223 s, up to 0.83 m/s and 34° a second of turn. **Worth Will's look:** the back lane passes 0.8 m from the clock house's back wall, which then fills a third of the frame ([cast1 screenshot](2026-12-12-mexican-cuckoo-village/phase1/cast1-screenshot.png)); the plan's stops put it there, and widening it means moving the stop or houses 9 and 10.

| Gate | Result |
|---|---|
| `python3 layout_data.py` | **PASS**: "layout holds together" (dial 12.9 %) |
| Near-plane clearance along the whole Journey (`clearance.py`, run by the build) | **PASS**: 19 legs × 161 spline samples; eye at least 0.61 m from every surface (pad 0.6); 27 531 view-pyramid rays clear within 0.6 m; the front view sees the dial, aperture, hatch, 4 bays, 4 marks and 16 loop points. Yule Lads' Cove clears the pyramid's first metre; here that cannot pass in the west alley and back lane (about 2 m wide beside 11 m walls), so the gate uses the plan's 0.6 m pad (five times the 0.12 m hither) and reports 2 739 rays that meet a wall between 0.6 and 1 m |
| Dial in an engine capture of the held view | **PASS**: 93 px of 720 = **12.9 %** (plan 12.85 %), in both the performance view and Still |
| The four grey-box views as engine captures | **PASS**: engine camera equal to `timeline.py` (0.0 to 0.3 mm), sheets below; the Journey frozen at the market street and the lookout matches the review views |
| cast1 baseline at maximum settings (35 houses; the grey-box has no effects yet) | **PASS** (floor 30 fps): coordinator `profile` job `J‑2f491bf6964a`, 2026‑12‑12 21:06 to 21:08 local (the Journey moving, between shows), the one-level probe `73e1d8d3…` ([probe.sh](../../wflevels/mexican_cuckoo_village/probe.sh) on the Clocks pack `742468ea…`, `--frame-profile`), 30 s warm-up, 100 s. Presented **59.24 fps**, p50 16.68 ms, p99 33.37 ms, worst 33.37 ms, 1.2 % missed refreshes. Engine, 29 windows of 5 s: 293 to 300 frames a window (median 59.5 fps), CPU p50 **3.22 ms** (p95 4.50, worst window p95 4.59), render p50 2.70 ms, **1 107 triangles, 50 draws** (median; 1 025 to 1 125). Memory at the end: TOTAL PSS **46.2 MB**, GL mtrack **14.0 MB**. The device's own Clocks build `646b94f5…` was reinstalled from the coordinator's staged copy (job `J‑528f0fd8bd0a`, installed hash verified). Evidence: [presented](2026-12-12-mexican-cuckoo-village/phase1/cast1-presented.json), [engine windows](2026-12-12-mexican-cuckoo-village/phase1/cast1-frame-windows.md), [meminfo](2026-12-12-mexican-cuckoo-village/phase1/cast1-meminfo.txt) |

[![Held performance view: the plan's grey-box beside the engine capture](2026-12-12-mexican-cuckoo-village/phase1/compare-performance.png)](2026-12-12-mexican-cuckoo-village/phase1/compare-performance.png)

[![Market street keyframe: plan beside engine](2026-12-12-mexican-cuckoo-village/phase1/compare-market-street.png)](2026-12-12-mexican-cuckoo-village/phase1/compare-market-street.png)

[![High oblique: plan beside engine](2026-12-12-mexican-cuckoo-village/phase1/compare-oblique.png)](2026-12-12-mexican-cuckoo-village/phase1/compare-oblique.png)

[![The lookout keyframe: plan beside engine](2026-12-12-mexican-cuckoo-village/phase1/compare-hillside.png)](2026-12-12-mexican-cuckoo-village/phase1/compare-hillside.png)

**The Phase 1 note (for Will, not decided):** two stand-ins for the painting's lost hillside, both behind the north edge so no house moves, hidden by default: a low far **ridge** (crest 9.5 to 14.5 m at y = 40) and a gentle **slope** (0.3 m a metre from the north edge, meeting the east hillside). The ridge reads above the north roofs either side of the clock house; the slope shows only as a sliver. The sky panorama's pine hills and cones wait for the sky dome (Phase 5). Numbers: [engine-captures.json](2026-12-12-mexican-cuckoo-village/phase1/engine-captures.json).

[![Backdrop trial: none, ridge, slope, in the held and oblique views](2026-12-12-mexican-cuckoo-village/phase1/backdrop-trial.png)](2026-12-12-mexican-cuckoo-village/phase1/backdrop-trial.png)

**Not verified:** cast1 at a held view and through the hour's show (one Journey run only; the effects and the dressed village will change every number); the sky is black on the desktop because the grey-box has no dome and the matte colour does not reach the clear colour (as in Phase 0's captures); the Journey has not been watched in motion; no real-VM test of the director yet (Phase 2), only the camera's pose read back from the engine at each capture.

### Phase S results (2027‑01‑01)

The shared parts are in [`wflevels/marigold_common/`](../../wflevels/marigold_common/README.md): the mesh shapes, the parts, the palette, the camera, the director, the clearance gate, the exporter and `textures/` (moved with `git mv`). A keeps its layout, its ground and backdrop trial, its route and `build.sh`. The module names start with `marigold_` because the build tools follow plain module names, not packages. The cast, the show half of the timeline and the hands do not exist yet: Phases 2 and 3 write them straight into the kit.

| Gate | Result |
|---|---|
| A's grey-box rebuilt byte-identical | **PASS**: SHA-256 before and after equal for `mexican_cuckoo_village-standalone.iff` (`2a2ad9b9…`), `.iff` (`f15b7c48…`), `.lvl` (`526a748b…`) and `.lev` (`908bb39e…`) |
| `timeline.py` self-test and the clearance gate | **PASS**: lap 219 to 223 s, eye at least 0.61 m from every surface, as before |
| Nothing under `wflevels/` imports from A's directory except A | **PASS**: [`tests/test_marigold_kit.py`](../../tests/test_marigold_kit.py) checks that the kit imports no village |
| The kit serves B (added here) | **PASS**: the shared parts come out equal from both layout files, and all 35 of B's house sites and both its lookouts build |

### Phase 2 results (2027‑01‑02)

The clock is in the shared kit ([`marigold_clock.py`](../../wflevels/marigold_common/marigold_clock.py), the model; `marigold_kit.add_clock`, the parts; `marigold_director.py`, the zForth), so version B gets it too: both hands, Roman numerals with Arabic 24-hour ones as the alternative, the sun and moon aperture, the hatch's two doors with a niche behind them, and the Xoloitzcuintli as plain blocks (Phase 3 models it).

| Gate | Result |
|---|---|
| The director in the real VM against `timeline.py` | **PASS**: 3 444 frames, **0 mismatches**, worst 0.10 mm and 1.1e-6 revolutions ([verify_marigold_forth.py](../../tests/verify_marigold_forth.py)). Three deliberately wrong directors fail it ([test_marigold_clock.py](../../tests/test_marigold_clock.py)) |
| Entry at `09:59:59`, `10:00:10`, `10:30:04`, `23:59:59`, noon, midnight, and jumps both ways | **PASS**, in the same run; a start at `10:00:10` shows the seventh call |
| The sun at 06:00 and 17:59, the moon at 18:00 and 05:59 | **PASS** |
| Every actor inside the room | **PASS**, the timeline self-test |
| The engine's poses against `timeline.py` | **PASS**: camera, hands, doors and dog within 0.3 mm in 28 desktop captures |
| The dial at least 10 % of the picture | **PASS**: 93 px of 720, 12.9 % |
| Labels clear of each other, the ticks, the boss and the aperture by 4 cm | **PASS**, both styles, checked at every build (`dial_problems`) |
| Director time a frame on cast1 | **0.13 to 0.14 ms** (p50 of each of 11 windows; the worst single frame 0.33 ms), job J‑3018e286da60, between shows, 1080p; the whole frame 4.0 to 4.1 ms of CPU and about 60 fps after loading |

**A one-call hour and a twelve-call hour**, from the desktop engine at 1920 x 1080, cut to the clock house:

[![01:00: the doors open, one call, the dog goes in, the doors shut behind it](2026-12-12-mexican-cuckoo-village/phase2/clock-one.png)](2026-12-12-mexican-cuckoo-village/phase2/clock-one.png)

[![12:00: the doors open, calls 1, 7 and 12, the dog goes in, the doors shut](2026-12-12-mexican-cuckoo-village/phase2/clock-twelve.png)](2026-12-12-mexican-cuckoo-village/phase2/clock-twelve.png)

[![The dial at 10:08 and 22:08 in Roman and in Arabic: the sun by day, the moon at night](2026-12-12-mexican-cuckoo-village/phase2/clock-dials.png)](2026-12-12-mexican-cuckoo-village/phase2/clock-dials.png)

[![The whole held view at noon, during call 7](2026-12-12-mexican-cuckoo-village/phase2/held-view-noon.png)](2026-12-12-mexican-cuckoo-village/phase2/held-view-noon.png)

**Choices made here, easy to change:**

- **The doors shut as soon as the dog is in**, so they shut at `:04.7` after one call and by `:20.1` after twelve. The plan only says "by `:24`".
- **The dog stands in a real niche** cut into the façade, instead of pushing through a painted panel.
- **Numerals:** Roman 0.34 m tall, about 15 px on a 1080p screen; Arabic 0.315 m. Until the settings holder (Phase 6) the style is picked with desktop mailbox 692.

**Fixed on the way:** sky showed through under the clock house's front eaves; the hatch's doors first stood 3 cm before the wall, and the first cast1 picture, taken from beside the fountain, saw past them into the niche, so they now sit in the opening.

**Not verified:** the cast1 run used the build before the doors moved (two triangles and 5 cm different), and did not cover an hour's show; whether the dial reads from the sofa; night lighting, since the sky and the light do not change before Phase 5, so midnight is drawn in daylight. Nobody has reviewed the pictures yet.

### Phase 3, part 1: the cast, modelled and rigged (2027‑01‑02)

The four performers and the Xoloitzcuintli replace the grey-box stand-ins, textured from the plan's own maps ([`marigold_cast.py`](../../wflevels/marigold_common/marigold_cast.py)). They stand still in their arches; the walk, the solos and the promenade are part 2, after **cultural review 1**.

[![The four performers side by side](2026-12-12-mexican-cuckoo-village/phase3/cast-lineup.png)](2026-12-12-mexican-cuckoo-village/phase3/cast-lineup.png)

[![Design sheet: each performer from the front, the side and behind, and in its own move; the dog below](2026-12-12-mexican-cuckoo-village/phase3/cast-designs.png)](2026-12-12-mexican-cuckoo-village/phase3/cast-designs.png)

[![In the engine at noon, during the first call, cut from the held view](2026-12-12-mexican-cuckoo-village/phase3/in-the-level.png)](2026-12-12-mexican-cuckoo-village/phase3/in-the-level.png)

- **Each is modelled in its playing position,** hands on the instrument, so at rest it holds and plays; the walk needs only the legs, and each solo is small turns of the joints. One mesh and one skeleton each ([POSE](../howto/pose-rigging.md)), 16 to 18 bones.
- **The catrina's skirt is hinged, not swapped:** eight hinges round her waist flare it smoothly. The plan had two skirt shapes to swap between.
- **Differences between the musicians:** a red, a turquoise and an orange tie, sash and hatband.
- **Larger than planned:** 1 480 to 1 675 triangles each (planned about 700 and 900), 844 for the dog (planned 400). The scene goes from 2 638 to 9 383.

| Check | Result |
|---|---|
| [`test_marigold_cast.py`](../../tests/test_marigold_cast.py) | **PASS**: legs swing forward on their own side only; the bow stays across the strings through its stroke; trumpet, hands and mouth rise together; the skirt flares evenly and the waist stays; no two faces share a plane (flicker), no sliver the engine would refuse |
| The clock and the director after the change | **PASS**: 3 444 frames, 0 mismatches |
| Desktop captures | **PASS**: every shot matches `timeline.py` within 0.3 mm |

**Not verified:** the cost on cast1, still or moving; the figures moving in the engine (their moves above are Blender renders posed with the engine's own arithmetic). Will saw these pictures the same day and said "start" on the movement, with no changes asked.

### Phase 3, part 2: the show (2027‑01‑02)

The performers move: the promenade on the hour and a solo each at `:15`, `:30` and `:45`, all worked out from the clock alone ([`marigold_troupe.py`](../../wflevels/marigold_common/marigold_troupe.py)). **[Clip of the whole show](2026-12-12-mexican-cuckoo-village/phase3/show.mp4)** (66 s, silent: the hour, then the three solos).

[![The promenade in eight moments, cut from the held view](2026-12-12-mexican-cuckoo-village/phase3/promenade.png)](2026-12-12-mexican-cuckoo-village/phase3/promenade.png)

[![The three solos, and the trumpeter stepping back](2026-12-12-mexican-cuckoo-village/phase3/solos.png)](2026-12-12-mexican-cuckoo-village/phase3/solos.png)

```mermaid
flowchart LR
    F["Formulas<br/>marigold_troupe.py"] --> M["Python model"]
    F --> Z["zForth words"]
    Z --> V["Real VM"]
    M --> C{"Same place,<br/>same bones?"}
    V --> C
    M --> T["Posed figures: feet, piers,<br/>picture edges, bow"]
    Z --> E["Engine: one pose a frame<br/>for whoever is moving"]
```

- **The walk follows the distance covered,** so a foot on the ground stays put: within 4 mm walking straight, and within 40 mm of an 840 mm step at the loop's tight ends.
- **Each has its own move:** the guitarist strums and sways, the violinist draws long bows and rises on the toes, the trumpeter leans back with the bell up for two long notes, and the catrina makes four turns round the loop and one more before going in.
- **Between shows nothing is posed:** each performer gets one resting pose, then costs no skeleton work.
- **The loop moved (a layout change):** its near side ran off the bottom of the held view, and the catrina lost her hem. Centre from y −2.2 to −0.6, depth from 2.6 to 2.2 m, for both versions; the camera did not move. The drawings are redrawn, and a test keeps everybody in the picture, hat to hem.
- **A solo takes 14 s, not 8:** 8 s of playing plus the steps out and back, and the camera now waits for all of it.
- **The performers stand midway between their piers,** up to 0.15 m from the bay's centre, and the guitar's neck and the catrina's arms are held a little closer, so that nothing passes through a pier.

| Check | Result |
|---|---|
| [`verify_marigold_forth.py`](../../tests/verify_marigold_forth.py), now with every bone | **PASS**: 4 725 frames, 0 mismatches, at most 0.1 mm and 0.02° off; starts mid-show and clock jumps included |
| [`test_marigold_troupe.py`](../../tests/test_marigold_troupe.py) | **PASS** (23): feet, no jumps, piers, at least 1.9 m apart, single file, facing the way they walk, the bow on the strings, all in the picture, only the soloist moving at a quarter |
| A wrong director fails | **PASS**: six deliberate mistakes, each caught |
| Desktop captures | **PASS**: 12 moments, every performer where the model puts it |
| cast1 | **PASS**, 58 to 60 fps through two full promenades (floor 30): 10.7 ms of main-thread work a frame, against 4.9 between shows; the director 1.8 ms, against 0.15 (`J‑ffb99d03a358`; between shows `J‑f51dbd60f5fa`) |

The cast1 run used a test build whose director plays the hour's show over and over (`probe.sh BASE.apk OUT.apk 0`), so it did not have to wait for the clock.

**Not verified:** a solo's cost on cast1 (one performer moves, so it should cost less than four); the real `:00` on the TV. **Watch in Phase 4:** the show already uses 10.7 of the 16.7 ms a 60 fps frame has, before the village's textures and effects.

### Phases A‑I, 4, 5 and 6 results (2027‑01‑02)

The island, the dressed village, its day and night, and the settings were built in one pass (Will, 2027‑01‑02: "finish marigold plaza"), because the houses, the candles and the switches all hang on the same scene. What is left is Phase 7, and it starts with Will.

[![The held view by day, as the engine draws it](2026-12-12-mexican-cuckoo-village/phase4/held-view.png)](2026-12-12-mexican-cuckoo-village/phase4/held-view.png)

[![Six views of the dressed village: hillside, market street, island, fountain corner, east lane, stair and lookout](2026-12-12-mexican-cuckoo-village/phase4/village.png)](2026-12-12-mexican-cuckoo-village/phase4/village.png)

[![Six times of day, from 06:05 to 20:05](2026-12-12-mexican-cuckoo-village/phase4/day-night.png)](2026-12-12-mexican-cuckoo-village/phase4/day-night.png)

```mermaid
flowchart LR
    T["Wall clock<br/>and date"] --> L["marigold_life.py"]
    S["MexicanVillageSettings"] --> L
    L --> Sky["Three sky domes<br/>and two lights"]
    L --> W["Lit windows,<br/>one by one from 17:30"]
    L --> C["Candle flames<br/>and glow"]
    L --> E["Papel picado, fountain,<br/>glints, a drifting canoe"]
    L --> H["Houses 0 to 35,<br/>in one order"]
    L --> Ev["Three seasonal sets"]
```

- **The island (A‑I):** a stone-banked mound with three small houses, a landing, steps, candles and three canoes, one of them drifting. The lakeshore stop looks straight at it; the held view still does not show it (question 20).
- **Behind the clock house: a ridge with pines,** my choice from the two Phase 1 stand-ins, joined to the east hillside. The volcano in the painted sky stands to the right of the clock house.
- **Every face has its picture:** 22 of the texture maps are on the village and 4 more on its cast, tiling ones laid at real size. The lake's map was sunset purple against the blue lake in the sky's picture, so the build takes it most of the way to that blue.
- **Day and night** follow the shared recipe: dawn from 05:30, dusk from 17:30, the dial lit all night. Candles burn from dusk to dawn in 18 clusters, never in a ring (question 26).
- **The seasonal sets follow the date alone.** Día de Muertos brings two ofrendas with patterned frames (no portraits, no religious images) and a path of petals from the stair; Independence swaps the outer strings for green, white and red bunting; the posadas bring star lanterns and a piñata with seven points. **Not built:** the extra candles and lake candles the table lists for Día de Muertos, and lanterns for Independence; the village already has its candles all year.
- **Eleven settings, all live.** The type also includes the shared Rendering page (Frustum culling, Static batching), which the plan did not list: on cast1 it draws 104 batches instead of 126 in the fullest view. The night tour’s main-thread work fell from a median 11.1 to 8.3 ms a frame, but the two launches’ frame rates do not show a gain (medians 41 and 31 fps), and frame rate on this TV varies from one launch to the next.

[![Día de Muertos, the day after, Independence and the posadas](2026-12-12-mexican-cuckoo-village/phase4/seasons.png)](2026-12-12-mexican-cuckoo-village/phase4/seasons.png)

[![Houses at 0, 18 and 35](2026-12-12-mexican-cuckoo-village/phase4/houses.png)](2026-12-12-mexican-cuckoo-village/phase4/houses.png)

[![Each effect switched off in turn](2026-12-12-mexican-cuckoo-village/phase4/switches.png)](2026-12-12-mexican-cuckoo-village/phase4/switches.png)

[![The dial at 10:08 and 22:08, Roman and Arabic](2026-12-12-mexican-cuckoo-village/phase4/dials.png)](2026-12-12-mexican-cuckoo-village/phase4/dials.png)

| Gate | Result |
|---|---|
| The director against its model in the real VM: every setting at each value, no holder at all, the whole day, every date of a common and a leap year | **PASS**: 6 018 frames, 0 mismatches, at most 0.13 mm off; a wrong leap year, a wrong default and a sky hidden too early are each caught |
| Journey clearance with everything standing, seasonal sets included | **PASS**: 0.61 m from the nearest surface (floor 0.6), all 35 things the held view must show are in sight |
| Houses 0, 18 and 35 | **PASS**: whole houses, always in the same order |
| Every map on the right faces, the right way up | **PASS** in engine captures |
| Dial at least 10 % of the frame | **PASS**: 17.1 % |
| Engine captures against the model | **PASS**: 73 shots, positions and lights within 0.002 |
| Settings: ranges, help, registration, phone page | **PASS** ([tests](../../tests/test_mexican_cuckoo_village_settings.py)) |
| Model size | 20 866 triangles in all, seasonal sets and both numeral styles included |
| cast1, night tour at the defaults | **PASS**: never under 30 fps in any 5 s window of 8 minutes, up to 58; 8.3 ms of main-thread work a frame (`J‑eb64d76aebff`; without culling `J‑e2aa70233270`) |
| cast1, everything at maximum, the hour's show played over and over | **PASS, on the floor**: a steady 30 fps; 18.5 ms of main-thread work in the 33 a frame has (`J‑4a81a2f5a5eb`). The four posed figures are sent to the graphics chip again every frame, 0.9 MB of it |
| Each effect off and on again, night, 35 houses, held view | **PASS**, nothing needs a lower default: papel picado costs 1.9 ms a frame, window lights 1.1, candle glow 0.6, the fountain 0.6, marigolds 0.3. With everything on it holds 30 fps; with papel picado off, 40 (`J‑3ebae0a258be`) |

**Found on the way:**

- A thin dark line stood in the eastern sky: the sky picture's outermost columns blended with the black beside it in the texture page. Fixed in the shared [sky_dome.py](../../wflevels/clock_common/sky_dome.py), so every village loses it when it is next rebuilt; none was rebuilt now.
- cast1's own screensaver started over a test and ended it (`J‑14d398e9000a`): the idle time has to be raised before a long run and put back after.

**Not verified:** a phone driving the settings, the settings form on the TV, and the seasonal sets on a device.

## Acceptance

From the [HOWTO](../howto/cuckoo-clock-village.md#acceptance-checklist), with this village's specifics. Each version is accepted on its own (2026‑12‑13): A's list below, then B's.

### Version A

- [x] 10:08 reads correctly by day and at dusk; the dial is at least 10 % of frame height in the performance view.
- [x] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [x] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance; Still holds the same front view.
- [x] Numerals: Roman and Arabic each read at 10:08 and 22:08 from the held view (the dial still at least 10 % of frame height), midnight and noon are right in Arabic, and switching live shows exactly one ring.
- [ ] Every setting visibly changes the running level; with every effect off, the clock and the hour count stay readable.
- [x] Chromecast: readability, frame rate and a sustained run are recorded, at the defaults and at maximum settings.
- [x] The sun shows at 06:00 and 17:59, the moon at 18:00 and 05:59.
- [x] Houses 0, 18 and 35 add and remove whole houses in order, and nothing else moves.
- [x] Each chosen seasonal event shows from a start inside its window and after a date jump into and out of it; Seasonal events Off hides it.
- [x] Every texture map shows on the right faces, the right way up, in a cooked engine capture.
- [ ] Both cultural reviews are recorded, with each requested change resolved.
- [ ] The About sheet shows Name `Marigold Plaza`, Version equal to `VERSION`, and the 256 × 144 artwork, on the TV form and the phone, all read-only; the artwork is the approved dusk image, not the stand-in painting; load time and level size are unchanged within noise.
- [ ] Every independently measured effect has a live setting, and the cast1 comparisons followed the pack HOWTO's procedure (same APK and view, FPS visible, several windows, transitions excluded).
- [ ] The perm page's memory and the mipmap A/B/A are recorded as presented FPS, frame pacing and GPU memory apart from the arena.
- [ ] **The island landmark:** the island, its three houses, landing, candles and canoes are in the level; the lakeshore and lookout stops show it as this plan's views do; it does not move with the Houses slider; its candles follow Candle glow; the island checks pass in the build.
- [ ] Cultural review 1 has looked at the island landmark's candles against the vigil (question 26), with any change made.

### Version B

- [ ] Everything in A's list above that concerns the shared parts, checked again in B's level: 10:08 by day and dusk with the dial at least 10 % (12.9 % by the numbers), each solo and a one-call and a twelve-call hour, entry and clock jumps, both numeral styles, the sun and moon, every setting changing the scene, the seasonal events, every texture map the right way up on B's own surfaces (hill, quay, terraces).
- [ ] `layout_data_island.py` prints "layout holds together", and sites 1 to 8 are still A's.
- [ ] A full Journey loop on B's island shows no clipping or blocked performance, at the laps per quarter chosen (question 24); Still holds the same front view as A.
- [ ] The held view shows the hill and summit lookout left of the clock house and nothing over the clock house's roofline; the lake shows at the edges.
- [ ] The east lookout stop sees the square, the loop and the dial (by the numbers: 86 %, 16 of 16, dial seen).
- [ ] Houses 0, 18 and 35 add and remove whole houses in order on B's island; no house floats or sinks on the slope (each on its terrace).
- [ ] Chromecast: B's readability, frame rate and a sustained run, at the defaults and at maximum settings, measured on B's own level.
- [ ] The About sheet names B's display name, with B's own `VERSION` and artwork.
- [ ] The cultural review of B is recorded: no monument, cemetery, vigil, church or portrait; questions 25 to 28 resolved.
- [ ] If B ships in the Clocks pack: the load-time check and the bundle checklist with both versions in the bundle, and the pack size recorded.

Then the general **Verification checklist** from the shared [plan template](../../../python-tui-lib/templates/todo/plan.md) (steps recorded; tests; regression guard; baseline failures; generated files fresh; real target; before and after evidence; shared state restored; docs; TODO; commits; cleanup), ticked as each phase lands, with **Not verified** listing what was skipped (Will, 2026‑12‑12: "fill out a checklist of verifications and add to plan template"). It is empty until Phase 7. Each version fills its own.

**The screensaver checklists** (new 2026‑12‑12) apply as well: the [level checklist](../howto/screensaver-level-checklist.md) to this level, then the [bundle checklist](../howto/screensaver-bundle-checklist.md) and the [Homeboard integration checklist](../howto/homeboard-screensaver-integration-checklist.md) to the Clocks pack when it ships. Beyond what this plan already covers (settings, Display and About sheets, Houses, Seasonal events, live comparison switches, cast1 acceptance), they add items that become Phase 6 and 7 gates:

- [ ] **Command-line settings.** Level settings are accepted as launch parameters where the host supports them: valid overrides take effect, invalid values are handled, omitted ones keep the defaults, and the invocation is documented (the Time of day and Houses fields are the useful ones to override).
- [ ] **Inputs and licences documented:** authored inputs, imported assets and their licences, generators, schemas, build options, intermediates, the standalone and the final bundle (Codex's maps are recorded in `PROVENANCE.md`).
- [ ] **Incremental build:** an unchanged build does no work, a changed input rebuilds only its dependants.
- [ ] **Persistence:** in-level edits do not persist across launches today (a TODO item), so saved launch overrides are tested apart from the form.
- [ ] **Pack and Homeboard:** the bundle checklist (manifest order, APK assets, stored bundle, digest, unattended playback, system Dream) and the Homeboard checklist (Dream preview metadata, `task test-screensaver-preview-metadata`, Preview and idle playback, interruption).

## Risks and open questions

**Risks.** A cultural misstep is the biggest and the most expensive to undo after release (mitigation: the rules above, Will's two review checkpoints, seasonal ofrendas; with one reviewer and no independent check, the risk is carried by his knowledge of the place). Overdraw on cast1 (a live switch for each effect, the spike first). Thin skeleton limbs below the small-triangle threshold (1.5× scale, an exported-area check). The dial's 12.9 % margin, if the grey-box eye must move back (the dial can grow to 1.8 m). The Journey spline cutting corners (the build's clearance gate). Load time at the end of the Clocks bundle (the bundle is stored; check before deploying). Codex's weekly allowance was at 98 % when the maps were made (resets 2026‑12‑13 21:49, Bangkok time), which limits redos until then.

**Risks the two versions add (2026‑12‑13).** The pack: two standalones carry the texture page twice, about 47 MB more (an estimate) in a bundle that is stored, not compressed. The shared module: a change for one version can break the other, so every shared change rebuilds both and A's byte-identical proof is the first gate. B's camera: a 175 m Journey and a steep hill give the director's spline more corners to cut (B1's clearance gate, with in-between points as A needed). B's hill: the plinths under the hill houses (up to 4.0 m) need terrace walls that read as built, not as stilts. B's island and Janitzio: the cultural risks listed under [Region and cultural care](#region-and-cultural-care), carried by Will's review as for A.

**Open questions for Will:**

1. ~~**Level id:** `mexican_cuckoo_village` (proposed), `marigold_plaza`, or a region id? Permanent once shipped.~~ **Decided: `mexican_cuckoo_village`** (Will, 2026‑12‑12: "take your recommendations").
2. ~~**Hour animal:** the Xoloitzcuintli (recommended, for its iconic link to Día de Muertos) or the hummingbird (the rule's bird)?~~ **Decided: the Xoloitzcuintli**, for its iconic link to Día de Muertos (the HOWTO's bird rule allows an iconic reason); the hummingbird stays as a drawn alternative only.
3. ~~**Ofrendas all year, or only in the Día de Muertos window** (proposed)?~~ **Decided: only in the Día de Muertos window.**
4. ~~**The cultural review:** who, how it is paid for if it is, and two reviews (proposed) or one.~~ **Decided: Will reviews, once at each of the two checkpoints, and there is no second reviewer** (Will, 2026‑12‑12: "i lived in mexico for many years"; "i'm not going to have a second reviewer"). Nothing to arrange or pay for.
5. ~~**Region:** A, Lake Pátzcuaro (recommended for the look), or B, the Oaxaca valleys?~~ **Decided: A, Lake Pátzcuaro** (Will, 2026‑12‑12).
6. ~~**Dial:** Roman numerals with the day-night aperture and lit face (proposed), or 24-hour Arabic rings?~~ **Decided: Roman numerals with the day-night aperture and lit face.**
7. ~~**The clock house as a civic building**, with lantern cupolas and no crosses (proposed)?~~ **Decided: a civic building with lantern cupolas and no crosses.**
8. ~~**No cemetery** in the village (proposed)?~~ **Decided: no cemetery.**
9. ~~**Which seasonal events** to build, from the candidate table?~~ **Decided: all three that fit the region** (Will, 2026‑12‑12: "sure, all of them. why not?"): Día de Muertos, Independence (the Grito) and the posadas season. They stay "candidate, unverified" in the table until each source is read, and the Oaxaca-only events (Noche de Rábanos, the Guelaguetza) are not built.
10. ~~**Sound:** commission original audio, or leave it Off?~~ **Moved to TODO** (Will, 2026‑12‑12): sound is one decision for all screensaver levels, tracked as its own item; the village's Sound setting stays Off until it lands.
11. ~~**Concept art:** should Codex paint the expanded village by day, dusk and night from this layout before the grey-box level?~~ **Decided: yes, three images (day, dusk, night) from the held performance view, painted after the layout is settled** (Will, 2026‑12‑12: "don't know. what makes the most sense?", so the recommendation). Reasons: the layout can still change (question 13, the lookout), so paintings made now could be thrown away; the Codex allowance is nearly used up until it resets (2026‑12‑13 21:49 Bangkok time); and the existing painting plus the grey-box and wireframe views already cover the look. It runs in Phase 0 beside the other work, from a layout drawing, with the prompts kept in the bundle (HOWTO, "Concept art").
12. ~~**Settings:** keep the proposed Papel picado switch and the Time of day preview override? Houses default 18 of 35?~~ **Decided: keep the Papel picado switch and the Time of day preview override, and Houses default 18 of 35** (Will, 2026‑12‑12: "accept recommendation").
13. ~~ **The lookout:** the grey-box shows the clock house hides the square from the whole hillside. Accept the lookout as a roofscape view (proposed; the square is seen from the front and the side keyframes), or move the hillside to one side of the square in a revised layout?~~ **Decided: the alternative, the hillside east of the square** (Will, 2026‑12‑12, after the Phase 0 comparison: "try proposed first but we will probably compare to second", then the alternative chosen from the [Phase 0 results](#5-the-lookout-open-question-13-proposed-against-the-alternative)). Its lookout above the east frontage sees 81 % of the square, all 16 points of the promenade loop and the dial, against 6 %, one point and a dial facing away from the first proposal's. It is now the layout of record in `layout_data.py`, the drawings, the grey-box and wireframe views and the Journey; the first proposal survives only as the comparison variant (`layout_data.BEHIND`). What replaces the hillside behind the clock house in the held view is a Phase 1 note (Phase 1 row), not a decision.
14. ~~ **Perm page size:** start at 2048 × 2048 (proposed), plan the maps to re-cook into a larger page without changing UVs or names, and decide the page when cast1's ceiling is measured (a TODO item now re-measures it). Measure 2048 × 4096 for this village at grey-box time?~~ **Not a question; Will's directive** (2026‑12‑12: "i don't understand the question. my directive is to figure out largest texture page you can make on cast1"): find the largest perm page cast1 can hold, by measurement, and give the maps that page. The measurement is the open TODO "Re-measure how much VRAM cast1 can carry" (now being worked); Phase 0 takes its result and re-cooks the maps into that page. **Decided (Will, 2026‑12‑12):** the measured 64 MiB per-level art budget is accepted (commits `1c80961d9`, `c58896943`), and this village takes the **4096 × 4096 page plan, cooked `GL_RGB5_A1` (`COMPACT_BINARY_ALPHA=1`)**: about 47 MiB with the mip-safe page and its chain, about 17 MiB inside the budget; cooked `GL_RGBA8` it would be about 95 MiB, over the budget. Two rules come with it: black-keyed cutout maps (papel picado, candles, flowers, clock parts, xolo) stay off `MIPMAP_TEXTURES`, because textile's mip-safe page makes their holes opaque, and they are resized with nearest, never a filter, because a filtered resize eats the holes ([Phase 0 results](#3-the-perm-page)).
15. ~~**Flag speed:** leave the papel picado's flutter a pure function of the clock (proposed), or add Gompa's flapping-speed slider, which needs its accumulated phase (a departure from HOWTO T2)?~~ **Decided: a pure function of the clock, as proposed** (Will, 2026‑12‑12: "as you recommend"). Gompa's speed slider can be compared later.
16. ~~**Shared string code:** lift Gompa's string builder into `clock_common/flag_strings.py` for both levels, proved by Gompa's byte-identical rebuild (proposed), or import it from Gompa's directory?~~ **Decided: lift Gompa's string builder into shared code for both levels** (Will, 2026‑12‑12: "sure! obviously"). The cloth sub-HOWTO's `cloth/` module is the first version of it; the TODO to move Gompa and this village onto it carries the work. **2026‑12‑12: the shared [cloth module](../howto/cuckoo-clock-village/cloth/README.md) supersedes the `clock_common/flag_strings.py` lift:** Gompa's `flags.py` and `flagtex.py` call it (its standalone level rebuilt byte-identical) and this village imports it.
17. ~~**About artwork:** which concept image becomes the About sheet's 256 × 144 thumbnail?~~ **Decided: the dusk image Codex paints from the settled layout** (Will, 2026‑12‑12: "sure"); until it exists the current dusk painting stands in, though it shows the crosses and chapel the village must not. **No padlock** on the About rows (Will, 2026‑12‑12: "no padlock, correct"), matching the Gompa's card; the HOWTO says so now.

18. ~~**Numerals against the level checklist.** The level checklist says a clock that shows hour numbers uses 24-hour numbering, `00` to `23`; question 6 decided Roman.~~ **Decided: a live Numerals setting, Roman (default) or Arabic 24-hour** (Will, 2026‑12‑12: "dunno, make it a level setting"). Roman keeps the day-night aperture and lit face, which the HOWTO's D6 allows and which meets the AM and PM rule; Arabic meets the checklist's 24-hour rule.

19. **Version B's id and display name.** Proposed: id `mexican_island_cuckoo_village` (beside `mexican_cuckoo_village`, naming the kind of village), display name **Marigold Island** (a sibling of Marigold Plaza; no apostrophe). Alternatives: `marigold_island`, `mexican_cuckoo_village_island`; Isla Cempasúchil, Marigold Plaza on the Lake. Not Janitzio's name. Ids are permanent once shipped.
20. **A's island in the held view.** The held view cannot see A's lake (52.1° off the axis against a 45.75° half-width, and below the frame), so the island is a Journey landmark (lookout and lakeshore). Accept that (proposed), or move or grow the lake into the view, which changes A's layout of record and its west houses?
21. **One level with a Layout setting, or two levels?** Recommended: two levels (A ships without waiting for B; each is its own Dream clock; runtime cost per level unchanged), at about 47 MB more in the pack (an estimate). One level stores the page once but couples A's release to B and makes the version a setting rather than a Dream choice. See [Two versions, one kit](#two-versions-one-kit).
22. **Does B ship in the Clocks pack with A,** later in the same pack, or in a pack of its own? (With A "for now", proposed: A first; B joins the Clocks pack when its own gates pass.)
23. **The island landmark's houses in A:** the same house kit at its smallest size (proposed: three casas of 2.4 × 2.0 m, the kit's materials and maps), or a smaller kit piece of their own (another model, the same pages)?
24. **B's Journey pace:** its route is 175 m against A's 118 m. Three laps a quarter at A's pace (about 290 s a lap, proposed), or four laps at about 0.8 m/s (A's mean is 0.54 m/s)?
25. **B's summit:** A's open lookout pavilion (proposed), nothing at all, or something else? No statue, figure or monument in any case (Janitzio's summit statue is not copied).
26. **Candles and the vigil:** do A's island candles (all year, Candle glow) read as Janitzio's vigil? Proposed: keep them at the houses' doors and the landing, never in a ring, and leave the Día de Muertos lake candles out of B (no candlelit boats crossing to an island).
27. **Butterfly nets** on B's moored canoes: an honest regional detail (the fishermen of Janitzio are known for them, per [English Wikipedia](https://en.wikipedia.org/wiki/Janitzio)) or a cliché to leave out? Not modelled until Will says.
28. **Naming the inspiration:** should either version's About sheet (or the plan's public text) name Lake Pátzcuaro as the inspiration, or stay with "a pueblo by a lake in Michoacán"?

Decisions are recorded here as they are made: `Decisions (Will, YYYY-MM-DD: "...")`.

- **Decisions (Will, 2026‑12‑12: "1-3, 5-8: take your recommendations"):** questions 1, 2, 3, 6, 7 and 8 take the plan's recommendations as marked above (question 5, Lake Pátzcuaro, was decided separately). Question 11 follows the recommendation (Will, 2026‑12‑12). Question 12 follows the recommendation as well, and 13, 14 and 16 are decided as above (Will, 2026‑12‑12). Question 9 is decided above. Questions 4, 9 and 15 are decided above. No open questions remain.

- **Decisions (Will, 2026‑12‑12: "Lake Pátzcuaro, for sure!"):** the region is A, Lake Pátzcuaro. Region B (the Oaxaca valleys) is set aside, so the events the seasonal table lists for B only (Noche de Rábanos, the Guelaguetza) leave the build candidates, which narrows question 9. The layout, the lake and the lookout stay as drawn for A.

- **Decisions (Will, 2026‑12‑13: why not the island in the lake? option 1 "for now", "may choose #2 later"; then "actually, i want you to do 2 versions using the same resources", "sharing the same models and textures, that is"):** two versions from one kit. Version A keeps every earlier decision (the id `mexican_cuckoo_village`, the hillside east of the square, the Numerals setting, the Xoloitzcuintli, no cemetery, the seasonal events) and gains an island landmark in its lake; version B is the whole village on an island, with the same cast, clock house, dial, effects and settings. Nothing decided earlier changes; the island adds questions 19 to 28.

## Next step

**Released into the Clocks pack, 2027‑01‑02.** Will: “marigold plaza isn't a study; it's a 3d clock / fix page / bundle and deploy”. That is the go-ahead this phase waited for. No separate notes from a second cultural review are recorded, so its box stays open.

- **In the pack:** the last row of [clocks-menu.manifest](../../wflevels/clocks-menu.manifest), with a picker preview, a loading picture, the phone settings page and the rotation timer.
- **The picture:** [dusk.png](2026-12-12-mexican-cuckoo-village/art/dusk.png), painted by Codex from the built layout ([provenance](2026-12-12-mexican-cuckoo-village/art/PROVENANCE.md)). It replaces the concept painting, with its crosses, chapel, portraits and crowd, on the About card.
- **The gallery:** the card is under **Clocks**, no longer under Studies.

- **On the devices (2027‑01‑02, evening):**

| Device | Installed | Marigold Plaza |
|---|---|---|
| cast2 | the full pack, 28 clocks, `fd54f0d74d38…` (`J‑0eab18f73b4f`) | 21.8 and 22.0 FPS over 60 s at night (`J‑c1760f17e70a`, `J‑a17a31c26bd1`); Cloudgate Gompa 18.4 (`J‑56fdcda3737d`). Below the usual floor of 30 |
| cast1 | the full pack, 28 clocks, `fd54f0d74d38…` (`J‑b21b717b81db`, installed after midnight on 3 January). It was refused the evening before with 776 MB free; 1,266 MB was free by 23:48, and a 22 MB test build installed first made more room | 38.9 FPS over 60 s at night, measured in the temporary 19-clock pack (`J‑bb513e0c8eff`) |
| tablet | the full pack, 28 clocks, `fd54f0d74d38…` (`J‑37a583cd33cc`, 3 January). The job is marked failed because the tablet was locked: the install is verified, the app was not opened | not checked |
| Pixel | the full pack, 28 clocks, `fd54f0d74d38…` (`J‑ab9c4edc148e`, 3 January, after pairing again) | not checked |

**For Will, when looking at it on the TV:** the ofrendas, the bunting and the piñata, and the island's candles (question 26).
