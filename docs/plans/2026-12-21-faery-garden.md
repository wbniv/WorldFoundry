# Færy Garden · clock village outline

**Menu title** — **Færy Garden** · **Phase 1** — Village and daily life · **Phase 2** — Light glow (deferred)

> “faery (use ligature in menu) garden”  
> “the new engine feature that i want to add to this level is light GLOW”

## Phase 1 · Life at flower height

Follow the dew collector from the foxgloves to the potting bench. She slows before landing, offers the cup to the gardener and returns home empty-handed. The village runs on the existing renderer. Lanterns, clock flowers and windows use ordinary coloured or prelit surfaces. Halos, bloom, moving light spill and lantern reflections belong to Phase 2.

## The painted garden

![Færy Garden loading illustration with the oak clock and the pond](2026-12-21-faery-garden/loading.png)

*Loading illustration and visual target.* Keep the clock readable through the canopy, the bridge open underneath and the sky clear enough for a wing silhouette.

### Colours sampled from the illustration

![Measured palette of bark, moss, water, blossoms, sky and gold](2026-12-21-faery-garden/study.svg)

Twelve representative colours selected from a 40-colour median-cut analysis of the loading image. The first row belongs to the landscape. The second picks out flowers, sky and highlights.

### Resident colours in the level

![Dresses above and wings below for the six residents](2026-12-21-faery-garden/residents.svg)

Each column pairs one dress with its wings. These are the model colours before time-of-day shading.

## Level map and camera route

![Measured overhead view of the garden with the camera loop and errands](2026-12-21-faery-garden/layout.svg)

The map looks straight down. The Still camera faces up the page from (0, −27), 8.8 m above the pond. The grid spacing is 5 m. The cream loop follows the actual camera spline. Dashed lines connect work stations in each resident’s colour and simplify the turns. The far hills continue beyond the map.

| Landmark | Location in metres | Role |
|---|---|---|
| Clock face | (−10, 5), centre 10 m high | Visible over the root door |
| Potting bench | (−2.2, −5), 3.3 m wide | Shared grip during the dew handoff |
| Stone bridge | x from 0 to 14, y from 8 to 10 | Arch over the narrowing stream |
| Waterfall | x from 5 to 10, 8 m drop | Far end of the pond |
| Cottages | H1–H7 by default, H8 optional | Seven homes in the first wide view |

## Desktop review

These captures show the first playable version. Six residents follow looping routes through the garden. The cup changes hands at the bench. The hour flowers open around the dial, and the windows brighten at night. Light glow is reserved for phase 2.

### Morning flight

![Several residents flying over the garden](2026-12-21-faery-garden/flight.png)

### At the potting bench

![The blue and green residents at the handoff](2026-12-21-faery-garden/handoff.png)

### Journey camera

![Closer camera on the garden route](2026-12-21-faery-garden/journey.png)

### Noon performance and evening windows

![Noon hour flowers](2026-12-21-faery-garden/noon.png)

![Evening lighting before Phase 2](2026-12-21-faery-garden/NightArabic.png)

## Painted texture maps

![Sky panorama with distant hills and castle](2026-12-21-faery-garden/sky.png)

*Sky panorama · 1024 × 256.* The shared day and night system changes its appearance over the day.

![Moss, pond water, oak bark and masonry](2026-12-21-faery-garden/surfaces.png)

*Surface atlas · 1024 × 1024.* Top left is moss, top right is water, bottom left is oak and bottom right is masonry.

## Earlier reference

![Earlier Advent concept showing the tree houses, faeries, lanterns, bridge, pond and waterfall](2026-11-21-advent-calendar/faery-garden.png)

