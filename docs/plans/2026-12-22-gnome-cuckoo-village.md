# Under the Beech

**Gnome cuckoo village · Concept review · 22 December 2026**<br>
Playable level `gnome_cuckoo_village` · Standard renderer · [Desktop captures](#playable-level) · The [WATERCOLOR trial](../howto/shaders.md#camera-styles-and-watercolor) starts at zero wash for comparison.

**Desktop layout review** · [Lighting ownership](#one-lighting-system-for-any-level) · [Blender inspectors](#blender-inspectors) · [Lantern glow](#the-carriers-lantern) · [Enter the underground home](#one-door-a-whole-household) · [World Foundry preview](#engine-preview) · [Animated firelight plan](#firelight-below-the-beech). Check scale, camera motion, clock timing and provisional character poses with Standard. Trial [WATERCOLOR](#watercolor-renderer) after those checks and before final art. [Implementation order](#implementation-phases).

[Winter under the beech](#winter-under-the-beech) · [Live settings](#settings) · [Winter build and checks](#winter-build-and-checks)

<!-- paintings -->

> At the hour, four red caps travel along the underside of a root. Each disappears in turn as its owner ducks. The last gnome takes off his hat. The robin tilts its head.

[15 full pages and searchable catalogue](2026-12-22-gnome-cuckoo-village/catalogue.html) · [Layout data](2026-12-22-gnome-cuckoo-village/layout.json) · [Village HOWTO](../howto/cuckoo-clock-village.md)

<!-- plates -->

## Playable level

[Build and run Under the Beech](../../wflevels/gnome_cuckoo_village/README.md) · [Live settings](#settings) · [Camera schedule](#four-excursions-from-one-doorstep)

**WF Clocks · Entry 25.** The green door is the first house. Select one house to keep just the cutaway, or zero to stay at the tree clock during its visit. The default is 96. The last four entrances add one per route.

These desktop GL captures use Standard with the local clock held on 22 December. Open a frame at full size. Frame counters are early samples. The hourly count is visual. The four workers and three birds use POSE. The furniture, trees and cutaway are modelled geometry. The concept paintings below show the intended finish.

<div class="grid">
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-hour.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-hour.png" alt="Hour show · 100 homes"></a><figcaption>Hour show · 100 homes · 10:00:07</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-night.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-night.png" alt="Underground · Night"></a><figcaption>Underground · Night · 22:13:30</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-roman.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-roman.png" alt="Woodland · Roman dial"></a><figcaption>Woodland · Roman dial · 10:08:02</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-gold.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-gold.png" alt="Golden oriole · 24-hour dial"></a><figcaption>Golden oriole · 24-hour dial · 10:08:03</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-baltimore.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-baltimore.png" alt="Baltimore oriole · Night"></a><figcaption>Baltimore oriole · Night · 23:00:04</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-solo.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-solo.png" alt="Mender’s solo · Dusk lighting"></a><figcaption>Mender’s solo · Dusk lighting · 10:30:03</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-hare.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-hare.png" alt="Hare bank"></a><figcaption>Hare bank · 10:02:10</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-windfall.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-windfall.png" alt="Windfall"></a><figcaption>Windfall · 10:06:10</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-fern.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-fern.png" alt="Fern hollow"></a><figcaption>Fern hollow · 10:10:10</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-boots.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-boots.png" alt="Winter stores"></a><figcaption>Winter stores · 10:17:10</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-one.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-one.png" alt="One house · Green door and hearth"></a><figcaption>One house · Green door and hearth · 10:13:29</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/level-zero.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/level-zero.png" alt="Zero houses · Tree clock"></a><figcaption>Zero houses · Tree clock · 10:13:30</figcaption></figure>
</div>

## The idea

Will asked for “a gnomes village that looks like the style of the GNOMES book” and “not full of mushrooms like the first design already proposed”. The other requirement is “a new renderer: WATERCOLOR”.

A giant clock is set into the beech trunk. Below the roots, a second clock ticks over a small hearth. You can see through the bank into an occupied house. A mender threads a needle, somebody carries wood and an enormous hare sleeps against the warm wall. From the far side of the hill you would walk right past this place. Only a vent, a line of tiny footprints and one lit green door give it away.

This is a fresh proposal alongside [Toadstool Hollow](../investigations/toadstool-gnome-clock-concept.md). Zero mushroom buildings, cap roofs, mushroom lamps or decorative mushroom clusters. The workshops, clock, performers, animal rounds and comedy are inventions. The low root and view into the earth come from the reference study.

## Artist research and catalogue

[The museum](https://rienpoortvlietmuseum.nl/over-rien-poortvliet) describes Rien Poortvliet as a storyteller through drawing whose subjects included wildlife and everyday work. Use the observational quality of the illustrations in Wil Huygen and Poortvliet’s **1976 Dutch book** as the main reference. [Book history](https://en.wikipedia.org/wiki/Gnomes_(book)) · [Abrams edition and credits](https://www.abramsbooks.com/product/gnomes_9781419769856/) · [Public publisher preview](https://www.maeva.es/libros/lecturas/primeras-paginas-los-gnomos-.pdf).

[Search the catalogue](2026-12-22-gnome-cuckoo-village/catalogue.html#books) or [download 314 records](2026-12-22-gnome-cuckoo-village/works.csv). The scope is 313 records from [Jay Penn’s bibliography](https://rienpoortvliet.wordpress.com/) plus the Abrams reissue, consulted 22 December 2026. Distinguish the 1976 Dutch and 1977 English editions from later publications. **Excluded by Will, 22 December 2026** — the 1998 *Gnome Clock Book* is a bibliography entry only. Do not use it for visual direction, prompts, palette or renderer evaluation. The bibliography mixes roles and editions. Original paintings, exact media and later editions have incomplete coverage. No disputed attribution has been resolved.

The [Facebook thread](https://www.facebook.com/groups/2082094472031599/posts/3920133378227690/) blocked direct inspection. Will supplied the [15 clean JPEGs](2026-12-22-gnome-cuckoo-village/catalogue.html) and six earlier screenshots. Preserve the originals for internal review only. One direct download duplicates plate 14. No source pixels, page lettering or named characters ship. Plate numbers are local and the exact editions are unknown.

| Compare | Observation | Decision for the original scene |
|---|---|---|
| [05](2026-12-22-gnome-cuckoo-village/catalogue.html#p5) and 13 | The cutaway is busy below the earth. The winter tree is almost empty above it. | Use 05 for the underground reveal and 13 for the first long view. Include a shaft, storage, work surfaces and a trapdoor. Omit labels. |
| [03](2026-12-22-gnome-cuckoo-village/catalogue.html#p3) and 07 | The quiet exchange with a robin leaves air around two faces. The carpentry scene leads with diagonals. | Give the robin a pale recess. Put busy tools out at the sides. |
| [04](2026-12-22-gnome-cuckoo-village/catalogue.html#p4) and 01 | The cap stands out against a single dark animal shape. The lantern scene breaks the shadow only around the task. | Frame the hare close enough to fill the view. Test selective warm light against cool fur. |
| [02](2026-12-22-gnome-cuckoo-village/catalogue.html#p2), 09, 13 and 14 | Snow goes from nearly bare paper to cold shadow. Fine branch lines survive both. | Test winter whites separately from night shadows. Keep large quiet shapes. |
| [08](2026-12-22-gnome-cuckoo-village/catalogue.html#p8), 11, 12 and 15 | Hats work from behind, feet brace under load and a rope connects four poses. | Check the rear silhouette, shoulder reach, planted soles and staggered bows. |
| [06](2026-12-22-gnome-cuckoo-village/catalogue.html#p6) and 10 | Even large animals feel small under the trees. A nearby wing can dominate a page. | Save the giant animal close-up for Journey. Keep the held shot clear. |

**Reference selection.** Plate 05 guides composition, 03 acting, 04 and 01 animal scale and light. Review the illustrated design before implementation. The renderer requires separate engine approval.

## Region and cultural care

An imaginary Dutch woodland, with [Veluwezoom](https://www.natuurmonumenten.nl/natuurgebieden/nationaal-park-veluwezoom) as a landscape reference. This is an invented household economy, not a claim about regional customs. Check the bird against [Vogelbescherming’s roodborst](https://www.vogelbescherming.nl/ontdek-vogels/kennis-over-vogels/vogelgids/vogel/roodborst). A Dutch reader should review names, seasonal details and dress before release. Avoid national caricatures, logos, religious decoration and portraits.

## Visual target

[Day · root arch](2026-12-22-gnome-cuckoo-village/art/day.png) · [Dusk · round beam](2026-12-22-gnome-cuckoo-village/art/cutaway.png) · [Midnight · procession](2026-12-22-gnome-cuckoo-village/art/hour.png) · [Cast](2026-12-22-gnome-cuckoo-village/art/workers.png) · [Journey · Hare Bank](2026-12-22-gnome-cuckoo-village/art/hare-bank.png)

**Recommendation.** Use the painted day study for the roots and the new desktop model for the giant round tree clock. Keep the same housing through every lighting change. Borrow the hearth, hanging tools and hatch from the closer round-clock alternative. Set the hatch behind the walking lane. The five paintings explore the look of WATERCOLOR before implementation. See the [desktop captures](#engine-preview) for the current geometry.

| Study and sources | Keep | Resolve in the 3D layout |
|---|---|---|
| [Cast prompt](2026-12-22-gnome-cuckoo-village/art/workers.txt) · 08, 07, 03 | The four tools, distinct profiles and little pause between the lantern and bird | The carrier greets the bird high to her left. The robin stays at the clock. |
| [Dusk prompt](2026-12-22-gnome-cuckoo-village/art/cutaway.txt) · 05, 03 | Household objects reveal what happens in each room, as in the cutaway page. | The close view pushes the dial too high and the workers fill the openings. Keep this framing for a passing detail shot. |
| [Day prompt](2026-12-22-gnome-cuckoo-village/art/root-arch.txt) and [correction](2026-12-22-gnome-cuckoo-village/art/day.txt) · 06, 05, 03 | Air around the trunk, clear floor, one hat per worker. The correction removes the duplicate cap. | The early painting gives the dial about 17% of the frame height. The [new engine view](2026-12-22-gnome-cuckoo-village/checks/view-02.png) gives it 56%. Use the model for scale. |
| [Midnight prompt](2026-12-22-gnome-cuckoo-village/art/hour.txt) · 14 | Cold snow separates the amber workrooms from the forest. The visible hand and cap tell the joke. | Keep body scale constant. Test four successive ducks at the root. The illustration shows a stride. The clock must use real hands and scripted labels. |
| [Hare Bank prompt](2026-12-22-gnome-cuckoo-village/art/hare-bank.txt) · 14, 13, 04 | The hare, footprints and a few occupied doors establish a much larger forest. | Keep the outdoor resident separate from the keeper at the clock. Test the high bank from the full route before setting the distant tree density. |

The built-in image generator painted the five studies. The [first day draft](2026-12-22-gnome-cuckoo-village/art/root-arch.png) remains in the bundle for edit provenance only. Coordinate checks, dial digits and the final poses belong to the model and scripts.


Travel at gnome eye level beside the bank, then lift to the held view. The clock sits between two roots, a strip of pale grain behind the hands. The rooms below have timber floors, a shallow stove and green doors. Use a permanent modelled section with capped soil edges and branching roots. Build the return walls and a continuous rear slope so Journey can pass behind the house without seeing through it.

Day leaves large paper-coloured areas around the robin. Dusk pools honey around the workbench. Night keeps the trees in broad blue-grey shapes with a few lifted highlights on the hats. A single near-black stroke can describe a hinge. Avoid black outlines around every object, repeated brown noise and glossy timber.

### Palette study

[Study sheet](2026-12-22-gnome-cuckoo-village/palette-study/palette-study.html) · [Data](2026-12-22-gnome-cuckoo-village/palette-study/palette.json) · [Blender palette](2026-12-22-gnome-cuckoo-village/palette-study/palette.gpl) · [Rebuild](2026-12-22-gnome-cuckoo-village/build_palette.py)

Use the **dusk cutaway** as the colour source for the timber and interiors. The shared palette tool measured these twelve dominant colours by coverage. The study sheet’s computed day and night grades are experiments. The separately painted day and night views guide composition.

![Dusk swatches](2026-12-22-gnome-cuckoo-village/palette-study/palette-study.png)

Ink hands and labels on ivory give **12.07:1** against a 4.5:1 target. Flame windows on earth give **6.97:1**. The initial idea of warm oak behind every worker needs a change. A median cap sample (#8d2919) gives only **2.08:1** on oak. Reserve pale plaster or an ivory highlight behind the caps for **6.59:1**. The robin breast sample (#ee7013) gives **5.17:1** on ink. Keep its recess dark. The two small samples come from 13 × 13 patches in the dusk art. These are swatch contrasts. Recheck moving edges under both lighting extremes and run the [texture checks](../howto/cuckoo-clock-village/palette-study/README.md) on final pages.

### WATERCOLOR renderer

**Required engine feature.** A reusable scene renderer selected per camera, implemented across the existing graphics backends. A moving 3D world must keep the look while the camera passes under a root or a hand turns. A painted sky alone cannot demonstrate this.

| Stage | Proposed implementation | Proof in this village |
|---|---|---|
| Wash | Take the normal diffuse, palette and light result before final display encoding. Mix broad translucent pigment tones over a warm paper white in linear light. Preserve highlights. | Plate 02 snow retains quiet blank areas. The shaded side of a green door stays coloured. |
| Pigment | Vary absorption with a low-frequency authored wash and a fine granulation mask. Anchor marks to model UVs on moving actors, local terrain coordinates on soil. Filter by projected footprint. | Freeze the clock and move the camera, then freeze the camera and turn a sleeve. Marks stay attached in both cases. |
| Edge | First trial uses painted edge weights and a narrow curvature accent on selected edges. Keep hard lost-and-found strokes for bark, hat seams and feather tips. | Plate 03 moss reads against pale ground. No halos on cutouts, mesh seams or intersections. |
| Paper | Apply one faint, fixed paper tooth in viewport coordinates at a consistent display scale. Keep opacity unchanged. Never reseed per frame. | Compare Still and a slow pan at two resolutions. Reject crawling, obvious tiling or a dirty screen. |
| Detail | Explicit material policy for wash, fine line or bypass. Protect hands, digits and sharp eye marks. Process sky once. Keep HUD, About and loading art outside the effect. | At 10:08 the minute hand stays crisp. Compare all numerals, foliage holes and the bird’s eye. |

**Leave the lighting choice open.** Keep Standard as the current baseline. Compare the same dusk lantern and hearth under Watercolor with ordinary ambient and directional light first. If the picture needs more warmth, try a soft pool on the boards with bloom off, then add the visible core and halo separately. The two locations may suit different treatments. See the [lighting trials and renderer design](2026-12-22-cel-and-watercolor.md#watercolor).

**First spike after permission.** Build a small test scene containing a root, snow patch, jointed figure, green door, moving hand and feather cutout. Try one forward pass first. Keep the wash and edge weight in spare channels only where alpha is free. If silhouettes still look cut out, compare a separately switchable depth-aware composition pass. Reject it if it bridges depth gaps, requires unavailable depth sampling or misses budget. At 1920 × 1080 each additional RGBA8 target costs about 7.9 MiB before depth and multisampling. No history buffer or simulated fluid is needed in the first trial.

**Proposed code boundary.** Follow [shader integration](../howto/shaders.md#integrate-a-built-in-shader) and [material contracts](2026-12-20-material-shaders.md). Keep style selection on the camera. GL and Metal currently skip scene lighting for active styles. Select both requests for the current view before binding targets. If the combined treatment wins, apply pigment to the lit surface while preserving emission for the existing bloom and exposure resolve. Simply extending the active predicate would lose local light. Carry style, strength and per-slot participation through recording, queued batches, replay, static and streamed mesh paths. Flush or key by changed state. Reset on camera changes. Add authored slot data to the Blender registry and packed reader only where needed. WATERCOLOR is the display name. Reserve a new code only after checking the registry. WATR already exists.

Desktop GL, Android GLES and WebGL 2 share the shader equations. Implement matching Metal semantics. Verify colour space, fog, cutouts, light palettes, emissive windows and POSE deformation. Never stack Impasto relief with a wash on one slot. Disabled, zero-strength and unsupported paths must match standard rendering, report unsupported selection once and leave the next level unchanged. Test reload, lost context, camera switches, absent masks and invalid inputs. Compare screenshots with a declared tolerance across GPUs and pixel equality against baseline on the same disabled path.

**Decision requested before code.** Approve the camera renderer, material policy, exporter, backend and regression work together. Decide on any extra composition pass from the first measurements. No engine changes are made by this plan.

## Shape and camera

### One door, a whole household

[Plate 05, home beneath the roots](2026-12-22-gnome-cuckoo-village/catalogue.html#p5) rewards a second look. The entry has its own boot room and water supply. Beyond a partition, people gather around the table and hearth. The illustrator tucks beds into the walls. A trapdoor in the foreground hints at another level, while a narrow shaft leads back toward the surface. The small details explain where everyone comes from and where they go.

**Keep the village almost invisible from above.** Each of the 100 sites marks an entrance. A low green door, an amber pane, an occasional vent or some fresh tracks are enough. Most doors serve two adults. Their rooms can extend sideways beneath the roots. The front of the bank gives very little away.

The desktop study uses **the green door**. Stay on its brass knob for a moment. As the camera eases back and down, a strip of foreground soil drops out of view. The door stays where it was, directly above the ladder. Follow the ladder past two pairs of boots. Two residents share a table beside the fire. Two quilts mark the sleeping alcove. A second ladder disappears through a hatch. The exposed earth is a way to see inside, like the section on the page. The residents experience an ordinary enclosed room.

<!-- engine-home -->

The illustrated house is the reference for how a room tells a story. These dimensions and this household are original blocking decisions.

| Detail | Desktop model | What to judge |
|---|---|---|
| Entrance | 32 × 26 cm site, 12 × 19 cm door panel | A 15 cm adult ducks the tip of a 24 cm silhouette under the lintel. Test the actual passage with a rig. |
| Interior | Floor 43.5 cm below the surface, roughly 1.3 m wide across the three spaces, about 31 cm clear under the beam | Both adults can stand with caps on. The ladder and hatch illustrate circulation. Walkable openings and clearance through them remain to be built. |
| Sleeping alcove | Two 21 × 12 cm mattresses, two pillows and different quilts | Each sleeper has 6 cm to spare lengthwise with the cap off. Check a reclining pose. |
| Hearth | A 12 cm clock over the fire, two places at the table and shelves of preserves | The little dial gives the time even when the camera has left the beech. |

**Use the reveal sparingly.** Give each journey one household worth stopping for. A seed sorter beneath the hare bank can hang winter provisions above the beds. Under the fallen bough, a woodworker can turn a shaving into a cradle. The lantern carrier can bring the light home. A resident in a green cap can put down a cup as the hour strikes. Keep the everyday action small enough that the audience still notices the clock. These are proposed vignettes.

For production, give each featured doorway a footprint below ground, an entrance shaft and an approach for the camera. Check volumes against neighbours, roots and cellars. Build a small kit of rooms for the houses we enter. The other 95 entrances in this first study need only surface geometry. The foreground panel is a separate mesh moved by the director. Before adopting the effect, check the edges in motion, narrow displays, oblique views and a return to the intact hillside. Reserve a safe alternative view when the selected door is absent at a lower house count.

### Engine preview

[Compare the three clock birds in 3D](2026-12-22-gnome-cuckoo-village/layout.html#bird). Use **Clock bird** to switch species in the browser or in the desktop preview’s Under the Beech settings. The European robin follows painting 03. The Baltimore oriole has a black hood, orange breast and white wing bars. The Eurasian golden oriole has a yellow head, dark eye stripe and red bill. Snow cover leaves the selection alone.

The three birds share the perch and the same count. All three receive the current pose on each frame, so changing species preserves the beat.

[Tree clock](2026-12-22-gnome-cuckoo-village/checks/view-02.png) · [Green door](2026-12-22-gnome-cuckoo-village/checks/view-08.png) · [Halfway down](2026-12-22-gnome-cuckoo-village/checks/view-12.png) · [Underground](2026-12-22-gnome-cuckoo-village/checks/view-17.png) · [Neighbourhood](2026-12-22-gnome-cuckoo-village/checks/view-56.png)

The tree dial is **1.2 m across**. That is eight bareheaded gnomes, five with their caps on, or ten mantel clocks. Both pairs of hands read the same local wall time. Compare the two at 10:08 above and at 15:30 below. The little hand is halfway from three to four at half past. The minute hand points down.

<!-- engine-clocks -->

Run the isolated desktop build from the repository root with Node, the normal World Foundry level build environment and the desktop player available.

~~~bash
bash docs/plans/2026-12-22-gnome-cuckoo-village/build_preview.sh
bash docs/plans/2026-12-22-gnome-cuckoo-village/run_preview.sh
~~~

With no argument the minute loop follows local time. Pass a two-digit second such as `17` to freeze the view at 10:08:17. To test a different time, set `WF_WALL_CLOCK=2026-12-22T15:30:17@0` and leave the argument off.

| Seconds in each minute | Camera |
|---|---|
| 0–7 | Giant tree dial and the four workers |
| 7–9 | Green door |
| 9–15 | Foreground earth drops and the camera pulls back |
| 15–22.5 | Shared home and mantel clock |
| 22.5–52.5 | [Hare bank](2026-12-22-gnome-cuckoo-village/checks/view-26.png), [Windfall](2026-12-22-gnome-cuckoo-village/checks/view-34.png), [Fern hollow](2026-12-22-gnome-cuckoo-village/checks/view-41.png) and [Winter stores](2026-12-22-gnome-cuckoo-village/checks/view-48.png), each for 7.5 seconds |
| 52.5–60 | Neighbourhood from above |

The [orbit study](2026-12-22-gnome-cuckoo-village/layout.html#burrow) uses the same layout and geometry. Select **Green door** or **Underground** to compare the two endpoints. The green door is the first house. Only Houses 0 hides the section. The desktop captures here use Standard materials and 96 entrances. These earlier captures show the blockout. The current desktop build includes Journey, POSE, the hour show and dial choices. Sustained device measurements remain pending. Frame counters in the stills are early samples.


### Firelight below the beech

**Standard desktop preview · 22 December.** Three flame meshes change height and lean independently. The hot cores emit light into the bloom pass. A separate point illuminates the hearth. The carrier’s moving lantern and the trail lantern each have a point and luminous material. Both respond to the lantern controls. The clock hands and faces opt out of local light.

| Default | Local light and emission disabled for this source |
|---|---|
| ![Hearth lit](2026-12-22-gnome-cuckoo-village/checks/hearth-on.png) | ![Hearth unlit](2026-12-22-gnome-cuckoo-village/checks/hearth-off.png) |
| ![Lantern lit](2026-12-22-gnome-cuckoo-village/checks/lantern-on.png) | ![Lantern unlit](2026-12-22-gnome-cuckoo-village/checks/lantern-off.png) |

Hold the underground view with `run_preview.sh --property=BeechSettings.Camera=2` or use `3` for the lantern. Set **Flame motion** off to stop the swing and flicker. Toggle each source’s emission and illumination separately. The counters here are startup samples.

**Further visual checks**

1. **Animate the silhouette.** Keep the coal bed and log ends fixed. Pivot three short flame meshes at their roots. Let a pale core rise out of an orange tongue, lean, shrink behind the log and reappear a little to one side. Offset their phases so the whole row never bows together. Drive the poses from elapsed time with smooth repeating curves. Review at normal speed and in slow motion. No frame-by-frame randomness or full-room flashing.
2. **Make the flames luminous.** Give only the hot cores and a few embers their own `EMIS` material slots. Test `ESTR` below the [garden flame’s setting of 4](../../wflevels/faery_garden/generate.py) first. Keep **Scene bloom** off. Use a narrow bloom radius so a small warm fringe follows the visible flame. Hold exposure fixed. A white apron, a clock face and a pillow must never become light sources.
3. **Light the room.** Place one warm local light just inside the firebox opening. Modulate its intensity gently from a smoothed combination of the same flame curves. Try ±8% around a steady value on a warm fixture. Look for a change on the hearthstones, a boot and the nearest floorboards. Keep the clock, sleepers and ground above steady. If illumination leaks through the bank, reduce the spill or use the emission-only version. A hidden flame should lose its halo immediately, while light may still reach an exposed floor.
4. **Keep the reveal continuous.** Advance the fire phase with the room out of sight. Skip its light and geometry while the bank is closed. Bring the light up as the opening comes into view and let it recede as the camera leaves. Preserve the shape animation and warm material colours when scene lighting is unavailable.

**Review.** Hold a dedicated Underground camera, 96 entrances and fixed dusk light. Freeze the hands at 10:08, let the fire run and repeat at night. Capture final, emission, filtered bloom and local light views. Compare the same moment with the hearth partly covered, completely covered and revealed. Check the mantel clock at 12:00 and 6:30 for clipped marks or washed-out hands. Repeat with Standard, WATERCOLOR and the unsupported path.

**Measure FPS over time.** In one running build, leave FPS visible and change flame motion, local firelight and bloom separately. Use off → on → off, settle for 5 seconds after each switch and record all three complete 30-second windows per feature. Keep the camera, resolution, exposure, lighting, other settings and starting fire phase identical. Record device, backend, settings and results. Recheck the full journey with normal defaults. If bloom is too expensive, keep animated fire and compare local light alone.


### One lighting system for any level

**Implemented in the desktop preview and Færy Garden.** Follow the [lighting HOWTO](../howto/lighting.md) for the Blender recipe, seven controlled room comparisons and release checks. The [mailbox reference](../reference/scripted-light-controls.md) gives the targets and ranges for both lanterns and the hearth.

Select the lantern in Blender to change its glow. Select the light under its handle to change the pool of light on the floor. Select the dial to keep it readable. Reserve level settings for decisions that affect the whole picture.

#### What was in SceneLighting?

The first proposal introduced one invisible Blender object with exactly **one authored field** beyond ordinary object metadata. It was a way to locate a director’s script data. It was never implemented.

| Original inspector | Example value | Meaning |
|---|---|---|
| Object type | `SceneLighting` | Its presence requested the scene lighting pass. |
| Lighting mailbox base | `600` (illustrative) | First address of a reserved block. The level script would have to populate that block. |
| Model and transform | No mesh, position ignored | Moving this object would move no light. |

The long list of light positions, powers, blocker bounds and bloom settings belonged to the **runtime frame data**. The object contained none of those values. I proposed it to reuse the garden’s existing renderer quickly. It would still make the level author maintain a second description of the lights in a script. **Drop the mailbox object.** Keep the frame data internal.

#### Where the current implementation draws the line

- The [Blender exporter](../../wftools/wf_blender/export_level.py) sends native Point colour, energy divided by 4π and custom cutoff distance to the [Light OAD](../../wfsource/source/oas/light.oas). The default range is seven world units. Object parenting and **Linked light** both supply an actor and local offset. Bone attachments are unsupported.
- Materials identify luminous slots with `EMIS` and `ESTR`. Each actor controls its own emission scale and reception. Two actors can share a model while only one glows.
- [Level](../../wfsource/source/game/level.cc) gathers point actors and reads shared lighting controls. Færy Garden now chooses eight of sixteen porch lights in its director. The renderer reserves a separate primary slot for the moving lantern and its blocker.
- The [plain room study](2026-12-22-gnome-cuckoo-village/light_study.py) passed seven desktop GL checks without a lighting director or authored settings object. Both lamps referenced `left.iff`. Moving the point, changing its colour, enabling the second emitter and disabling wall reception each produced the expected result. Emission alone activated the pass. Removing both sources bypassed it. Build with `build_preview.sh --study` and run [check_study.py](2026-12-22-gnome-cuckoo-village/check_study.py) with `/tmp/beech-study --capture` to launch the seven desktop scenes and verify fresh captures.
- **Remaining checks** include sustained timings, fallback rendering, context recovery, GLES, WebGL 2 and Metal. The desktop study covers object parenting. A POSE attachment and the carrier’s full performance remain future work.

#### Blender inspectors

The following are tuning examples. Select the native lamp for power, colour and distance. Use the actor properties for World Foundry controls.

| Select in Blender | Example inspector values | What changes on screen |
|---|---|---|
| **Lantern / Wick light** · Blender Point, Light OAD | Enabled · warm amber · power 1.0 · range 3 WF units · blocker reference to the lantern back · parent to the wick | The moving pool follows the wick. Shortening the range limits how far the light reaches. |
| **Hearth / Fire light** · Blender Point, Light OAD | Enabled · orange · power 0.7 · range 2.5 WF units · no blocker · fixed to firebox | The nearby stones brighten. The fire script varies this light’s own power independently of the lantern. |
| **Lantern / Flame** · material slot | `EMIS` · `ESTR` 2 · amber base colour | Only the visible flame supplies the halo. The metal bars use an ordinary opaque material. |
| **Lantern** · owning actor OAD | Emission scale 1 · receive local light on · linked light Wick light | Setting emission scale to zero removes this instance’s emission. The linked point light has an independent power control. Turning the lantern off as a whole sets both to zero. |
| **Floorboards and worktable** · receiving actor OAD | Receive local light on, the ordinary default | Any nearby enabled source can illuminate them. The creator need not list every lamp on every floorboard. |
| **Clock hands and dial** · receiving actor OAD | Receive local light off · ordinary non-emissive material | Firelight leaves the hand contrast steady. Separate the face from a receiving wooden case when they need different responses. |
| **Level Render Settings** · scene controls | Bloom on · authored emitters only · intensity 35% · radius 25% · exposure 100% · resolution Auto · view Final | Both halos use the same image filter. Switching bloom off leaves the local lights and luminous surfaces visible. |

At this village’s scale the two example ranges are 30 cm and 25 cm. They are artistic trials. Define a single export conversion for Blender distance and power to WF range and intensity. Test it at a known distance. Keep the native colour, energy and transform as the authoring source. Expose only WF-specific options such as a blocker reference in the extra light panel.

~~~mermaid
flowchart TD
    Point[Blender point light] --> Light[Light OAD and live actor transform]
    Link[Parent or POSE attachment] --> Light
    Mesh[Material slots] --> Draw[Per draw emission and receiver flags]
    Actor[Actor OAD and live overrides] --> Draw
    Light --> Frame[Visible light data for this view]
    Render[Level render settings] --> Frame
    Frame --> Scene[Draw illuminated surfaces and visible emission]
    Draw --> Scene
    Scene --> Bloom[Optional shared bloom and composite]
    Bloom --> Overlay[HUD and FPS]
~~~

#### What remains at scene scope

The existing [LevelRenderSettings](../../wfsource/source/oas/levelrendersettings.oas) includes an optional lighting group. There is no separate `SceneLighting` actor to place. Keep a single set of defaults when the group is absent. A point light can illuminate a room with bloom off. A glowing clock can bloom with zero point lights.

| Group | Contents |
|---|---|
| Image | Exposure, bloom enable, selective or whole-scene source, intensity, radius, threshold, soft knee and energy conservation |
| Quality | Blur levels, render resolution, compact composite and distant-light culling |
| Inspection | Final, emission, filtered bloom or local illumination. Keep global test overrides separate from saved actor values. |
| Runtime only | A temporary list of enabled sources, world positions, colours, ranges, powers and blocker bounds for this view. Material emission and receiver flags travel with each draw. The renderer owns its targets. |

#### Implementation and proof

The original acceptance checklist follows. Use the desktop results above to distinguish verified behaviour from outstanding work.

1. **Export individual sources.** Add Point to the Light schema and runtime. Check existing scenes for Blender points used as ambient fill and author those explicitly as Ambient before rebuilding. Preserve the current directional and ambient behaviour. Export an actor reference plus local offset for a moving source. Evaluate it after animation, including a POSE attachment where available. Diagnose a missing parent, invalid blocker or unsupported attachment during export.
2. **Separate emission from reception.** Extend the common mesh actor properties with local-light reception and an instance emission multiplier. Default to receiving and a multiplier of one. Retain the existing material slots as the emission mask. Feed per-instance values into each submitted draw, including deferred draws. Keep shared geometry and materials immutable. Scripts animate actor-local values and the linked light directly. One flame can go out without duplicating its mesh or changing its neighbour.
3. **Collect lights in the engine.** Register sources on load and remove them on unload. After pose updates, gather enabled sources whose range intersects the view, including off-screen lamps that light visible surfaces. Choose the pass from active sources, material requirements and view settings. Remove the garden schema check and the garden-specific mailbox reads from the render loop. Build one internal snapshot per view. Keep the existing begin, resolve and release lifecycle.
4. **Carry the actual fields to every backend.** Extend the light data with per-source colour and range. Use the existing main and fixture capacity for the first test. Reserve the blocker-capable slot for a source requesting it. Assign remaining slots deterministically and report overflow or competing blocker requests. Never swap which source casts a shadow as the camera moves. Keep the ordinary material appearance on unsupported renderers. Test GL, GLES, WebGL 2 and Metal.
5. **Migrate and compare.** Capture the [garden baseline](../diagnostics/faery-garden-2026-12-21/README.md) and [Cast1 controls](../diagnostics/faery-garden-2026-12-21/cast1-lighting.md). Rebuild its moving lamp, bridge blocker and cottage fixtures as authored objects. Preserve water, baked lighting, house-count behaviour and the familiar live controls. Use the beech as the second consumer. Remove the old address-based lighting path in the same migration.
6. **Prove reuse in a third scene.** In a plain Blender room, add one point, two linked lantern meshes and a matte wall. Move the point, change its colour, extinguish one lantern and disable reception on the wall. Check each result separately. Delete the point and verify emission alone, then remove emission and check that an ordinary scene bypasses the pass. Require no level-specific C++, mailbox allocation or lighting director. Test reload, live edits, camera changes, context loss and the unsupported path.


### The carrier’s lantern

**Let the light follow the wick.** As the carrier raises the lantern, a small amber halo should slip between the cage bars. The underside of her hand should brighten first, then a stripe of floor, then the edge of the green door. When she turns away the metal back should hide the flame. The square silhouette must remain recognisable at the clock’s full viewing distance.

- Give the wick and inner flame an `EMIS` slot. Keep the frame, handle and cap opaque. Use the same prop transform for the wick, light origin and cage at every pose, including when the lantern is set down. Give the flame a slight delayed lean on the swing. Leave a warm painted core visible on the Standard fallback.
- **Two lights in one room.** The [current backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) provides one main light with a box blocker and up to eight unshadowed fixtures. Use the main light for the travelling lantern and one fixture for the stationary fire. Keep the assignment stable even when a source goes dark. Both visible flames can feed the same selective bloom pass.
- The fixture has no independent shadow blocker. Test for light above the soil, on the dial and across the bedroom wall. If it leaks, dial down the fixture or keep just the hearth’s warm material and halo. Propose a second blocker only if captures demonstrate the need. Check both light ranges at **10 cm per WF unit**.
- Provide separate live controls for **Lantern emission**, **Lantern light**, **Hearth emission**, **Firelight**, **Flame motion** and shared **Bloom**. Use the actor’s emission multiplier for the emission comparisons and the linked light’s power for local illumination. Keep the camera, pose, exposure and other source fixed. A shared bloom switch affects both halos.
- Capture lantern alone, fire alone, both and neither. Hold at her waist, mid-lift and beside the hearth. Check for a detached halo, light passing through earth and a flash when the camera changes. Repeat the FPS windows above per switch. Confirm the lantern remains readable when bloom is disabled.


<div id="woodland"></div>

### A woodland measured in gnomes

**Proposed scale · 100× the original ground area.** A gnome on the doorstep can see only part of a boot. Follow the stitching up, pass the brass eyelets and climb high enough to discover a pair of abandoned walking boots with a winter store tucked inside the second toe. Keep a gnome beside the object throughout the reveal. The viewer should discover the scale before the camera pulls back.

[Plate 08, front and back](2026-12-22-gnome-cuckoo-village/catalogue.html#p8) gives the forest gnome’s bare height as **15 cm**. Adopt 10 cm per WF unit for this level. A standing gnome is 1.5 units, roughly 2.4 to the tip of the cap. The original clock neighbourhood becomes one small part of the forest. Keep the people at that scale when changing the tree dial or moving the camera.

| Ground area | WF dimensions | Woodland in human metres | What fits |
|---|---|---|---|
| Original | 60 × 40 | 6 × 4 | The cutaway and its doorstep neighbourhood |
| 10× | ≈190 × 126 | 19 × 12.6 | A root walk under one broad canopy |
| 20× | ≈268 × 179 | 26.8 × 17.9 | Several near trees and a fallen limb |
| **100×** | **600 × 400** | **60 × 40** | Four excursions with room for long stretches of forest between tiny settlements |

The long axis is **400 gnomes** laid end to end. This proposal grows each horizontal axis tenfold. A hundredfold increase on each axis would instead cover 600 × 400 human metres. Save that possibility for a later test if the tree-scale views still feel confined.

<!-- woodland -->

### Familiar objects set the scale

These are design dimensions for specific models. Use a 1.5-unit measuring figure in every blocking view. Size animals from the body, then get the dramatic contrast in plates 04 and 06 by bringing them close to the lens. Retire the oversized ear idea.

| Model | WF units | How to reveal it |
|---|---:|---|
| Beech, 25 m tall with a 1.8 m trunk diameter | 250 high, 18 across | Roots form deep ravines. Follow a woodpecker’s holes upward until the crown disappears into washes of light. Only the high bank shows the whole silhouette. |
| Fallen bough, 12 m long | 120 long, 7 thick | A bark fissure hides the joiner’s shop. Pass below the broken end to find the timber yard. |
| Fern, 1.2 m high | 12 high | Cross underneath the fronds. Let their shadows sweep over the caps. |
| Tall boot, about 34 cm long and 45 cm tall | 3.4 long, 4.5 high | Follow the stitching up the shaft. The toe is a pantry. Keep the lantern carrier beside the toe. |
| Large resting hare, about 70 cm from rump to muzzle | 7 long | Seat the keeper against its flank. Let the ears break the skyline. |
| Fallen leaf, 12 cm long | 1.2 long | Two workers carry it overhead like a stretcher. Keep this encounter away from the clock parade. |

### Four excursions from one doorstep

Each new loop gets a four-minute slot and returns to the held eye. The following actions belong to the woodland. Use separate local residents so the performers stay visible at home.

| Direction | Near settlement | Far settlement | Signature moment |
|---|---|---|---|
| Northwest · Hare bank | Moss beds | Burrow stores | A keeper leans against the hare. Pull back until both are tiny beneath the beech. |
| Northeast · Windfall | Splinter yard | Broken crown | Follow one long branch past a string of workshops and reveal its splintered end. |
| Southeast · Fern hollow | Spore baskets | Leaf ferry | Follow the leaf carriers, then climb out of the fern canopy into sunlight. |
| Southwest · Winter stores | Nut lofts | Boot pantry | Reveal the boots, a half-buried lace and a mouse pulling at the loose end. |

**Clock-safe schedule.** Use the seconds since the local quarter boundary. Hold through second 24 at the hour or 8 after a solo. Use the intervening time to settle on the workbench until second 30. Start three outer loops at seconds 30, 270 and 510, returning at 750. Select loop indices (3q + i) modulo 4 for local quarter index q since midnight and slot i from 0 to 2. The next quarter picks up the fourth loop. From 750 to 870 take a short close look around the central bays, then hold at the front for 30 seconds. Keep Still fixed. Sample the route from wall time on entry and resume. Never race home from the far edge.

**Placement.** Houses 1–32 form the original neighbourhood. Add one site per outer settlement per round over eight rounds. At 64 each outlying group has four homes, at the default of 96 each has eight. Houses 97–100 add one entrance per route in order, at Moss beds, Splinter yard, Spore baskets and Nut lofts. Each new centre clears every straight camera segment by at least five horizontal world units. At zero retain the landforms, giant landmarks and working clock. Keep wild terrain between groups. The map shows centres and travel segments. Landmark footprints, vertical terrain, orientation and collision sweeps still need grey-box review.

### Core inset and held view


[Checked layout](2026-12-22-gnome-cuckoo-village/layout.json) · [Generator](2026-12-22-gnome-cuckoo-village/layout_data.py). X right, Y away, Z up. Central neighbourhood 60 × 40 within a 600 × 400 forest. The 20 × 7 root house starts at Y 0. Reserve X ±12 from Y −16 to 8. The public floor is Z 0. The hatch sits left of the dial. Four bays at X −6, −2, 2, 6 face the front lane at Y −2. Keep trees and optional homes outside the reserve.

<!-- layout -->

Still and the show share the eye (0, −20, 8.75) looking at (0, 0, 8.75). Dial centre (0, −1.4, 10.4), radius 6. The shared check estimates 55.7% of picture height. At 16:9 the held width at the face is about 38.2 units. Check physical screens and narrower aspects. Keep the selected bird to the lower left and the workers clear below the rim.

The original four-minute neighbourhood loop remains a local test route. It passes through the west stores at 42 s, hare bank at 86, rear tree at 123, east carpentry at 164, feeding ledge at 209 and home at 240. Aim at activity with a level horizon. Approach the front before each show, hold through settlement and rejoin gently. The path is provisional. Test swept near-plane clearance, capped backs and actual projected occlusion along the interpolated route.

## The cast

The four workers live in open bays even with Houses at zero. The mender and lamp carrier are women. The woman beside the hearth wears a green cap and a pale apron. Her hands are free. Props and silhouettes distinguish them from across the room.

| Bay | Worker and silhouette | Solo, rig and return |
|---|---|---|
| Left store | Keeper with a long spoon | :15 scoops oats, shakes one loose and backs into the store. Shoulder, elbow and wrist carry the spoon. |
| Left bench | Mender with a round spool of thread | :30 plants a heel to pull thread, then winds it back. Two hands converge on a fixed prop target. |
| Right bench | Joiner with a broad mallet | :45 taps a sticking latch free and turns home. Keep the other hand clear. |
| Right store | Lamp carrier with a square, glowing lantern | Starts the hour, raises the lamp and removes a cap to pass the root. Use a separate cap with matched hand and head transforms. |
| Bark recess | Selected clock bird | A rigid wooden shutter slides aside. POSE neck bob, beak and tail counterbalance each count. |
| West bank | Resting hare | One ear turns toward the lantern. Limit the effect to the edge of the held shot. |

Use [POSE](../howto/pose-rigging.md) for connected limbs. Bind facing −Y, up +Z, zero local roll on aligned test bones. A −0.05 turn X hip pulse takes the boot forward and up. Check isolated left and right joints, head nod and tip travel at four headings before choreography. Record actual bind axes, hinge directions and roll per bone after export. Measure foot drift in the bend and turnaround. Use rigid pivots for doors, hands and hatch.

## The show

| Local cue | Action |
|---|---|
| :15, :30, :45 | One 8 s solo. Step 0–2, work 2–5, recover and return 5–8. Others stay visible. |
| :00 + 0–3 s | Lamp carrier steps out first. A trapdoor opens beside the workbench. The selected bird emerges from its recess. |
| 3–10 s | They step down to Y −2 in sequence, then travel 1.5 units left together. Each bay has its own low arch on the same root. Offset the low points for successive bows. The keeper goes first and the carrier last. |
| 10–15 s | The carrier lifts the cap clear. The bird tilts its head sideways, the hare turns an ear and the lamp reveals a bowl of oats. |
| 15–24 s | Return in reverse along the same lane without overtaking. The shutter closes after the last call. Land every actor at its bay. |

On the hour call local hour modulo 12, mapping zero to 12. First at +1.0 s, then every 1.4 s, last possible +16.4 s. Bob visibly even when muted. The greeting cannot add another count. Sample directly from local wall time. Resume and jumps choose the current pose with no backlog. Write timeline.py before the zForth director and compare against the real VM.

~~~mermaid
sequenceDiagram
    Clock->>Camera: Arrive before boundary
    Clock->>Workers: Solo or procession
    Clock->>Bird: Hour count at scheduled instants
    Workers->>Workers: Duck in order and return
    Clock->>Camera: Release after settlement
~~~

~~~mermaid
stateDiagram-v2
    Journey --> Hold
    Hold --> Solo
    Hold --> Parade
    Solo --> Journey
    Parade --> Journey
~~~

## Time, dial and numerals

Cut the clock into the trunk with a pale inset, dark tapered hands, a short counterweight and a single ring. Use script-composited Arabic 1–12 by default, Roman I–XII, Arabic 24-hour half rings or None. Both hands move continuously. Use the [dial standard](../howto/cuckoo-clock-village/numerals-and-dial.md). Show morning and evening through exterior light and staggered windows.

Drive the mantel and tree clock hands with the same local hour, minute and fractional second. Use plain ticks on the tiny face. Check their agreement at noon, midnight and on a time change.

## Lessons reused

| Precedent | Reuse and limits |
|---|---|
| [Gompa dancers](2026-12-12-gompa-dancer-shared-geometry.md) and [mesh reuse](2026-12-20-offline-mesh-reuse.md) | Share identical exported kits using blank Mesh Name. Check material differences and actual bytes. Distinct workers keep independent bones and props. |
| [Pier Boogie](2026-12-20-pier-boogie-zero-textures.md) | Compare simple material colours for flat timber. Check coplanar and stacked faces at doors, inset clock, floors and soil seams. Remove buried faces. |
| [Day and night](../howto/cuckoo-clock-village/day-night-and-sky.md) and [season calendar](../howto/cuckoo-clock-village/seasonal-events.md) | Import day_night.py and use clock_common/sky_dome.py. Reuse date-based visibility swaps and fixed window offsets. |
| [Gompa loading](2026-12-06-gompa-loading-screen.md) and [About](2026-12-12-gompa-about-sheet.md) | Use shared loading art, timeline and full-image viewer. Verify thumbnail and original in level chunks. |
| [Cast1 measurement](../howto/cuckoo-clock-village/measuring-on-cast1.md) | Carry over the acceptance procedure. No speed, memory or triangle results have been measured here. |

## World and life

Sculpt three shallow central banks with capped root fronts. Reserve entries, lanes and camera sweeps before scattering bracken and twigs. Replay seed 2212. Houses zero keeps the terrain, tree clock and surface workers. Alternate a plane shaving curling from the bench, a turning hare ear and a mouse gathering oats. Leave stretches of stillness. No pond, steam, strings or simulated cloth in the first build.

Use the shared woodland skydome beyond the full path within far clip. Local dawn 05:30–06:30, dusk 17:30–18:30. At night keep a warm work pool separate from steady fill on dial and faces. Test sparse and dense canopy.

## Settings

| Field | Proposed default | Range and purpose |
|---|---|---|
| Camera | Journey | Journey, Tree, Underground, Lantern or a one-minute Tour |
| Clock bird | European robin | European robin, Baltimore oriole or Eurasian golden oriole. Live, independent of season. |
| Time of day | Local | Local, Dawn, Day, Dusk, Night. Preview lighting only. |
| Houses | 96 | 0–100 in placement order. House 1 is the cutaway. Compare 0, 1, 32, 64, 96 and 100. |
| Numerals | Arabic | Arabic, Roman, 24 hour or None |
| Flame motion, Firelight, Lantern light | On each | Separate live switches. Freezing motion holds the flame pose. |
| Hearth emission, Lantern emission, Bloom | On each for trial | Two emitter controls and one shared halo pass. Test source and illumination separately. |
| Parade, Window lights, Forest life | On each | Independent live switches. Parade off holds workers at home. |
| Undergrowth | 65% | 0–100% of seeded sites |
| Renderer | WATERCOLOR | Standard or WATERCOLOR in one build |
| Wash, Granulation, Edge pigment, Paper tooth | 70%, 25%, 35%, 10% | Each 0–100%. Zero disables that work. Values are trials. |
| Detail protection | On | On or Off for contrast diagnosis |
| Season | Automatic | Automatic, Woodland or Winter. [Try the controls](#winter-under-the-beech). |
| Seasonal events | On | Allow dated decorations and automatic winter. An explicit Season choice takes priority for the landscape. |
| Snowfall | Light | Off, Light, Moderate or Heavy. Controls falling flakes only. |
| Snow accumulation | Moderate | Light, Moderate or Deep. Sets the shape of the settled snow. |
| Animal tracks | On | Show hare, mouse and other animal prints. |
| Icicles | On | Show ice beneath exposed ledges. |
| Visible breath | On | Show brief outdoor puffs from nearby residents and animals. |
| Sound | Off | Enable only with original or licensed calls. No loop. |
| Show framerate, Mipmapping | On each | Shared global fields |
| About | Read-only | Name, version 1.0.0, artwork. Use the day cutaway as the proposed thumbnail and full artwork. |

**Under the Beech** Four neighbours carry a light under the roots. Watch what the last one does with his hat.

**Engine addition proposed** WATERCOLOR lets the moving scene retain the grain, washes and fine marks of a painted page.

**Featured techniques** Jointed POSE performances, clock-driven animal calls, a cutaway house and changing woodland light.

About uses the shared form, inline bold title and description, then engine contribution and techniques. Update to shipped facts at release. Verify artwork opens fully fitted, Back returns, VERSION matches on phone and TV and both images are tracked build inputs.

| Candidate date | Change | Evidence |
|---|---|---|
| 27 April, Saturday 26 if Sunday | Orange thread and an extra spool | [King’s Day](https://www.netherlandsandyou.nl/web/nl-host-nation/w/kingsday). Candidate, unverified calendar rule. |
| 5 December evening | A shoe and carrot by the hearth | [Dutch traditions](https://www.netherlandsandyou.nl/documents/d/turkiye/shared-heritage-2025#page=107). Candidate, unverified. |
| 1 December 00:00 until 1 March 00:00, local | Winter landscape in Automatic | Design choice for this woodland. See plates 02, 09, 13 and 14. |

## Winter under the beech

**Desktop and [3D layout](2026-12-22-gnome-cuckoo-village/layout.html#burrow) preview · Under the Beech.** A line of small prints crosses a quiet bank and stops at a green door. As the camera draws back, the bank opens. A gnome below is stacking firewood, the mender is still at work and the mantel clock agrees with the clock in the bare tree. Leave a thin strip of cold daylight above the warm rooms so both worlds fit in one shot.

The playable level uses coloured geometry, three fall layers, the hare’s breath and a day and night sky. The paintings guide further material and animation work. [Check the desktop calendar and visibility](2026-12-22-gnome-cuckoo-village/check_winter.py).

**Desktop captures · 22 December 2026, 10:08 local** · Automatic, light snowfall and moderate cover. Open a frame at full size. FPS counters are single samples. The desktop regression cases check visibility in separate launches. The browser model also passed live switching.

<div class="grid">
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-tree.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-tree.png" alt="96 houses · Tree clock"></a><figcaption>96 houses · Tree clock</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-door.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-door.png" alt="1 house · Green door at 8 s"></a><figcaption>1 house · Green door at 8 s</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-reveal.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-reveal.png" alt="1 house · Mid-reveal at 12 s"></a><figcaption>1 house · Mid-reveal at 12 s</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-home.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-home.png" alt="1 house · Hearth at 17 s"></a><figcaption>1 house · Hearth at 17 s</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-empty.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-empty.png" alt="0 houses · Same instant at 17 s"></a><figcaption>0 houses · Same instant at 17 s</figcaption></figure>
<figure><a href="2026-12-22-gnome-cuckoo-village/checks/winter-hare.png"><img style="height:auto" src="2026-12-22-gnome-cuckoo-village/checks/winter-hare.png" alt="96 houses · Hare Bank"></a><figcaption>96 houses · Hare Bank</figcaption></figure>
</div>

<!-- winter-controls -->

[Woodland day](2026-12-22-gnome-cuckoo-village/art/day.png) · [Winter midnight](2026-12-22-gnome-cuckoo-village/art/hour.png) · [Hare Bank in snow](2026-12-22-gnome-cuckoo-village/art/hare-bank.png) · [All setting defaults](#settings)

### When winter appears

**Season** and the six companion controls in the [settings table](#settings) are live fields in `BeechSettings`. Reuse the village [season calendar](../howto/cuckoo-clock-village/seasonal-events.md) with `Annual((12, 1), (3, 1))`. Use the device’s local calendar even when previewing a different time of day.

| Season | Seasonal events on | Seasonal events off |
|---|---|---|
| Automatic | Winter from 1 December through the last day of February, Woodland otherwise | Woodland all year |
| Woodland | Woodland all year, with any decorations due today | Plain woodland |
| Winter | Winter all year, with any decorations due today | Winter without dated decorations |

For a quiet snowy morning in July, select **Winter** and set **Snowfall** to **Off**. The drifts stay. Forcing Winter never creates a December holiday. Keep winter controls visible but inactive in Woodland and remember their values. Switching back restores the same weather immediately. Leave the clock bird, time of day, camera, household count, animation phase and light switches alone.

### Colour and silhouette

Use [02 · Downhill](2026-12-22-gnome-cuckoo-village/catalogue.html#p2) for the spacing of prints and [13 · Tree in winter](2026-12-22-gnome-cuckoo-village/catalogue.html#p13) for the crown. In [09 · Moonlit bank](2026-12-22-gnome-cuckoo-village/catalogue.html#p9) and [14 · Winter provisions](2026-12-22-gnome-cuckoo-village/catalogue.html#p14), a single bright mark tells us where to look. Reserve that mark for the worker or the open door.

<div class="pigments">
<div><div style="background:#EDDCCC;height:4em;border-radius:5px"></div><strong>Open snow</strong><br>#EDDCCC<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p2">Plate 02</a> · (672, 369)</div>
<div><div style="background:#9DA8AA;height:4em;border-radius:5px"></div><strong>Cold wash</strong><br>#9DA8AA<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p14">Plate 14</a> · (44, 296)</div>
<div><div style="background:#3A3D44;height:4em;border-radius:5px"></div><strong>Deep shadow</strong><br>#3A3D44<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p2">Plate 02</a> · (85, 550)</div>
<div><div style="background:#291C17;height:4em;border-radius:5px"></div><strong>Exposed bark</strong><br>#291C17<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p13">Plate 13</a> · (322, 560)</div>
<div><div style="background:#FBD9B4;height:4em;border-radius:5px"></div><strong>Light on snow</strong><br>#FBD9B4<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p14">Plate 14</a> · (473, 504)</div>
<div><div style="background:#B63337;height:4em;border-radius:5px"></div><strong>Red cap</strong><br>#B63337<br><a href="2026-12-22-gnome-cuckoo-village/catalogue.html#p9">Plate 09</a> · (225, 495)</div>
</div>

These are colour references from the supplied JPEGs. Each chip uses the median of each RGB channel in a 7 × 7 pixel square centred at the given zero-based coordinates from the top left. Keep the paper tint in the lights and cool the shadows. Test the result beside the [dusk timber and hearth palette](#palette-study) under Standard first. Keep the numbers, hands and bird recess clear of snow and bloom.

| Part of the village | Winter treatment | What stays shared |
|---|---|---|
| Beech and distant woods | Show fine bare forks and broken streaks of snow along upper boughs. Leave gaps of sky between crowns. | Trunks, roots and the largest branches |
| Floor and footpaths | Drift snow against the banks. Keep worn paths low and pack the snow around steps. Light leaves patches of moss, Moderate joins the patches of snow, Deep rounds the banks and buries the bases of stems. | Walking surfaces, planted feet and camera clearances |
| Houses and clock | Cap the lintels, roof ridges and upper clock rim. Hang a few icicles beside the doors. Keep the hand sweep, perches, hinges and vents free. | Building kits, both clocks, warm windows and the selected bird |
| Undergrowth | Replace the fern canopy with bent stalks and a few red berries at the same seeded sites. | Placement seed 2212 and the Undergrowth slider |
| Forest life | At Hare Bank, a trail ends where the hare rests. At Winter stores, a mouse pulls a loose bootlace beside a half-buried cache. Show breath on an exhale outdoors. | Existing routes, residents, rigs and the Forest life switch |
| Sky and rooms | Cool the exterior fill and sky with the day and night cycle. Let the hearth and lantern carry the warm colour below ground. | Local clock, existing lights and independent emission controls |

### Green door in the snow

Use the current [one-minute preview](#engine-preview) to judge the transition. These sample times belong to the preview. The four full Journeys keep their [quarter-hour schedule](#four-excursions-from-one-doorstep).

| Preview | Shot and action | Clearance check |
|---|---|---|
| [8 s · Approach](2026-12-22-gnome-cuckoo-village/checks/winter-door.png) | Follow prints to the green door. Hold the snow on the lintel just above the cap. | Keep the threshold and door swing free at Deep. |
| [12 s · Reveal](2026-12-22-gnome-cuckoo-village/checks/winter-reveal.png) | Lower the foreground snow, prints and soil together. Leave a rim of snow on the fixed bank. | Check the cut from both sides for a floating crust, open seams or flakes in the room. |
| [17 s · Home](2026-12-22-gnome-cuckoo-village/checks/winter-home.png) | Hold on the hearth, the occupied bench and the small clock. Let a few flakes pass beyond the opening. | Check the hat gesture against the firelight and the mantel hands against both light settings. |

The green door is **house 1**. At zero houses keep the bank closed, hide the room, prints, fire and ice, and hold the tree clock for this shot. Returning to one or more houses restores the current pose and reveal.

### Winter build and checks

1. **Block one bank in Standard.** Start with the clock tree, green door and a stretch of path. In Blender, separate the permanent structure, leafy crowns, bare twigs, replacement ground and small snow caps. Export one ground surface per season and depth at each site. Fit caps to the silhouette and remove buried or coplanar faces. Give the moving cap and prints the same foreground displacement as the soil.
2. **Wire the live settings.** Compute the season once in the level director from the local wall clock and settings. Drive the seasonal groups with visibility mailboxes as for the [clock birds](2026-12-22-gnome-cuckoo-village/preview.py). Allocate distinct gates and combine them with house presence, undergrowth and cutaway state before drawing. Preserve bird gates 700–702. Compare the Python timeline with the real zForth VM on start, resume, both clock directions and a live settings change. Use explicit 0 and 1 for visibility.
3. **Build weather in layers.** Try small repeatable groups of falling flakes at three depths along the routes. Use sparse distant flakes for Light, add a middle layer for Moderate and a few nearer flakes for Heavy. Offset the fall and sideways drift between groups. Keep volumes outdoors and outside the dial sightline. Turn off unused groups and their updates. Attach short breath poses to outdoor heads and hide them indoors. Test overlap at the door before populating the forest.
4. **Extend to all four routes.** Share the seasonal kits across 100 sites. Reserve space in PERM quadrant C for tracks, ice and flake cutouts. Use the existing terrain and sky allocations for the winter variants. Check the packed page, mip gutters, resident mesh bytes and peak memory with both seasons loaded. Record any shortfall before increasing the budget. The first pass uses existing level features. Keep WATERCOLOR and any new engine capability on their separate approval path.
5. **Prove the calendar and the picture.** Test 30 November → 1 December, 31 December → 1 January, 28 February → 1 March in an ordinary year and both midnights around 29 February in a leap year. Check all six combinations above, including a July override and a disabled event on 5 December. Compare matched day and night captures at 0, 1, 2, 96 and 100 houses. Switch through all birds, all three depths and a continuous hour show without reloading or restarting the camera.
6. **Measure on Cast1.** Follow the [measurement procedure](#cost-and-budget) with FPS visible. Hold camera, time, population and lighting constant. Compare Winter → Woodland → Winter, then isolate snowfall, accumulation, tracks, icicles and breath with one live control per comparison. Include the default and Deep with Heavy at 100 houses. Report five-second FPS windows, worst window, draws and memory. Check the 29.97 presented FPS floor and replay a full Journey at night.

## Models and texture maps

| Kit or model | Rough triangles per instance | Surface |
|---|---:|---|
| Outer district kit · beech, bough, fern, paired boots and leaf | 12,000 per nearby group as a trial | A, B, C |
| Terrain, cut earth, roots, beech and rear slope | 9,000 combined | A |
| Hearth, loft or store entrance with door, shutter, frame, vent, steps and window | 280–450 | A, B |
| Beamed rooms, planks, green doors, stove, drawers, benches, trapdoor, woodpile | 4,500 combined | A, B |
| Dial blank, rim, two hands, hub, recess, slider | 950 combined | C and plain colours |
| Keeper, mender, joiner, carrier with removable cap | 1,100 each | B |
| Spoon, oats, bowl, spool, thread, mallet, latch, lantern | 650 combined | B |
| Clock bird (one visible), hare, mouse | 650, 1,600, 300 | B |
| Fern, twig, shaving, snow patch, prints, shoe, carrot | 12–120 each | C |
| Woodland dome | 768 | D |

Start with a 2048² RGBA8 PERM budget (16 MiB before mips). A and B each get one 1024² quadrant, C a third and D the fourth. A uses four guarded bark, timber, earth and moss tiles. B uses a 4 × 4 unique grid for fur, clothing and props. C reserves half for the script-labelled dial and half for cutouts and seasonal details. D uses a 1024 × 512 panorama with remaining space for mask trials. Verify gutters and actual Textile placement. A 4096² trial costs 64 MiB before mips and must earn that cost with readable close grain. Keep the smaller page if equivalent.

No textures commissioned before source review. After approval store original prompts, PNGs and provenance under wflevels/gnome_cuckoo_village/textures, review every page at native size, link thumbnails and byte counts here and run palette checks. Keep pigment detail separate from the lighting response.

## Mockups

The checked map and front diagram are preliminary. The 15 pages are references. The cast, clock alternatives, winter performance and outdoor Journey studies are ready for review. Produce the settings and About replica, maximum-density grey-box views from front, rear, high bank and street, and front and high wireframes. Render the [HOWTO review sheets](../howto/cuckoo-clock-village/render_pngs.sh) at 1440 × 900. Record defects and fixes. No grey-box clearance claim yet.

## How it fits together

~~~mermaid
flowchart LR
    Time[Local clock] --> Director
    Settings --> Director
    Director --> Show[POSE and dial]
    Director --> Camera
    Blender --> Export --> Textile --> Level
    Level --> Camera
    Camera --> Choice[Choose style and lighting together]
    Choice --> Standard --> Display
    Choice --> Watercolor --> Display
~~~

## Cost and budget

**First scale test.** Block the full 600 × 400 ground and one 250-unit tree before detailing the core. Check exporter and runtime coordinate ranges, room bounds including parked actors, camera height, far clip, depth precision and fog. Solve skydome clearance for every eye and the tallest tree together. Do not simply increase the far clip until the clock hands flicker. Test one quiet ground-level vista and one lifted reveal for each route. Test the 240-second route joins with zero endpoint velocity and measure speed through curves. The checked leg averages are below 4 units/s. That bound does not cover instantaneous speed.

Use repeated mesh exports and spatially grouped terrain. Measure the visible set, memory and actual culling before assuming it works at this extent. Prototype simplified distant trunks and baked woodland silhouettes against full geometry in identical shots. Keep paper grain stable at the transitions. If visibility or precision needs new engine work, propose it separately. Preserve the planned extent while testing.


Report FPS over time on Cast1, 30 FPS steady floor with the guide’s 29.97 presented cadence, 60 aim. Test default Journey and maximum population separately. Freeze the APK. Use coordinator sessions only. On Still, Day, 96 houses, fixed time and population, warm up and collect three complete 60 s windows per feature, on/off/on, discarding transitions. Repeat at night and replay matched noon shows. Log settings, device, frame windows, presented cadence, draw calls, submitted triangles, overdraw and peak GPU memory in the [measurement log](../howto/cuckoo-clock-village/measuring-on-cast1/measurement-log.md). Compare each renderer component and every independent effect alone. Measure the proposed second pass separately if approved. Run a sustained Journey before release.

### Minified surfaces

| Surface | Views and risk | Check |
|---|---|---|
| Bark, soil, roof timbers | Rear loop and high bank compress grain | Inspect lower mip padding and oblique shimmer |
| Leaves and animal fur | Front and departing loop lose tip coverage | Compare cutout density and colour fringes |
| Sky, dial and wash | Wide shots lose thin lines, fine tooth may crawl | Protect digits and filter paper to displayed size |

Record actual MIPMAP_TEXTURES inputs and inspect packed levels on each backend. Compare global mip on/off/on at fixed views. Keep a no-LOD baseline for comparison. If needed, test simpler distant doors separately for popping and speed.

## Build and gates

Start from [level conventions](../level-building.md), [OAS](../2026-05-03-oas-actor-types.md) and [troubleshooting](../level-design-troubleshooting.md). Keep all parked actors inside the room. Proposed level folder includes build.sh, timeline.py, generator, director and README. Run layout checks, timeline self-test, real VM parity, desktop capture, [bundle rebuild](../howto/rebuild-aquarium-and-clocks.md) and coordinator verification in order.

## Implementation phases

~~~mermaid
flowchart LR
    Layout --> Clock --> Cast --> A[3A Desktop WATERCOLOR] --> B[3B Backend parity and Cast1] --> Village --> Life --> Settings --> Release
~~~

**Renderer review after blocking, before final art.** Review side-by-side stills and the same pan on each backend. Pigment must stay on the sleeve, the clock hand must stay legible, snow must retain highlights and the unsupported path must match Standard. Reject visible shimmer or seams. A steady Cast1 window below the 30 FPS floor on this small scene sends us back to simplify the renderer. Repeat the Phase 1 baseline at 96 entrances with the wash enabled. Carry WATERCOLOR and a switchable Standard baseline through every later phase.

Will reviews each gate before proceeding. Runs are planning estimates.

| Phase | Deliverable and review gate | Cast1 measure | Tier, runs and parallel work |
|---|---|---|---|
| 1 | Desktop blockout at 96 entrances, check the green door and both dials. Sweep all four full loops next. | Baseline Journey | T3 geometry, 2. Prepare poses. |
| 2 | Verify clock model and director timing. Animate the fire on Standard. Verify Færy Garden and test the shared lighting path with the hearth and lantern. | Dial and timing | T3 time logic, 2. Record calls. |
| 3 | Four workers and all three bird choices clear root and floor | Peak parade | T4 rigging, 3. Kit UVs. |
| 3A | After design and explicit engine approval, implement WATERCOLOR on desktop GL. Review a moving comparison against Standard using the same bark, snow, door, sleeve, feather and clock hand. | Prepare the identical scene for Android. | T4 graphics, 1–2 runs. Prepare repeatable camera and pose samples. |
| 3B | Bring the renderer to GLES, WebGL 2 and Metal. Verify static and streamed paths, unsupported fallback, zero strength, switching and context recovery. | Record FPS over time, memory and mips. Isolate each wash component with live switches. | T4 graphics, 2–3 runs. Parallel cultural review. |
| 4 | Approve kit, colour and atlas | PERM and houses | T3 content, 3. About copy. |
| 5 | Life and [winter landscape, weather and calendar](#winter-build-and-checks) | Deep snow, Heavy snowfall and occupied homes | T2 isolated effects, 2. Local review. |
| 6 | Settings, phone and artwork | Live switching | T2 integration, 2. Regression suite. |
| 7 | Pack and release decision | Sustained default loop | T3 verification, 2. Backend comparisons. |

## Acceptance

- [ ] Compare the original art and moving captures with 05, 03, 04 and 01. Obtain cultural and rights review.
- [ ] Prove that a third scene can use Blender lights and actor OADs without engine edits. Verify the moving lantern and the fire together, apart and occluded.
- [ ] Review the green door, two residents, the ladder and sleeping alcove. Test the animated hearth, spill and bloom in isolation. Confirm that hidden rooms produce no glow above ground.
- [ ] Dial clear at 10:08 day and dusk. Capture each solo, one-call hour and twelve-call hour, muted too.
- [ ] Start at 09:59:59, 10:00:10, 10:30:04 and 23:59:59. Check both jump directions, noon, midnight and date swaps.
- [ ] Verify [winter overrides and calendar boundaries](#when-winter-appears). Review the snowy cutaway at 8, 12 and 17 seconds and verify a dry interior through the whole move.
- [ ] Sweep camera and actual meshes at zero, default and maximum densities. Check foot contact, hat tips, shadow seams and z-fighting.
- [ ] Verify all settings live, palette and contrast checks, shared sky, source artwork rebuild, About on TV and phone.
- [ ] Verify desktop GL, Android Cast1, Cast2 and Pixel, hardware WebGL 2, Metal macOS and iOS, unsupported fallback, performance windows and sustained run. Record skips and evidence.

## Risks and open questions

The low arch must read as a joke even at sofa distance. Test exaggerated hat angles before adding detail. If darkness hides the far rooms, lift the wall wash first. If a rear view reveals the cut, deepen the bank. The name, ID, four trades, Dutch setting and seasonal windows are proposals. The first decision is whether the working cutaway and four staggered bows capture the book. The next is whether the renderer trial earns the full village.
