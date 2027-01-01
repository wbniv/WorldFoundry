# Crab Tanks · Eight water meters for Max

**Implemented 31 December 2026 · Verified 1 January 2027**

## Verification results

| Check | Result | Evidence |
|---|---|---|
| Water and crab motion | PASS | The [native checks](../../wflevels/crab_tanks/README.md#reproduce-the-checks) covered all eight solo bands, mixed and full levels, release, reduced motion and both detail settings. Each crab kept its offset from its moving waterline. |
| Blender and native views | PASS | [Six matched views and the lighting controls](../diagnostics/2027-01-01-crab-tanks/verification/README.md) show the Fiddler clearing the rim and all eight bases lighting the floor. |
| Homeboard picker | Verified by screenshots and traces | [Both TV walkthroughs](../diagnostics/2027-01-01-crab-tanks/verification/picker.md) preserved the saved choice across pause, disconnect, return and reduced-motion reconnect. Both jobs flagged older crashes from other processes. |
| Playback and lighting | PASS | [Local playback on Cast1](../diagnostics/2026-12-31-crab-tanks/README.md#local-playback-on-cast1) showed individual rises and returns to rest. Will confirmed playback on Cast2. The native checks also verified Point power and reflection selection. |
| Unattended activation | PASS | [Android started the Dream on Cast1](../diagnostics/2026-12-31-crab-tanks/README.md#unattended-android-dream-on-cast1). The original WF Clocks selection and idle settings were restored. |
| Performance and gallery | PASS | [Moving and fixed camera comparisons](../diagnostics/2027-01-01-crab-tanks/README.md) recorded 29.96 FPS on Cast1 and 30.06 FPS on Cast2 with the lighter meshes and moving camera. The gallery checks verified all 195 images. |
| Tablet performance | PASS | The [Lenovo Tab P11 Pro replay](../diagnostics/2027-01-01-crab-tanks/tablet/README.md) averaged 60.79 FPS over 535 seconds. The lowest five-second window reached 58.8 FPS and returned to 60.8 FPS on repeat. |
| Phone and live decoding | PASS | The [Pixel replay](../diagnostics/2027-01-01-crab-tanks/pixel/README.md) averaged 119.95 rendered FPS. The [Lenovo during MP3 playback](../diagnostics/2027-01-01-crab-tanks/tablet/live/README.md) averaged 60.75 rendered FPS. |
| Android release and framing | PASS | [Four matching installations and the physical Lenovo capture](../diagnostics/2027-01-01-crab-tanks/README.md#verified-android-installations) complete the rollout. The [Pixel landscape capture](../diagnostics/2026-12-31-crab-tanks/README.md#mobile-framing) predates the mesh optimization. |

The design below predates implementation. The verification links above distinguish measured results from proposed checks.

## Original design

[Compare full and light crab detail on both Chromecasts](../diagnostics/2027-01-01-crab-tanks/README.md).

[Android deployment, screenshots and Cast1 baseline](../diagnostics/2026-12-31-crab-tanks/README.md)

[Play the silent mockup, sweep the bands and adjust the water by hand](2026-12-31-crab-tanks/index.html)

![A front view of eight illuminated towers. Each crab floats on its own waterline.](2026-12-31-crab-tanks/tanks.png)

*Concept illustration from the interactive study. The finished level will use the rigged World Foundry crabs. The mockup generates sample levels locally and never listens to the room.*

Imagine a kick drum lifting a column of ruby water on the far left. A cymbal sends the pink tank on the right almost to the rim. In the pause between them the water falls, exposing little lines of light on the glass. **Each crab rides the top of its own water column.** Its eyes and claws stay above the surface and the tips of its legs trail in the water. The eight crabs trace the sound across the screen. Eight fixed lights illuminate the bases. A narrow highlight travels with each crab.

## Keep Sound Check’s order

Keep the eight equal columns of Homeboard’s `SoundCheckActivity`. Give every band a permanent resident from [Crab Choir’s cast](../../wflevels/crab_choir/level.py). The third and sixth are two fiddler models. One has a huge display claw and the other has a matching pair of small claws. Both appear in Sound Check as Fiddler. Never shuffle them between launches.

| Band in Hz | Model | Water | Gesture on a rise |
|---|---|---|---|
| 32–70 | Red · Christmas Island | Ruby | Open both claws as the water lifts the shell |
| 70–150 | Spider · Japanese spider crab | Tangerine | Unfold the long legs slightly |
| 150–330 | Fiddler | Gold | Raise the large claw |
| 330–710 | Ghost | Mint | Look up on tall eyestalks |
| 710–1,550 | Decorator | Turquoise | Turn the leafy shell |
| 1,550–3,350 | Female · fiddler | Sky blue | Alternate the small claws |
| 3,350–7,300 | Blue | Violet | Fan the rear paddles |
| 7,300–16,000 | Bubbler · sand bubbler | Rose | Flick both tips over a few bubbles |

Use the existing [Crabs model factory](../../wflevels/crabs/generate.py), bind and export helpers. Reuse Choir’s bone-name conventions, clear the Blue paddle channels before the next rig, and fit **each animated pose** inside 0.90 m width, with the highest claw at most 0.50 m above its waterline. Give each rig a fixed vertical offset from its pivot to the point where its lower shell meets the water. Make a separate sizing pass for Spider. One principal per tank gives eight visible actors at every volume. Leave Choir’s extra singers, stage layout and threshold joins in Choir.

## Make the water the instrument

![Dimensioned front and top views with a diagram showing the water responding to a single input pulse](2026-12-31-crab-tanks/section.svg)

Start with **1 × 1 m square footprints, 4.50 m of clear height and 0.25 m gaps**. The row spans 9.75 m. Give the fixed camera a slight view down into the glass and frame the whole row inside the TV safe area. Keep all eight sills on a shared baseline. Try a centred letterboxed row first on portrait displays. Keep text, sliders and frequency labels in the study and debug tools.

For normalized level `u`, set the water height to **1.20 + 2.70 × u metres**. The crabs settle at 1.20 m in silence, ride at 2.55 m on a half signal and rise to 3.90 m at full signal. Leave 60 cm above the highest waterline so even the tallest claw clears the rim by 10 cm. Give each surface a narrow bright edge, a faint top face and a few short graduation marks on the side rail. Make the height legible in greyscale. The crab’s own shell colours should survive the tint.

1. Author a one-metre fill mesh with the pivot on its floor. Drive Z scale from the water height. Compute the surface Z once per tick. Move the horizontal cap and the crab root together using that value and the rig’s constant offset. Apply smoothing once, before splitting the signal. Keep small claw gestures local to the bones so the crab never hangs above a falling wave or sinks on an attack. Use the [pond’s scale and position writes](../../wflevels/bamboo_tipper_pond/generate.py) as the reference. Verify pivot preservation after export.
2. Draw one tinted layer behind the crab. Keep opaque rails and thin highlights in front. Limit transparency to the water edge and local accents. Look for rear faces drawing over the shell, double edges, gaps below the fill and incorrect ordering at half height.

## Give each tank its own light

![The same Decorator crab at the same water level with six lighting combinations](2026-12-31-crab-tanks/lighting.png)

*Browser study at 74% level. The first three views isolate the base effects. The last two add one optional effect each to the fourth view.*

[Try the light switches in the study](2026-12-31-crab-tanks/index.html). Pause on a mixed chord, then toggle **Sills**, **Point lights**, **Surface light** and **Bloom** separately. Turn on **Rising pulse** and **Reflection** and run **Solo sweep**. The browser approximates these effects in Canvas. The implementation below uses the existing [scene lighting system](../howto/lighting.md#follow-one-frame).

**Start with one coloured Point per base, an emitting strip at the sill and a thin emitting lip at the surface.** Only the lip travels with the crab. Let the eye follow the two bright ends of each water column. Leave the middle dark enough to read the height from across the room.

| Layer | What the viewer sees | How it runs |
|---|---|---|
| Sill | A thin line of light remains on in silence | Separate emitting material on each plinth. Scale its brightness from 0.40 at rest to 1.00 at full level. |
| Point light | Colour pools on the floor and catches the bottom corners of the frame | Put a shadowless secondary Point just above the front of each sill. Start with 0.70 m reach and power scale 0.20–1.00. Adjust in Blender against the 1.25 m centre spacing. |
| Surface light | A fine line catches both rails and outlines the wet legs | Use an emitting edge and two short end highlights on the moving cap. Drive their emission gently with height. Leave the crab’s eyes and claws sharp. |
| Bloom | A soft fringe around the sill and surface highlights | Select emission-only bloom. Start with low intensity and one blur level. Keep **Scene bloom** off and exposure fixed. Inspect the isolated emission and blur views before increasing radius. |
| Rising pulse · optional | A short band of light travels up the water after a strong attack | Move a feathered emitting strip behind the fill. Trigger on a rising crossing of 45%, allow one pulse per tank, fade it over 0.55 seconds and clamp the top to the moving waterline. Suppress it in reduced motion. |
| Reflection · optional | A pale glint catches the leading tank’s waterline | Use one shadowless primary Point and horizontal water caps. The browser draws a stylized glint. |

The engine has two distinct limits. Lamp lights share the directional slots. The [Point collection loop](../../wfsource/source/game/level.cc) and [renderer view data](../../wfsource/source/gfx/renderer_backend.hp) provide **one primary Point plus eight secondary Points**. Keep Primary light off and Light blocker unset on all eight. Leave the primary off by default.

### Follow the strongest band

1. Choose the highest smoothed band above or equal to 45%. For an initial tie, prefer the lowest frequency. Give it 180 ms in the lead before switching on the glint.
2. Keep the current leader through ties. Switch only after a challenger holds a lead of at least 12 percentage points for 180 ms. Reset the timer when the lead breaks. Release below 20%. Clear the selection for reduced motion and silence.
3. Put the primary just above the leading water surface. Give each horizontal cap the `WATR` material. Enable **Receive local light** on the leading cap alone. The [renderer](../../wfsource/source/gfx/glpipeline/backend_modern.cc) can show a reflection beyond the Point’s range. Keep the eight plinth lights independent of this choice.
4. Freeze two adjacent bands at 72%. Raise the second to 83%, then 90%. Capture the tie, the narrow lead, the handoff and the release. Verify that no glint jumps to a neighbour or stays lit after the surface falls. Compare the grazing angle against the gameplay camera before accepting the effect.

The [original crab exporter](../../wflevels/crabs/generate.py) marks the shared material prelit and bakes vertex colour. Preserve that look on the shells. Use dedicated light-receiving materials on the plinth, floor and lower rails. Compare spill with **Receive local light** off and on. If the moving shell needs extra definition, test a small highlight mesh bound to the shell before changing the shared crab material. Match the native Blender Point power and custom distance, preview the emissive strips and compare the falloff in a paired screenshot.

Reuse the [scripted controls](../reference/scripted-light-controls.md) on named actors. Here the Director has already applied the live switches and reduced-motion policy to the per-band scales.

```forth
: red-light ( -- )
  RED_SILL_LEVEL read-mailbox INDEXOF_EMISSION_SCALE RED_SILL write-actor-mailbox
  RED_SPILL_LEVEL read-mailbox INDEXOF_POINT_POWER_SCALE RED_POINT write-actor-mailbox
  RED_EDGE_LEVEL read-mailbox INDEXOF_EMISSION_SCALE RED_EDGE write-actor-mailbox ;
```

Zero the Point scale to remove its pool while retaining the visible strip. Zero the strip scale for the opposite comparison. Use the existing LevelRenderSettings lighting group for shared bloom controls. Keep colour fixed per band, avoid global brightness swings and use steady light scales in reduced motion. Test the eight active Points on cast1 before committing to bloom quality. If direct lighting is too costly, compare the same scene with local floor patches and emitting sills alone.

## From a sample to the waterline

```text
Homeboard local playback
   ↓  CrabBands, eight display levels
CrabChoirSession  →  CHOIR_V1  →  ChoirActivity
                                     ↓  game thread
                         eight targets + reduced motion
                                     ↓
                         one envelope per tank
                            ├─ fill, surface and crab height
                            ├─ pool of light
                            └─ claw pose and bubbles
```

Follow the [audio companion guide](../howto/audio-reactive-screensavers.md). Keep a single outstanding request and use the freshest reply. Read the original eight bands in order, independent of Signal Cathedral’s wall controls. Keep the host’s clamp, invalid-sample handling and 300 ms expiry. No microphone permission or new audio transport is needed.

**An ordinary Android Dream or standalone launch starts quiet.** Homeboard supplies live levels when it explicitly starts the companion with a session for local playback. In quiet mode let all eight crabs float on the resting waterlines. If updates stop, drain smoothly to that same view. A connected session reporting silence should look identical. Don’t invent music pulses during idle.

Start with the [Choir Director’s follow word](../../wflevels/crab_choir/choir.fth). For each band, choose attack when the target exceeds the envelope and release otherwise. Each tick closes a fraction `min(1, dt × rate)` of the gap, with elapsed seconds capped at 0.055. Try rates of 12 per second up and 4 per second down. Keep a small ripple local to the edge. Reserve any input marker for the diagnostic build.

Generate the mailbox constants from the band table once. Name inputs `BAND_RED` through `BAND_BUBBLER` for host slots 600–607 and `REDUCED_MOTION` for 608. Give each envelope and each actor a separate name. The proposed Forth for one tank shares the same surface position between water and crab

```forth
: red-water ( -- )
  RED_LEVEL read-mailbox WATER_TRAVEL * QUIET_DEPTH +
  dup INDEXOF_Z_SCALE RED_FILL write-actor-mailbox
  SILL_Z + dup INDEXOF_Z_POS RED_SURFACE write-actor-mailbox
  dup INDEXOF_Z_POS RED_EDGE write-actor-mailbox
  RED_PIVOT_OFFSET + INDEXOF_Z_POS RED_CRAB write-actor-mailbox ;
```

Keep `WATER_TRAVEL`, `QUIET_DEPTH` and `SILL_Z` in the level’s dimensions table. Convert the local surface height to world coordinates once. Check the first and last bands with single impulses to catch a misplaced slot.

## Build and verify in four commits

### 1 · Prove one tank, then fill the row

Build `wflevels/crab_tanks/` beside [Crab Choir](../../wflevels/crab_choir/README.md). Export one tank with the full Fiddler pose range. Add the remaining seven after the cap, claws and base read clearly at couch distance. Use a single band table to generate the model assignments, test labels and named Forth bindings. Make the generator depend on its local geometry, materials, Forth source, shared rig factory, imported pose helpers, exporter and settings schema. Change one shared input and prove that the next build regenerates the level. Check that a second unchanged build skips it.

**Screenshots** · Save matching Blender and native front and oblique views at zero, half and full. Name the pairs `fiddler-{quiet,half,full}-{front,side}`. Compare the floor pivot, claw clearance, top surface and coloured footprint. Add `row-quiet.png` and `row-full.png` with all eight actors visible.

### 2 · Make playback and lighting testable

Create a desktop bridge check like [Choir’s](../../wflevels/crab_choir/check.py). Feed silence, eight single-band holds, an alternating high/low pattern, all high, a short pulse, then a lost session. Record targets, envelopes, surface Z, crab root Z and base scale at the same ticks. On every frame of attack and release require the crab root minus its pivot offset to match the surface within 1 cm. Repeat with crab gestures off and reduced motion on. After settling, require each surface within 2 cm of the formula and adjacent quiet surfaces within 2 cm of the rest line. Check the host’s expiry separately from the visual release. Play the same trace at different frame rates.

| Live level setting | Proposed default | How to compare |
|---|---|---|
| Response | Quick rise, gentle fall | Slow, normal and fast presets. Reduced motion always wins |
| Water surface | On | Hold height and toggle ripple detail |
| Crab motion | On | Disable claw and leg gestures only. The shell always travels with the surface |
| Sills, Point lights and Surface light | On | Switch each layer independently without affecting the waterline |
| Bloom | Low | Compare off and on with the same point powers and exposure |
| Rising pulse | Off | Compare with a single travelling accent on each strong rise |
| Reflection | Off | Test leadership, ties and release with all base lights enabled |
| Bubbles | Sparse | Compare off, sparse and full inside the current water bounds |
| Camera | Fixed | Diagnostic orbit checks corners, side walls and sorting |
| Show framerate | Off | Turn on for internal measurements |

Reduced motion keeps the camera fixed, removes rocking, ripples, reflection, pulses and travelling bubbles, slows both rates to 3 per second and holds the base light steady. Both crab and surface still rise and fall together. Start with the existing settings mechanism and mailbox operations. Any engine change needs a separate discussion.

**Screenshots** · Store `solo-01.png` through `solo-08.png`, `alternating.png`, a three-frame strip of the Fiddler rising, cresting and falling with its surface, a matched `lights-off.png` and `lights-on.png` pair, `reduced.png` and `expired.png`. For lighting, freeze the alternating pattern and capture sills alone, Point spill alone, surface light alone, all three with bloom off, and all three with bloom on. Check the dark gaps and look for a missing eighth light or a capacity warning. Assemble a labelled contact sheet. Check that each isolated pulse moves exactly one tank and one crab.

### 3 · Connect Homeboard and package the Dream

* Give the Android flavor `crabtanks` its own package `org.worldfoundry.game.crabtanks`, level manifest, generated asset directory, packed `cd.iff`, Dream metadata, launcher icon and TV banner. Follow [Signal Cathedral’s manifest](../../android/screensaver/src/cathedral/AndroidManifest.xml). Reuse Choir’s Java source set, exact `ChoirActivity` class and `ChoirDreamService`. Keep the debug strip scoped to Choir.
* Register the flavor in Gradle, the build task, icon generator, package checks and device test registry. Check a clean release build and prove the APK contains the newly generated standalone bytes. Keep the app independent of the Clocks and Aquarium bundles.
* In the sibling Homeboard checkout, add the exact package and activity pair to `CrabChoirSession.supports`. Cover accepted and rejected pairs in `AudioCompanionTest`. Check picker discovery, Preview, return, disconnect, reconnect and reduced motion. Install both builds before judging the live response. Keep the existing Sound Check and Choir entries working.

**Screenshots** · Capture the Homeboard picker, a locally playing Preview during a bass passage, the same view paused, and a plain Android Dream without a session. Verify the saved choice before and after Preview. Use the coordinator on cast1 and cast2. Archive the installed hashes and evidence with the captures.

### 4 · Measure the busiest scene and publish the evidence

Use one frozen APK per comparison. Replay the same 60-second trace twice on each TV. Run 10 seconds of silence, 16 seconds sweeping one band every two seconds, 24 seconds of alternating bursts with all eight crabs active, then 10 seconds of decay. Record FPS over time at the fixed gameplay view and on a repeatable moving inspection path. Identify the worst repeatable stretch and spikes, then replay that interval with one setting changed. Report both the full run and the slowest interval. Target a sustained 30 FPS on cast1. If needed, reduce overlapping translucent surfaces and bubbles first. Preserve all eight independent waterlines and lit bases.

**Screenshots** · Save the worst moving view and the matching frame after each change with FPS shown. Recheck the fixed front view at TV resolution and on a narrow display. Store the trace, settings, images and results under `docs/diagnostics/crab-tanks/`. Link them from the level README, the [audio guide](../howto/audio-reactive-screensavers.md) and this plan.

Finish with a clean, HUD-free native capture of a mixed chord. Update the release gallery catalog, source recipe, input hashes, thumbnail and lock together. Check the gallery at card and enlarged sizes. Run the existing Crabs, Choir, Cathedral, APK and gallery tests alongside the new tests. Confirm that the release card shows the shipped level.
