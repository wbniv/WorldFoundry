# Marigold Plaza: a Mexican cuckoo clock village

**Status:** plan awaiting review (2026‑12‑12; nothing is built) · **Proposed level id:** `mexican_cuckoo_village` (a proposal: ids are permanent, so Will decides) · **Display name:** Marigold Plaza · **Concept art:** [concept page](2026-12-12-mexican-cuckoo-village/concept.html)

Idea 35 in the [village ideas](../investigations/2026-12-01-cuckoo-village-ideas.md), started from the [village HOWTO](../howto/cuckoo-clock-village.md), its [attached files](../howto/cuckoo-clock-village/) and its [plan template](../howto/cuckoo-clock-village/plan-template.md), not from an older village's plan. The numbers are in [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py), which runs the HOWTO's [layout checks](../howto/cuckoo-clock-village/village_layout_checks.py) and prints "layout holds together"; every drawing and 3D view reads its `layout.json`. TODO entry: "Mexican cuckoo village (Marigold Plaza)" in [TODO.md](../../TODO.md).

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
- **Review:** not arranged yet (open question). Proposed: one or two reviewers of Mexican heritage who know Día de Muertos as it is lived, ideally from the chosen region (for A, someone familiar with Purépecha observance round Lake Pátzcuaro; for B, someone from Oaxaca): someone Will knows, a paid cultural consultant, or an educator at a Mexican cultural institution. I have contacted no one. **When:** twice, after Will approves this plan and before dressing (plan, concept, grey-box, figure designs, texture maps), and before release (the dressed level by day and night, the show, each seasonal event in the running engine). **What it checks:** the skeletons read as affectionate and festive; the charro suits and instruments; the catrina as an original figure, not a caricature; the hour animal's look and role; the ofrendas (patterned frames, no faces, no religious images; all year or only in the window); the clock house as civic; the architecture, palette and any Spanish text; the seasonal events; the display name. **What it produces:** a written record beside this plan (who, date, each change asked for, its resolution). Release waits for the second sign-off.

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

## Shape and camera

- **Footprint 50 × 40 m**, against the German village's 38 × 24. The square is 25 × 10.8 m in front of the clock house (13 m wide, 11 m to the eaves). The hillside rises from y = 12 at 1 m per m to 10 m at the back edge, with a candle-lined stair up to a lookout. The lake (option A) fills the front-left corner.
- **The square's two side frontages are deliberate rows** (Will, 2026‑12‑12: "some places rows are appropriate"): a Mexican plaza is framed by portales, a continuous arcade in front of a row of shops, as round Plaza Vasco de Quiroga. Each frontage is three tiendas behind one portal of stone piers. Every other house is scattered. The checks' row test measures rows across the view (constant y), so these rows along y pass it with the default `rows_max`; nothing was arranged to pass it.
- **Dial 12.9 % of picture height** from the held performance view (the check wants at least 10 %): radius 1.6 m at 7.6 m up, from the front eye at (0, −15.5, 6.0). The grey-box view below measures 12.9 % the same way. Nothing stands in the strip between the eye and the dial (`sight_problems`); the fountain is right of the promenade loop.
- **Journey** (default): a closed tour of about four minutes and 124 m of keyframes: front, lakeshore, market street (under the west portal), the portal corner, the back lane, behind the clock house, then the **separate hillside path** up the candle stair to the lookout and the upper lane, down the east back street, the fountain corner and back. It glides to the front view before each quarter and holds until the event ends. **Still** holds the front view.
- **Clearance:** `layout_data.py` samples the straight segments between keyframes every 0.25 m against every house, the clock house and the lookout (0.6 m pad). It caught a first route that went through five houses. The director's spline and the near plane are checked by the build at grey-box time.
- **Houses: 35 sites, default 18, no fixed count.** 35 is what the footprint holds with the square, lanes, stair and Journey clear and the foreground under the front view empty: a search for further sites that pass every check found only foreground positions that would hide the near half of the square from the front eye. The grey-box at maximum (below) is the judge of "enough". The first twelve sites frame the front view (the two casonas beside the clock house and the six frontage tiendas first); later ones climb the hillside, fill the back streets and reach the corners. A change of count adds or removes the next whole house and never moves the rest.

