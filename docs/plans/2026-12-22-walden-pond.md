# Walden Pond

**Clock village · Concord, Massachusetts · 1845–47 · Mirror Cove selected · Renderer choices and object catalogue · 22 December 2026**

[Next implementation plan · A year in Mirror Cove](2026-12-23-walden-pond.md) · [Scrub the seasonal cycle](2026-12-23-walden-pond/year.html)

[Compare all three clocks and scrub the time](2026-12-22-walden-pond/dials.html) · [Search 211 museum records](2026-12-22-walden-pond/catalogue.html) · [Art briefs](2026-12-22-walden-pond/brief.txt)

## Implementation audit

**24 December 2026** · The 27-clock bundle includes Mirror Cove. Cast1, Cast2 and Pixel passed installation and launcher checks for the quarter-hour wildlife release. The [level guide](../../wflevels/walden_pond/README.md) describes the live controls. The maps, object catalogue and proposed settings below describe the larger design. [Walden Ducks](2026-12-23-walden-ducks-level.md) has a separate camera tour and schedule.

| Area | In the level today | Still open |
|---|---|---|
| [Clock and hourly show](../../wflevels/walden_pond/performance.py) | Sapling arch, reflected lower marks, animated loon with wing hands, diving loon, counted waves and flashes, train with smoke and steam, [three quarter-hour solos](../../wflevels/walden_pond/wildlife.py), [blue jay on ice](2026-12-24-walden-seasonal-wildlife.md) | Skiff and a coordinated ensemble |
| [Pond life](../../wflevels/walden_pond/flock.py) | Four selectable adults, up to twelve ducklings dependent on the black duck hen, wakes and crossings on both sides of the arch. [Fish rises, fireflies, migrating geese and wake-driven leaves](2026-12-24-walden-seasonal-wildlife.md) | Check the full seasonal cycle on TV |
| [Weather and ice](../../wflevels/walden_pond/atmosphere.py) | Local and accelerated seasons, changing daylight, mist, precipitation, cloud shading, wind, sunset sheen and optional freeze–thaw with pond-wide activity switches | Check transitions during the full seasonal playback test. |
| Woodland and settlement | Seasonal foliage, left-bank trees, reeds and railway | Tree count slider, optional cabin exterior, chimney smoke, window light, bean field, woodpile, Thoreau’s daily activities and seasonal work including ice harvesting |
| Camera | Still composition with gradual lens and framing changes | Journey, Tour, event holds and a landscape that can be viewed from all points along both routes |
| [Rendering](../howto/shaders.md#planar-reflections) | Standard and Watercolor wood, full-resolution dial geometry, authored scenery on Low and live opaque reflections on supported modern GL paths | Generic cropped detail pass, simultaneous live reflections and scene lighting, cabin lighting, Metal live reflections and WebGL verification |
| Sound | The show communicates the count visually | Optional calls and railway whistle, including source and rights review |

### Quarter-hour wildlife

**Implemented 24 December** · Choose **Wildlife timing → Review** to see the three eight-second solos in 30 seconds. The clock keeps local time. [Controls and Blender preview](../../wflevels/walden_pond/README.md#quarter-hour-wildlife)

![Squirrel descending the oak, turning and climbing back](2026-12-22-walden-pond/quarter-oak.png)

At **:15** the red squirrel runs down the left oak, turns and climbs back. Its 12 joints include separate forepaws and a two-part tail. These desktop GL crops show seconds 2, 4 and 6.

![Kingfisher approaching and banking above the cove, then the doe approaching and drinking on the far bank](2026-12-22-walden-pond/quarter-pond.png)

At **:30** the seven-joint kingfisher sweeps in from the right, banks and returns. The top two rows show seconds 2 through 5. At **:45** an 18-joint doe walks to the water, lowers her head and backs away. The bottom row shows seconds 2 and 4. These are fixed-eye desktop captures. Device review is still open.

**Scope** · Keep the cabin exterior only. Ducks stay off the pond whenever ice is visible. At 1% ice the dive and rain impacts switch off across the pond. Keep rain on the pond surface.

**Suggested order** · Cabin exterior and field, Thoreau’s outdoor routines and finally the ensemble. Keep the hourly count independent of the new performers.

**Camera decision** · Keep Still available throughout. The [lower dial and swimmers](../../wflevels/walden_pond/README.md#how-the-dial-stays-whole) use a projection tied to one eye. Before building the two four-minute routes, move the eye in a small test scene. Check the arch ends at the waterline, all five lower marks and duck occlusion from several angles. A travelling camera also exposes the backs of scenery built for one view.

### Cast1 performance

At 1920 × 1080 with four adults and twelve ducklings, the [reflection sweep and FPS traces](../diagnostics/walden-ceiling-2026-12-24/README.md) measured 29.92 FPS in calm weather on Low, 19.98 on Medium and High, and 18.84 on Ultra. Low with rain reached 29.55 FPS before adding the train.

The later [smoke comparison](2026-12-24-walden-smoke.md) isolated the busy crossing in rain. Balanced is now the default. Both Balanced runs use the same crossing window as Full. Sustained 30 FPS remains open.

| Smoke | Crossing FPS | Full run FPS | Slowest five seconds FPS |
|---|---:|---:|---:|
| Full | 20.80 | 24.41 | 20.0 |
| Balanced, first run | 27.80 | 28.47 | 27.2 |
| Balanced, repeat | 28.29 | 28.55 | 27.0 |

For the next comparison, replay the same crossing on both TVs at 1080p. Follow with a full seasonal loop, rotation away and back and an extended playback check. See the [seasonal test plan](2026-12-23-walden-pond.md) and [water and dial review](2026-12-23-mirror-cove.html).

## The idea

A loon dives. For a few seconds the only sign of it is a ring spreading through the reflection of the trees. Then it surfaces somewhere else. On the hour a wisp of white appears between the pines and a train slips past the far end of the pond.

**Design decision · 22 December 2026** · Will selected #6, Mirror Cove. The arch and its reflection form the dial. Heartwood and Moss Bank remain reference studies.

### #6 · Mirror Cove

![A half arch of driftwood and its reflection complete a clock on the pond at twilight](2026-12-22-walden-pond/mirror.jpg)

**The water supplies half the clock.** [Bamboo Tipper Pond](2026-11-24-bamboo-tipper-pond.md) already has twelve stones and a floating lantern. Here a bowed sapling rises from the shallows. Seven pale cuts run from IX over XII to III. Five reflected interior marks complete the twelve. The two ends sit exactly on the water.

1. **Arch** · The desktop study uses a 2.4 m span and an eye 3.35 m back and 0.65 m high. The original 9 m trial made the dial too small at this field of view. The sapling follows one smooth semicircle. Its typical diameter is 8.2 cm, down from 16.8 cm. Fine bark grain carries the surface detail. Render a mirrored copy clipped to the pond for the lower arc, even with full scenery reflections disabled.
2. **Bird wings** · Follow the painting’s edge-on silhouettes. Both wings sweep gently through the wrist and taper to a single point. Read the hour at the short tip and the minutes at the long tip. Draw the hour wing in front and exclude both from the reflected scene.
3. **The hour** · The loon dives just outside the ring. One ripple per hour travels out from the pivot. Each arrival briefly lights the incisions. The hands and tick positions stay stable. The train appears through a gap to the right. Reject a composition in which smoke crosses the hub.
4. **Winter** · The lower arc becomes a trapped line of air bubbles under clear ice, with five frosted incisions. Keep the separate hand layer and replace the surface wave with a short sweep of grazing light.
5. **Failure test** · At 3:15 the long hand lies exactly along the waterline. At 6:00 the hands point in opposite directions. At 7:35 both occupy the water. At 11:55 they nearly coincide. Test each in glare, darkness and ice. Use a dark keyline with a pale edge, preserve the centre pivot and reject any extra reflected pointers.

### Alternate designs · reference only

### #2 · Heartwood

![Growth rings and iron hands on a fallen oak at sunset](2026-12-22-walden-pond/oak.jpg)

The tree carries two scales of time. Its rings record years and the hands measure minutes. Approach from along the trunk so the viewer passes moss and shelf fungi before the sawn end comes into view. Let the off-centre growth rings wander around a precise circle of carved marks. The short hour hand is a forged oak leaf and the minute hand a long dark spear.

- **Build** · Start with 0.9 m of exposed end grain at 3.5 m optical depth. Cut back the radial crack near II so it cannot read as a third hand. Compare a full carved Roman ring with four deeply carved quarters and eight shallow cuts.
- **Motion** · A squirrel crosses the top at quarter past. At the hour a woodpecker on the far edge of the log taps the count while the loon dives. Keep the bird in profile, clear of XII.
- **Seasons** · Snow sits on the bark lip. Wet wood darkens around a sheltered centre. A low side light picks up the inner edge of each carving at night.
- **Risk** · The concept occupies most of the left bank. Pull back to about 40% of frame height and check whether the room gains more landscape than it loses in readability.

### #7 · Moss bank

![A sloping bank of moss, violets and four large trilliums by the pond](2026-12-22-walden-pond/grove.jpg)

The clock grows out of a sloping bank. Four large clusters establish the quarters. Eight smaller groups mark the hours. Keep the middle quiet with two pale split-ash hands above dark moss. Plant each group at a precise angle, then vary the outward spread and height of individual leaves. Avoid a continuous floral rim.

| Season | Four large markers | Eight small markers | Motion at the hour |
|---|---|---|---|
| Spring | White trilliums | Violets | A butterfly settles on the current hour |
| Summer | Gold blooms | Pale flower sprays | A bee lifts off as the bird calls |
| Autumn | Rust-coloured leaf fans | Buff mushroom caps | One loose leaf turns in the wake of a wing |
| Winter | Snow-tipped evergreen stars | Red winterberry clusters | A jay dislodges powder from the outer edge |

**Build** · Start with a 1.3 m planting at 5 m. Align its normal with the held camera. Keep stems outside the hand sweep and give the hour hand a broader head. Show a glint of dew on the hour group as a second cue. Retain all twelve groups at minimum vegetation density. The winter study uses simplified berries and snow stars. Verify regional species and flowering dates before modelling.

**Risk** · The flowers can suggest a second centre when the camera moves away. Use the stem bases for alignment and test from the edges of the hold. Restrict movement to outer petals so wind cannot shift the apparent hour.

**Build sequence** · References → colour study → sightlines → dial → performers → shore and cabin → light and water trials → seasons and controls → Cast1 comparison → release review.

## Artist research and catalogue

The brief asks for “rich atmospheric depth, luminous skies and meticulously observed woodland.” Give each painter a different distance. Study Durand at arm’s length, Inness across the water and Church above the horizon.

[Working catalogue · 211 records](2026-12-22-walden-pond/catalogue.html) · 156 Durand, 33 Inness, 22 Church. Searched [National Gallery of Art Open Data](https://github.com/NationalGalleryOfArt/opendata) and [The Met Open Access](https://github.com/metmuseum/openaccess) on 22 December 2026. This is a two-collection inventory, including prints, collaborations and related credits. It leaves out private collections, other museums and some name variants. Keep each museum’s attribution and accession number. The eight study images below come from NGA Open Access. Follow each title for the object record.

### Asher Brown Durand · A frame made of living trees

![Durand, Forest in the Morning Light](2026-12-22-walden-pond/56571.jpg)
![Durand, A Pastoral Scene](2026-12-22-walden-pond/56572.jpg)

[Forest in the Morning Light, c. 1855](https://www.nga.gov/artworks/56571-forest-morning-light) sets a leaning, light-struck trunk against almost black shade. Model the oak’s roots and the fork above the bank. [A Pastoral Scene, 1858](https://www.nga.gov/artworks/56572) opens a bright interval between unequal tree masses. Keep that opening clear throughout the held shot. The concept’s canopy is too uniformly golden for summer. Break it up with cooler, overlapping leaf masses.

### George Inness · How little railway is enough?

![Inness, The Lackawanna Valley](2026-12-22-walden-pond/30776.jpg)
![Inness, Lake Albano, Sunset](2026-12-22-walden-pond/46426.jpg)

[The Lackawanna Valley, c. 1856](https://www.nga.gov/artworks/30776-lackawanna-valley) lets a thin white plume carry the motion of the train. Borrow the scale and leave the industrial valley in Pennsylvania. In [Lake Albano, Sunset, c. 1874](https://www.nga.gov/artworks/46426) the dark near bank makes the pale strip of water glow. At dusk let the far shore lose contrast before the oak does.

![Inness, Sunset in the Woods](2026-12-22-walden-pond/166496.jpg)
![Inness, Harvest Moon](2026-12-22-walden-pond/178273.jpg)

[Sunset in the Woods, 1891](https://www.nga.gov/artworks/166496) concentrates the remaining light on a single trunk. Try one warm patch near the dial. [Harvest Moon, 1891](https://www.nga.gov/artworks/178273) holds a small orange disc low in muted haze. The desk painting below has a brighter, larger moon. Try the quieter Inness treatment alongside it.

### Frederic Edwin Church · Light carried into water

![Church, El Rio de Luz](2026-12-22-walden-pond/50299.jpg)
![Church, Fog off Mount Desert](2026-12-22-walden-pond/126132.jpg)

[El Rio de Luz, 1877](https://www.nga.gov/artworks/50299) links a pale opening in the sky to a vertical streak in the river. Break that streak locally when the loon crosses. [Fog off Mount Desert, 1850](https://www.nga.gov/artworks/126132) gives distant forms much softer edges than near rocks. Keep that depth separation while excluding tropical vegetation, Atlantic breakers and dramatic peaks from Concord.

## Region and cultural care

Use [Thoreau’s Place](https://www.walden.org/education/for-students/thoreaus-place/) for the mixed pine and oak shore, morning mist, bean field and winter ice harvest. Use the [Concord trail map](https://www.concordma.gov/DocumentCenter/View/19390/Walden-Pond-State-Reservation-trail-map) to separate the original cabin site from the modern replica and place the railway along the western end. Build the [10 × 15 ft house](https://www.walden.org/education/roving-replica/) at approximately 3.05 × 4.57 m. Leave modern facilities, roads, station buildings and a fictional village square out.

In [“Sounds”](https://etc.usf.edu/lit2go/90/walden-or-life-in-the-woods/1542/sounds/) Thoreau describes farmers setting their clocks by the trains. That is the reason to use a locomotive here. An hourly crossing is our choreography. Verify a period engine, passenger cars, clothing, cabin opening and winter ice work with a local historian before release. The pond was a working landscape connected to Concord. Avoid implying that Thoreau was its first or only inhabitant.

## Visual target

The Mirror Cove twilight painting sets the visual target. The [first outdoor study](2026-12-22-walden-pond/concept.png) and [winter desk study](2026-12-22-walden-pond/night.png) remain lighting references only. Re-measure the selected design before producing textures.

Day reveals bark, leaf groups and submerged pebbles. Dusk puts the warmest light on the water. Night keeps a low-value interval between the sky and the ridge, with warm light in the cabin window. Reserve crisp detail for the near bank. Use an open sky and a continuous 3D landscape. No painted full-frame backdrop during playback.

### Palette study

[Measured swatches and grades](2026-12-22-walden-pond/palette-study/palette-study.html) · [JSON](2026-12-22-walden-pond/palette-study/palette.json) · [GIMP palette](2026-12-22-walden-pond/palette-study/palette.gpl)

The shared study clustered the 1,672 × 941 oak painting in OKLab. Rounded coverage follows. The study tool calls the ungraded painting “dusk”. It is the dawn illustration here. Its generic grade ramps are exploratory. The winter painting is a separate reference.

| Swatch | Use | Cover | Swatch | Use | Cover |
|---|---|---:|---|---|---:|
| #c7ada2 | Mist | 15.2% | #ca9a6c | Polished brass | 7.4% |
| #a48d82 | Pond grey | 12.4% | #5b462d | Trunk shadow | 7.4% |
| #e9bd99 | Cloud underside | 10.6% | #4b3119 | Bark | 5.6% |
| #6c573c | Far woodland | 10.0% | #35200f | Root hollows | 5.4% |
| #826645 | Faded leaves | 9.1% | #fce0a6 | Sun path | 4.3% |
| #97795b | Pine boards | 8.7% | #1d1108 | Deep shadow | 3.8% |

The measured reflection is warm grey. Drop the initial idea of blue water at dawn. Keep the sky’s colour in the reflected portion. Prevent a brown summer by deriving a second green set from Durand before the summer build.

The enamel study belongs to the retired watch. Mirror Cove has no opaque face. For each hand, sample the visible edge against the **local moving background** at the hub, halfway point and tip. Aim for at least 4.5:1 on one side of the dark core and pale edge, and 3:1 on secondary accents. Check glare, blue shadow, steam, snow, ice and the exact waterline after bloom and TV output. The proposed cabin window #f7c577 against #463626 gives 7.27:1.

## Shape and camera

[Interactive overhead, clock, cabin and wireframe study](2026-12-22-walden-pond/studio.html) · Scrub the route, change the viewing mode or set the watch to a difficult time.

![Overhead with Journey in gold, Tour in mint, rail on the left](2026-12-22-walden-pond/overhead.png)

**400 × 220 m compressed stage.** West is left. The gold route stays near the original cabin and cove. The mint route follows open water. The wedge is the proposed railway sightline. This is a composition map with exaggerated symbols, separate from the historical map. One house site. At zero houses hide the cabin and chimney smoke.

| Second | Journey · low and slow | Tour · open water |
|---:|---|---|
| 0 | Hold on the dial and look across the cove | Same departure |
| 30 | Back clear of the dial and follow the bank | Follow the wake toward the west |
| 60 | Pass behind the cabin | Look back from the rail end |
| 90 | Drift along the edge of the bean rows | Follow the southern bank |
| 120 | Descend past a gap in the pines | Cross the long reflection |
| 150 | Come level with the water | Turn near the eastern bank |
| 180 | Watch the loon from offshore | Approach the cove |
| 210 | Turn toward the home tree | Pick up the oak silhouette |
| 240 | Settle into the identical opening pose | Same arrival |

The map interpolates straight segments. Build smooth, level curves with eased ends and a near-plane sweep. Keep the low cove approach clear of reeds. Use a separate stationary composition for Still. Stop two seconds before each quarter-hour solo and ten seconds before the hourly show. Compress or lengthen the last lap to avoid a sudden cut.

### Archived camera experiment

The original watch test below documents the railway opening only. Its dial size and foreground clearance results do not apply to Mirror Cove.

**Original lens check.** A 46 mm dial at 0.36 m optical depth with a 36° vertical field of view occupies about 19.7% of frame height, or 212 pixels at 1080p. Start with a 50 mm near plane and verify actual projection, hand depth separation and far-bank stability. Test an off-axis position rather than scaling up the watch. The first painting looks west toward the train with a low sun. Treat this as golden-hour colour guidance. Put the visible low sun in the west at dusk and show reflected dawn light behind the camera in the west-facing shot.

### Can the train and watch share the shot?

[Try the depth test](2026-12-22-walden-pond/sightline.html) · Change the opening in the trees, move the train along the track or adjust the field of view. Compare the same moment below.

![Unbroken woodland partly obscures the coaches](2026-12-22-walden-pond/woods.jpg)
![A six-degree opening reveals the train](2026-12-22-walden-pond/clearing.jpg)

**Use a 6° opening for the first blockout.** In this layout just three tree centres obstruct the central crossing. Moving those positions outside the sightline should let the locomotive emerge from the trees, remain legible for the middle of the pass and disappear into the woods again. A wider 12° opening produced exactly the same result for this planting.

| Opening | Tree positions omitted | Early pass | Centre | Late pass |
|---|---:|---:|---:|---:|
| None | 0 | 73% | 66% | 54% |
| 6° | 3 | 100% | 100% | 92% |
| 12° | 3 | 100% | 100% | 92% |
| 18° | 4 | 100% | 100% | 100% |

These are **projected silhouette measurements** from a browser depth buffer at 1280 × 720, with the train at map Y coordinates 265, 285 and 305. The three measured positions fit inside the frame. The watch face and loon remained fully visible. The 36° vertical lens gives a 212 px dial at 1080p. The slider also includes a cropped approach at 245. Cropping and tree occlusion are reported separately.

The first map placed the camera over water. Move it to the point at map (358, 193), approximately 0.45 m inland on the simplified shoreline, 1.35 m above water. Aim 37.8° south of west. The [map and test share their coordinates](2026-12-22-walden-pond/layout.js). The [projection code](2026-12-22-walden-pond/sightline.js) uses a flat shore, 480 seeded tree positions and simplified shapes. The foreground branch, moving foliage, terrain elevations and full camera sweep still need an engine test. Run this check again with the final placements.

## The cast

| Performer | Where it waits | Action and return | Animation |
|---|---|---|---|
| Common loon · hour bird | Behind the near rushes | Dives on the hour and resurfaces beyond the last ripple. The waves carry the count | POSE neck and feet, dive roll and wake keyed to immersion |
| Red squirrel | Oak fork above the face | Runs down the outer trunk, pauses and reverses | POSE spine, alternating foot contacts, lagging tail |
| Kingfisher | Beyond the right bank | Skims the pond and returns | Shoulder and tip joints, bank and recovery |
| Deer | Gap on far bank | Steps to the water and lifts its head | Four planted hooves, neck and ear motion |
| Rowing figure | Moored skiff | Pulls through the right side of the view and coasts back | POSE torso and hands, rigid paired oars and hull |
| Winter jay | Branch clear of the dial | Replaces the loon when the pond freezes | Call, head tilt, wings and landing |
| Thoreau | Cabin or bean rows | Hoes, carries wood, reads or rows | One figure shared between activities, no simultaneous doubles |

Use the opening in the rushes as the bird’s entrance. The winter jay emerges from behind the trunk. Keep the dial free of doors. Record forward and up axes, bind rolls, hinge limits and tip directions. Test opposite sides in isolation, all four headings and planted-foot drift. In Still mode the performers need to read in silhouette across the room.

## The show

**At six, count six waves.** The loon’s dive starts the scene. The pivot sends a separate, deliberately rhythmic signal across the water. One quick glint lights all twelve markers as each wave arrives, so the hour reads even on a muted television.

![Six waves leaving the pivot and reaching the dial during one hourly performance](2026-12-22-walden-pond/chimes.svg)

| Local time at the six o’clock show | What happens |
|---|---|
| 5:59:50 | Settle into the held view. Ease down the short ripples near the dial. Let the rest of the pond keep moving. |
| 5:59:58 | The loon approaches from the rushes. A wisp of steam appears through the pines. |
| 6:00:00 | The loon dives beside the arch. Its small wake stays away from the pivot. The skiff enters on the right. |
| 6:00:01 through 6:00:08 | Six rings leave the centre at +1.0, +2.4, +3.8, +5.2, +6.6 and +8.0 seconds. The three soloists enter in sequence. |
| 6:00:09 through 6:00:16 | The last glint fades. The train completes one crossing in the right-hand gap. Leave the water in front of the clock quiet. |
| 6:00:17 through 6:00:24 | The loon resurfaces on the opposite side. Steam disperses, performers leave and normal wind returns. Release the camera at +24. |

**Timing rule.** Use the local twelve-hour count, with twelve waves at noon and midnight. Launch the first ring at +1 second and each subsequent ring 1.4 seconds later. Start with a 1.2 m radius and an artistic speed of 1.2 m/s. The disturbance reaches the projected dial radius after one second. Light the cuts together for about 0.2 seconds, then fade the ring before the next one reaches them. A wave on a horizontal pond projects as an ellipse. Drive the glint from the timed arrival cue so the upper cuts and the lower reflected marks agree. At twelve the final launch is +16.4 and its glint starts at +17.4. Wait until +18 to bring the bird back at twelve.

Calculate the age of each possible ring from the wall sample. At late entry show only rings still alive. Keep the hour rhythm independent of ambient ripple density, weather and sound. A missed frame must never add an extra count.

| Other performance | Eight-second solo or substitution |
|---|---|
| Quarter past | The squirrel follows the outside of the trunk and returns. |
| Half past | A bird skims the reflected sky, clear of the dial. |
| Quarter to | The deer approaches the water, drinks and withdraws. |
| Frozen pond | A jay takes the loon’s cue. One grazing sweep per count lights trapped bubbles. A wood carrier replaces the rower and a perched bird replaces the low flight. |

Hold the camera before every solo. Separate the dial, performers and train in depth. With wildlife disabled the pivot still gives the count. With the wave effect disabled keep just the glints. With Parade disabled suppress the whole performance and leave ordinary timekeeping and ambient movement running.

## Time, dial and numerals

[Interactive dial comparison](2026-12-22-walden-pond/dials.html) · The paintings hold a fixed pose. Scrub one twelve-hour cycle across all three vector studies. Use the season selector to inspect substitutes for snow and ice.

Use the device’s local clock. Place the seven upper cuts at 30° intervals and reflect only the five interior marks. Keep the two wing hands independent of the reflection. Discard all lettering in the paintings. Drive the minute and hour hands continuously at 6° per minute and 30° per hour, including partial units. The sky, chimney and window distinguish AM and PM. Use a thin rim highlight and keep glare off the dial.

Derive poses from the current wall sample. At noon and midnight show twelve calls. Entering at +10 s gives the current phase, with no backlog. Recompute on resume, clock correction, timezone or daylight-saving change. Test 11:55, 12:00, 12:30, 23:59 and second boundaries on either side of a call.

## Lessons reused

| Precedent | Reuse | Recheck here |
|---|---|---|
| [Bruegel winter village](2026-12-20-bruegel-winter-village.md) | Artwork selection, cold-distance values and staged motion on ice | Low horizon and much quieter activity |
| [Færy Garden](2026-12-21-faery-garden-lighting.md) | Window emission, limited local fill, independent reflection and glow controls | Whether the window needs any dynamic spill |
| [Under the Beech](../investigations/2026-12-22-under-the-beech-rendering.md) | Measure coverage before splitting large receivers | The pond’s reflection can extend beyond lamp reach |
| [Water](../howto/cuckoo-clock-village/water.md) and [steam](../howto/cuckoo-clock-village/smoke-and-translucency.md) | Opaque base, local wakes, spacing and overlap tests | Steam over haze and water, worst-case overdraw |
| [Clock dial](../howto/cuckoo-clock-village/numerals-and-dial.md) and [sky](../howto/cuckoo-clock-village/day-night-and-sky.md) | Scripted labels and shared clock-driven transitions | The new dial’s angle, scale and background |

## World and life

| Season | Water and air | What changes on land |
|---|---|---|
| Spring | Broken ice edges, rain rings and low fog | Buds, new grass, a returning bird |
| Summer | Deep reflected green, short wakes and fish rises | Bean work, reading in shade, fireflies after dusk |
| Autumn | Copper leaves drifting across a cool surface | Raking, wood gathering and migrating geese |
| Winter | Ice, snow streaks and a moon path | Stacked logs, jay, smoke and distant ice cutting |

For a four-minute loop choose a few quiet encounters and leave stretches without an entrance. Keep the wind consistent across steam, branches and ripples. Time of day and weather should shift gradually. Separate the season from the date so winter can be reviewed in July.

### Water through the year

| Condition | What moves | What stays readable |
|---|---|---|
| Still morning | Low mist lifts behind the sapling. The inverted shore almost meets its reflection. | Both feet of the arch touch their mirrored ends. |
| Breeze | Long, shallow ripples break the reflected bark into short strokes. | The five lower marks stay at their angles. |
| Rain | Impacts spread into overlapping rings. | Thin out impacts near the pivot. Keep random impacts distinct from the hourly count. |
| Autumn | Leaves drift across the reflected sky and turn in the wake. | Route leaves around the centre so none can rest on a pointer. |
| Sunset | A narrow column of gold breaks into bright fragments. | Keep the brightest part of the sun path to the right of the arch. |
| Night | Moonlight catches pale cuts. A few fireflies light the shoreline reeds. | Give the hands a continuous pale edge even when the insects are dark. |
| First ice | Still patches grow outward from sheltered banks. A few leaves and bubbles become trapped. | Register the five frozen marks to the same angles as the watery ones. |
| Deep winter | A low glint travels along a bubble arc under clear ice. Frost catches on the arch. | Retain a clear window through the snow. Shut off open-water wakes, diving and the extra reflection view. |
| Thaw | Open patches widen and the moving reflection returns through them. | Crossfade matched tick shapes. Never show two lower arcs or a missing marker. |

**Freeze and thaw.** Use a single coverage value per surface point, with a shore-biased pattern so the edge advances in patches. Blend the moving reflection into the stationary bubble pattern with complementary weights. Keep the hand angles and the pivot independent of coverage. Test the transition in both directions and on a cold start at half coverage. Choose the jay and ice cues if the dive lane is blocked. An automatic season change must not strand a skiff on ice.

### Desktop prototype · Compare the clock

Switch between **Concept painting** and **10:10** to compare the wing profiles. The stills are World Foundry desktop GL captures at 960 × 540. The material comparisons use 10:08. The six hand studies hide the train to isolate the wing silhouettes.

![Mirror Cove at 10:10 with diffuse Phong](2026-12-22-walden-pond/desktop/1010.png)

[Concept painting](2026-12-22-walden-pond/mirror.jpg) · [10:10](2026-12-22-walden-pond/desktop/1010.png) · [Flat](2026-12-22-walden-pond/desktop/flat.png) · [Phong](2026-12-22-walden-pond/desktop/phong.png) · [Wash 25%](2026-12-22-walden-pond/desktop/wash25.png) · [Wash 100%](2026-12-22-walden-pond/desktop/wash100.png) · [Shore off](2026-12-22-walden-pond/desktop/no-shore.png) · [Glints off](2026-12-22-walden-pond/desktop/calm.png) · [03:15](2026-12-22-walden-pond/desktop/0315.png) · [06:00](2026-12-22-walden-pond/desktop/0600.png) · [07:35](2026-12-22-walden-pond/desktop/0735.png) · [11:55](2026-12-22-walden-pond/desktop/1155.png) · [12:00](2026-12-22-walden-pond/desktop/1200.png)

**Reading the wings** · The wings meet at the shoulders of a small loon. Its pale breast and turned bill stay still while the hands turn. A warm glint traces the leading edge of each dark wing. The hour wing is 68 cm long and 4.9 cm thick at the root. The minute wing is 101.5 cm long and 3.8 cm thick at the root. Both taper to a fine point. At noon their opposite bends keep the shorter silhouette visible.

**What to compare** · Start on Flat, switch to Phong and follow the light along the crown. Compare Flat against Wash 25% to isolate the pigment. Granulation is 30%, Edge pigment 20%, Paper tooth zero. Those are trial values. Reset uses the shared defaults. Toggle Shore off and watch the far treeline disappear from the water while all five lower cuts remain. The last five views test the hands against the same sunset.

**Scope** · The [playable study](../../wflevels/walden_pond/README.md) has a fixed eye, a working local clock, layered woodland silhouettes, sunset sky and animated lake glints. The [verification script](../../wflevels/walden_pond/verify.py) relaunches the same build with recorded settings. These images assess legibility and material response. They give no evidence of device performance. These early captures predate the live planar pass and duck crossings.

### Six o’clock through the seasons

[Watch the six o’clock show](2026-12-22-walden-pond/desktop/six-oclock.mp4) · [Dive](2026-12-22-walden-pond/desktop/dive.png) · [First ring](2026-12-22-walden-pond/desktop/wave.png) · [Sixth flash](2026-12-22-walden-pond/desktop/sixth.png) · [Resurfacing](2026-12-22-walden-pond/desktop/return.png)

The fixed bird anchors the clock. A second loon dives to its right, leaving a small wake. Count the six larger rings that follow from the pivot. Each one lights all twelve markers together. Turn off **Hourly waves** to count the flashes alone or **Marker flashes** to count just the rings. **Loon dive** controls the swimming bird. **Parade** switches off the entire performance including the railway.

![Spring thaw](2026-12-22-walden-pond/desktop/spring.png) ![Summer canopy](2026-12-22-walden-pond/desktop/summer.png)

![Autumn leaves](2026-12-22-walden-pond/desktop/autumn.png) ![Winter ice](2026-12-22-walden-pond/desktop/winter.png)

**Season** defaults to Local. The four views above show the same instant on the first day of March, June, September and December. Choose any season manually without changing the clock. Winter replaces open water with ice, suppresses diving and moving reflections, and carries the count across the ice in light. These captures show the early seasonal prototype. Today Seasonal ice defaults to off. Enable it for gradual freeze and thaw. The winter jay remains planned.

### Railway crossing

[Play the silent desktop recording](2026-12-22-walden-pond/desktop/crossing.mp4) · [First wisp](2026-12-22-walden-pond/desktop/approach.png) · [Locomotive](2026-12-22-walden-pond/desktop/crossing.png) · [Coaches](2026-12-22-walden-pond/desktop/coaches.png)

The first wisp rises behind the pines two seconds before the hour. Watch the coupling rod follow the two driving wheels, then look for the window lights crossing the sun’s reflection. The second coach clears the opening by 16 seconds past. The locomotive is a period-inspired model awaiting historical review.

**Try it live** · Under Railway, switch Crossing from On the hour to Every 20 seconds. The hands keep ordinary time. Toggle Smoke for the stack, Steam for the cylinder jets or Train reflection for the moving silhouettes. Shore reflection controls the entire reflected landscape. The dial stays intact with both reflections off.

**How the plume works** · The [level generator](../../wflevels/walden_pond/maps.py) cuts four nested shapes from one cloud of noise and stores them in the alpha channel of a shared texture. At the edges only one translucent layer catches the light. At the centre all four overlap on Soft and Full. Light and Balanced use two contours on tilted cards. Choose the [smoke detail](2026-12-24-walden-smoke.md) under Locomotive smoke. Each puff grows and fades as it rises. Smoke and steam stay out of the reflected scene.

### Renderer proposal · Mirror Cove

**Paint the distance, keep the time sharp.** Start with Standard, continuous diffuse Phong on curved wood and stone, a switchable Watercolor trial on wood and ordinary distance fog. Let the grain in the sapling texture follow its bend. At dusk the brightest uninterrupted stroke should be the wing’s leading edge. Break up the gold on the water to its right.

![Mirror Cove at dusk, showing the arch in front of the distant shore and the loon to the right](2026-12-22-walden-pond/mirror.jpg)

| Look here | First build | What to judge in motion |
|---|---|---|
| Arch and near rocks | Lit textured `STND` with diffuse Phong. Export smooth corner normals across UV seams and split them at cuts. | Raking light travels around the bend without revealing facets. Compare face lighting on the same mesh. |
| Hands, pivot and incisions | Crisp `STND` with a painted light edge. Separate `EMIS` accents for the count. | Read 7:35 in the water with bloom disabled and all scenery reflections off. |
| Near woodland and siding | `WCOL` on broad, rigid areas. Start at 25% wash, 30% granulation, 20% edge pigment and zero paper tooth. | Preserve Durand’s root contours and individual knots. Check the same tree from both routes. |
| Reeds, fern tips and rigid plumage | `WLIN` on rigid fine details, 28% of the wash or 7% here. Keep moving wings, fur and faces on `STND`. | Check feather markings during takeoff. Drop the wash wherever pigment slides over a bending surface. |
| Ridge, distant pine masses and railway gap | Low-contrast painted shapes, ordinary camera fog and a few low mist strips. Start fog at 65 m and finish at 450 m. | Tune against the train crossing. Inness’s engine should emerge through haze, with a legible plume. |
| Sky and reflected light | Prelit `STND` dome with painted cloud layers and separate celestial shapes. Tie sky, horizon and a narrow gold strip to one time sample. | Follow Church’s light from cloud opening to pond during a turn. Check the strip from the Tour route. |
| Open pond | Opaque `STND` base, painted shore proxy and local ripple geometry. Try `WATR` on a separate near-cabin patch **only** for the lamp streak. | Switch lamp reflection off while retaining the landscape and all twelve marks. Check the patch boundary. |
| Ice and thaw | `STND` frost, bubble arc and shore-shaped ice patches. Stage the transition with matching patch variants first. | Test five lower marks at 0, 50 and 100% coverage. A continuous per-pixel blend remains a separate experiment. |
| Cabin at night | `EMIS` pane and fireflies. Trial local spill and optional bloom on the exterior. | Toggle spill and bloom independently. Reject permanent orange light by day or doubled light at night. |

**Camera setup.** Start with Standard until the wood trial passes. Enable Watercolor on every route and the held view. A wash of zero gives the plain comparison. Scene lighting supports Watercolor. Each material slot carries one code, so give the lit window its own faces and keep the lightmapped alcove separate from washed siding. Use a painted base colour for every effect. Verify the actual draw on each backend.

**Leave out of the default.** Cel bands (`CELB`) step the soft dusk gradients. Underwater absorption and projected caustics would affect the above-water camera. Keep both at zero. Reserve `IMPA` for an isolated bark study and `SKYI` for a sky study with a slope and star map. Modern GL selects the scene program ahead of those paint programs. Check those studies with scene lighting off before considering either for production.

**What the merge covers.** The [material registry](../../wftools/wf_blender/material_shaders.py), [shader guide](../howto/shaders.md), [camera controls](../../wfsource/source/oas/camera.oas) and [modern GL draw selection](../../wfsource/source/gfx/glpipeline/backend_modern.cc) support the first comparisons above. `WATR` supplies a light streak. The [shared planar pass and mask](../howto/shaders.md#planar-reflections) now handle scenery and ice on modern GL. Mirror Cove uses dedicated geometry for the lower arc. The generic cropped detail pass below remains a proposal.

![Ray diagram of a proposed mirrored view across the pond](2026-12-22-walden-pond/reflection.svg)

### Renderer integration · One hookup for every village

The original Watercolor binding looked up BeechSettings by name and read four offsets from its generated C++ layout. That left other levels with a camera flag and no way to vary the wash through their own controls. Mirror Cove uses the same [shared sheet](../../wfsource/source/oas/watercolor.inc) at a different offset.

| Layer | Change for this prototype | What another village reuses |
|---|---|---|
| Settings registration | Add [WaldenSettings](../../wfsource/source/oas/waldensettings.oas), regenerate the actor tables, OAD and header, then rebuild the desktop binary. | Include the sheet once in an existing settings holder. No style-specific actor class is required. |
| Runtime | [Level](../../wfsource/source/game/level.cc) discovers the complete Watercolor group by key after launch overrides and on property changes. Convert percentages once per update. | Same group and four keys in any order. No Beech or Walden name check for this effect. Cameras without a matching sheet keep their authored value. |
| Blender | Enable Watercolor on the Camera. Export two material variants from one curved surface. Use lit STND with corner normals for flat or Phong and WCOL for the wash. Keep cuts and hands Standard. | Existing material slots and normal stream. Wash zero preserves ordinary shading. At zero Wash the Smooth wood switch selects diffuse Phong. Positive Wash selects the painted pair instead. Only one pair is visible. |
| Director | Read the smooth wood, ripple and shore switches. Compute both hands from the local time sample. | Existing actor mailboxes. No shader calculates time. |
| Pond | Use the fixed eye to position a full-detail lower arc and independent pointer layer. Render the shore proxy separately. | This is a single-view construction. Moving viewpoints need a fresh projection or the selective reflection proposal below. |

**Why two variants** · [InstanceShader](../../wfsource/source/gfx/rendobj3.hp) enables the actor’s Phong switch only on lit Standard slots with normals. The first WCOL-only test returned identical Flat and Phong frames. The prototype exports two versions per arc with matching UVs. This costs two additional resident models. It avoids drawing the same surface twice. Switching back to zero Wash restores the selected Standard treatment. The level’s Forth director handles this choice. Generic Watercolor controls do not switch meshes for other levels.

**Verification** · Compare both settings layouts at zero and nonzero wash. Hold the camera and clock fixed. Check Standard markings when changing wash, turn shore reflection off without losing the dial and test hands below the waterline. Keep performance conclusions for Cast1. See the [authoring guide](../howto/shaders.md#camera-styles-and-watercolor).

### Wood trial · Standard and Watercolor

**Fine line is a Watercolor material setting.** It came from Under the Beech in commit `a7bd65016`. The [bird material](../../wflevels/gnome_cuckoo_village/generate.py) uses `WLIN` to hold back pigment relative to `WCOL` on the trunk. The [renderer](../../wfsource/source/gfx/renderer_backend.hp) multiplies the same wash by 0.28. At 25% that gives 7%. It draws no outlines.

In the browser preview, move **Divider** across both samples. Standard is on the left of each gold line. Try 25% on oak and pine, switch to Fine line, then push Wash to 100% to see what is lost. Slide Divider to either end for a clean view.

**First read** · At 25% the deep bark creases lighten while the knots in the boards stay sharp. Try the wash on cabin siding first. Keep the oak on Standard as a reference.

The WebGL study in the [generated preview](2026-12-22-walden-pond/preview.py) uses the shared [Watercolor function](../../wfsource/source/gfx/watercolor.inc) and the ordinary GL colour transfer on two front-facing 1.35 × 1.2 m panels. Granulation is 30%, edge pigment 20% and paper tooth zero. The panels isolate texture response. Verify grazing edges, moving light and reflected grain on real geometry before choosing the default. Keep the dial on Standard throughout.

### Selective planar reflections

**The surface sets the scenery quality. An object can request main-view detail in that surface.** Use the same mirrored camera and the same actor poses for both. Leave clocks, timekeeping and ice choreography in the level. The renderer only needs to know the plane, which objects participate, their bounds and how many pixels those bounds cover.

![Diagram of a low-resolution scenery view and a tightly cropped reflection composited in the main view](2026-12-22-walden-pond/selective.svg)

**Proposed Blender controls** · These are design names for a future extension. A flat pond or canal supplies a plane and a visible surface mask. Coplanar patches can share a view. Put reflection participation on the object instance so two copies of a mesh can use different settings with the same geometry, textures and UVs. An optional plane link restricts a request to a particular receiver. Default to ordinary scene participation.

| Object setting | Meaning | Mirror Cove | Another use |
|---|---|---|---|
| Scene | Follow the surface quality | Trees, railway and skiff | Distant canal houses |
| Main-view detail | Preserve the object’s projected pixel density in the reflection | Sapling and seven cuts as one group | Lettering on a ferry or a bridge’s ironwork |
| Exclude | Never create a reflected copy | Wing hands and pivot | An overlay or an already mirrored mesh |

**First implementation to evaluate** · For opaque, rigid objects over a flat plane, try drawing mirrored geometry directly into the visible water region at the main resolution. Reuse the mesh, transform its pose across the plane, reverse winding and clip at the surface. Respect both the main view’s water mask and visibility **from the mirrored camera**. A foreground reed can cover the water while a boat can block a reflection. Test both cases.

**When distortion needs an image**, use a cropped reflection target. It allows the material to sample a displaced position without paying for a full-resolution lake.

1. Cull the reflected bounds against visible water. Expand for filtering and maximum displacement, clamp to the viewport and snap to pixels. Reject empty bounds. A camera looking away costs no detail pass.
2. Group nearby overlapping requests on the same plane. Use an off-axis crop of the mirrored projection, retaining the main view’s pixel spacing. Merely shrinking the entire camera into a small texture would blur the marks again.
3. Leave selected objects out of the low-resolution colour pass. In each crop, render depth for intersecting opaque blockers and colour plus coverage for selected objects, including mutual occlusion. Clear uncovered pixels to transparent. Start with opaque materials. Test cutouts before admitting leaves, glass or steam.
4. Composite premultiplied colour and coverage over the scenery at the water shading step. Remap from screen coordinates to the crop, apply the same underlying wave field to both layers and limit displacement near protected details. Clip to the visible surface so the reflection cannot spill onto shore. Never leave a blurry second silhouette behind a sharp one.
5. Cap total crop pixels and draw submissions per view. When a crop is too large, put that group back into the ordinary pass **before** building its draw list. A level requiring a complete silhouette even with reflections disabled supplies a simple authored proxy. Use exactly one path per object. Keep the clock proxy and ice animation in Walden’s asset set.

**Why this matters at 1080p** · The proposed 2.4 m circle spans about 443 pixels at the held lens. Its lower half occupies roughly 443 × 222 pixels. In a 480 × 270 view the same arc gets only about 111 × 56 pixels. A padded 512 × 288 crop uses 7.1% of a full 1080p target and approximately 1.13 MiB with RGBA8 and 32-bit depth. The small scene plus this crop would total about 2.11 MiB before padding. This estimates storage only. Extra submissions and depth work could outweigh the pixel savings. Compare against the direct geometry path and a single full-resolution view.

**Reuse test** · Place two instances of one marked beam by a canal, select only one for main-view detail and pass a boat between them and the reflected eye. Swap their settings without duplicating mesh storage. Check moving camera edges, overlapping crops, occlusion, support for multiple receivers, removal of the surface and fallback. The test should work without loading Walden or knowing what a dial is.

### How the two halves meet

1. **Scenery** · Evaluate each actor once. For a live reflection, mirror the camera across the pond plane, reverse winding and clip away submerged geometry. Omit the pond, arch, hands and recursive reflections from this pass. Start with sky and a simplified shore. Then add the train, skiff and birds. The loon’s reflection must vanish as it dives.
2. **Dial** · Draw the physical upper arch and its inverted counterpart at main-view detail. Clip the lower copy to visible pond pixels, including shoreline and object occlusion. Share the two endpoints exactly. Keep this narrow pass independent of scenery quality. It must survive even with scenery reflections off.
3. **Wings** · Evaluate each wing at its true angle once. The dry portion has a dark core and warm edge. Where it crosses the surface, change the shading to suggest refraction. Keep its axis, pivot and tip fixed. Never reflect the pointer into a second hand.
4. **Weather** · Distort reflected scenery using world-space wind and a small set of local disturbances. Add the sun path separately. Apply atmospheric colouring once. On ice blend the lower bark into a single arc of bubbles.
5. **Readability** · Centre a soft falloff on the projected dial. Start by attenuating displacement and glare inside 0.85 dial radii and return to normal by 1.25 radii. Anchor the marks and pointer tips separately so the bark can still ripple. Inspect slow pans for a visible circular boundary. Keep the override adjustable and measure its cost.

**Camera clearance.** A low viewpoint needs clear water well in front of the arch. For a level eye at height `h`, arch radius `r` and horizontal distance `d` to the pivot, the ray to the inverted crown meets the water at distance `d × h / (h + r)` from the camera. At the prototype’s 0.65 m eye height, 1.20 m radius and 3.35 m distance this is **1.18 m from the lens**, about 2.17 m in front of the arch. Check that the shoreline, rushes and ice edge leave that point visible throughout the hold. This is a geometric estimate. The old watch sightline test cannot verify it.

**Full resolution and texture detail are separate requirements.** A sharp crop cannot recover an incision already averaged into the bark texture. The map checks below apply to every reflection path.

### Reflection quality on Cast1

Keep the main scene and dial at **1920 × 1080** in every comparison. The sizes here apply only to the optional scenery reflection. Memory estimates assume one RGBA8 colour target plus a 32-bit depth attachment before padding, resolve buffers or driver overhead.

| Preset | Scenery reflected | Extra target | Estimated memory |
|---|---|---|---:|
| Off | Painted water and the dedicated dial | None | 0 MiB |
| Low | Simplified sky and shore using painted or proxy geometry | None planned | 0 MiB |
| Medium | Live scene | 480 × 270 | 0.99 MiB |
| High | Live scene | 960 × 540 | 3.96 MiB |
| Ultra | Live scene | 1920 × 1080 | 15.82 MiB |

Use Off as the measurement baseline. Compare shore-only and full moving scenery at the **same** target size before changing resolution. Skip the extra camera when water is fully frozen or outside the view. Measure before considering reduced update frequency and check for lag during camera turns. Unsupported paths must retain the base material, complete dial and ordinary timekeeping, with one diagnostic per unsupported shader.

After approval, verify appearance on desktop GL first, then measure on Cast1 and compare Cast2 at the same main resolution. Check WebGL 2 and Metal next. Verify render-target lifetime, reflected culling, state restoration, context loss and fallback on each backend.

## Settings

These are the original proposals. For example, the implemented defaults use Low reflections and open water. Check the [settings schema](../../wfsource/source/oas/waldensettings.oas) before building or testing.

| Setting | Proposed default | Choices |
|---|---|---|
| Houses | 1 | 0–1 |
| Camera | Journey | Still / Journey / Tour |
| Time of day | Local | Local / Dawn / Day / Dusk / Night |
| Season | Local | Local / Spring / Summer / Autumn / Winter |
| Red squirrel, Kingfisher, Deer | Each on | Quarter hours or Review. Parade controls all three. The squirrel also requires Bank trees. |
| Parade, Loon dive, Hourly waves, Marker flashes | Each on | Live in the fixed desktop study |
| Thoreau, wildlife | Each on | Planned |
| Train, Smoke, Steam, Train reflection | Each on | Live in the fixed desktop study |
| Crossing | On the hour | On the hour / Every minute / Every 20 seconds |
| Trees | 280 | 0–480, excluding the dial structure |
| Skiff, fish rises, wind, mist, fireflies | Each on | Independent and season-aware |
| Seasonal events | On | Candidate Jan 15–31 ice harvest and May 15–31 planting, artistic windows pending review |
| Weather | Calm | Calm / Breeze / Rain. Keep time of day independent. |
| Surface | Seasonal | Seasonal / Open / Freezing / Frozen / Thawing |
| Ice coverage | Seasonal | Automatic or 0–100% for repeatable transition checks |
| Distance fog, smooth rigid surfaces | Each on | Independent toggles for fog and face lighting versus diffuse Phong |
| Watercolor | 0 / 70 / 60 / 45% | Wash, granulation, edge pigment and paper tooth, each 0–100% |
| Lamp spill, lamp streak, bloom, baked indirect light | On / Off / On / Off | Separate switches. The streak needs scene lighting and open water. The bake needs UV2. |
| Reflection quality | Off for baseline | Off / Low / Medium / High / Ultra. Choose the shipping default from device results. |
| Detail path · comparison builds | Authored proxy | Proxy / Scene only / Direct geometry / Cropped view, last three require a live reflection implementation |
| Reflect moving objects | On when live | Compare shore only and full scene at the same live resolution |
| Dial protection | On | Off / On. Compare glare and ripple attenuation with identical weather. |
| Wind ripples, rain rings, wakes, sun path, hourly waves | Each on | Independent controls, subject to weather and ice state |
| Sound | Off | Off / Original or licensed calls and distant whistle |

Use the level schema as the source of defaults for direct builds, Blender, Android, phone controls and reset. Check each dependency live. With wildlife off, let the central pivot catch a small light pulse on the count. With zero trees the dial remains. With the parade off the hands and quiet ambient cycle continue. Include an About sheet with the village name, build version, thumbnail, painting credits and the historical interpretation.

## Object catalogue

**107 planned entries across eight groups.** Read these as production requirements. A row can be a mesh, a material slot, a repeated kit, an effect or a control. Counts describe placements or pools. The cooked mesh count, triangle totals and texture bytes will come from export. The model budgets below cover whole kits.

**Reading the mirror column** · Detail supplies the independent clock image. Scene identifies candidates for the optional live view. Exclude means the mirror camera skips the entry. The authored proxy already supplies the lower arc. When live detail takes over, hide the proxy. In the baseline only painted water and the dedicated dial are needed.

**Population rules** · Count the home oak and its branches together as one tree. Allocate the remaining tree budget across species and clumps, counting each represented tree. At zero remove woodland trees and their attached actions, leaving the sapling and timekeeping intact. Hide the entire cabin assembly through chimney smoke with Houses at zero. Keep the outdoor field and tools available. Props follow their owner. Reuse rigid meshes and UVs across placements with independent transforms.

**Material key** · Standard means `STND`. Phong means a lit Standard mesh with smooth normals. The named surface after each code identifies its texture family. Use the renderer table for controls and fallback.


### Dial

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Bent sapling | 1 | Phong · bent grain | Fixed at two feet | Detail |
| Incision bevel | 7 + 5 | Standard · pale wood | One mesh at twelve angles, share endpoints | Detail |
| Lower arch proxy | 1 | Standard · dark grain | Reuse arch shape inverted, retire on ice | Exclude |
| Pivot | 1 | Standard · loon with pale breast | Fixed shoulder joint with a short broken reflection | Exclude |
| Hour wing | 1 | Standard · dark umber | Short, edge-on, in front at crossings | Exclude |
| Minute wing | 1 | Standard · charcoal | Long, edge-on, behind the hour wing | Exclude |
| Count glint | 12 + hub | EMIS · pale sliver | Pulse together, hub alone without wildlife | Exclude |
| Bubble arc | 1 | Standard · trapped air | Frozen substitute for lower arch | Exclude |
| Frosted cut | 5 | Standard · frost | Reuse bevel at lower angles | Exclude |
| Ice sweep | 1 | Standard · silver | Timed count on ice | Exclude |

### Pond and bank

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Open surface | 1 | Standard · ripples | Opaque receiver, local motion | Exclude |
| Shore reflection proxy | 1 set | Standard · inverted woods | Low preset, follow shoreline | Exclude |
| Lamp streak patch | 0–1 | WATR · pond | Replace matching water patch for trial | Exclude |
| Sun and moon path | 1 | Standard · broken gold or silver | Shared strip tracks sky | Exclude |
| Pond bed | 1 | Standard · sand | Exposed shallows only along open bank | Exclude |
| Pebble patch | Repeated | Standard · gravel | Rotate patches along waterline | Exclude |
| Bank boulder | Repeated | Phong · granite | Shared shapes, varied scale | Scene |
| Shore slope | 1 strip | Standard · soil | Land meets water exactly | Scene |
| Ice sheet | 1 set | Standard · clear ice | Coverage patches replace water | Exclude |
| Frost margin | Repeated | Standard · frost | Shore-first advance | Exclude |
| Snow cover | 1 set | Standard · snow | Clear dial window, roof follows house | Scene |
| Trapped leaf | Repeated | Standard · leaf | Reuse drifting leaf, fixed pose | Exclude |
| Hour ring | Pooled | Standard · pale crest | Launch by wall time, separate from rain | Exclude |
| Wind ripple | Pooled | Standard · wave | Short strokes, quiet near hub | Exclude |
| Rain impact | Pooled | Standard · ring | Small instance of ring profile | Exclude |
| Fish rise | Pooled | Standard · ring | Reuse impact at wider scale | Exclude |
| Loon wake | 1 | Standard · foam | Follow immersion, stop below surface | Exclude |
| Hull wake | 1 | Standard · foam | Length follows skiff speed | Exclude |
| Oar splash | 2 | Standard · foam | Blade contact only | Exclude |

### Sky and air

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Sky dome | 1 | Standard · prelit sky | Time palette, follow camera position | Scene |
| Cloud layer | Few | Standard · clouds | Slow wind drift | Scene |
| Sun disc | 1 | Standard · amber | Day arc | Scene |
| Moon disc | 1 | Standard · ivory | Night arc | Scene |
| Star field | 1 batch | Standard · pinpoints | Night fade | Scene |
| Far ridge | 1 belt | Standard · muted hills | Fog silhouette | Scene |
| Mist ribbon | Few | Standard · haze | Lift behind arch | Exclude |
| Rain streaks | 1 pool | Standard · drops | Weather and wind | Exclude |
| Snow streaks | 1 pool | Standard · flakes | Winter drift | Exclude |
| Firefly | Pooled | EMIS · gold | Dusk pulses in reeds | Exclude |

### Woodland

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Home oak trunk | 1 | WCOL · oak | Fixed frame at cove | Scene |
| Root buttress | Few | WCOL · moss | Fit bank slope | Scene |
| Fork and perch | 2+ | WCOL · branch | Squirrel, jay and fishing bird anchors | Scene |
| Pine | Tree pool | WCOL · pine | Shared trunk and crown | Scene |
| Oak | Tree pool | WCOL · oak | Seasonal variants | Scene |
| Birch | Tree pool | WCOL · birch | Pale accents | Scene |
| Distant grove | Tree pool | Standard · pine mass | Cluster mesh leaves rail gap | Scene |
| Leaf cluster | Repeated | Standard · seasonal leaves | Wind at tips, bare winter variant | Scene |
| Bud spray | Repeated | WLIN · buds | Spring branches | Scene |
| Grass tuft | Repeated | Standard · grass | Wind patches | Scene |
| Fern | Repeated | WLIN · frond | Rigid bank clusters | Scene |
| Rush clump | Repeated | WLIN · reeds | Frame loon lane | Scene |
| Drifting leaf | Pooled | Standard · copper | Avoid pivot, ride wake | Exclude |

### House and field

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Cabin shell | 0–1 | WCOL · pine boards | House master | Scene |
| Roof | 1 | WCOL · shingles | Winter snow cap | Scene |
| Chimney | 1 | Standard · brick | Smoke socket | Scene |
| Door | 1 | WCOL · planks | Hinge at jamb | Scene |
| Window frame | 1 set | Standard · trim | Fixed to opening | Scene |
| Window pane | 1 set | EMIS · glass | Dusk fade | Scene |
| Chimney smoke | 1 pool | Standard · smoke | Drift with wind | Exclude |
| Log | Repeated | WCOL · cut timber | Shared woodpile and carried bundle | Scene |
| Bean row | Repeated | Standard · furrow | Field stays with house off | Scene |
| Bean plant | Repeated | Standard · leaves | Planting and growth | Scene |
| Hoe | 1 | Standard · iron and ash | Hand socket during field work | Scene |
| Rake | 1 | Standard · ash | Autumn gathering | Scene |

### Cast and boats

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Thoreau | 1 | Standard · cloth | One POSE rig for field, rowing and carrying | Scene |
| Skiff | 1 | Phong · planks | Moor, row, coast, beach before freeze | Scene |
| Oar | 2 | Standard · ash | Shared mesh, opposed pivots | Scene |
| Mooring post | 1 | WCOL · timber | Docking anchor | Scene |
| Loon | 1 | Standard · feathers | POSE dive, suppress submerged copy | Scene |
| Winter jay | 1 | Standard · feathers | POSE landing and call | Scene |
| Kingfisher | 1 | Standard · feathers | POSE skim and bank | Scene |
| Perch plumage | Shared slot | WLIN · feathers | Rigid feather accents only | Scene |
| Red squirrel | 1 | Standard · fur | POSE trunk run and return | Scene |
| Deer | 1 | Standard · coat | POSE step and drink | Scene |
| Goose | Flock | Standard · feathers | Shared flight cycle with phase offsets | Scene |
| Ice cutter | Small crew | Standard · work clothes | Shared worker rig, stagger strokes | Exclude |
| Ice saw | Per cutter | Standard · steel | Hand socket | Exclude |
| Cut ice block | Repeated | Standard · ice | Lift and stack | Exclude |

### Railway

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Embankment | 1 strip | Standard · ballast | West bank | Scene |
| Rail section | Repeated | Standard · iron | Two parallel runs | Scene |
| Sleeper | Repeated | Standard · timber | Shared track module | Scene |
| Locomotive | 1 | Phong · boiler and iron | Follow crossing path | Scene |
| Driving wheel | Repeated | Standard · iron | Rotate from travel distance | Scene |
| Connecting rod | Paired | Standard · steel | Follow wheel crank | Scene |
| Tender | 1 | Standard · timber and iron | Follow engine | Scene |
| Coach | Repeated | Standard · carriage | Shared body, fixed spacing | Scene |
| Stack smoke | 5, 10 or 30 active | Standard · layered alpha masks | Rise, trail and dissipate | Exclude |
| Cylinder steam | 5 | Standard · same masks | Two pulses per wheel revolution | Exclude |

### Controls

| Object | Quantity | Material | Motion or reuse | Mirror |
|---|---|---|---|---|
| Wall clock and director | 1 | Logic | Hands, cues, resume and season | Exclude |
| Settings | 1 | Logic | Live schema and reset | Exclude |
| Camera rig | 1 | Logic | Still, Journey, Tour and show hold | Exclude |
| Sun and sky fill | 1 rig | Light | Time palette and direction | Exclude |
| Window light | 0–1 | Light | House-dependent local spill | Exclude |
| Pond plane and mask | 1 | Guide | Surface registration and ice coverage | Exclude |
| Planting zones | 1 set | Guide | Tree budget, railway gap and dial clearance | Exclude |
| Actor routes and sockets | 1 set | Guide | Flight, dive, rail, rowing and foot contacts | Exclude |
| Loon and jay calls | 2 cues | Audio | Seasonal alternative, sound switch | Exclude |
| Train whistle | 1 cue | Audio | Crossing, sound switch | Exclude |

## Models and texture maps

![Four material samples, oak bark, pine siding, beach pebbles and water](2026-12-22-walden-pond/materials.jpg)

*First material study · Read clockwise from upper left as oak, pine, water and pebbles. [Prompt](2026-12-22-walden-pond/brief.txt). The colour variation works at close range. Test seams, repeated knots and baked highlights before cutting production tiles.*

| Model or kit | Estimated triangles per item | Planned texture area |
|---|---:|---|
| Sapling arch, waterline pivot and two wing hands | 800–2,400 | Driftwood, pale cuts and reflected marks |
| Oak trunk, branch fork, roots | 2,400 | Bark and moss |
| Pine, oak, birch and distant tree clumps | 36–320 | Shared leaf groups and bark |
| Cabin shell, roof, chimney, door, window | 1,600 | Pine, shingles, brick and glass |
| Woodpile and tools | Recount after modelling | Wood and iron |
| Pond bed, shore, ice and far hills | 3,000 total | Pebbles, water, snow and ground |
| Sky and distant silhouettes | 800 | Cloud panorama and horizon |
| Loon, jay, fishing bird, squirrel, deer | 300–900 | Feather and fur atlas |
| Thoreau, skiff, oars, ice crew | 600–1,800 | Cloth and timber |
| Locomotive, tender, coaches and track | 2,400 total | Iron and wood |
| Bean rows, ferns, reeds, leaves, mist, smoke and wakes | 2–32 per patch | Foliage and effects |

### Texture approval before scenery production

**First deliverable after the design review** · A textured section of sapling, one cut, a primary feather and a patch of pond. Inspect the dry object and its reflection side by side at the held distance, close approach and farthest readable angle. Use identical art across reflection modes. Capture colour alone, the lit object and the final water composite. Decide which detail actually survives before painting the rest of the kit.

| Texture source | First trial allocation | Authoring and rejection criteria |
|---|---|---|
| Bent sapling | 2048 × 256 strip, compare 1024 × 256 | Run grain along the bend. Put the UV seam behind the arch and retain the underside. Reject mirrored knots, baked sunshine and visible repeats. |
| Seven incisions | Small shared pale wood patch and separate bevel geometry | Keep narrow marks independent of bark mip levels. Use the same geometry and UVs in the reflected pass. The 3 and 9 endpoints must never double. |
| Wing hands | Two 256 × 64 feather maps | Keep the feather shafts close in value and use a fine warm glint on the leading edge. Taper to one dark primary. Inspect both wings at noon. |
| Pond | 512² tile for broad ripples and a second 256² fine slope tile if useful | Linear data for slopes. World-space coordinates keep patterns fixed during pans. Reject baked landscape highlights, repetitive checker patterns and shoreline seams. |
| Ice | 512² bubble and frost mask trial | Use separate mask channels for coverage and fine frost if supported. Anchor the five marker shapes independently. Test partial thaw against moving water. |
| Woodland and shore | Repeatable bark, leaf clusters, ground and pebbles | Match Durand’s near detail and Inness’s distant masses. Inspect leaf coverage, silhouette shimmer, colour bleed and mirrored shoreline alignment. |

A 443 px dial has roughly **696 px along its semicircle**. A 1024 texel strip offers about 1.47 source texels per visible pixel along that arc before foreshortening and texture filtering. A 2048 strip offers 2.94. Compare both at the closest approach. A full-width 2048 strip plus gutters cannot fit a 2048 page. Try a shorter padded strip, split it at a hidden seam or budget a separate texture. Avoid enlarging the entire atlas for one strip.

**Cooked map audit** · Record each source file, dimensions, colour space, wrap mode, UV island, gutters, mip count, packed format, measured GPU bytes and intended consumers. Inspect the actual PERM page and mip levels after packing. Check the final image names against `MIPMAP_TEXTURES` in `textile.flags` after every atlas change. Verify which level is sampled in both views. Keep normal derivative-based filtering in the detail pass. Forcing mip zero can turn thin grain into flicker. Check for alpha erosion on foliage and neighbouring tile colours on cut edges.

**Verification** · Compare mips on/off/on on Cast1 in the same build with lighting, reflection quality and lens fixed. Separately vary source-map resolution at fixed filtering, then vary reflection resolution at fixed textures. Record FPS over time, memory, and matched 1080p crops of the physical and reflected marks. Reject a faster combination if any of the twelve positions becomes ambiguous.

Start with a 2048² PERM page, 16 MiB RGBA8 before mipmaps. As an initial packing trial, allocate a 1024² quadrant each for near materials, foliage and actors, sky and effects, and dial plus architecture. Pad all islands for mipmaps. Tile bark, ground and siding only in repeat-safe regions. Repack if the arch strip needs a wider padded island. Account for separate linear maps outside the colour page. A 4096² page costs 64 MiB before mipmaps. Try it only if the dial or tree detail is visibly limited and Cast1 memory allows. This plan supplies a material study. Final production pages, UV packing, loading art and the cooked PERM inspection belong to the approved build.

## Mockups

![Dusk cabin elevation](2026-12-22-walden-pond/cabin.png)
![High oblique massing](2026-12-22-walden-pond/oblique.png)
![Wireframe massing](2026-12-22-walden-pond/wire.png)

The [interactive study](2026-12-22-walden-pond/studio.html) provides day, dusk and night colours, two elevations, house visibility, projected massing with 480 tree markers and wireframe. It is a schematic. The map and oblique share the same route points. The elevations test composition independently.

**What needs work.** The distant train is small enough that the plume carries the event. Recheck the opening from the lower Mirror Cove camera. The oblique leaves too much empty land near the water. Bring a second band of low brush to the bank while protecting the railway gap. Verify actual 3D clearance, full-density occlusion and the phone form in the next pass.

## How it fits together

| Flow | Path |
|---|---|
| Clock | Local wall sample → reference timeline and zForth director → hands, calls, activity, camera hold and light |
| Animation | One evaluated pose → primary and reflected views → one presentation |
| Content | Layout and references → Blender meshes, rigs and UVs → model export → textile and level compiler → standalone and bundle |
| Controls | Level schema → generated registration, form and defaults → runtime values → director and renderer |

## Cost and budget

Target **30 presented FPS on Cast1 at 1920 × 1080**. See the [Cast1 baseline](#cast1-performance) above for the build preceding the quarter-hour solos. Start with the bare shore, then add trees, cabin, actors, atmosphere, reflection and wakes individually. Repeat A/B/A with visible FPS, constant camera, local time override and identical settings in one build. Warm up for 15 seconds, take three 30-second windows per view and record per-second presentations. Then run a complete moving lap and a twelve-call hour at maximum density. Keep the resolution of the main scene fixed.

Report CPU, memory, draws, reflected draws, render-target bytes and worst dips. If timing is needed, express it in normalized scanlines at 60 Hz and 1,125 scanlines per refresh. The 30 FPS budget is 2,250 scanlines per frame, independent of physical scanout. Use desktop for correctness and device measurements for performance.

### Minified surfaces

Compare leaf shimmer, tracks, notebook edges and hour marks with mipmaps enabled and disabled. Verify actual generated mip levels. Share trees and test frustum rejection and static batching independently. Compare distant tree clumps to individual crowns with a live detail switch, watching the shore and reflection for mismatched transitions. Keep terrain partitioning an optional follow-up after [its own evaluation](2026-12-22-static-mesh-partitioning.md).

## Build and gates

Use the [level build instructions](../../wflevels/walden_pond/README.md#build-and-compare). Validate layout, test the timeline in Python and compare it against the real zForth VM. Run standalone and packaged desktop builds before device trials. Verify direct-build rotation timers in both generated assets and test a complete screensaver transition.

## Implementation phases

Each row ends with a review. Estimates are planning ranges in agent runs. Independent art and research can proceed beside the indicated technical work.

| Phase | Deliverable and review gate | Cast1 observation | Estimate |
|---|---|---|---|
| 0 · Direction | Test the Mirror Cove sightline and reflection options. Confirm historical scope and arrange review | Visibility of a life-size trial dial | T2 · 1–2 design runs |
| 1 · Geometry | Full-density blockout, camera curves and wireframes. Check all sightlines | Baseline FPS by shot | T3 · 2–3 spatial runs |
| 2 · Clock | Hands, counts, resume, jumps and timed holds. Compare VM with reference | Dial at 1080p and closest approach | T3 · 1–2 timing runs |
| 3 · Cast | Signed rig tests, flight, wake and winter substitutions. Review at noon | Busy show against empty stage | T3 · 2–4 animation runs |
| 4 · World | Forest, cabin, track, texture provenance and PERM inspection | Texture memory and minification | T3 · 2–4 asset runs |
| 5 · Rendering | Compare Standard, Phong, wash, fog and cabin effects individually. Gate live reflections separately | FPS and memory for each supported preset | T4 · 3–5 cross-platform runs |
| 6 · Controls | Form, reset, About, season transitions and dependency tests | Maximum-density changes without restart | T2 · 1–2 integration runs |
| 7 · Release | Review sustained playback, attribution, rotation and cultural accuracy | Warm and cold launch, full loop and soak | T3 · 2–3 verification runs |

## Acceptance

### Verified in the implementation

**Verification PASS · Quarter-hour wildlife, desktop** · Both level packages rebuilt. The [director tests](../../tests/test_walden_pond_settings.py) passed and the [Blender preview](../../wflevels/walden_pond/README.md#scrub-the-solos-in-blender) reopened with the three animated armatures. The crops above show the cooked level at 960 × 540. TV playback remains to be checked.

- [x] The [director suite](../../tests/test_walden_pond_settings.py) passed all 20 tests on 24 December. It checks all three quarter-hour gates, late entry, review timing, POSE channel counts, wave and flash timing across 24 hours, independent switches, duck selection, ice progression in both directions at all five quality settings and smoke controls.
- [x] The director requests no extra reflection view at full ice. The lower dial has its own geometry.
- [x] Cast1 ran Low through Ultra at 1080p with sixteen ducks. The separate smoke study repeated the busiest stretch on Balanced.

### Android deployment · 24 December

The 27-clock APK built from `0b010e356` passed the asset checks. Both native libraries were present. The packaged Walden level and settings matched the committed inputs byte for byte. All three installed copies matched SHA-256 `99ba545d45ced056eafca0df404f38a0411338020832d381b437463a0c61b1ce`.

| Device | Coordinator evidence | Result |
|---|---|---|
| Cast1 | J‑85f86028e644, J‑245f119a4046 | After two storage refusals, removal, installation and launcher verification passed. Clocks and Triple-axis Tourbillon were reselected. All 387 shared settings matched. The previous profiling build also exposed a Færy Garden light-filtering switch absent here. |
| Cast2 | J‑03c7263e0ae6 | Installation and launcher verification passed. |
| Pixel 8 Pro | J‑90de416ebae7, J‑9774f52fdd3e | Installation passed. The process exited during the first launcher check. A separate launcher check passed. |

The [storage recovery procedure](../device-coordinator.md) applies to every APK update. Visual review of the solos on the TVs remains open.

### Remaining checks

- [ ] One dial visible in the held shot. Face diameter at least 10% of frame height, legible at all hours and clear during every entrance.
- [ ] Both routes close smoothly. Camera enters the hold before every event. No clipping, duplicate hands, tree obstruction or near-plane cut.
- [ ] Check the three quarter solos on both TVs. Exercise late entry, pause, resume and clock jumps during playback. Listen and watch for repeated cues.
- [ ] Test 3:15, 6:00, 7:35 and 11:55 in calm, rain, glare, moonlight, ice and thaw. Check the hand against the waterline, both hands below it and near overlap. No ghost hand, seam or lost tick.
- [ ] Count six waves and six glints at six. Verify twelve at midnight, silent and wildlife-off modes, mid-show resume and the release at +24 seconds.
- [ ] Compare direct and cropped reflections on the same textured arch. Repeat on an unrelated mesh. Check blockers, group overlap, budget fallback and shared GPU storage.
- [ ] Approve the sapling texture trial. Inspect the cooked atlas, actual mips and reflected UVs before expanding the art set.
- [ ] Include Off in a matched five-preset comparison at 1080p. Inspect the dial with reflections off and confirm on the GPU that no extra view runs on solid ice.
- [ ] Frozen and open-water animation agree with the season. Reflections follow the camera, stop at the shore and disappear beneath ice.
- [ ] Unsupported renderers draw the full base scene. Check individual switches, zero houses, maximum trees, sound off, phone reset and rotation.
- [ ] Report measured FPS, assets, memory and reproducible settings with verified standalone and bundle evidence. Review rights and period details before release.

## Risks and open questions

**Framing test** · A 2.4 m circle at 9 m optical depth with a 36° vertical field of view would occupy about 41% of frame height head-on. Test the lower arc from the actual camera height, including perspective distortion and glare. Keep the waterline pivot aligned with the ends of the arch.

**First reflection decision** · Compare painted water with a mirrored shore before committing to all moving reflections. If the shore alone gives the painting its depth, spend the remaining budget on convincing bird motion and quiet woodland activity.

Historical review is unassigned. Check period details before adding the cabin, field activities and seasonal events.
