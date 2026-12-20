# Shackleton Shift

**Moon Base Village, second study · 20 December 2026 · Concept review**

[Open the interactive review](2026-12-20-shackleton-shift-cuckoo-village/concept.html) · [Previous Moon Colony study](2026-12-01-moon-colony-cuckoo-village.md) · [Village HOWTO](../howto/cuckoo-clock-village.md)

![Shift change, with a lit crew hatch and four utility carts on a wheel-marked apron](2026-12-20-shackleton-shift-cuckoo-village/shift.png)

## The idea

**Build the switchback town around the apron clock.** Start the tour low behind the long-range rover. Follow the ruts around a shoulder of broken rock. From here the crew entrance is easy to find because it has the only broad staircase and the only clock. A worker waiting at the foot of the stairs gives the whole place a scale. At shift change the ridge still catches sunlight while work lamps come on below.

The base grows by deliveries. Three fixed habitats share a pressure spine. Six more cylinders sit on prepared footings by default. Put a tool locker, a handrail and a pair of dusty boots at one airlock. Leave an empty cradle by the freight yard for the next delivery. Repetition should come from a common launch envelope. Vary what is attached to it.

## Artist research and catalogue

The source is flight hardware and engineering studies. Start with the project’s [surface asset survey](../investigations/2026-06-02-moon-site01-future-surface-assets.md), [3D model sources](../investigations/2026-06-03-moon-surface-asset-3d-model-sources.md) and [Moon Site 01 model notes](2026-06-03-moon-site-01-surface-asset-models.md). The browser review pairs four existing reference images with their roles here.