[![Overhead plan: clock house and four bays, the square's portal frontages, promenade loop, fountain, lake, candle stair, lookout, 35 house sites, the Journey](2026-12-12-mexican-cuckoo-village/layout.png)](2026-12-12-mexican-cuckoo-village/layout.html)

[![The Houses slider at 12, 18 and 35: same order, nothing reshuffles](2026-12-12-mexican-cuckoo-village/houses.png)](2026-12-12-mexican-cuckoo-village/houses.html)

```mermaid
flowchart LR
    F[Front view<br/>Still and every hold] --> L[Lakeshore and dock]
    L --> M[Market street<br/>under the west portal]
    M --> B[Back lane<br/>behind the clock house]
    B --> S[Candle stair<br/>the hillside path]
    S --> K[Lookout and upper lane]
    K --> E[East back street]
    E --> C[Fountain corner]
    C --> F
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
| `:15`, `:30`, `:45` | Performer 1, 2 or 3 steps from its arch to its mark, plays an 8 s solo, returns. |
| `:00` | The catrina steps out; all four take their marks by `:03`, walk one lap of the promenade loop in single file from `:03` to `:17` (27.9 m, about 2.0 m/s for figures at 1.5× scale; half a lap if that reads as hurried), and are back at their marks and arches by `:22`; doors settle by `:24`. |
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
    D->>T: catrina out, all four to their marks (:00 to :03)
    D->>X: call and bob from :01, every 1.4 s, 1 to 12 times
    D->>T: promenade lap, papel picado wave follows the catrina (:03 to :17)
    D->>T: back to the marks and arches (:17 to :22)
    D->>X: back in after the last call, hatch shut by :24
    D->>Cam: rejoin the Journey
```

```mermaid
stateDiagram-v2
    [*] --> Between
    Between --> Hold: camera reaches the front view
    Hold --> Solo: 15, 30, 45 past
    Hold --> Hour: on the hour
    Solo --> Between: 8 s
    Hour --> Between: 24 s
    Between --> Between: any settings change, Journey or Still
```

**Entry mid-show and clock jumps:** every pose, light and camera position is a pure function of the local wall clock (HOWTO T1, T2), so a start at `10:00:10` shows the procession in progress and the animal at its right call at once; a forward or backward correction never replays missed calls (T3). Parked figures stay inside the room bounds ([FAQ](../level-design-troubleshooting.md#parked-actor-outside-room)); the reference model's self-test asserts it.

## Time, dial and numerals

- **Numerals:** Roman, I to XII, as a hand-painted civic clock would carry, composited by script onto Codex's blank dial (generators misdraw numerals).
- **Which half of the day (D6):** a **day-night aperture** above VI shows a sun from 06:00 to 18:00 and a moon from 18:00 to 06:00, and the **dial face is lit** after dusk. Because the switch is at exactly 06:00 and 18:00, every reading is unambiguous: of 10:08 and 22:08, one shows the sun and the other the moon, and so for every hour. Alternative: the German village's 24-hour Arabic rings (open question 6).
- **Night:** the dial face is prelit and stays readable; the arches are lit; the performers' bone-white skulls read against them.
- **Source of truth:** `timeline.py` first, then the zForth director, tested against it in the real VM (T4), including the seasonal windows' edges.

[![Front elevation by day at 10:00:05: the Xolo calling, four performers in their arches, Roman numerals, sun in the aperture](2026-12-12-mexican-cuckoo-village/elevation.png)](2026-12-12-mexican-cuckoo-village/elevation.html)

[![Front elevation at night, 21:40: candles, window lights, lit dial, moon in the aperture, hatch closed](2026-12-12-mexican-cuckoo-village/elevation-night.png)](2026-12-12-mexican-cuckoo-village/elevation-night.html)

## World and life

- **Ground and hillside:** cobbled square, earth lanes, dry grass on the hillside, all tiling maps; the ground runs out to the skydome.
- **Sky:** the shared [sky_dome.py](../../wflevels/clock_common/sky_dome.py) with Codex's daylight panorama of a lake basin, pine hills and distant volcanic cones (no buildings); night and twilight tinted from it; draw only the layers each moment needs.
- **Day and night** on the HOWTO recipe (dawn 05:30–06:30, dusk 17:30–18:30; dome opacity on mailbox 3051, light colours on 3048–3050) with a deeper violet night tint toward the painting. Windows come on in a fixed stagger.
- **Candle glow** (a setting): candles on the stair, at the lookout, on sills and, in the Día de Muertos window, on the ofrendas. One mesh per cluster, prelit flames that flicker by the German village's [Option A](2026-11-22-cuckoo-village-candle-flicker.md) (two shapes swapped by visibility at 2.3 and 3.7 revolutions a second), so a pure function of the clock; a glow halo card goes with the flames in one setting.
- **Marigolds** (a setting): opaque textured mounds on the fast opaque path, not alpha-cut cards; a few modelled heads in the foreground. Reduced keeps the foreground and planters; Off removes them.
- **Papel picado** (a setting): over the square the strings run **front to back along its sides**, plus one along the portal roof edge under the dial and others across the market street and the back lane. The first grey-box render had strings across the square, and they hid the arches and performers from the front view (D3), so they moved; see [Mockups](#mockups).
- **Fountain** (a setting): opaque stone basin, two or three water sheets scrolled as a function of the clock.
- **Life between shows:** the papel picado stirs, lake water glints, a canoe drifts at the dock, candles flicker; repeating patterns use periods that divide 3600 s and seconds since the hour.
- **Kit:** plaster wall panels in five colours, tile roofs, cantera arches, piers and steps, doors and windows (lit and unlit by UV swap), balconies, lanterns, planters, flower cards. Bases at local z = 0, solid models single-sided, loose flat faces (petals, papel picado) double-sided.

## Settings

One `MexicanVillageSettings` holder on the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level) (pre-approved), ending with `@include global_settings.inc`, opened by holding OK for one second.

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
| Sound | On / Off | not in the holder until original or licensed audio exists | Off until then; no looped music or speech; short original cues only (a call per count, at most a short phrase per solo); mariachi tunes only with a recorded licence |
| Show framerate | On / Off | the global Display sheet | global |

[![Level Settings form replica, Houses focused](2026-12-12-mexican-cuckoo-village/settings.png)](2026-12-12-mexican-cuckoo-village/settings.html)

[![Level Settings form replica, Seasonal events focused](2026-12-12-mexican-cuckoo-village/settings-seasonal.png)](2026-12-12-mexican-cuckoo-village/settings-seasonal.html)

**Seasonal events, candidates, unverified**, each a pure function of the local date and clock:

| Event | Window, local date (proposal) | What the village shows | Source | Region |
|---|---|---|---|---|
| Día de Muertos | 31 Oct 00:00 to 2 Nov 23:59 | Ofrenda tables beside the square (patterned frames, no faces, no religious images), a marigold-petal path from the stair to the square, more candles, lake candles at night | [UNESCO](https://ich.unesco.org/en/RL/indigenous-festivity-dedicated-to-the-dead-00054); Michoacán 1 and 2 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/dia-de-muertos-patzcuaro.html)); Oaxaca's 2026 programme 26 Oct to 3 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/oaxaca-fiesta-dia-de-muertos.html)) | both |
| Independence (the Grito) | 15 Sep 18:00 to 16 Sep 23:59 | Green, white and red bunting and lanterns; no flag or coat of arms | [Expansión](https://politica.expansion.mx/sociedad/2026/09/14/que-se-celebra-15-y-16-de-septiembre-mexico) | both |
| The posadas season | 16 to 24 Dec | Paper lanterns and one piñata over the square; no procession, no nativity figures (a religious observance) | [Mexico News Daily](https://mexiconewsdaily.com/culture/primer-why-do-mexicans-celebrate-posadas), [Expansión](https://expansion.mx/tendencias/2024/12/06/cuando-inician-las-posadas-navidenas-en-mexico) | both |
| Noche de Rábanos | 23 Dec | Carved-radish stalls on the square | [México Desconocido](https://www.mexicodesconocido.com.mx/noche-de-rabanos-oaxaca-tradicion-diciembre.html), [Visit Mexico](https://visitmexico.com/en/actividad/832/-) | B only |
| Guelaguetza | The two Mondays after 16 July (a week later when the first falls on 18 July) | Banners and garlands; no dancers copied without the review's advice | [Mexican embassy to the Holy See](https://embamex.sre.gob.mx/vaticano/index.php/noticias/771-la-guelaguetza) | B only |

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

**1. Model catalogue.** Triangle counts are **estimates for planning, not measurements**; the grey-box level's export counts them.

| Model or kit piece | Count at maximum | Triangles each (estimate) | Texture pages |
|---|---|---|---|
| House (casa, casona, tienda, patio house): walls, gable roof with eaves, door, windows, sills | 35 | about 120 | `plaster-*`, `roof-tiles`, `doors-windows`, `stone-cantera`, `timber` |
| Portal frontage: piers and roof | 2 | about 90 | `stone-cantera`, `roof-tiles` |
| Clock house: walls, gable, two cupolas, portal of five arches, door | 1 | about 600 | `plaster-terracotta`, `stone-cantera`, `roof-tiles`, `timber` |
| Dial, ring, two hands, day-night aperture | 1 | about 150 | `dial-face` (numerals composited), `clock-parts` |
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
| Papel picado strings | 8 | about 30 | `papel-picado` |
| Candles, two flame shapes, halos | about 60 | 18 | `candles` |
| Ofrendas (seasonal) | 2 | about 150 | `ofrenda`, `candles`, `marigold-mass` |
| Skydome (day, twilight, night) | 3 | about 256 | `sky-panorama` |
| Lanterns and balconies (flat colour) | about 30 | about 20 | none |

The estimates add to about 13 600 triangles at maximum, inside the starting cap under [Cost and budget](#cost-and-budget).

**2. Texture pages.** A one-room level keeps every texture in its perm page, which textile-rs grows up to 2048 × 2048: 16 MiB, the per-level budget on cast1 ([level guide](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)). In 256 × 256 cells that is 64, and this allocation uses 60 (the hummingbird takes the xolo's cell if chosen). The palette comes from the concept painting, measured from it: terracotta `#a44834`, oxblood `#6f3228`, cream `#f1c397`, coral `#e18058`, sand `#d99b76`, violet `#635a94`, mauve `#895d7e`, plum `#453943`, plus marigold `#f29a1d`, magenta `#c2337a` and turquoise `#3aa0c8` for the accents. Pure black is the engine's transparent key ([FAQ](../level-design-troubleshooting.md#texture-colour-disappears-in-game-transparent-key-0x0000)): cutout sheets use it deliberately, and the pack script lifts it to near-black on opaque maps.

| Map | Page | Source size (px) | Engine cell (px) | Tiles | UV grid | Palette | Used by | Prompt |
|---|---|---|---|---|---|---|---|---|
| ![plaster-terracotta](2026-12-12-mexican-cuckoo-village/tex/plaster-terracotta.png) | `plaster-terracotta` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | terracotta #a44834 | houses (casa, casona), clock house walls | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/plaster-terracotta.txt) |
| ![plaster-ochre](2026-12-12-mexican-cuckoo-village/tex/plaster-ochre.png) | `plaster-ochre` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | ochre, sand #d99b76 | houses, tiendas | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/plaster-ochre.txt) |
| ![plaster-cobalt](2026-12-12-mexican-cuckoo-village/tex/plaster-cobalt.png) | `plaster-cobalt` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cobalt, violet #635a94 | houses | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/plaster-cobalt.txt) |
| ![plaster-rose](2026-12-12-mexican-cuckoo-village/tex/plaster-rose.png) | `plaster-rose` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | rose, coral #e18058 | houses, tiendas | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/plaster-rose.txt) |
| ![plaster-turquoise](2026-12-12-mexican-cuckoo-village/tex/plaster-turquoise.png) | `plaster-turquoise` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | turquoise #3aa0c8 | houses, lookout | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/plaster-turquoise.txt) |
| ![stone-cantera](2026-12-12-mexican-cuckoo-village/tex/stone-cantera.png) | `stone-cantera` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cream #f1c397 | arches, piers, portales, steps, stair, fountain, lookout, window surrounds | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/stone-cantera.txt) |
| ![roof-tiles](2026-12-12-mexican-cuckoo-village/tex/roof-tiles.png) | `roof-tiles` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | terracotta, oxblood #6f3228 | every roof, cupolas, portal roofs | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/roof-tiles.txt) |
| ![cobbles](2026-12-12-mexican-cuckoo-village/tex/cobbles.png) | `cobbles` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | cream, sand | the square | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/cobbles.txt) |
| ![earth](2026-12-12-mexican-cuckoo-village/tex/earth.png) | `earth` | 1024 × 1024 | 256 × 256 | yes | 1 x 1 | oxblood, sand | lanes, ground | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/earth.txt) |
| ![hill-grass](2026-12-12-mexican-cuckoo-village/tex/hill-grass.png) | `hill-grass` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | dry gold-green | the hillside | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/hill-grass.txt) |
| ![timber](2026-12-12-mexican-cuckoo-village/tex/timber.png) | `timber` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | brown, faded turquoise | doors, hatch doors, dock, canoe, balconies | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/timber.txt) |
| ![marigold-mass](2026-12-12-mexican-cuckoo-village/tex/marigold-mass.png) | `marigold-mass` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | marigold #f29a1d | marigold mounds and planters, ofrenda arches, petal path | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/marigold-mass.txt) |
| ![water](2026-12-12-mexican-cuckoo-village/tex/water.png) | `water` | 1254 × 1254 | 256 × 256 | yes | 1 x 1 | violet, teal | lake, fountain sheets (scrolled) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/water.txt) |
| ![doors-windows](2026-12-12-mexican-cuckoo-village/tex/doors-windows.png) | `doors-windows` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | timber, cream | every house: door, window unlit and lit (UV swap), shop window | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/doors-windows.txt) |
| ![flowers](2026-12-12-mexican-cuckoo-village/tex/flowers.png) | `flowers` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | magenta #c2337a, marigold | flower clusters on walls, balconies and pots (cutout cards) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/flowers.txt) |
| ![papel-picado](2026-12-12-mexican-cuckoo-village/tex/papel-picado.png) | `papel-picado` | 1254 × 1254 | 512 × 512 | no | 4 x 2, black key | all accents | papel picado strings (one mesh per string, fin deformer) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/papel-picado.txt) |
| ![ofrenda](2026-12-12-mexican-cuckoo-village/tex/ofrenda.png) | `ofrenda` | 1024 × 1024 | 512 × 512 | no | 2 x 2 | cream, orange, purple | the seasonal ofrenda tables | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/ofrenda.txt) |
| ![candles](2026-12-12-mexican-cuckoo-village/tex/candles.png) | `candles` | 1254 × 1254 | 512 × 512 | no | 2 x 2, black key | cream, gold | candles, the two flame shapes, glow halo | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/candles.txt) |
| ![clock-parts](2026-12-12-mexican-cuckoo-village/tex/clock-parts.png) | `clock-parts` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | blue-black, gold | hour and minute hands, day-night aperture discs | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/clock-parts.txt) |
| ![dial-face](2026-12-12-mexican-cuckoo-village/tex/dial-face.png) | `dial-face` | 1254 × 1254 | 512 × 512 | no | 1 x 1, numerals composited | cream, gold, marigold | the dial (Roman numerals by compose_dial.py) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/dial-face.txt) |
| ![xolo](2026-12-12-mexican-cuckoo-village/tex/xolo.png) | `xolo` | 1254 × 1254 | 512 × 512 | no | 2 x 2, black key | slate grey, marigold | the Xoloitzcuintli (default hour animal) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/xolo.txt) |
| ![hummingbird](2026-12-12-mexican-cuckoo-village/tex/hummingbird.png) | `hummingbird` | 1024 × 1024 | 512 × 512 | no | 2 x 2, black key | emerald, magenta | the hummingbird (bird alternative; takes the xolo cell if chosen) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/hummingbird.txt) |
| ![mariachi](2026-12-12-mexican-cuckoo-village/tex/mariachi.png) | `mariachi` | 1024 × 1024 | 512 × 512 | no | 2 x 2 | black, silver, bone | guitarist, violinist, trumpeter | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/mariachi.txt) |
| ![catrina](2026-12-12-mexican-cuckoo-village/tex/catrina.png) | `catrina` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | magenta, purple, bone | the catrina dancer | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/catrina.txt) |
| ![instruments](2026-12-12-mexican-cuckoo-village/tex/instruments.png) | `instruments` | 1254 × 1254 | 512 × 512 | no | 2 x 2 | honey wood, brass | guitar, violin, trumpet | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/instruments.txt) |
| ![sky-panorama](2026-12-12-mexican-cuckoo-village/tex/sky-panorama.png) | `sky-panorama` | 1536 × 1024 | 768 × 256 | no | panorama, 3:1 band | warm sky, pine, blue cones | the skydome (day; night and twilight tinted from it by sky_dome.py) | [prompt](../../wflevels/mexican_cuckoo_village/textures/prompts/sky-panorama.txt) |