*Earlier [Advent garden study](2026-11-21-advent-calendar.md#faery-garden). Proposed starting point for the garden. Leave the numbered doors and calendar grid behind.*

## The clock and the garden

**Still** looks across the pond at flower height. The old tree fills the left third. A round clock nestles in a knot above its main door, with pale hands over dark wood. A low bridge opens a view through to the waterfall. The distant castle is a small silhouette beyond the flowers.

**Journey** drifts past the foxgloves, follows the stream to the bridge and rises towards the tree. Keep an open flight path across the water. Return to Still before each performance.

**On the hour** the lantern keeper touches the clock rim. Starting at one, a little flower opens and lights at each successive hour mark. At seven, seven flowers remain lit together for a breath. They dim slowly, leaving the hands easy to read. At each quarter a faery visits a single bellflower beside the bridge.

## A day in the garden

> “i want to see them flying about and doing daily activities”

From the Still view, let the viewer pick out one faery and follow her from home to work and back. Keep several households active between clock performances. Give each resident a recognisable wing shape, colour and way of flying. A folded wing, a basket left on a step or a freshly hung cloth tells us where someone has been.

| Resident | Flight through the garden | What happens on landing |
|---|---|---|
| Dew collector · blue, long narrow wings | Darts from a root door to the tips of the foxgloves. Returns more slowly with a full acorn cup. | Braces against a bending stem, tips a drop into the cup and carries it to a neighbour watering seedlings. |
| Baker · russet, round wings | Follows a low route along the bank with a covered basket. Flies up to the higher windows for the last deliveries. | Sets the basket down, lifts the cloth and hands a warm roll to someone leaning out of a window. |
| Gardener · leaf green, pointed wings | Hovers beside a drooping bellflower, then backs away as the flower springs upright. | Pulls a spent bloom free with both hands, loads it onto a leaf and tows it to the compost heap. |
| Launderer · violet, scalloped wings | Skims the water to rinse a little sheet, then climbs to a line stretched between two twigs. | Wrings out the sheet, clips one corner, catches the loose end in a gust and pins it down. The cloth stays out until evening. |
| Boat keeper · copper, broad wings | Flies ahead of a drifting leaf boat, lands on the bridge rail and drops down to the bow. | Catches the mooring thread, steadies the boat and helps unload berries for the baker. |
| Lantern keeper · gold, translucent wings | Flies from the tree to the bridge and up to the clock. Stops at dark porches on the way home. | Opens each lantern, lights the wick and closes the glass. The lit porches trace the route after the keeper has gone. |

### The changing day

- **Dawn** — Shutters open in succession. The keeper puts out the night lamps while the first dew collectors leave home. One sleepy resident stretches on a mushroom cap.
- **Morning** — The busiest crossing is between the bakery and the root houses. The gardener accepts a cup of dew. A returning courier briefly flies alongside the baker before peeling away.
- **Afternoon** — Cloth dries over the stream and the berry boat arrives. Two friends take a break on the bridge. One dips a toe into the pond and a ring of ripples passes beneath the lily pads.
- **Dusk** — The washing comes down. Flights turn homeward and the lantern keeper begins the rounds. A resident holds a door open for a neighbour carrying a basket.
- **Night** — Keep a few quiet flights visible. A night gardener tends the luminous mushrooms, the keeper checks a distant lamp and a reader turns pages in a warm window. Fireflies gather over the water, then disperse.

### Flight paths from the Still camera

Each row sits a little closer to the viewer. Arrows show the outward trips. The opening between the tree and the bridge keeps arrivals visible from across the room.

```text
           OLD TREE                  STREAM                FAR BANK

Far        Upper windows  ←───────  high crossing  ──────  waterfall
           Clock face               ↑                      distant garden
           keep clear               │ baker climbs

Middle     Root cottages  ←───────  bridge rail    ←─────  bakery
           Twig line      ←───┐     arch below             ↑
                              │                            │ berry basket
Near       Foxgloves  ────────┼──→  seedlings              leaf boat
                              │     pond edge              at mooring
                              └───  lily pads
```

The launderer climbs behind the collector’s low route. Let the sheet clear the crossing before the collector returns. The baker takes the high path on the way out and glides back along the bank. At dusk the lantern keeper flies beneath the arch, rises on the waterfall side and approaches the clock from the right, landing below the dial.

### Two minutes in the garden · 09:06–09:08

Proposed morning scene for the first wide-view review. Follow the blue wings and the little acorn cup. The other residents give the eye somewhere to wander while the collector is at rest.

| Local time | Dew collector and gardener | Elsewhere in the frame |
|---|---|---|
| 09:06:00 | The collector nudges the root door open with her shoulder, cup in both hands. She drops off the step and catches the air. | The baker tucks a cloth over the basket. A neighbour opens an upstairs shutter. |
| 09:06:15 | She lands on a foxglove. The stem bows, a bead rolls down the petal and she catches it. | The launderer wrings out a sheet over the lily pads. Droplets disturb the reflection. |
| 09:06:30 | She lifts the full cup carefully and flies low across the pond. The gardener puts down a trowel and turns towards her. | The baker climbs to the open window. The launderer waits on the bank. |
| 09:06:45 | The collector lands beside the seedlings. The gardener takes the cup with both hands before the collector lets go. | The baker passes a roll through the window. The neighbour waves as the baker leaves. |
| 09:07:00 | The gardener pours the dew. Both watch a drooping seedling straighten. | The launderer lifts the sheet to the twig line. It catches a gust and briefly hides her face. |
| 09:07:20 | The gardener returns the empty cup. The collector takes off more quickly this time and banks back towards the tree. | The last peg goes on. The sheet stays up. The baker glides home below the bridge rail. |
| 09:07:40 | The collector sits on the doorstep and sets the cup beside her. The gardener picks up the trowel. | A second upstairs window opens. A faery leans out to shake crumbs from a cloth. |
| 09:08:00 | The collector stretches her wings as the next errand begins. | The washing is still on the line and the watered seedling stands upright. |

Use these times as review cues. Let each household keep its own schedule beyond the two-minute study. For a second viewing, follow the baker from the basket to the window and back.

### How the flight should feel

**Takeoff, travel and landing** each need their own animation. A faery crouches, opens her wings and pushes off with her feet. She leans into acceleration, banks through turns, then flares her wings and reaches for the perch. The stem dips beneath her weight. Her wings settle a beat later. A heavy cup stays upright while a hanging lantern swings through the turn.

**Stage the traffic at three depths.** Let one close flight pass the pond where hands, faces and wingbeats can be seen. Keep a second route between the bridge and cottage doors, with occasional distant crossings above the waterfall. Stagger departures and vary rest lengths. Leave the dial clear. During the hour show, nearby residents can turn to watch while work continues farther away.

**Make the stories repeat gracefully.** Give trips a reason and a return journey. Berries delivered at the bridge turn up at the bakery. Laundry hung in the morning stays on the line until someone collects it. Derive the state of each shared prop from the same schedule as its owners so a viewer arriving halfway through the day sees a coherent scene.

**Check the handoff on resume.** Start the screensaver just before, during and just after the exchange. There should be one cup. During the shared grip, both sets of hands meet its handles. After the pour the cup returns empty. At low population, keep the pair together or have the collector set the cup on the potting bench. Nobody should reach for a missing neighbour.

**First animation review** — Show one uninterrupted trip from collecting dew to handing it over, close enough to see the grip change. Then hold the wide view for two minutes between chimes. Check that we can follow several different errands, see at least one exchange and recognise a resident on the return trip. Compare quiet and busy population settings at the same time of day.

## Phase 1 build sequence

```text
01  Gather garden, flight and lighting references
              ↓
02  Compare visual directions  →  Review together
              ↓
03  Frame the tree clock and sample the palette
              ↓
04  Map daily errands, shared props, flight paths and hour flowers
              ↓
05  Present the illustrated design  →  Approve or revise
              ↓ approval
06  Test a complete flying errand and the bridge crossing
              ↓
07  Build the clock, hands and hourly performance
              ↓
08  Model, paint and animate the garden
              ↓
09  Review the full flight and measure village performance
              ↓
10  Package, deploy and verify Færy Garden on TV
```

### Before the build

Collect numbered references for mossy tree hollows, flowers, insect wings, lanterns in mist and reflected light. If an artist guides the design, catalogue their work before the first concept prompt. Review the references together. Compare daylight, blue hour and night in the same composition.

Expand the [full village plan](../howto/cuckoo-clock-village/plan-template.md) with a measured palette, site plan, sightlines, wireframes, animation studies, texture catalogue, settings mockups, loading art and performance budget. Review the village independently of the deferred lighting work.

### After approval

Test the dew handoff and bridge crossing before detailing the village. Check the hour count at noon and midnight, quarter hours, resume and time jumps. Give resident count, flight, daily activities, fireflies, water and foliage independent live controls. Keep carried objects attached when motion pauses. Check dial clearance at both ends of the house-count range and throughout Journey.

Verify **Færy Garden** with the single character **æ** (U+00E6) in the packed menu font, Android picker, settings and loading title. Check saved settings, screensaver rotation and playback on physical devices.

## Phase 2 · Light glow (deferred)

Keep this proposal for a separate renderer review after the village is playable.

| Source | What the viewer should see |
|---|---|
| Carried lantern | A bright flame inside a soft amber halo. The handle and cage stay sharp. The halo follows the swing on every frame. |
| Cottage windows and mushrooms | A faint warm fringe along the panes and under the caps. Preserve the dark gaps between houses. |
| Fireflies and clock flowers | Tiny, individually timed lights. A firefly can pass in front of a leaf, disappear behind it and reappear without a flash. |
| Water | Broken streaks below the lantern. Animate the reflection separately so the streaks follow the ripples. |
| Wings and clock hands | Keep their fine edges legible even as a lantern passes behind them. |

### The lantern round · one minute at dusk

Start the study two minutes before an evening hour. The keeper has time to finish the errand and settle on the clock ledge before the flowers begin their count. Use the same flight, camera and sky for each lighting comparison.

| Elapsed | The keeper’s action | What to watch in the light |
|---|---|---|
| 0–10 s | Unhook the lantern, turn sideways through the root door and push off. | Fingers briefly cross the flame. The warm fringe follows the glass as the lantern swings behind the hand. |
| 10–20 s | Descend past a spray of leaves. Slow down as the boat keeper ducks under the rail. | A leaf masks part of the flame. The glow softens as less of the flame is visible. A nearby firefly keeps its own rhythm. |
| 20–30 s | Slip behind the near stone pier, then emerge under the arch. | When the pier completely hides the lantern, its halo disappears. A reflected streak can remain only where the water still has a clear path to the light. |
| 30–40 s | Skim the pond. A wingtip brushes the water and the keeper pulls up. | The lantern swings forward as the keeper brakes. Ripples break the reflected streak into shorter glints that drift apart. |
| 40–50 s | Land on the far porch. The resident lifts the little glass door so the keeper can light the wick. | Two distinct lights are visible for a moment. The porch lamp stays lit when the keeper flies away. |
| 50–60 s | Climb to the ledge below the dial and fold the wings. | The hands stay readable. The carried light settles with the lantern, and the porch remains a warm point across the stream. |

**Review from two distances.** In Still, follow the moving light all the way to the clock without losing sight of the porch it has lit. In Journey, watch the grip, the pendulum swing and the moment the wick catches. Repeat with glow disabled to check that the flame, porch state and choreography remain intact.

### Phase 2 prototype

1. **Check the existing renderer.** Trace the Morph glow input, emissive materials, depth and transparent drawing order. Identify which paths can already brighten the source and which can spread light beyond its silhouette.
2. **Prototype selective bloom on desktop GL.** Mark the emitting parts of a material with a mask and a live intensity. Collect only visible emission, downsample it, blur it at reduced resolution and add the result to the scene before menus and overlays. Test thin lantern bars and translucent wings separately. Keep the dial, sky and ordinary pale petals out of the emission pass.
3. **Compare a cheaper alternative.** Put a soft, depth-tested halo at each light. Compare both approaches during the identical bridge flight. Reject halos that shine through stone or vanish abruptly at a leaf edge. Keep the ordinary lit surface visible when glow is disabled or unavailable.
4. **Decide the scope of local lighting.** Bloom surrounds the bright source. A moving patch of amber on the faery’s palm, the underside of the bridge or the moss requires a separate lighting effect. Show these independently in the prototype.
5. **Verify each backend.** Review desktop GL first, then Android on Cast1 and Cast2, WebGL 2 and Metal. Follow the [shader HOWTO](../howto/shaders.md) for any material interface. Confirm the implementation and engine edits with Will before coding.

**Live comparisons** — Hold the camera, wall time and flight path fixed. Switch glow and local lighting independently. Vary halo radius, intensity, light count and bloom resolution. Record FPS over the same approach, occlusion and reappearance windows, with settings and captures. Check the busiest night view at twelve o’clock and bright daylight with glow off.
