# Shackleton Shift

[Astronaut rig and gait checks](2026-12-21-shackleton-astronaut-rig.md) · [Astronomical sky and station data](2026-12-21-shackleton-sky.md)

The planned station uses NASA Connecting Ridge Site 01 pixel (1600, 1600), 89.463158° S, 222.498015° E at +1,944.767 m. The approach faces grid +Y, bearing 137.501985° from lunar north. The sky follows UTC while 50E shows local time. This is the project’s chosen reference point within a NASA study area.

**Moon Base Village · 20 December 2026 · Clock 22 in 3D Clocks**

[Open the interactive review](2026-12-20-shackleton-shift-cuckoo-village/concept.html) · [Previous Moon Colony study](2026-12-01-moon-colony-cuckoo-village.md) · [Village HOWTO](../howto/cuckoo-clock-village.md)

![Shift change, with a lit crew hatch and four utility carts on a wheel-marked apron](2026-12-20-shackleton-shift-cuckoo-village/shift.png)

**Implemented.** [Shackleton Shift](../../wflevels/shackleton_shift_cuckoo_village/README.md) is entry 22 in the [clock roster](../../wflevels/clocks-menu.manifest). The [level guide](../../wflevels/shackleton_shift_cuckoo_village/README.md#cast1-playback) records Cast1 playback on the original 22-clock build. The study below preserves the design targets and proposed experiments.

[Full front view](../diagnostics/shackleton-shift-2026-12-20/FullFront.png) · [Night with Arabic numerals](../diagnostics/shackleton-shift-2026-12-20/NightArabic.png) · [Journey](../diagnostics/shackleton-shift-2026-12-20/journey.png)

> “use realistic parts to construct the moon town”

Start here for the [palette](#palette-study), [site drawings](#shape-and-camera), [material catalogue](#models-and-texture-maps) and [solid and wireframe views](#mockups).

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

[Shift change · measured colours and contrast](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette-study.html)

![Shift change · measured colours and contrast](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette-study.png)



[Measured swatches](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette-study.html) · [Numbers](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette.json) · [GIMP palette](2026-12-20-shackleton-shift-cuckoo-village/palette-study/palette.gpl)

The shadow painting clusters heavily in black. Consolidate the repeated near-blacks for painting. Use #080808 for vacuum, #151313 for rock shadow, #272220 and #3A3330 for tyre cuts, #4F4640 for undisturbed ground, #6B5B51 and #98806D for lamp spill and #D5C0AC for lit blankets. These warm values belong to the work lights. Keep daylight insulation neutral. Ivory #F4EEE2 on graphite #13171B measures 15.59 to 1. Amber #EFB33C on graphite gives 9.59 to 1 and only 1.63 to 1 against ivory, so give rails a dark backing.

| Sample | sRGB | Coverage |
|---|---|---:|
| Vacuum | #09090a | 16.16% |
| Black sky | #080808 | 14.61% |
| Surface fines | #4f4640 | 14.26% |
| Rock shadow | #151313 | 14.18% |
| Wheel tracks | #3a3330 | 13.19% |
| Dark metal | #272220 | 11.13% |
| Ridge light | #6b5b51 | 8.92% |
| Lamp spill | #98806d | 3.90% |
| Blanket highlights | #d5c0ac | 2.00% |
| Sky II | #080808 | 0.74% |
| Sky III | #080808 | 0.67% |
| Sky IV | #080808 | 0.25% |

The repeated sky samples round to the same 8-bit colour. Keep them in the measurement and merge them in the kit. The painted face reads nearly black. Lift it to graphite for hand separation. Use the ivory hand colour for indices and optional labels. Occupied ports use the same high-contrast ivory against a recessed graphite surround. Flags and strings have no role here.

## Shape and camera

[Overhead · full build with the camera loop in mint and freight route in amber](2026-12-20-shackleton-shift-cuckoo-village/overhead.html)

![Overhead · full build with the camera loop in mint and freight route in amber](2026-12-20-shackleton-shift-cuckoo-village/overhead.png)

[Front elevation · clock, housing benches and the power ridge](2026-12-20-shackleton-shift-cuckoo-village/elevation.html)

![Front elevation · clock, housing benches and the power ridge](2026-12-20-shackleton-shift-cuckoo-village/elevation.png)

[Houses · the fixed core, six deliveries and all twelve](2026-12-20-shackleton-shift-cuckoo-village/growth.html)

![Houses · the fixed core, six deliveries and all twelve](2026-12-20-shackleton-shift-cuckoo-village/growth.png)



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

The proposed timeline.py evaluates local seconds on every frame. On entry midway through a show, seek all poses to that second and suppress elapsed audio. After a clock jump, discard pending calls and evaluate the new window. Each machine backs down its outbound lane. Keep the arm’s shoulder and elbow, the reel spindle, the survey mast slide and the sample lift as distinct pivots.

```mermaid
sequenceDiagram
    participant T as Local clock
    participant C as Camera
    participant R as Utility carts
    participant H as Inspection head
    T->>C: Settle at the hold before the event
    alt Quarter, half or three quarters
        T->>R: One solo in bay order
        R-->>C: Park by second 8
    else Hour
        T->>R: Carrier leads, other three follow
        T->>H: Open shutter
        loop One to twelve times
            H->>H: Nod from second 1 every 1.4 seconds
        end
        H-->>C: Stow and close
        R-->>C: Reverse into bays by second 24
    end
    C->>C: Resume selected view
```

```mermaid
stateDiagram-v2
    [*] --> Docked
    Docked --> Advance : local event
    Advance --> Work : reach mark
    Work --> Reverse : tools stowed
    Reverse --> Docked : home
    Docked --> Docked : parade disabled
```

## Time, dial and numerals

One 3.3 m dial at (0, 0, 6.5) subtends 14.85% of the held picture at 60° vertical FOV. The default [50E · Terminator](../investigations/2026-12-21-shackleton-clock.html#50E) displays local time with a gold day disk, cyan minute arc and 24-hour digits. The optional analog design retains continuous hands and twelve indices. Optional Arabic and Roman I–XII rings follow the [dial guide](../howto/cuckoo-clock-village/numerals-and-dial.md). The browser overlays live local time on both close paintings to correct the static painted hands. The block rehearsal shows noon.

## Lessons reused

Use [Cloudgate’s terrain approach](2026-12-15-gompa-village-climb.md) for the switchback and its pads. Sample every wheel and boot from one surface. Follow the [About sheet](2026-12-12-gompa-about-sheet.md) for artwork inspection. Use the [Moon sky study](../investigations/2026-06-01-moon-sky-earth-sun-stars.md) for horizon checks. Avoid atmospheric haze, drifting smoke and stars at sunlit exposure.

| Prior work | Application here | Evidence still needed |
|---|---|---|
| [Dial](../howto/cuckoo-clock-village/numerals-and-dial.md) | Composite labels and continuous hands separately | TV legibility at night |
| [Lighting](../howto/cuckoo-clock-village/day-night-and-sky.md) | Shared day_night.py and sky_dome.py with a black sky | Low-angle shadows on the finished ridge |
| [Loading](../howto/cuckoo-clock-village/loading-and-load-time.md) | Use the apron art with loading_art.py and load_timeline.py | Cold and warm loads |
| [Depth checks](../howto/cuckoo-clock-village/smoke-and-translucency.md) | Check treads, seams and gantry planes with zfight.py | Full mesh intersections |
| [Cast1](../howto/cuckoo-clock-village/measuring-on-cast1.md) | Repeatable A/B/A windows | All device measurements pending |

## World and life

### A shift in motion

[Play the four-minute movement study](2026-12-20-shackleton-shift-cuckoo-village/motion.html) · [Open the noon rehearsal under 3D study](2026-12-20-shackleton-shift-cuckoo-village/concept.html)

![Overhead movement study with the freight haul, excavator, paired walkers, relay and camera](2026-12-20-shackleton-shift-cuckoo-village/motion.png)

**Keep three distances alive.** A person locks a case near the camera, the excavator cuts a trench across the middle distance and a dish slowly acquires a target at the skyline. Let a job end in a visible change. The next visit to the cargo yard should find a different stack of pallets.

| Work area | Proposed action | Timing study | What catches the eye |
|---|---|---|---|
| Haul lane | A six-wheel carrier brings a load from the west, turns at the hairpin and docks east | 5–190 s of the example tour | Steering before the turn, suspension lag and the sweep of low headlights |
| Receiving | A short articulated boom transfers cases from a pallet to a cradle | 38 s per cycle | Unlatch, lift clear, slew, lower, latch, return empty |
| West cut | Opposing bucket drums collect regolith in shallow passes | 96 s out and back | A fresh strip behind each pass, short ballistic arcs at the drum edges |
| Crew frontage | Two suited workers make independent inspections on opposite sides of the hatch | 67 and 83 s routes | Push off, settle into the next step, pause to turn a valve or read a wrist display |
| Relay | Track, hold and acquire a new target | 59 s demonstration | A moving dish silhouette above the roofline |
| Airlock | A lamp changes state, the outer door opens, a crew member steps down and the door seals | Once during a return visit | Keep the inner door shut and suggest the longer pressure cycle with status lights |
| Service bays | Camera pans, reel takes up slack, arm folds and rack clamps lock | Short staggered idle gestures | Save full extensions and departures for the show |

**The busiest moment is the handoff.** The road clears by second 190. The camera settles at 210. At 216 the carrier starts the noon sequence. Distant work continues quietly. Resume through traffic once the four carts are home. In the level, schedule traffic around actual quarter hours and let ambient jobs run independently of the camera. When the camera is still, keep the outer bays and crew active in frame.

The diagram loops a single demonstration with enlarged symbols. It shows positions and timing. The loop resets the delivery, and the final production movement still needs turning radii, work pauses, wheel contact, tool articulation, airlock interlocks and load transfer. The separate 3D rehearsal shows the cart choreography.

Proposed live controls for testing are **Rover traffic**, **Cargo handling**, **Excavation**, **EVA crew**, **Relay tracking**, **Airlock cycle** and **Bay gestures**, each On by default. Test each independently from the same camera and time. Keep the hour count legible with everything enabled. Animate mechanisms through their joints. Keep the ridge solar wings nearly still and leave exhaust, blowing dust and wind motion out of the vacuum.


Stage a local-clock lighting cycle for the screensaver. A low grazing key picks out insulation by day. During dusk the shadow edge climbs the benches. At night narrow pools of light link the work areas, the few occupied ports glow and the clock remains readable independently. This compresses lighting for timekeeping. It does not model a terrestrial day on the Moon. Between shows a cruiser enters from the freight route and a bucket excavator works beyond receiving.

## Settings

| Sheet | Fields and initial values |
|---|---|
| Village | Journey or Still, default Journey. Time of day defaults to Local with Dawn, Day, Dusk and Night overrides. Houses 0–12 starts at 6. Marks by default, Arabic or Roman optional. Window lights, Parade, Rover traffic, Work lamps and Seasonal events are On/Off and start on. Sound starts off pending original audio. |
| Global | Show framerate and Mipmapping on |
| About | Shackleton Shift, 1.0.0, shift.png fitted to 256 × 144 with full artwork on selection |

Seasonal events has no active dates pending a verified event for this fictional base. Houses adds sites in numbered order, keeping the same crew core at zero. Performance machines always remain available.

[Village · density and effects](2026-12-20-shackleton-shift-cuckoo-village/settings.html)

![Village · density and effects](2026-12-20-shackleton-shift-cuckoo-village/settings.png)

[Movement · independent jobs](2026-12-20-shackleton-shift-cuckoo-village/jobs.html)

![Movement settings](2026-12-20-shackleton-shift-cuckoo-village/jobs.png)

[Global · diagnostics and filtering](2026-12-20-shackleton-shift-cuckoo-village/global.html)

![Global · diagnostics and filtering](2026-12-20-shackleton-shift-cuckoo-village/global.png)

[About · artwork and version](2026-12-20-shackleton-shift-cuckoo-village/about.html)

![About · artwork and version](2026-12-20-shackleton-shift-cuckoo-village/about.png)



## Models and texture maps

[![Four material quadrants](2026-12-20-shackleton-shift-cuckoo-village/surface-kit-preview.png)](../../wflevels/shackleton_shift_cuckoo_village/textures/src/surface-kit.png)

**Surface kit** · [Full source](../../wflevels/shackleton_shift_cuckoo_village/textures/src/surface-kit.png) · [Prompt](../../wflevels/shackleton_shift_cuckoo_village/textures/prompts/surface-kit.txt) · [Provenance](../../wflevels/shackleton_shift_cuckoo_village/textures/PROVENANCE.md)

One 1254 × 1254 source, 2,883,316 bytes. The 2 × 2 grid follows the measured dusk palette with blue photovoltaic cells from the reference mast. Cut and pad the quadrants individually before packing. The blanket seam falls just inside the edge. The cell dividers vary in width. Neither edge should wrap directly across the sheet.

| Patch | Model parts and count | Mapping and motion |
|---|---|---|
| Upper left · aggregate | Terrain, haul road, berms, rocks and landing track | Tile after a seam test, vary scale for distant slopes. Merge tyre marks into terrain |
| Upper right · insulation | Three crew uppers, up to twelve labs, passage collars, two suits | Cylindrical unwrap with a seam at the rear. Fold seams into the end caps |
| Lower left · graphite | Three service decks, airlock, stairs, truss, handrails, hatch, shutter and six pallets | Local rectangular islands, amber rail accents |
| Lower left · mechanisms | Survey, reel, arm, carrier, raven head, crew rover, cruiser and excavator | Separate rigid parts for wheels, lift, drums, hood and pivots |
| Lower right · cells | Five folding array wings | Fit the grid once per panel, avoid fractional cells |
| Graphite and solid colour | Mast bases, relay, cable, dial, hands, indices, ports, lamps and sky | Tint metal, composite the numerals separately and keep the vacuum black |

Begin with a 2048 × 2048 permanent page, 16 MiB at four bytes per texel before mips. A 4096² page costs 64 MiB before mips and could retain finer fabric and tyre detail. Test both under the largest pack on Cast1 and select the largest stable size. The generated sheet is a material study pending UV and tiling tests.

Audit the [existing Blender builders](../../wflevels/moon_site01/blender_create_moon.py) for dimensions, pivot axes, ownership and UVs. Start with _build_fsh, _build_vsat_tower and _build_lunar_cruiser. Use _build_blue_moon_mk1 for cargo scale. Build the pressure barrels, flexible collars, service truss, inspection head and carts as a coordinated kit. Give footings adjustable legs. Divide fabric by real seams, foil by folds and hardware by panel. Concentrate abrasion below the sills, on steps and around mating rings.

Author original insulation, regolith, wheel tread, photovoltaic and bare metal maps. Keep lighting out of the diffuse maps. Put narrow hazard stripes on dark mountings. Model the tread depressions in the shared ground surface or merge them into its colour map. Keep the dial, shutter and moving hands on separated planes. Reference photographs stay in research.

## Mockups

The sunlit apron and shift change are the day and dusk targets above. The night view below is a lighting drawing. Each title opens the corresponding browser page. Each camera pair uses identical geometry at twelve modules and the eight-second point of the hour show.

[Night · work lamps, ports and lit indices](2026-12-20-shackleton-shift-cuckoo-village/night.html)

![Night · work lamps, ports and lit indices](2026-12-20-shackleton-shift-cuckoo-village/night.png)

[Performance · check the four separate carts and shutter](2026-12-20-shackleton-shift-cuckoo-village/hold.html)

![Performance · check the four separate carts and shutter](2026-12-20-shackleton-shift-cuckoo-village/hold.png)

[Performance wireframe · check the dial against the rear habitat](2026-12-20-shackleton-shift-cuckoo-village/wire-hold.html)

![Performance wireframe · check the dial against the rear habitat](2026-12-20-shackleton-shift-cuckoo-village/wire-hold.png)

[Journey bend · check the line of sight past the end caps](2026-12-20-shackleton-shift-cuckoo-village/ridge.html)

![Journey bend · check the line of sight past the end caps](2026-12-20-shackleton-shift-cuckoo-village/ridge.png)

[Journey wireframe · check spacing on the upper bench](2026-12-20-shackleton-shift-cuckoo-village/wire-ridge.html)

![Journey wireframe · check spacing on the upper bench](2026-12-20-shackleton-shift-cuckoo-village/wire-ridge.png)

[High oblique · check the whole settlement and ridge](2026-12-20-shackleton-shift-cuckoo-village/oblique.html)

![High oblique · check the whole settlement and ridge](2026-12-20-shackleton-shift-cuckoo-village/oblique.png)

[High oblique wireframe · check the gaps between modules](2026-12-20-shackleton-shift-cuckoo-village/wire-oblique.html)

![High oblique wireframe · check the gaps between modules](2026-12-20-shackleton-shift-cuckoo-village/wire-oblique.png)

**What the drawings exposed.** The right-hand bend crowded the closest barrel in the first Journey view. The revised view uses the next, higher keyframe. Two route segments crossed the array sweep clearance, so both turns moved outward. The held view still compresses the inspection head against the hatch. Test its silhouette at TV distance before detailing it.

In [the review](2026-12-20-shackleton-shift-cuckoo-village/concept.html), choose **Site plan** for the overhead, growth and elevation drawings. **3D study** offers solid and wireframe views of the maximum build and a silent 24-second noon rehearsal. **Level settings** previews the form independently. [Art prompts and inputs](2026-12-20-shackleton-shift-cuckoo-village/prompts.md) document the three studies. The initial apron and switchback diagrams were image inputs. The checked layout supersedes both.

## How it fits together

Keep the art direction, site numbers and performance timing separate. The browser draws from layout.json. Later the level generator can consume the same coordinates and assign the terrain heights. Keep the service core, home bays, timing and dial independent of scenery density.

```mermaid
flowchart LR
    A[Local time] --> B[Timeline]
    B --> C[Hands and light]
    B --> D[Hold and performance]
    E[Level settings] --> F[House count and effects]
    E --> B
    G[Layout and source maps] --> H[Blender kit and texture pack]
    H --> I[Level bundle]
    F --> J[Runtime scene]
    I --> J
    D --> J
    C --> J
```

## Cost and budget

Start with one shared kit atlas, a separate dial and tiled terrain. Compare 0, 6 and 12 modules from identical cameras with the FPS counter visible. Log a full tour and the 24-second show, then toggle traffic and lamps separately. No device budget has been measured.

### Minified surfaces

Check the five wings, guard rails, tyre ribs and stitched seams in motion with mipmapping both ways. Merge distant solar cells into bands. Avoid thin repeated highlights and overlapping ground decals.

| Surface | Likely minification | Test |
|---|---|---|
| Regolith and track | Hold beyond the apron and upper bend | Check distant sparkle and tile seams |
| Blankets and seams | Opposite bench on Journey | Inspect bleeding between atlas islands |
| Solar cells | Ridge from hold | Check shimmer and disappearing dividers |

Record actual MIPMAP_TEXTURES inputs and verify the cooked levels of detail on the backend. No distance-based mesh swaps are proposed. Use a fixed camera, show FPS, compare on/off/on for 30 seconds each after warmup and exclude transitions. Repeat for each effect. Record presented FPS over time, pacing, GPU memory, draws, triangles and overdraw in the [measurement log](../howto/cuckoo-clock-village/measuring-on-cast1/measurement-log.md). Target the display refresh rate without sustained frame loss.

## Build and gates

Rebuild the browser study with `task village:mockups -- docs/plans/2026-12-20-shackleton-shift-cuckoo-village`. The planar checks cover all 13 counts, dial size, lanes, marks, freight track and camera segments against conservative equipment footprints. The model remains a schematic with a simple grade.

## Original implementation sequence

1. Review the composition and the noon rehearsal. Resolve the inspection head silhouette at TV distance.
2. After design approval, block the ground, pressure spine and gantry in the level. Verify the camera and the show first.
3. Fit the kit, animate the mechanisms, light both extremes and finish the maps.
4. Capture the quarter solos, one and twelve calls, a complete tour and the settings changes on target devices.

## Acceptance

Require at least 10% dial height at hold, unobstructed doors and carts, no sliding wheels or intersecting pads, continuous road contact and 3 m camera clearance outside the show. Check all house counts, local time, lighting overrides, mute and playback through midnight. Inspect the final art from across a room.

## Risks and open questions

The clock is deliberately oversized for viewing across a room. The art explores different scales, terrain and mast spacing. Use the measured plan for placement. The pressure connections, power distribution, array shadows, shielding and landing separation would require engineering analysis for a real settlement.