**3. Generated.** Every map was rendered by Codex's built-in image generator (`codex exec -m gpt-6.1-terra`, high effort) from a prompt I wrote, by [run_codex.py](../../wflevels/mexican_cuckoo_village/textures/run_codex.py), with a crop of the concept painting that leaves out its crosses, portraits and dog attached as the palette reference. Prompts: [textures/prompts/](../../wflevels/mexican_cuckoo_village/textures/prompts/), one per page plus [_common.txt](../../wflevels/mexican_cuckoo_village/textures/prompts/_common.txt) (art direction only). Full-resolution PNGs: [textures/src/](../../wflevels/mexican_cuckoo_village/textures/src/). Provenance (tool, model, date, prompt, SHA-256 of the raw output and of the committed file): [PROVENANCE.md](../../wflevels/mexican_cuckoo_village/textures/PROVENANCE.md). The dial's numerals are composited by [compose_dial.py](../../wflevels/mexican_cuckoo_village/textures/compose_dial.py). The engine pages are packed later, by the level's pack script, from [catalogue.py](../../wflevels/mexican_cuckoo_village/textures/catalogue.py). A map is accepted for the level only after a cooked engine capture shows it on the right faces, the right way up ([atlas notes](../level-building.md#textured-blender-assets-atlas-and-runtime-checks)).