| Part | Evidence and design choice |
|---|---|
| Crew quarters | [NASA habitat concepts](https://ntrs.nasa.gov/citations/20240000265) and [our surface habitat reference](screenshots/ref_fsh.png). Keep the stepped profile, lower equipment deck, blanket seams and access hardware. The horizontal lab family is an extrapolation. |
| Power | [Vertical solar array mechanisms](https://ntrs.nasa.gov/citations/20240004914) and [mast reference](screenshots/ref_vsat_tower.jpg). Place five deployed wings up on the ridge. Show pivots, stabilizers and the trunk cable down to distribution. |
| Mobility | Use the open two-crew LTVs and opposing bucket drums of IPEx in [NASA’s program overview](https://www.nasa.gov/moonbase-phases/) for short trips and earthworks. Treat the older Moon RACER model as a source of suspension details. The [pressurized cruiser](screenshots/ref_lunar_cruiser.jpg) serves longer traverses. |
| Freight | [Blue Moon cargo study](screenshots/ref_blue_moon_mk1.jpg). Reserve the foreground for unloaded equipment. The haul route leaves the map toward a separate landing area. No active landing or reactor beside the crew. |

## Region and cultural care

An invented settlement near the lunar south pole. The name suggests a region. Neither coordinates nor a NASA site plan are implied. Use [the environment study](https://www.nasa.gov/reference/moonbase-environment/) for terrain, extreme lighting and separated work zones. Follow the [mapping investigation](../investigations/2026-05-30-moon-mapping-data.md) for relief at distance. Avoid invented mission insignia and national ownership claims.

## Visual target

![A pressurized rover overlooking the switchback and the solar ridge](2026-12-20-shackleton-shift-cuckoo-village/switchback-day.png)

**Keep the ground from this shot.** A shallow cut exposes sharp rock. Multiple tyre passes overlap on the inside of the bend. Large boulders stay at the margins. Give the solar ridge a thin hard edge against black. The tiny Earth belongs only on a sight line that clears the horizon. The lab clock here occupies about 5% of frame height. Remove it when combining the studies.

![Frontal daylight study of the clock gantry and service carts](2026-12-20-shackleton-shift-cuckoo-village/apron-day.png)

**Keep the service gantry from this shot.** The truss carries the dial independently of the pressure vessel. Carry the matte black dial and narrow safety rails through both light states. Break the perfect symmetry behind it with stepped pads, side yards and a gap toward the ridge. Move the parked open rover clear of the solo lanes.

### Palette study

[Measured swatches](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette-study.html) · [Numbers](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette.json) · [GIMP palette](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette.gpl)

The shadow painting clusters heavily in black. Consolidate the repeated near-blacks for painting. Use #080808 for vacuum, #151313 for rock shadow, #272220 and #3A3330 for tyre cuts, #4F4640 for undisturbed ground, #6B5B51 and #98806D for lamp spill and #D5C0AC for lit blankets. These warm values belong to the work lights. Keep daylight insulation neutral. Ivory #F4EEE2 on graphite #13171B measures 15.59 to 1. Amber #EFB33C on graphite gives 9.59 to 1 and only 1.63 to 1 against ivory, so give rails a dark backing.

## Shape and camera

[Checked layout](2026-12-20-shackleton-shift-cuckoo-village/layout.json) · [Generator and tests](2026-12-20-shackleton-shift-cuckoo-village/layout_data.py)

The 200 × 135 m working area has a continuous terrain surround. X points right, Y uphill, Z up. Three 6.5 m wide crew volumes at (−9, 9), (9, 9) and (0, 19) share a cross passage. The 9 × 4 m horizontal units have their own seals, power and access. Fit unused ports with caps. Six freight pallets to the left and a relay to the right balance the approach. A 6 m wide track has a freight spur and a turning loop. Hold all through traffic outside the front view during events.

Journey takes 240 seconds, starting at the Still eye (0, −19, 3.4). Rise east alongside the relay, cross behind the solar wings, descend past receiving and return via the outside bend. Keep the horizon level. Ease into the hold before every event and leave only when everything is parked. The planar test moved the east and west turns outboard to clear the array sweep. Prove the smoothed route and every timed detour against finished meshes separately.

## The cast

Four 2.7 m bays at y = −3 face four marks at y = −8. Keep a central corridor open for the hatch. The small machines are original utility designs. Two suited figures service the hatch and supply human scale.

| Bay x in m | Performer | Readable action |
|---|---|---|
| −9 | Survey cart | Raises a stereo camera, scans and retracts |
| −4.5 | Cable tender | Pays out a tether and takes up the slack on return |
| 4.5 | Manipulator | Unfolds an elbow and tests its grapple |
| 9 | Sample carrier | Raises a sealed sample rack and leads the group |

A raven-like inspection camera lives behind a shutter under the dial. Its lens hood opens like a beak. Keep it black with a single amber edge. The head dips on every count. The second piece of clockwork, after the dial, is visible only during the show.

## The show

At :15, :30 and :45 the first three carts take successive eight-second solos. At :00 the carrier rolls first, followed by the other three in staggered lanes. All deploy their tools, stow and reverse into their original bays by second 24. The camera head calls 1–12 times starting one second in, 1.4 seconds apart. Noon and midnight get twelve. Treat the sound as a two-note radio cue heard inside a helmet. Preserve the physical nod when muted. Keep dust scarce and ballistic.

## Time, dial and numerals

One 3.3 m dial at (0, 0, 6.5) subtends 14.85% of the held picture at 60° vertical FOV. Use continuous hands and twelve indices. Optional Arabic and Roman I–XII rings follow the [dial guide](../howto/cuckoo-clock-village/numerals-and-dial.md). The browser overlays live local time on both close paintings to correct the static painted hands. The block rehearsal shows noon.

## Lessons reused

Use [Cloudgate’s terrain approach](2026-12-15-gompa-village-climb.md) for the switchback and its pads. Sample every wheel and boot from one surface. Follow the [About sheet](2026-12-12-gompa-about-sheet.md) for artwork inspection. Use the [Moon sky study](../investigations/2026-06-01-moon-sky-earth-sun-stars.md) for horizon checks. Avoid atmospheric haze, drifting smoke and stars at sunlit exposure.

## World and life

Stage a local-clock lighting cycle for the screensaver. A low grazing key picks out insulation by day. During dusk the shadow edge climbs the benches. At night narrow pools of light link the work areas, the few occupied ports glow and the clock remains readable independently. This compresses lighting for timekeeping. It does not model a terrestrial day on the Moon. Between shows a cruiser enters from the freight route and a bucket excavator works beyond receiving.

## Settings

| Sheet | Fields and initial values |
|---|---|
| Village | Journey or Still, default Journey. Time of day defaults to Local with Dawn, Day, Dusk and Night overrides. Houses 0–12 starts at 6. Marks by default, Arabic or Roman optional. Window lights, Sound, Rover traffic and Work lamps start on. |
| Global | Show framerate and Mipmapping on |
| About | Shackleton Shift, 1.0.0, shift.png fitted to 256 × 144 with full artwork on selection |

No seasonal calendar is proposed for this fictional base. Houses adds sites in numbered order, keeping the same crew core at zero. Performance machines always remain available.

## Models and texture maps

Audit the [existing Blender builders](../../wflevels/moon_site01/blender_create_moon.py) for dimensions, pivot axes, ownership and UVs. Start with _build_fsh, _build_vsat_tower and _build_lunar_cruiser. Use _build_blue_moon_mk1 for cargo scale. Build the pressure barrels, flexible collars, service truss, inspection head and carts as a coordinated kit. Give footings adjustable legs. Divide fabric by real seams, foil by folds and hardware by panel. Concentrate abrasion below the sills, on steps and around mating rings.

Author original insulation, regolith, wheel tread, photovoltaic and bare metal maps. Keep lighting out of the diffuse maps. Put narrow hazard stripes on dark mountings. Model the tread depressions in the shared ground surface or merge them into its colour map. Keep the dial, shutter and moving hands on separated planes. Reference photographs stay in research.

## Mockups

In [the review](2026-12-20-shackleton-shift-cuckoo-village/concept.html), choose **Site plan** for the overhead, growth and elevation drawings. **3D study** offers solid and wireframe views of the maximum build and a silent 24-second noon rehearsal. **Level settings** previews the form independently. [Art prompts and inputs](2026-12-20-shackleton-shift-cuckoo-village/prompts.md) document the three studies. The initial apron and switchback diagrams were image inputs. The checked layout supersedes both.

## How it fits together

Keep the art direction, site numbers and performance timing separate. The browser draws from layout.json. Later the level generator can consume the same coordinates and assign the terrain heights. Keep the service core, home bays, timing and dial independent of scenery density.

## Cost and budget

Start with one shared kit atlas, a separate dial and tiled terrain. Compare 0, 6 and 12 modules from identical cameras with the FPS counter visible. Log a full tour and the 24-second show, then toggle traffic and lamps separately. No device budget has been measured.

### Minified surfaces

Check the five wings, guard rails, tyre ribs and stitched seams in motion with mipmapping both ways. Merge distant solar cells into bands. Avoid thin repeated highlights and overlapping ground decals.

## Build and gates

Rebuild the browser study with `task village:mockups -- docs/plans/2026-12-20-shackleton-shift-cuckoo-village`. The planar checks cover all 13 counts, dial size, lanes, marks, freight track and camera segments against conservative equipment footprints. The model remains a schematic with a simple grade.

## Implementation phases

1. Review the composition and the noon rehearsal. Resolve the inspection head silhouette at TV distance.
2. After design approval, block the ground, pressure spine and gantry in the level. Verify the camera and the show first.
3. Fit the kit, animate the mechanisms, light both extremes and finish the maps.
4. Capture the quarter solos, one and twelve calls, a complete tour and the settings changes on target devices.

## Acceptance

Require at least 10% dial height at hold, unobstructed doors and carts, no sliding wheels or intersecting pads, continuous road contact and 3 m camera clearance outside the show. Check all house counts, local time, lighting overrides, mute and playback through midnight. Inspect the final art from across a room.

## Risks and open questions

The clock is deliberately oversized for viewing across a room. The art explores different scales, terrain and mast spacing. Use the measured plan for placement. The pressure connections, power distribution, array shadows, shielding and landing separation would require engineering analysis for a real settlement.
