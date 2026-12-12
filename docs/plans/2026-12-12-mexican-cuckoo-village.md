# Marigold Plaza: a Mexican cuckoo clock village

**Status: design plan, 2026‑12‑12, awaiting Will's review. Nothing is built: no grey-box, no level, no device work.** Working name. Idea 35 in the [village ideas](../investigations/2026-12-01-cuckoo-village-ideas.md) ("the strongest parade, with strong colour against a night sky and lots of candles"), started from the [village HOWTO](../howto/cuckoo-clock-village.md) and its [attached files](../howto/cuckoo-clock-village/), not from an older village's plan. The layout numbers are in [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py), which runs the HOWTO's [layout checks](../howto/cuckoo-clock-village/village_layout_checks.py) and prints "layout holds together"; every drawing below reads them. TODO entry: "Mexican cuckoo village (Marigold Plaza)" in [TODO.md](../../TODO.md).

Facts about Mexican places, customs and dates in this plan are **candidates found in public sources, not verified**. Each is cited where it is used, and the cultural review below is where they get checked.

## Will's brief

Will asked for a new screensaver village from the concept page [Marigold Plaza: a Día de Muertos cuckoo village](2026-12-12-mexican-cuckoo-village/concept.html) (copied into the bundle, links fixed). Its brief, in short:

- A fictional Mexican pueblo celebrates remembrance in a candlelit square. Skeleton mariachis and catrinas parade past marigolds and family ofrendas. A **Xoloitzcuintli** comes out of a hatch above the dial and calls the hour. The square is festive and affectionate, with room for quiet remembrance as well as music.
- Use the painting for colour, silhouette and atmosphere, and expand beyond its frame into several streets and a hillside. Grey-box at least as large as the German village (38 × 24 units).
- Dial, hands, dog, hatch doors and performers are separate movable parts. **Four performers** in visible resting bays: guitarist, trumpeter, violinist and catrina dancer, with readable arm pivots, a turn and skirt silhouette for the dancer, and clear return routes.
- The dial, hatch and parade stay clear in the held performance view; the dial is at least 10 % of frame height. A clear foreground route and a **separate hillside path** for the touring camera. Do not copy the painting's crowd.
- A small reusable kit: plaster façades, tile roofs, arches, steps, flower clusters. Papel picado and marigold masses mostly as texture, a few modelled foreground accents. Candle flames and water are optional effects; test overdraw and draw calls on target hardware.
- Original, respectful details: ofrendas commemorate people, and Día de Muertos is a living tradition. Research a specific regional inspiration, seek informed cultural review before release, and do not copy real family portraits or religious artwork.
- Suggested live settings: Camera (Journey or Still), Time of day, Parade, Marigold density, Candle glow, Fountain, Sound (only once audio exists). The clock and the hour count stay readable with the effects off.

[![The concept painting: generated art, not a capture or a layout](2026-12-12-mexican-cuckoo-village/concept-painting.png)](2026-12-12-mexican-cuckoo-village/concept.html)

The painting is generated concept art, kept as a colour and mood target. What this plan changes from it: the bell towers lose their crosses and the clock house becomes a civic building, not a church; the hillside chapel becomes a lookout; the ofrenda portraits become patterned frames with no faces; the crowd becomes four performers; the dial's baton markers become Roman numerals (see [Dial](#time-dial-and-camera)).

## Level id and name (Will's decision)

| | Proposal | Why |
|---|---|---|
| **Level id** | `mexican_cuckoo_village` | Matches `iceland_cuckoo_village` and `dutch_cuckoo_village`; names the kind of village, not a region or a display name that may still change. |
| Display and menu name | **Marigold Plaza** | From the concept page. No apostrophe, so the settings holder's strings are safe (the Yule Lads' Cove trap in the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level)). |
| Settings holder | `MexicanVillageSettings` | Appended at the end of `objects.mac`, as the recipe requires. |
| Directory | `wflevels/mexican_cuckoo_village/` | |

**The id is permanent once it ships**: saved Dream choices and the phone settings keys use it ([HOWTO, step 1](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package)). Alternatives: `marigold_plaza` (ties the id to a name that might change) or a region id such as `patzcuaro_cuckoo_village` (only if Will picks a region and wants it named). This is open question 1.