**Checked by eye, and redone.** I looked at every map at full size, tiled each repeating map 2 × 2 to look at its seams, and measured each wrap edge against the image's own pixel-to-pixel change. Five failed and were redone the same day, one at a time:

- `plaster-rose` came back **byte-identical to `plaster-turquoise`**: with four Codex jobs in parallel, one job copied another job's image. `run_codex.py` now refuses an image identical to another map's and defaults to one job.
- `doors-windows`: the lit and unlit windows had different shapes (one arched, one rectangular), so a UV swap could not turn the lights on; the prompt now names one identical rectangular window.
- `sky-panorama`: a dusk sky, mirror-symmetric, where the skydome needs a daylight panorama to tint night and twilight from; redone in midday daylight.
- `marigold-mass` and `water`: visible wrap seams; redone with a stronger seamless-repeat instruction. The new marigold map tiles cleanly; the new water map still measures a faint vertical seam, which the pack script's tiling check (or a later redo) settles.

Accepted with notes: `plaster-terracotta` is busier than real lime plaster (grey blotches where it shows chips); `cobbles` and `earth` carry candy-coloured stones, in keeping with the painting's palette; the sky's left and right edges are joined by `sky_dome.py`, as for every village. The hummingbird and the Xoloitzcuintli are both original and friendly; the catrina and mariachi faces are original calavera designs; the ofrenda frames hold flowers. Committed size: 27 PNGs in `textures/src/`, 26.2 MB of generated maps plus the composited dial, each a 256-colour palettized PNG at its generated resolution (the sky full colour). They live with the level, not the plan, because the level's pack script reads them; the plan bundle holds only the 128-pixel thumbnails.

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
| [The lookout](2026-12-12-mexican-cuckoo-village/greybox-hillside.html) | Journey keyframe at the top of the hillside path | the hillside view: roofs, and the clock house from behind | **the clock house hides the square from the whole hillside**; a search of every hillside point, and of a lookout raised to 22 m, found no clear line to the square's centre. The lookout is a roofscape view; see open question 13 |

