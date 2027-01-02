# World Foundry 2.0 · Studies for playable features

**Plan for the playable gallery · 2 January 2027**

Give each of the **33 features in Features in action** a small World Foundry level. The **Baseline level** card uses the actual starter level. The other 32 have dedicated studies, including **Spotted ray** and **Three pines**. Each one should give a visitor something fun to try and a clear answer to “What just changed?”

The [73 regular demos](../release-2/demos.js) keep their own section and their own levels. The [release page](2026-12-31-world-foundry-2-release-page.md) shows 91 feature cards. The 58 without a playable study still open in the image viewer. If another feature becomes playable later, give it a study of its own.

## Local implementation · 2 January

All 36 studies have [source](../../wflevels/feature_studies/README.md), an independent standalone build and an engine capture. The [playable page](../release-2/README.md#playable-preview) stages **73 demos and 34 study cards** across 105 distinct levels. Embedded rendering has two examples. It downloads the selected study while enlarging the card. The [catalog](../release-2/play/studies.json) records the working controls and availability. The tables below preserve the original design ideas.

| Study | What runs now |
|---|---|
| [Soda fizz](../release-2/captures/studies/study_saturn.webp) | Steer the bubble shadow through three hoops, switch shadows off and inspect the lamp from the side. |
| [A thousand scales](../release-2/captures/studies/study_scales.webp) | Batching cuts 359 WebGL draws to 46 at 10,872 triangles. |
| [Lantern canyon](../release-2/captures/studies/study_canyon.webp) | Frustum culling cuts 312 draws to 104. |
| [Stained glass avenue](../release-2/captures/studies/study_avenue.webp) | Filtering cuts 128 lamp assignments to 44. All three fixed-view comparisons matched pixel for pixel at 960 × 540. These counts describe rendering work in that view. |
| Block stack and Kinetic bloom | Jolt simulates a ball knocking nine rounded cubes apart. The player shows six Palette choices beside the flower and follows changes made with Space. |
| [Ragdoll pile](../release-2/captures/studies/study_ragdoll_pile.webp) | Drop 1 to 160 jointed figures, let their muscles go, circle the pile. Ten run live on cast1. |
| The instant of impact and Bathysphere | The web player pauses and advances a single engine frame. The dive panel reads and writes the level’s depth mailbox. |
| Cabinet of wonders (disabled) and Unpacking the circus | The web host reads a real About record from the level and measures compressed bytes, download duration and time to first frame. The loading figures belong to this browser session. |
| [The flipbook](../release-2/play/study_flipbook.mp4) | The desktop engine recorded 381 H.264 frames at 960 × 540. Watch the 12.7-second recording alongside the web level. |

**Availability.** Remote lighthouse awaits a paired Android session. Spectrum garden appears in both sections. About sheets is disabled through the [release inventory](../release-2/sources.json), which also omits Cabinet of wonders from the staged player. The study source, artwork and catalog entry remain available.

## Jolt Physics · Block stack

The simulation runs inside the level since 2 January 2027. See [reusable physics](2027-01-02-jolt-interface.md), step A.

**Selected for the feature card.** Follow the [December 31 Blender concept](2026-12-31-world-foundry-2-card-artwork/jolt-physics.webp). Send the red ball from the left past three glowing rings into a three-by-three stack of rounded ivory, jade and brass cubes. Use a live WF capture of the impact for both cards.

1. Let the nine cubes settle against each other under gravity. Aim at the stack and fire a sphere by clicking or tapping. Support directional aim, fire and reset without a pointer.
2. Use Jolt to resolve contact, rotation, sliding and sleep. The blocks and the ball are [rigid actors](../../wflevels/feature_studies/README.md#block-stack), so the same IFF plays on desktop, web and TV. Keep the default character behavior of existing levels intact.
3. Verify a low hit, a high hit, a miss, repeated shots, reset and reopening the card. Capture the playable WF level without FPS. The updated level reuses the study_striker build target.

## Ragdoll Pile

**Built · 2 January.** [Results](2027-01-02-jolt-interface.md#step-c--ragdoll-pile). The camera has not been compared with the video, and there is no Pause button. Will asked for this as a study level, built on [reusable physics](2027-01-02-jolt-interface.md#recommended-scope--ragdoll-pile-as-the-second-user) in the engine. It reproduces Jolt’s [160 Ragdolls in a Pile](https://www.youtube.com/watch?v=pwyCW0yNKMA). The reference is the single pile featured in the [upstream gallery](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/Docs/Samples.md). Keep the [20 alternative concepts](2027-01-02-jolt-card-ideas.html) for future studies.

**What visitors see.** The cover catches the pile mid-collapse. Individual articulated figures are still falling above a dense layer of interlocked limbs. Opening the card starts a fresh drop in the engine. Match the reference camera, terrain silhouette, body shapes, shading and pacing. Let the pile settle. Give visitors Replay and Pause, with an optional free camera after the first run. Keep controls outside the recorded scene. Capture the final cover in WF with FPS off.

### Reusing a ragdoll in another level

**Step B of the [interface plan](2027-01-02-jolt-interface.md#step-b--ragdoll-actors), done on 2 January.** An artist picks a rig and an initial pose for an actor. A level designer can place that actor once or use it as a spawn template. The existing actor is the unit of ownership. Its 23 body parts in this example are internal to Jolt. A different rig can have a different number of parts.

| Where it belongs | Responsibility |
|---|---|
| Shared rig asset | Store the skeleton, collision shapes, mass distribution, joint limits, collision filters and mapping to visible parts once. Keep pose clips separately selectable. Compile the source assets offline with the pinned Jolt version. |
| Actor definition | Set Mobility to **Ragdoll**. The mesh file carries the rig and its poses, so the level format stays as it is. Start with authored placement, rotation and activation. Confirm how the root follows the solved pelvis and how a teleport moves the entire assembly. |
| Engine internals | Each instance gets its own bodies, constraints and collision group in the running level’s physics world. Share immutable assets. Read solved transforms after each physics step. Release all associated resources on actor removal, failed creation, replay and level exit. |
| Level script | Use ordinary actor placement, `spawn-template` and the existing `ALIVE` mailbox for removal. Keep the pile count, spacing, pose selection, release, camera and replay here. No new public scripting API is proposed. Document a concrete missing operation before considering one. |
| Level build | Declare rig, pose, terrain, converter and source dependencies in the manifest. Pack the selected data in the standalone IFF. Verify that changing a shared rig rebuilds its consumers and leaves unrelated levels untouched. |

**Reuse test.** Before scaling up, place a single figure in an independent room with a sloped floor. Spawn a second copy from the same template, remove only the first and verify that the second keeps moving. Remove the second, spawn again and unload. Check that body and constraint counts return to baseline. Repeat with a smaller rig to expose any hidden assumption about the human skeleton. Neither room needs a special engine path keyed to its level name.

### Establish the reference

The [vendored Jolt 5.5.0 archive](../../engine/vendor/jolt-physics-5.5.0.tar.gz) contains the code, terrain, ragdoll and pose files. Start from this pinned version. The gallery identifies the subject and count. The precise recording settings and camera still need visual comparison.

| Reference | How to use it |
|---|---|
| Featured video | Record the opening framing, release timing, first impacts, peak pileup, settling and final camera position at matching timestamps. Keep the separate sleeping visualization and powered-pose videos out of the main comparison. |
| [RigPileTest](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/Samples/Tests/Rig/RigPileTest.cpp) | Run the upstream sample with one pile per axis and 160 figures. Its release preset spreads 160 across a 4 × 4 grid. It uses four starting poses, random headings over half a turn, 0.6 m vertical spacing and pose motors. Start with Terrain1 and compare Terrain2. |
| [RagdollSinglePile](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/PerformanceTest/RagdollScene.h) | Also run the [single-pile benchmark](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/PerformanceTest/PerformanceTest.cpp) with Terrain2, pose 1, 0.4 m spacing, evenly stepped headings over one turn and motors enabled. Use it for repeatable measurements. |
| Chosen configuration | Compare both against the footage. Verify motor behavior separately because the gallery presents a distinct driven-pose example. Save the closest settings, initial transforms, timestep, camera path and reference frames. Record remaining differences, including any version drift. |

**Reference run · 2 January.** The upstream single-pile benchmark completed 600 discrete simulation steps with two threads. Its profiler reported dropped samples, so this run checks functionality only. The [offline converter](../../wftools/jolt_assets/README.md) restored the rig, all four poses and both terrain scenes in seven host tests. The rig contains 23 parts. Terrain2 has 457 bodies, giving 4,137 with the full pile. Terrain1 has 5,135, giving 8,815. Both totals exclude additional WF actors and headroom. WF loads the rig and poses since step B of the [physics plan](2027-01-02-jolt-interface.md). The level uses the part of Terrain2 within 30 m of the pile, simplified to 113 bodies.

### Build the study

1. **Prepare the assets.** Use the supplied physics shapes from `Human.tof`, the four `Human/dead_pose*.tof` files and the matching terrain collision scene. Preserve [Jolt’s license](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/LICENSE) and [asset notice](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/Assets/LICENSE). Draw the simulation geometry with WF materials. Check joint frames, scale, handedness and the conversion from the sample’s Y-up world into WF’s Z-up world exactly once. Verify a single figure against the upstream pose before adding more.
2. **Use ragdoll actors.** Place one figure and spawn the rest from it. Jolt moves them in the level’s own physics world and POSE draws each figure as a single mesh, so 160 figures are 160 actors. No browser-only module. Obtain explicit approval before editing engine code.
3. **Budget the full pile.** The [upstream count](https://github.com/jrouwe/JoltPhysics/blob/v5.5.0/Docs/PerformanceTest.md) is 160 × 23 = **3,680 moving bodies**. WF’s limit was **1,024 bodies total**; since step C the level sizes its own world. Account for the chosen terrain and leave room for other actors. Measure peak pairs, contact constraints and temporary memory during impact before sizing the level’s pools. Check browser memory and reset behavior. Keep unrelated levels at their current defaults.
4. **Package separately.** Register `study_ragdoll_pile` in the level manifest with the source archive, conversion tools, settings and artwork dependencies. Build a standalone IFF. Use the existing gallery player. Keep diagnostic settings for count, spacing, motors, sleep visualization and camera replay live in the same build. Recreate the pile when an initial condition changes. Identify any option that needs a world restart.
5. **Verify the stress test.** Exercise 1, 10, 40 and 160 figures on desktop and in the staged browser player. Compare matched views at release, impact and rest. Check body and constraint counts, visible separation at joints, pile height and footprint, time to settle and ten replay cycles without leaks. Compare the overall motion and distribution because individual impacts diverge. Record FPS over the moving camera route and the slowest repeatable collision interval with settings and measurement windows. [Timings on cast1](2027-01-02-jolt-interface.md#what-cast1-can-carry) rule out 160 figures at full speed. Accept 10 figures live on cast1 and 160 in labeled slow motion on the web.
6. **Record the test results.** Keep the captures and performance evidence with the test. Leave the block stack on the release page.

## Calculated shadows · Soda fizz

[Compare 20 replacement ideas](2027-01-02-calculated-shadow-ideas.html) · Move the lamp to preview the shadow arrangements. **08 Soda fizz** replaces Pocket Saturn in the gallery. The build target remains `study_saturn`.

A lamp shines through three brass hoops and a rising sphere. The sphere sits halfway between the light and the hoops, so its shadow travels twice as far relative to the lamp. Start with the bubble inside the middle ring. Let the automatic run show the path. Steering takes over horizontally while the bubble keeps rising. Turn shadows off to leave just the printed sign. Use the side camera to see how the projection works.

### Original prototype · Pocket Saturn

**Calculated shadows.** A little ringed planet hangs on the wall of a dark workshop. Slide a lamp sideways and the ring slips off. Line the two up again, then swing the camera around to see the trick. Four pieces of brass hang at different depths between a single lamp and the wall.

[Try the interactive shadow sketch](2027-01-02-feature-studies/pocket-saturn.html)

Drag the lamp slider, press **Align**, then switch **Shadows** off. This planning diagram projects the shapes from a point light. The final card will run the same experiment with [World Foundry lamps and blockers](../howto/lighting.md#lamps-in-a-place).

1. Frame the lit wall with the camera on the receiver side of the props, looking toward the wall. Start aligned. Hold for a beat, sweep the lamp far enough to separate the silhouettes, then ease it home. Any movement input takes control immediately.
2. Put a steeply tilted ring nearest the lamp, then a sphere, a capsule for the probe and a disc for the moon. That uses the room’s four blockers. Give each a matching visible prop. Keep the orbit lines on the wall separate from the shadows.
3. Bind left and right to lamp travel, **Action** to align and **View** to the side camera. Expose lamp position, sweep and shadows as live settings. Keep the lamp within its room. With shadows off the planet must vanish while the light pool and brass pieces remain.
4. Compare the authored setup in Blender and the running level at center and both extremes. Capture the aligned opening frame and the side view. Check the real blocker silhouettes and softness before choosing the final tilt and travel.

## What to borrow from the ray

[![The spotted ray lifting its wings above the seabed in World Foundry](2026-12-21-unified-animation/ray.png)](2026-12-21-unified-animation/ray.mp4)

[Watch the three-second swim cycle](2026-12-21-unified-animation/ray.mp4). The inner wing lifts first, the tip follows and a ripple runs off the trailing edge. One animal fills the frame. You can see where to look before you know what a weighted joint is. The [rigging study](2026-12-21-unified-animation.md) already does that well.

- **Show the effect on entry.** Compose a strong first frame at card size. Start a short repeatable action without making the visitor hunt through a scene. For an input study, show the target and the first instruction immediately.
- **Give the visitor one good verb.** Slide the lamp, fold a wing, drop a weight. Put a short hint next to the player. Support keyboard and touch where applicable. Let the visitor pause, compare and reset to the same camera, seed and phase.
- **Change one thing at a time.** Make each independent effect switchable through live level settings in the same build. Hold the other conditions steady. For optimizations the picture should stay the same, so show real work counts alongside it.
- **Let the engine do the work.** Share proven scripts, materials, exporters and build helpers. Author the subject, action and composition for each study. A new ID or camera angle on a regular demo does not qualify.

## The 35 studies

The names below are working titles. The **feature name** remains the card heading. Each row describes the moment a visitor should be able to reproduce. The controls and measurements are proposed until verified on the target runtime.

### Materials and surfaces · 8

| Feature | Study and level ID | What to try and what to look for |
|---|---|---|
| Impasto shading | **Painted tide** · `study_tide` | Rake a light across a curling wave made of thick, curved strokes. Turn relief off at the crest. The same painted marks stay in place while their glints disappear. |
| Cel shading | **Paper dragon** · `study_dragon` | Turn a folded dragon under a lamp. Step the shade bands across its cheeks while the pearl in its claws stays smoothly lit. Switch only the dragon’s material. |
| Watercolor wash | **Rain on rice paper** · `study_rain` | Pull the wash from dry to saturated on a branch of persimmons. Watch the pigment at the fruit edges against the paper. Hold the branch and lighting still. |
| Phong highlights | **Black pearl** · `study_pearl` | Steer a small light across a polished pearl in an open shell. Toggle its specular response and follow the bright spot across the curved surface. |
| Brushed metal | **Twin cymbals** · `study_cymbals` | Tilt two matching cymbals under one point lamp. Switch one from round to stretched highlights. The other remains a reference. |
| Translucent materials | **Glasswing** · `study_glasswing` | Fold tinted glass wings over a patterned tile. Vary opacity and inspect a single layer, the overlap and an uncovered stripe. Check both drawing orders as the wings cross. |
| Deformed surfaces | **Silver drum** · `study_drum` | Strike a taut metal membrane. Follow the moving highlight over the ripples. Freeze a crest and inspect the new face normals against the tilted surface. |
| Mipmapping | **Endless loom** · `study_loom` | Glide low along a receding woven runner. Toggle mipmapping and replay the glide. Watch the distant threads shimmer or settle while the nearest stitches stay legible. |

### Light and time · 6

| Feature | Study and level ID | What to try and what to look for |
|---|---|---|
| Calculated shadows | **Soda fizz** · `study_saturn` | Steer the bubble through the hoops. Turn the shadows off and look behind the sign. |
| Local lamps | **Firefly searchlight** · `study_firefly` | Aim a tiny lantern at rows of mushrooms. Narrow the cone to pick one out, then shorten its reach until the back row goes dark. |
| Strip lights | **Midnight garage** · `study_garage` | Stretch a point lamp into a long bar above a lacquered fender. Its reflection draws a long ribbon while the matte floor still receives light from the center. Keep the material fixed. |
| Ambient light from Blender | **Porcelain hollow** · `study_hollow` | Open the shaded folds of a curled porcelain fox with fill light. Toggle between zero and the exported Blender ambient value. Match the inner ear against the authored reference with the key fixed. |
| Key lighting | **Basalt giant** · `study_basalt` | Swing a directional light across a chiseled face. Watch the nose and eye sockets exchange light and shade. Two distant carvings respond in parallel at fixed ambient light. |
| Time of day | **The last ferry** · `study_ferry` | Scrub the Clocks preview hour on a miniature harbor through dusk and midnight. The sun falls and pier lights wake. Return to device time and confirm the system clock never changed. |

### Visibility and rendering cost · 4

| Feature | Study and level ID | What to try and what to look for |
|---|---|---|
| Backface culling | **Vanishing fan** · `study_fan` | Turn a fan of single-sided copper petals through half a turn. Each vanishes as its back faces you. A second fan with reverse faces stays visible. Pause and inspect the normal arrows. |
| Static mesh culling | **Lantern canyon** · `study_canyon` | Ride a bend between banks of lanterns. Freeze near the bend and toggle frustum culling. Groups outside the camera drop out of the submission count while the visible street stays intact. |
| Static mesh batching | **A thousand scales** · `study_scales` | Drift over a mosaic fish made of separate compatible opaque tiles. Toggle runtime OpenGL batching. The same visible triangles take fewer draw calls. Keep culling fixed. |
| Light filtering | **Stained glass avenue** · `study_avenue` | Track a row of shop windows with small, separated pools of light. Switch per-draw filtering. Compare the number of lamp assignments at the same view and check that no window loses illumination. |

### Motion and live objects · 6

| Feature | Study and level ID | What to try and what to look for |
|---|---|---|
| Skeletal rigging | **Spotted ray** · `pose_ray` | Keep the existing swim. Isolate the inner joint and the delayed tip, then restore camber and the trailing wave independently. Scrub one stroke. |
| Per-object scale | **Three pines** · `scalecard` | Resize the center pine from 0.5× to 1.5× in real time. Compare it with fixed 0.6× and 1.5× instances of the same mesh. Show the zForth mailbox writes and update the argument as the tree grows. |
| Particle effects | **Snow globe** · `study_flurry` | Reverse the wind over a tiny red funicular. Isolate one of eight groups of 70 flakes, then bring back the other speeds and sway. Repeat with the same seed. |
| Jolt Physics | **Block stack** | Aim and fire a ball at nine cubes arranged in three rows. Reset the stack to try a different impact. |
| Spawn templates | **Clockwork hatchery** · `study_hatchery` | Tap an empty egg cup to hatch a walking tin chick. Change the shell and hatch another. Each call to `spawn-template` creates a new actor while earlier chicks keep walking. |
| Live level settings | **Kinetic bloom** · `study_bloom` | Use the browser’s Level settings panel to set the real Palette property. The director consumes a one-based request in mailbox 730 and reports the current value in 731. Space cycles the palette and Down resets it. This study exposes one field from the Tulip sheet. |

### Playing, authoring and host controls · 10

These studies need the feature’s actual environment. Check each host before promising browser playback. For example, the phone study needs a TV session and a connected phone. A keyboard moving the same object would prove very little.

| Feature | Study and level ID | What to try and what to look for |
|---|---|---|
| Browser player | **Sky courier** · `study_courier` | Fly a small glider through three mail hoops. Swap keyboard for the browser joystick, change camera and enter fullscreen without losing the current hoop. |
| Touch controls | **Thumb harbor** · `study_tug` | Steer a tug into a striped berth with the actual touch pad. Lift a finger to stop turning. Open settings by touch, return and check that no input sticks. |
| Phone controller | **Remote lighthouse** · `study_beacon` | Scan the TV’s QR code on a phone. Aim the beam and apply a flash pattern. Check the TV, then reconnect and read the same setting back. |
| Audio-reactive screensavers | **Spectrum garden** · `study_reeds` | Each of eight luminous reeds bends to a separate Homeboard frequency band on Android. Feed isolated test tones, sweep the bands, then stop playback and watch the reeds settle. |
| Frame stepping | **The instant of impact** · `study_impact` | Pause a pendulum just before it strikes a row of tiles. Step with the actual debugger transport to find first contact, then resume. Check exactly one simulation frame advances per step. |
| Embedded rendering | [**Face to face**](../release-2/captures/studies/study_pair.webp) · `study_pair` | Watch one star from opposite sides of a room. Swap Pepe’s and Ember’s views, pause the star or move it by hand. |
| Embedded rendering | **Bathysphere** · `study_depth` | Pilot a sub past a wreck in a host panel. Its depth and heading instruments follow the engine view. Resize the panel while diving and keep the live session. |
| About sheets (disabled) | **Cabinet of wonders** · `study_cabinet` | Rotate a little wind-up fossil. Open the app’s About sheet to read its specimen label and credits. Close it and return to the same specimen. |
| Loading progress | **Unpacking the circus** · `study_circus` | Cold-load a detailed carousel in Clocks. Follow real loader events to the first spin. Repeat warm and allow quick loads to finish immediately. No added waits. |
| Baseline level | **World Foundry baseline** · `baseline` | Open the [starter level](../../wflevels/baseline/README.md) itself. Move around its labeled grid and compare the player with the unit cube and ruler. First footprint is disabled in the catalog. |
| Video capture | **The flipbook** · `study_flipbook` | Record a ribbon looping through a numbered wheel with the native capture tool. Play the resulting MPEG-4 beside the same run and compare successive marks for skips. |

## Build order

| Phase | Work | Ready to move on when |
|---|---|---|
| 1 · Prove the idea | Build **Pocket Saturn** end to end, then **Vanishing fan** and **A thousand scales**. Bring the ray and pines into the same build process. | One light trick, one visible geometry rule and one invisible optimization each work on their intended renderer. All five have reproducible builds and matching covers. |
| 2 · Complete the visual set | Build the remaining 19 studies from the first four tables in small groups. Start with **Snow globe**, **Clockwork hatchery** and **Painted tide**. | All 24 can be repeated from a known starting state. Review each at card size, in motion and in the comparison state. |
| 3 · Demonstrate the host | During phase 1, check which hosts support the ten experiences in the last table. Build the levels with the required player, app or tool and package the verified experience for each. | Each of the ten shows the actual feature on a named host. Document any missing engine capability separately. |
| 4 · Review the gallery | Test all enabled routes and recordings locally, then stage the private preview for review. | Every published study identifies its feature, opens its own scene or labeled recording and returns to the same card. |

### How to judge the first three

- **Soda fizz** must show three hollow rings and one solid bubble. Check automatic alignment, manual steering in both directions, the side view and shadow switching. The printed soda artwork stays visible throughout.
- **Vanishing fan** uses offset petal angles so the pieces disappear in sequence. In the comparison fan, explicitly author the reverse triangles. Attach the arrows independently so they stay visible when a petal vanishes. Pause at front, edge and back. Both fans should go edge-on together. Only the single-sided one should stay invisible from behind.
- **A thousand scales** needs separate static meshes, compatible materials and a repeatable camera move. Inspect the GL submissions before adding decoration. With the [runtime batching switch](2026-12-22-static-mesh-culling-and-batching.md) on, confirm fewer draws at equal visible triangle count and compare matched images. Report measured counts for the current view. Never animate an invented meter.

For [light filtering](2026-12-24-faery-garden-light-filter-validation.md) and culling, collect the relevant work counts separately. If a browser lacks the renderer or counters, show a labeled comparison from the measured build. For performance claims, lead with FPS over time along the same moving route in both orders. Record the settings, seed, warm-up, resolution, sample windows, slowest repeatable stretch and spikes alongside the full run.

## From a study to a card

### Build each level independently

1. Put the new scenes under `wflevels/` with their own Blender source or generator, director, level settings and short build and play instructions. Reuse the [ray generator](../../tests/fixtures/pose_ray/generate.py) and [scale generator](2026-12-31-world-foundry-2-card-artwork/scale.py) without changing the regression fixtures’ expected output. Generate separate interactive variants where needed.
2. Give each study an optional producer in the [level build manifest](../../wflevels/build-levels.json). Track scripts, art, exported settings and tool inputs. Build its own `<id>-standalone.iff` in isolation. A second build with unchanged inputs should do no work. Changing one study should rebuild only its affected outputs and media. Keep these studies out of ordinary game menus and unrelated `cd.iff` packages.
3. Use existing features such as [template spawning](2026-06-13-spawn-template-forth-primitive.md), [mipmapping](2026-12-06-production-mipmapping.md) and the [Homeboard receiver](../howto/audio-reactive-screensavers.md). Check renderer support, controls and diagnostics before final art. If an engine change is needed, describe the missing capability and obtain separate approval. Continue the other studies independently.

### Keep demos and studies separate

The [January 1 deployment](2027-01-01-release-card-to-live-level.md) points 32 feature cards at 22 ordinary demos. Two feature cards already open dedicated scenes. Replace the demo links as a group when switching to the new catalog. Keep unfinished studies out of the playable set until each passes review. The regular demos, including Robot lineup and Impasto study, remain independently playable.

- Add a study manifest beside [the player](../release-2/play/launch.js) with one entry per feature. Record a stable feature key, unique study ID, title, short instruction, build target, required host, evidence, poster key and availability. Use an explicit feature key in [the catalog](../release-2/features.js) so changing an image filename cannot change the level. Keep the shrimp study separate. Baseline alone shares its demo ID and standalone IFF.
- Generate the launch data in [staging](../release-2/play/stage.mjs) from this manifest and the build outputs. Remove the hand-maintained demo substitutions and the two special cases for fixture files. Keep each new web study in its own compressed, content-addressed file. Fetch only the selected study while the rows open.
- Separate availability from [card visibility](../release-2/visibility.js). **Play** requires the complete interaction in the web build. **Watch on Android** or **Watch desktop capture** opens a recording from the real study on that host. Name the source platform explicitly. Pending studies offer no launch. A failed load offers retry, the screenshot and return to the grid. Never substitute a regular level.
- Keep **Demos** and **Features in action** on the separate playable page with independent counts. Keep one condo walkthrough, preserve disabled entries in JSON and leave search, filters and the PILOT demo link intact. A study gets one feature card and no duplicate entry in Demos.

### Match the picture to the experience

Keep the approved explanatory diagrams, especially **Backface culling**. Give each study a separate opening capture from the actual engine. When a diagram card expands, fade to that capture during the [existing transition](2027-01-01-release-card-to-live-level.md#how-the-deployed-transition-works). Match camera, lighting, pose and aspect ratio at the handoff. Reveal the canvas after the first drawn frame and the end of the move.

Track each capture or recording in [the media sources](../release-2/sources.json) against its level inputs, build recipe, renderer, settings and capture recipe. Use separate keys for the diagram, study poster and ordinary demo cover. Run [the media check](../release-2/media.py) after changing any input. Review the alternate Engine view, captions and instructions for stale references to the previous demo. Keep FPS in internal evidence and remove it from publication artwork.

## Acceptance checklist

**Local review of `7fcb2fb99`.** Chrome opened all 32 web studies. The [browser check](../release-2/play/check.py) verified the running clock and action labels on each. Use `--studies` for the full set and `--mobile` for a 390 × 844 touch viewport. The preview dry run staged 364 assets, including 234 images. All 12 tests for the preview worker passed with test credentials. This review did not publish a new version.

- [x] Reconcile all 34 titles against the [current feature inventory](../release-2/features.js). In the [gallery tests](../../tests/test_release_gallery.py), replace the expectations that launch Q*bert, Lunar South Pole and Robot lineup with checks for unique study IDs, no overlap with demo IDs and no duplicate level payloads. Reject missing builds or media for published entries.
- [x] Update the [browser check](../release-2/play/check.py) to derive playable targets from approved web entries plus the 72 demos. Check recordings separately. Verify the feature’s interaction and reset as well as the first frame. Keep player code and levels off the 92-card release page.
- [x] Check desktop Chrome and mobile emulation. Painted tide, Lantern canyon and The flipbook opened and returned to their original scroll positions with focus restored. A quick tap changed the glider’s camera and its view survived rotation. Keyboard, reduced motion, failed download, retry, cancellation, browser Back and filter restoration passed.
- [ ] Review the transition and input on a physical phone.
- [ ] For host studies, keep a short recording with the input, result and platform visible. Test phone reconnect, actual measured loading, the exported video and a real embedded session. Use coordinated TV sessions for Android checks. Verify both private pages and every new asset remain behind the existing password.
