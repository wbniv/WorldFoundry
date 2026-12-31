# Crab Tanks · Eight water meters for Max

**Design proposal · 31 December 2026 · WF Crab Tanks**

[Play the silent mockup, sweep the bands and adjust the water by hand](2026-12-31-crab-tanks/index.html)

![A front view of eight illuminated towers. Each crab floats on its own waterline.](2026-12-31-crab-tanks/tanks.png)

*Concept illustration from the interactive study. The finished level will use the rigged World Foundry crabs. The mockup generates sample levels locally and never listens to the room.*

Imagine a kick drum lifting a column of ruby water on the far left. A cymbal sends the pink tank on the right almost to the rim. In the pause between them the water falls, exposing little lines of light on the glass. **Each crab rides the top of its own water column.** Its eyes and claws stay above the surface and the tips of its legs trail in the water. The eight crabs trace the sound across the screen. The lights stay at the bottom.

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
3. Fit a **prelit strip** into every square base. Give it a matching vertical falloff on the back panel and a soft elliptical patch on the dark floor. Keep a constant pilot glow. Drive the size of a second, feathered accent from the same smoothed level. Stop it before the adjacent plinth. Test without a full-screen bloom pass.
4. Use a dim ambient light and a shared key for shell relief. [A Lamp occupies one of three room light slots](../howto/lighting.md). Eight independently coloured pools therefore come from the authored surfaces. Compare one short-reach, shadowless fill Lamp across the centre pair only as a diagnostic. Drop it if the row looks uneven. In Blender, preview the emissive mesh, falloff and shell lighting at quiet, half and full. Document any runtime differences in the comparison sheet.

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
| Base lights | On | Toggle the luminous sills, spill and accents as one group |
| Bubbles | Sparse | Compare off, sparse and full inside the current water bounds |
| Camera | Fixed | Diagnostic orbit checks corners, side walls and sorting |
| Show framerate | Off | Turn on for internal measurements |

Reduced motion keeps the camera fixed, removes rocking, ripples and travelling bubbles, slows both rates to 3 per second and holds the base light steady. Both crab and surface still rise and fall together. Start with the existing settings mechanism and mailbox operations. Any engine change needs a separate discussion.

**Screenshots** · Store `solo-01.png` through `solo-08.png`, `alternating.png`, a three-frame strip of the Fiddler rising, cresting and falling with its surface, a matched `lights-off.png` and `lights-on.png` pair, `reduced.png` and `expired.png`. Assemble a labelled contact sheet. Check that each isolated pulse moves exactly one tank and one crab.

### 3 · Connect Homeboard and package the Dream

* Give the Android flavor `crabtanks` its own package `org.worldfoundry.game.crabtanks`, level manifest, generated asset directory, packed `cd.iff`, Dream metadata, launcher icon and TV banner. Follow [Signal Cathedral’s manifest](../../android/screensaver/src/cathedral/AndroidManifest.xml). Reuse Choir’s Java source set, exact `ChoirActivity` class and `ChoirDreamService`. Keep the debug strip scoped to Choir.
* Register the flavor in Gradle, the build task, icon generator, package checks and device test registry. Check a clean release build and prove the APK contains the newly generated standalone bytes. Keep the app independent of the Clocks and Aquarium bundles.
* In the sibling Homeboard checkout, add the exact package and activity pair to `CrabChoirSession.supports`. Cover accepted and rejected pairs in `AudioCompanionTest`. Check picker discovery, Preview, return, disconnect, reconnect and reduced motion. Install both builds before judging the live response. Keep the existing Sound Check and Choir entries working.

**Screenshots** · Capture the Homeboard picker, a locally playing Preview during a bass passage, the same view paused, and a plain Android Dream without a session. Verify the saved choice before and after Preview. Use the coordinator on cast1 and cast2. Archive the installed hashes and evidence with the captures.

### 4 · Measure the busiest scene and publish the evidence

Use one frozen APK per comparison. Replay the same 60-second trace twice on each TV. Run 10 seconds of silence, 16 seconds sweeping one band every two seconds, 24 seconds of alternating bursts with all eight crabs active, then 10 seconds of decay. Record FPS over time at the fixed gameplay view and on a repeatable moving inspection path. Identify the worst repeatable stretch and spikes, then replay that interval with one setting changed. Report both the full run and the slowest interval. Target a sustained 30 FPS on cast1. If needed, reduce overlapping translucent surfaces and bubbles first. Preserve all eight independent waterlines and lit bases.

**Screenshots** · Save the worst moving view and the matching frame after each change with FPS shown. Recheck the fixed front view at TV resolution and on a narrow display. Store the trace, settings, images and results under `docs/diagnostics/crab-tanks/`. Link them from the level README, the [audio guide](../howto/audio-reactive-screensavers.md) and this plan.

Finish with a clean, HUD-free native capture of a mixed chord. Update the release gallery catalog, source recipe, input hashes, thumbnail and lock together. Check the gallery at card and enlarged sizes. Run the existing Crabs, Choir, Cathedral, APK and gallery tests alongside the new tests. Confirm that the release card shows the shipped level.