[![Grey-box, held performance view](2026-12-12-mexican-cuckoo-village/greybox-performance.png)](2026-12-12-mexican-cuckoo-village/greybox-performance.html)

[![Grey-box, Journey keyframe: market street](2026-12-12-mexican-cuckoo-village/greybox-market-street.png)](2026-12-12-mexican-cuckoo-village/greybox-market-street.html)

[![Grey-box, high oblique of the whole footprint](2026-12-12-mexican-cuckoo-village/greybox-oblique.png)](2026-12-12-mexican-cuckoo-village/greybox-oblique.html)

[![Grey-box, the lookout on the hillside path](2026-12-12-mexican-cuckoo-village/greybox-hillside.png)](2026-12-12-mexican-cuckoo-village/greybox-hillside.html)

**Wireframe views** of the same scene: [performance view](2026-12-12-mexican-cuckoo-village/wireframe-performance.html) and [oblique](2026-12-12-mexican-cuckoo-village/wireframe-oblique.html) (dial in gold, figures and animal in pink, ground in blue).

[![Wireframe, held performance view](2026-12-12-mexican-cuckoo-village/wireframe-performance.png)](2026-12-12-mexican-cuckoo-village/wireframe-performance.html)

[![Wireframe, high oblique](2026-12-12-mexican-cuckoo-village/wireframe-oblique.png)](2026-12-12-mexican-cuckoo-village/wireframe-oblique.html)