## Region: two candidates

The concept asks for a specific regional inspiration. A village that represents a real place also owes that place's seasonal events (the HOWTO's seasonal rule). Two candidates, both from public sources and **not verified**:

| | A. Lake Pátzcuaro, Michoacán (recommended for the look) | B. Valles Centrales of Oaxaca |
|---|---|---|
| Architecture | Portales (arcades) round [Plaza Vasco de Quiroga](https://www.mexicodesconocido.com.mx/plaza-vasco-de-quiroga-patzcuaro.html), adobe houses and red tile roofs ([INAH visitor guide, PDF](https://www.difusion.inah.gob.mx/images/guias/patzcuaro.pdf)). [Lonely Planet](https://www.lonelyplanet.com/mexico/patzcuaro/attractions/plaza-vasco-de-quiroga/a/poi-sig/433878/361677) says the plaza has no church on it, which suits a civic clock house. | Plaster and stone towns in a valley ringed by hills. |
| Día de Muertos | The Noche de Muertos round the lake on 1 and 2 November, with a candlelit vigil in the cemetery on the island of Janitzio ([México Desconocido: Pátzcuaro](https://www.mexicodesconocido.com.mx/dia-de-muertos-patzcuaro.html), [Janitzio](https://www.mexicodesconocido.com.mx/dia-de-muertos-en-janitzio-michoacan.html)). | Street **comparsas** (parades): the 2026 programme ran 26 October to 3 November with a Gran Comparsa on 31 October ([México Desconocido: Oaxaca 2026](https://www.mexicodesconocido.com.mx/oaxaca-fiesta-dia-de-muertos.html)). The Muerteada of San Agustín Etla is described only in travel blogs I found. |
| What it gives the level | The painting's tile roofs, arcades and hillside; a lake as a distinct Journey district. | The strongest real parade tradition behind a parade village. |
| Other events | none found yet beyond the above | [Noche de Rábanos](https://www.mexicodesconocido.com.mx/noche-de-rabanos-oaxaca-tradicion-diciembre.html), 23 December; the [Guelaguetza](https://embamex.sre.gob.mx/vaticano/index.php/noticias/771-la-guelaguetza) on two Mondays in July |

The two are close: A matches the picture, B matches the parade. **My recommendation is A**, with the village fictional ("a pueblo by a lake in Michoacán"), because the painting already reads as A and the lake gives the tour a district no other village has. The vigil on Janitzio is a family observance in a cemetery; the village shows the plaza, not the cemetery (open question 8). The house colours I expected for Pátzcuaro (white walls, oxblood bases) were **not** confirmed by my searches, so the palette stays the painting's until the review says otherwise. The layout below draws option A's lake; option B replaces it with maize fields and agave and changes nothing else.

## The cast and the show

Standards C1 to C5: a troupe of four that belongs to the place, an hour animal with a hatch, every performer visible in its own bay between shows.

**The hour animal: a Xoloitzcuintli.** A hairless Mexican dog breed; in Mexica belief, as popular sources tell it, the dog guides the souls of the dead across a river of the underworld ([AKC breed history](https://www.akc.org/expert-advice/dog-breeds/xoloitzcuintli-history/), [El Universal](https://www.eluniversal.com.mx/english/xoloitzcuintle-mexican-hairless-dog-who-will-guide-you-underworld/); candidate, not verified). Slate grey, big upright ears, a marigold garland. Its doors are a lunette above the dial ([elevation](#time-dial-and-camera)).

**The troupe.** Skeleton figures in the calavera tradition. Mariachi is on UNESCO's list (2011), and the ensemble it describes plays trumpets, violins, the vihuela and the guitarrón ([UNESCO](https://ich.unesco.org/en/RL/mariachi-string-music-song-and-trumpet-00575)); the "guitarist" may better be a vihuela or guitarrón player (a question for the review). La Catrina began as José Guadalupe Posada's *Calavera Garbancera* (about 1910 to 1913) and was given a body and her name in Diego Rivera's 1946–47 mural ([Gobierno de México](https://www.gob.mx/epn/en/articulos/la-catrina-a-living-feature-of-mexico), [Wikipedia](https://en.wikipedia.org/wiki/La_Calavera_Catrina)). Ours is an original figure in that tradition, copied from neither.

| Bay | Performer | Prop and silhouette | Movement (each different, C1 guideline) | Plays at |
|--:|---|---|---|---|
| 1 | Guitarist | Guitar (or vihuela), charro suit with silver buttons, wide sombrero | Strumming forearm (elbow pivot), sways side to side as it steps | `:15` solo |
| 2 | Violinist | Violin and long bow | Long bowing strokes (shoulder and elbow pivots), head tilts, rises on its toes | `:30` solo |
| 3 | Trumpeter | Trumpet | Raises the bell skyward on a long note (shoulder pivot), leans back | `:45` solo |
| 4 | Catrina dancer | Wide flowered hat, flared skirt, fan | Full turns about her own axis with the skirt flaring (two skirt shapes swapped, as the German candles do); leads the promenade | `:00`, leads |

**The thing only this place does (guideline):** as the catrina leads the promenade, the papel picado over the square ripples in a wave that follows her round the loop, one coarse string mesh per string moved by the engine's fin deformer (the [prayer-flag spike](../investigations/2026-12-02-prayer-flag-spike.md): about 0.3 ms for 240 flags, so one actor per flag is ruled out).

**The bays** are four arches of the clock house's portal, two either side of the central door. The door is not a bay. Each performer stands in its arch between shows, lit at night, and returns straight back along its own short route from its mark.

| Local time | Action |
|---|---|
| `:15`, `:30`, `:45` | Performer 1, 2 or 3 steps from its arch to its mark, plays an 8 s solo, returns. |
| `:00` | The catrina steps out; all four take their marks by `:03`, walk one lap of the promenade loop in single file from `:03` to `:17` (27.9 m, about 2.0 m/s for figures at 1.5× scale; the grey-box may make it half a lap if that reads as hurried), return to their marks and arches by `:22`; doors settle by `:24`. |
| `:00` | The hatch opens; the Xolo comes out and calls the hour, 1 to 12 (12 at noon and midnight), first at `:01` then every 1.4 s, bobbing on each call, muted or not. After the last call (`:16.4` for twelve) it goes back in; the hatch closes by `:24`. |

```mermaid
sequenceDiagram
    participant W as Local wall clock
    participant D as Director (zForth)
    participant Cam as Camera
    participant X as Xolo and hatch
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

Every pose, light and camera position is a pure function of the local wall clock (T1, T2); a start mid-show is right at once and missed calls are never replayed (T3). `timeline.py` comes first and the zForth director is tested against it in the real VM (T4). A parked figure stays inside the room bounds ([FAQ](../level-design-troubleshooting.md#parked-actor-outside-room)); the reference model's self-test asserts it.

## Time, dial and camera

[![Front elevation by day at 10:00:05: the Xolo calling, four performers in their arches, Roman numerals, sun in the day-night aperture](2026-12-12-mexican-cuckoo-village/elevation.png)](2026-12-12-mexican-cuckoo-village/elevation.html)

[![Front elevation at night, 21:40: candles, window lights, lit dial, moon in the aperture, hatch closed](2026-12-12-mexican-cuckoo-village/elevation-night.png)](2026-12-12-mexican-cuckoo-village/elevation-night.html)

- **Dial (D1):** radius 1.6 m at 7.6 m up, on the façade above the portal roof. From the front eye at (0, −15.5, 6.0) it is **12.9 % of picture height** (the check wants at least 10 %), computed by the HOWTO's `dial_fraction` with the engine's 60° vertical view. Plan drawings, not engine captures; the grey-box measures it for real, as the Icelandic grey-box did when its eye had to move.
- **Which half of the day (D6):** **Roman numerals** I to XII, as a hand-painted civic clock would carry, plus two night-time cues: a **day-night aperture** above VI that shows a sun from 06:00 to 18:00 and a moon from 18:00 to 06:00, and a **lit dial face** after dusk. Because the switch is at exactly 06:00 and 18:00, every reading is unambiguous: of 10:08 and 22:08, one shows the sun and the other the moon, and so for every hour. Alternative: the German village's 24-hour Arabic rings. Open question 6.
- **Clear view (D3):** nothing stands in the strip between the front eye and the dial (checked: `sight_problems`); the fountain stands to the right of the promenade loop; the papel picado strings hang below the dial's lowest edge (6.0 m) in the front view.
- **Journey (D4, default)** is a closed tour of about four minutes, about 124 m of keyframes: the front, the lakeshore, the market street, round the portal corner, the back lane and behind the clock house, then the **separate hillside path** up the candle stair to the lookout (12.2 m), along the upper lane, down past the arcade walk and the fountain corner, and back. It glides to the front view before each quarter and holds until the event ends (D2). **Still** holds the front view.
- **Clearance (D5):** `layout_data.py` samples the straight segments between keyframes every 0.25 m against every house, the clock house and the lookout (0.6 m pad). It caught a first route that went through five houses. The director's spline and the near plane are checked by the build at grey-box time.

[![Overhead plan: clock house and four bays, promenade loop, fountain, lake, candle stair, lookout, 24 house sites, Journey](2026-12-12-mexican-cuckoo-village/layout.png)](2026-12-12-mexican-cuckoo-village/layout.html)

```mermaid
flowchart LR
    F[Front view<br/>Still and every hold] --> L[Lakeshore and dock]
    L --> M[Market street<br/>shops and ofrendas]
    M --> B[Back lane<br/>behind the clock house]
    B --> S[Candle stair<br/>the hillside path]
    S --> K[Lookout 12 m up<br/>view back over the square]
    K --> A[Arcade walk]
    A --> C[Fountain corner]
    C --> F
```

## Size

**50 × 40 m**, against the German village's 38 × 24 (Size standard: at least as large). The square is 25 × 10.8 m, the clock house 13 m wide and 11 m to the eaves. The hillside rises from y = 12 at 1 m per m to 10 m at the back edge, so the stair and lookout give the tour a height change, and the ground runs out to the skydome.

## Houses

[![The Houses slider at 6, 12 and 24: same order, nothing reshuffles](2026-12-12-mexican-cuckoo-village/houses.png)](2026-12-12-mexican-cuckoo-village/houses.html)

24 sites in a fixed placement order, **default 12** (about half). The first twelve frame the square in the front view; later ones climb the hillside, line the market street and reach the lake and the corners. Four kinds from the kit (casa, casona with a balcony, tienda with its own small portal, patio house), each turned to its own lane on terraces at several heights. The checks pass: no overlaps, none in the clock house, square, lake, stair or arcade, none in front of the dial, no more than two in any row, none on the foreground route. The clock house, the four bays, the fountain and the show never depend on the count; windows and window candles follow it.

## World and light

- **Day and night** on the HOWTO recipe (dawn 05:30–06:30, dusk 17:30–18:30, daylight and warmth driving the dome opacity, mailbox 3051, and the light colours, 3048–3050), with this village's own night tint: a deeper violet than the Dutch values, toward the painting's dusk. Windows come on in a fixed stagger.
- **Skydome** from the shared [sky_dome.py](../../wflevels/clock_common/sky_dome.py): one daylight panorama of a lake basin ringed by pine hills and distant volcanic cones (option A), with no buildings, people or text; night and twilight tinted from it. Draw only the layers each moment needs (Lantern Bridge's lesson).
- **Candle glow** (a setting): candles on the stair, at the lookout, on window sills and, in the Día de Muertos window, on the ofrendas. One mesh per cluster, flames prelit (`wf_prelit`), flicker by the German village's [Option A](2026-11-22-cuckoo-village-candle-flicker.md) (two shapes swapped by visibility, rule at 2.3 and 3.7 revolutions a second, whole cycles in a minute), so it is a pure function of the clock. A soft glow halo is a translucent card, the part most likely to cost overdraw; it goes with the flames in one setting, as the concept asks.
- **Marigolds** (a setting): masses of cempasúchil in planters, on the portal ledge and along the stair. Mostly opaque textured mounds on the fast opaque path, not alpha-cut cards; a few modelled heads in the foreground. Reduced keeps the foreground and the planters; Off removes them.
- **Papel picado** (a setting, proposed): strings across the square and the market street, original cut patterns (flowers, birds, calaveras) painted into one atlas page, one mesh per string on the fin deformer.
- **Fountain** (a setting): opaque stone basin; two or three translucent water sheets animated by texture scroll as a function of the clock.
- **Life between shows:** the papel picado stirs, lake water glints, a canoe drifts at the dock, candles flicker. All functions of the clock; repeating patterns use periods that divide 3600 s and seconds since the hour ([HOWTO pitfall](../howto/cuckoo-clock-village.md#pitfalls-the-engine-does-not-explain)).
- **The kit:** plaster façade panels in four widths and six colours, tile-roof pieces, arch and pier pieces (portal, arcade walk), stair flights, balcony, iron lantern, planter, flower cluster. Bases at local z = 0 ([mesh origin](../level-building.md#mesh-origin--base-lowest-vertex-at-local-z0)), solid models single-sided, loose flat faces (petals, papel picado) on a double-sided material, every triangle above the small-triangle threshold ([FAQ](../level-design-troubleshooting.md#probably-have-a-polygon-which-is-too-small--sub-threshold-triangles-abort-the-level)). Skeleton limbs are the thin parts most at risk; the figures start at 1.5× scale, as Yule Lads' Cove's did.

## Settings

One `MexicanVillageSettings` holder on the [settings recipe](../level-building.md#adding-a-settings-object-to-a-level) (pre-approved), ending with `@include global_settings.inc`, opened by holding OK for one second.

| Setting | Values | Default | From |
|---|---|---|---|
| Camera motion | Journey / Still | Journey | HOWTO standard, concept |
| Time of day | Local clock / Dawn / Day / Dusk / Night | Local clock | Concept ("optional preview override"); overrides the light only, never the hands or the show |
| Parade | On / Off | On | Concept; Off keeps the troupe resting in its arches and the Xolo still calling the count, so the hour stays readable |
| Marigold density | Full / Reduced / Off | Full | Concept |
| Candle glow | On / Off | On | Concept: glow and flicker together |
| Window lights | On / Off | On | HOWTO standard |
| Fountain | On / Off | On | Concept |
| Papel picado | On / Off | On | Proposed here, so the deformer's cost can be measured on its own |
| Houses | slider 0 to 24, live | 12 | HOWTO standard |
| Seasonal events | On / Off | On | HOWTO standard for a village of a real place |
| Sound | On / Off | not in the holder until original or licensed audio exists | HOWTO, concept |
| Show framerate | On / Off | the global Display sheet | global |

[![Level Settings form replica, Houses focused](2026-12-12-mexican-cuckoo-village/settings.png)](2026-12-12-mexican-cuckoo-village/settings.html)

[![Level Settings form replica, Seasonal events focused, with the candidate windows in its help](2026-12-12-mexican-cuckoo-village/settings-seasonal.png)](2026-12-12-mexican-cuckoo-village/settings-seasonal.html)

Each effect that will be measured on its own has its own live switch (marigolds, candles, fountain, papel picado, parade), so one APK can be profiled A/B/A with FPS visible and everything else held, as the [pack HOWTO](../howto/combine-levels-chooser-and-screensaver-launch.md#2-use-the-same-list-in-a-screensaver) and the German [flowers plan](2026-11-22-cuckoo-village-flowers.md) do. Time of day is the one setting that departs from T1 (everything from the wall clock): it overrides only the light, for previews and measurement, and its default follows the clock. Open question 5.

```mermaid
flowchart LR
    O["MexicanVillageSettings<br/>holder actor"] -->|"property@ at run time"| D[zForth director]
    F1[TV form<br/>hold OK 1 s] --> O
    F2[Phone form<br/>capabilities asset] --> O
    W[Local wall clock and date] --> D
    D --> X[Xolo and hatch]
    D --> T[Troupe, parade on or off]
    D --> V[Visibility mailboxes<br/>marigolds, candles, fountain,<br/>papel picado, houses, seasonal set]
    D --> L[Sky opacity 3051<br/>light colour 3048 to 3050]
    D --> C[Camera]
```

## Seasonal events

The HOWTO's rule: a village of a real place carries the events that place is known for, from the local date, behind one **Seasonal events** On/Off setting (default On). Each is a pure function of the local date and clock, so a start mid-event or a date jump shows the right scene at once. **Every row is a candidate, unverified, for Will and the cultural review to choose from.**

| Event | Window, local date (proposal) | What the village shows | Source | Region |
|---|---|---|---|---|
| Día de Muertos | 31 Oct 00:00 to 2 Nov 23:59 | Ofrenda tables beside the square (patterned frames, no faces, no religious images), a marigold-petal path from the stair to the square, more candles on the stair, lake candles at night | [UNESCO](https://ich.unesco.org/en/RL/indigenous-festivity-dedicated-to-the-dead-00054) ("the end of October to the beginning of November"; inscribed 2008); Michoacán 1 and 2 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/dia-de-muertos-patzcuaro.html)); Oaxaca's 2026 programme 26 Oct to 3 Nov ([México Desconocido](https://www.mexicodesconocido.com.mx/oaxaca-fiesta-dia-de-muertos.html)) | both |
| Independence (the Grito) | 15 Sep 18:00 to 16 Sep 23:59 | Green, white and red bunting and lanterns; no flag or coat of arms (national symbols are regulated in Mexico, a candidate for the review to confirm) | [Expansión](https://politica.expansion.mx/sociedad/2026/09/14/que-se-celebra-15-y-16-de-septiembre-mexico) (the ceremony the night of 15 Sep; the holiday 16 Sep) | both |
| The posadas season | 16 to 24 Dec | Paper lanterns and one piñata over the square; no procession, no nativity figures (the posadas are a religious observance) | [Mexico News Daily](https://mexiconewsdaily.com/culture/primer-why-do-mexicans-celebrate-posadas), [Expansión](https://expansion.mx/tendencias/2024/12/06/cuando-inician-las-posadas-navidenas-en-mexico) | both |
| Noche de Rábanos | 23 Dec | Carved-radish stalls on the square | [México Desconocido](https://www.mexicodesconocido.com.mx/noche-de-rabanos-oaxaca-tradicion-diciembre.html), [Visit Mexico](https://visitmexico.com/en/actividad/832/-) | B only |
| Guelaguetza | The two Mondays after 16 July (moved a week when the first falls on 18 July) | Banners and garlands; no dancers copied from the festival without the review's advice | [Mexican embassy to the Holy See](https://embamex.sre.gob.mx/vaticano/index.php/noticias/771-la-guelaguetza) | B only |

**The year-round question.** The concept makes the whole village a Día de Muertos scene every day, as Yule Lads' Cove shows the Yule Lads all year. My proposal splits it: the skeleton troupe, the Xolo, marigold planters, papel picado and candles are the village's look all year (clockwork figures in a folk-art tradition), but the **ofrendas appear only in the Día de Muertos window**, because an ofrenda commemorates real people at a particular time and the review may judge a permanent one wrong. With Seasonal events Off the ofrendas never appear. Open question 3.

```mermaid
flowchart TD
    S{Seasonal events} -->|Off| P[Plain village:<br/>troupe, Xolo, marigolds,<br/>papel picado, candles]
    S -->|On| Dt[Local date]
    Dt -->|31 Oct to 2 Nov| M[Día de Muertos set:<br/>ofrendas, petal path, more candles]
    Dt -->|15 to 16 Sep| I[Independence bunting]
    Dt -->|16 to 24 Dec| Po[Lanterns and a piñata]
    Dt -->|any other day| P
```

## Sound

Off, and not in the holder, until original or licensed audio exists (HOWTO standard). When it does: a short original call for the Xolo on each count, and at most a short original phrase for each 8 s solo; no looped music or speech; mariachi tunes only with a recorded licence; system volume and audio focus respected. The visible count never depends on sound. Open question 10.

## Cost on cast1: the approach

**Nothing is measured yet.** The numbers below are other levels' measurements, quoted for scale only.

- **Reference:** Yule Lads' Cove on cast1 measured a median of 40.6 to 47.0 fps, 9.9 to 11.6 ms of CPU a frame, 12 100 to 13 951 triangles and 113 to 130 draws ([its cost section](2026-12-02-icelandic-cuckoo-village.md#cost-on-cast1-2026-12-11)); the limit was on the GPU or presentation side, not the CPU. This village's risks are all on that side: overdraw from candle halos, marigold masses, fountain sheets and the sky.
- **Proposed starting caps**, to be replaced by measurement: the front view and the Journey within about the Yule Lads' Cove envelope (about 14 000 triangles, about 130 draws) at Houses 24 with every effect on; texture pages within the Clocks package's 2048 × 1024 slots and 1024 × 1024 permanent slot ([HOWTO step 4](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package)).
- **Gate:** no steady 5 s window below 30 fps at the defaults, at Houses 24, and through the hour's show; 60 fps is the aim, not the requirement.
- **How it is measured (at grey-box time):** the one-level probe method of the Yule Lads' Cove and Gompa plans (`--frame-profile`, coordinator `check` jobs, 100 s each), first with the grey-box and one representative of each effect, then A/B/A on each effect's own setting. The frame profile has no GPU timer, so overdraw is inferred from the effect switches; if they do not explain a shortfall, a GPU-timed capture is needed to rank the causes.
- **Spike first (HOWTO process step 2):** the candle clusters with halos, the marigold mounds and the fountain sheets go on cast1 before the design is committed to them.

## Cultural respect and the review

The concept asks for informed cultural review before release. How it is arranged is Will's call (open question 4); this is what I propose.

**Who.** One or two reviewers of Mexican heritage with knowledge of Día de Muertos as it is lived, ideally from the chosen region: for option A, someone familiar with Purépecha observance round Lake Pátzcuaro; for option B, someone from Oaxaca. Candidates: someone Will knows; a paid cultural consultant or sensitivity reviewer; an educator at a Mexican cultural institution. I have contacted no one, and none of these is chosen.

**When.** Twice. First, after Will approves this plan and before dressing: the plan, the concept painting, the grey-box captures and the figure designs. Second, before release: the dressed level by day and night, the hour's show, and each seasonal event in the running engine.

**What it checks:**

- that the skeletons read as affectionate and festive, not horror or Halloween;
- the charro suits, the instruments and whether a guitar or a vihuela belongs in the troupe;
- the catrina as an original figure in the tradition, not a caricature;
- the Xolo's look and its role as the hour animal;
- the ofrendas: patterned frames, no real portraits, no saints, crosses or images of the Virgin, and whether they belong all year or only in the window;
- the clock house as a civic building, with no crosses or church elements;
- the region's architecture, palette and place-names, and the spelling and accents of any Spanish text;
- the seasonal events: the list, the windows, and what each shows;
- the display name, and whether a Spanish name would be better.

**What it produces.** A short written record kept beside this plan: who reviewed, the date, each change asked for, and its resolution. Release waits for the second review's sign-off.

```mermaid
flowchart LR
    P[This plan] --> Wv[Will's review]
    Wv --> G[Grey-box and figure designs]
    G --> R1[Cultural review 1]
    R1 --> Dr[Dressing, settings, seasonal events]
    Dr --> R2[Cultural review 2]
    R2 --> Pk[Packaging and devices]
```

**Rules from the start**, before any review: original assets only, licences recorded; no copied family portraits, religious artwork, brands or logos; no sacred objects used as toys or props; no national flag or coat of arms as decoration; the ofrendas commemorate, they are never part of a gag.

## How it fits together

```mermaid
flowchart LR
    L["layout_data.py<br/>numbers and checks"] --> Dw[Drawings and mockups]
    L --> G["Grey-box<br/>wflevels/mexican_cuckoo_village/build.sh"]
    T["timeline.py<br/>pure function of the clock and date"] --> F[zForth director]
    G --> F
    F --> V["real-VM test against timeline.py<br/>tests/verify_mexican_cuckoo_village_forth.py"]
    V --> B["mexican_cuckoo_village-standalone.iff"]
    B --> M[clocks-menu.manifest, appended at the end]
    M --> K["task clocks-bundle<br/>task build-clocks-apk<br/>check-screensaver-apk-assets.py"]
    K --> Dv[Coordinator install and device tests]
```

## Phases after approval

1. **Grey-box and spike** (next step): block the clock house, portal arches, dial, hatch, four differently shaped figures, the marks and loop, the lake, stair and lookout, and the camera route, in `wflevels/mexican_cuckoo_village/` with `build.sh` in the Blender container. Measure the dial and clearances in real-engine captures. Spike candles, marigold mounds and fountain sheets on cast1.
2. **Clock first:** `timeline.py`, the director, and the real-VM test, sampling every boundary, noon, midnight, jumps both ways, and the seasonal windows' edges.
3. **Cultural review 1.**
4. **Dress** the troupe and the Xolo, then the kit, the village and the skydome.
5. **Settings** (`MexicanVillageSettings`, phone asset, audit) **and seasonal events.**
6. **Cultural review 2**, then packaging and devices on the [3D Clocks workflow](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package), deployed only when Will says so.

No engine change beyond the pre-approved settings holder without Will's permission.

## Acceptance checklist

From the [HOWTO](../howto/cuckoo-clock-village.md#acceptance-checklist), plus this village's own:

- [ ] 10:08 reads correctly by day and at dusk; the dial is at least 10 % of frame height in the performance view.
- [ ] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance; Still holds the same front view.
- [ ] Every setting visibly changes the running level; with every effect off, the clock and the hour count stay readable.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded.
- [ ] The sun shows at 06:00 and 17:59, the moon at 18:00 and 05:59.
- [ ] Houses 0, 12 and 24 add and remove whole houses in order, and nothing else moves.
- [ ] Each chosen seasonal event shows from a start inside its window and after a date jump into and out of it, and Seasonal events Off hides it.
- [ ] Every actor stays inside the room at random times across the cycle (the reference model's self-test).
- [ ] Both cultural reviews are recorded, with each requested change resolved.

## Risks

- **A cultural misstep** is the biggest risk and the most expensive to undo after release. Mitigation: the rules above, two reviews, ofrendas seasonal by default.
- **Overdraw on cast1** from candle halos, marigolds, fountain sheets and the sky. Mitigation: a live setting for each, the spike before the design commits, opaque marigold mounds.
- **Thin skeleton limbs** below the small-triangle threshold. Mitigation: 1.5× figure scale and an exported-area check in the build.
- **The dial at 12.9 %** has margin on paper; a grey-box eye that must move back to fit the square (as Yule Lads' Cove's did) eats it. Mitigation: the dial can grow to 1.8 m.
- **The Journey** is straight segments on paper; the spline may cut corners. The build's clearance gate catches it.
- **Load time:** a new village joins the end of the Clocks bundle; the bundle is now stored (A1), and the [load-time check](../howto/cuckoo-clock-village.md#load-time-and-the-pack) is run before deploying.

## Open questions for Will

1. **Level id:** `mexican_cuckoo_village` (proposed), `marigold_plaza`, or a region id? Permanent once shipped.
2. **Region:** A, Lake Pátzcuaro (recommended for the look), or B, the Oaxaca valleys (the stronger parade tradition)?
3. **Ofrendas all year, or only in the Día de Muertos window** (proposed)?
4. **The cultural review:** who, how it is paid for if it is paid, and whether two reviews (proposed) or one.
5. **Settings:** keep the proposed Papel picado switch and the Time of day preview override?
6. **Dial:** Roman numerals with the day-night aperture and lit face (proposed), or the German 24-hour Arabic rings?
7. **The clock house as a civic building**, with lantern cupolas and no crosses (proposed)?
8. **No cemetery** in the village (proposed)?
9. **Which seasonal events** to build, from the candidate table?
10. **Sound:** commission original audio, or leave it Off?
11. **Concept art:** should Codex paint the expanded village by day and night from this layout (HOWTO: Codex with `gpt-6.1-terra` at high effort), before the grey-box?
12. **Houses default 12**, half of 24?

## Plan bundle

[2026-12-12-mexican-cuckoo-village/](2026-12-12-mexican-cuckoo-village/):

- [layout_data.py](2026-12-12-mexican-cuckoo-village/layout_data.py): the numbers and the checks; writes [layout.json](2026-12-12-mexican-cuckoo-village/layout.json).
- [build_mockups.py](2026-12-12-mexican-cuckoo-village/build_mockups.py): the drawings and form replicas from those numbers.
- [concept.html](2026-12-12-mexican-cuckoo-village/concept.html): the concept page as Will gave it, links fixed; [concept-painting.png](2026-12-12-mexican-cuckoo-village/concept-painting.png) is its painting as a 224-colour PNG.
- Rebuild: `python3 layout_data.py && python3 build_mockups.py && ../../howto/cuckoo-clock-village/render_pngs.sh . && python3 build_mockups.py --shrink`, run in the bundle.