**Flat drawings** are under [Shape and camera](#shape-and-camera) (overhead plan, Houses at 12, 18 and 35) and [Time, dial and numerals](#time-dial-and-numerals) (day and night elevations); the bird alternative under [The cast](#the-cast); the settings form replicas under [Settings](#settings). **Day, dusk, night and performance art:** only the concept painting (dusk, performance) exists; day and night are the elevations, which are drawings, not art (open question 11).

**The bundle:** [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py) (numbers and checks, writes [layout.json](2026-12-12-mexican-cuckoo-village/layout.json)); [build_mockups.py](2026-12-12-mexican-cuckoo-village/build_mockups.py) (drawings, forms, 3D pages); [build_catalogue.py](2026-12-12-mexican-cuckoo-village/build_catalogue.py) (thumbnails, contact sheet, the texture table); [concept.html](2026-12-12-mexican-cuckoo-village/concept.html). Rebuild in the bundle: `python3 layout_data.py && python3 build_mockups.py && python3 build_catalogue.py && ../../howto/cuckoo-clock-village/render_pngs.sh . && python3 build_mockups.py --shrink`.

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

## Cost and budget

**Nothing is measured yet.** Other levels' measurements are quoted for scale only.

- **Reference:** Yule Lads' Cove on cast1 measured a median of 40.6 to 47.0 fps, 9.9 to 11.6 ms of CPU a frame, 12 100 to 13 951 triangles and 113 to 130 draws ([its cost section](2026-12-02-icelandic-cuckoo-village.md#cost-on-cast1-2026-12-11)); the limit was on the GPU or presentation side. This village's risks are on that side too: candle halos, marigold masses, fountain sheets and the sky; and the Advent village found its textured ground cost frames on cast1 ([its finding](2026-12-01-advent-24-buildings.md#what-costs-the-frames-the-textured-ground-2026-12-03)).
- **Starting caps** (proposals, to be replaced by measurement): about 14 000 triangles and about 130 draws in any view at maximum settings; textures within the 2048 × 2048 perm page (60 of 64 cells allocated).
- **Gate:** no steady 5 s window below 30 fps at the defaults, **at maximum settings (Houses 35, every effect on)**, and through the hour's show; 60 fps is the aim.
- **How it is measured, at grey-box time:** the one-level probe method of the Yule Lads' Cove and Gompa plans (`--frame-profile`, coordinator `check` jobs of 100 s), then A/B/A on each effect's own setting (Marigold density, Candle glow, Fountain, Papel picado, Parade) and on Houses 18 against 35, with FPS visible and the camera and the other settings held. The frame profile has no GPU timer, so overdraw is inferred from the switches; a GPU-timed capture ranks causes if they do not explain a shortfall.

## Build and gates

- **Directory:** `wflevels/mexican_cuckoo_village/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a `README.md`; `textures/` already holds the prompts, source maps, provenance and catalogue.
- **Order** (the HOWTO's Process): spike the risky effects on a device (candle clusters with halos, marigold mounds, fountain sheets), grey-box the sightlines and camera route; clock first (`timeline.py`, director, VM test); cultural review 1; dress the troupe and animal, then the village; settings and seasonal events; cultural review 2; PC verification, then devices in the HOWTO's batch order, deployed only when Will says so.
- **Gates:** `python3 layout_data.py` prints "layout holds together" (passes now); the timeline self-test (every actor inside the room at random times); the real-VM test against `timeline.py`; the build's near-plane clearance along the whole route; a PC run with captures at the acceptance times; the texture-map engine capture; then device checks and the [load-time check](../howto/cuckoo-clock-village.md#load-time-and-the-pack).
- No engine change beyond the pre-approved settings holder without Will's permission.

## Acceptance

From the [HOWTO](../howto/cuckoo-clock-village.md#acceptance-checklist), with this village's specifics:

- [ ] 10:08 reads correctly by day and at dusk; the dial is at least 10 % of frame height in the performance view.
- [ ] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance; Still holds the same front view.
- [ ] Every setting visibly changes the running level; with every effect off, the clock and the hour count stay readable.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded, at the defaults and at maximum settings.
- [ ] The sun shows at 06:00 and 17:59, the moon at 18:00 and 05:59.
- [ ] Houses 0, 18 and 35 add and remove whole houses in order, and nothing else moves.
- [ ] Each chosen seasonal event shows from a start inside its window and after a date jump into and out of it; Seasonal events Off hides it.
- [ ] Every texture map shows on the right faces, the right way up, in a cooked engine capture.
- [ ] Both cultural reviews are recorded, with each requested change resolved.

## Risks and open questions

**Risks.** A cultural misstep is the biggest and the most expensive to undo after release (mitigation: the rules above, two reviews, seasonal ofrendas). Overdraw on cast1 (a live switch for each effect, the spike first). Thin skeleton limbs below the small-triangle threshold (1.5× scale, an exported-area check). The dial's 12.9 % margin, if the grey-box eye must move back (the dial can grow to 1.8 m). The Journey spline cutting corners (the build's clearance gate). Load time at the end of the Clocks bundle (the bundle is stored; check before deploying). Codex's weekly allowance was at 98 % when the maps were made (resets 2026‑12‑13 21:49, Bangkok time), which limits redos until then.

**Open questions for Will:**

1. **Level id:** `mexican_cuckoo_village` (proposed), `marigold_plaza`, or a region id? Permanent once shipped.
2. **Hour animal:** the Xoloitzcuintli (recommended, for its iconic link to Día de Muertos) or the hummingbird (the rule's bird)?
3. **Ofrendas all year, or only in the Día de Muertos window** (proposed)?
4. **The cultural review:** who, how it is paid for if it is, and two reviews (proposed) or one.
5. **Region:** A, Lake Pátzcuaro (recommended for the look), or B, the Oaxaca valleys?
6. **Dial:** Roman numerals with the day-night aperture and lit face (proposed), or 24-hour Arabic rings?
7. **The clock house as a civic building**, with lantern cupolas and no crosses (proposed)?
8. **No cemetery** in the village (proposed)?
9. **Which seasonal events** to build, from the candidate table?
10. **Sound:** commission original audio, or leave it Off?
11. **Concept art:** should Codex paint the expanded village by day, dusk and night from this layout before the grey-box level?
12. **Settings:** keep the proposed Papel picado switch and the Time of day preview override? Houses default 18 of 35?
13. **The lookout:** the grey-box shows the clock house hides the square from the whole hillside. Accept the lookout as a roofscape view (proposed; the square is seen from the front and the side keyframes), or move the hillside to one side of the square in a revised layout?

Decisions are recorded here as they are made: `Decisions (Will, YYYY‑MM‑DD: "...")`.

## Next step

After Will's review: the decisions above are recorded here, then the grey-box level build in `wflevels/mexican_cuckoo_village/` with the device spike, then the HOWTO's order (clock first, cultural review 1, dressing, settings and seasonal events, cultural review 2, packaging).
