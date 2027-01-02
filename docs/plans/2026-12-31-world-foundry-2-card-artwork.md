# World Foundry 2.0 card artwork

**88 feature proofs and 71 demo previews** for the [release page](../release-2/index.html). Review each image at card size, then compare it with the brief. Use actual engine frames for runtime visuals. Keep diagrams for code, data flow and technical explanations.

[Graphics](#graphics) · [Settings](#settings) · [Platforms](#platforms) · [Editor](#editor) · [Engine](#engine) · [Tools](#tools) · [Scripting](#scripting) · [Languages](#languages) · [Demos](#demo-review)

[Compare the 100 options](#artwork-choices) · [Editor artwork](#editor-artwork)

## First proof sheet

Twelve cards open with diagrams. Choose **Engine view** or **Editor view** to see the capture.

| Backface culling | Deformed surfaces |
|---|---|
| <img src="../release-2/media/backface-culling-diagram.svg" width="402" alt="The normal points towards the camera on the drawn triangle and away on the culled triangle."> | <img src="../release-2/media/deformed-surfaces-diagram.svg" width="402" alt="Deformed surfaces in World Foundry"> |

| Transform gizmos | Phong highlights |
|---|---|
| <img src="2026-12-31-world-foundry-2-card-artwork/transform-gizmos.svg" width="402" alt="Three translation axes and a rotation about the upright axis."> | <img src="../release-2/media/phong-highlights.webp" width="402" alt="Phong highlights in World Foundry"> |

| Forth | Touch controls |
|---|---|
| <img src="2026-12-31-world-foundry-2-card-artwork/forth.svg" width="402" alt="The value is below the destination index on the Forth stack."> | <img src="../release-2/media/touch-controls-diagram.svg" width="402" alt="A virtual stick controls movement on the left. Four action buttons sit on the right."> |

## What is in this proof

Runtime cards use World Foundry captures. A static view shows the scene used to exercise an optimization. Timing and draw counts belong in the technical tests. The [lamp comparisons](2026-12-25-engine-lighting.md#results-of-steps-1-to-3-on-the-desktop) come from the engine sheet, including the matched shadow pair. The [Phong frame](2026-12-22-phong/phong.png) is the desktop player’s single-row Baseline view.

The [snow generator](../howto/cuckoo-clock-village/smoke-and-translucency/translucency.py) makes 70 flakes per mesh from crossed triangles. The [Gompa director](../../wflevels/monastery_village/timeline.py) moves eight meshes. For the new Particle effects card, the desktop player ran at 20:15:30 with Snowfall set to On. Keep a single condo walkthrough and the seven language examples.

The frame rate sparkline uses the [Walden Pond measurements](../diagnostics/walden-smoke-2026-12-24/README.md) from the `full1` series in one-second intervals. The live HUD shows the current number.

## Video capture alternatives

Compare these ten stills at card size. Each strip reads left to right. [Regenerate the artwork](2026-12-31-world-foundry-2-card-artwork/filmstrips.mjs) with Node. The selected artwork combines the tilted strip from **06** with the continuous arc from **05**.

| Filmstrip | Filmstrip |
|---|---|
| **01 · Bounce test**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-01.svg" width="352" alt="01 · Bounce test"> | **02 · Rolling wheel**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-02.svg" width="352" alt="02 · Rolling wheel"> |
| **03 · Camera pan**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-03.svg" width="352" alt="03 · Camera pan"> | **04 · Takeoff**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-04.svg" width="352" alt="04 · Takeoff"> |
| **05 · Follow the arc**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-05.svg" width="352" alt="05 · Follow the arc"> | **06 · Pendulum**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-06.svg" width="352" alt="06 · Pendulum"> |
| **07 · Downhill**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-07.svg" width="352" alt="07 · Downhill"> | **08 · Wave**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-08.svg" width="352" alt="08 · Wave"> |
| **09 · Motion trails**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-09.svg" width="352" alt="09 · Motion trails"> | **10 · Loop the loop**<br><img src="2026-12-31-world-foundry-2-card-artwork/film-10.svg" width="352" alt="10 · Loop the loop"> |

## Artwork choices

[Texture memory 11–30](#texture-memory-alternatives-1130) · [Resource diagnostics 11–30](#resource-diagnostics-alternatives-1130) · [Touch controls 01–10](#touch-controls-alternatives)

[Automatic TV resolution](#automatic-tv-resolution-alternatives) · [Scene debugging 01–10](#scene-debugging-alternatives) · [Scene debugging 11–20](#scene-debugging-alternatives-1120) · [Texture memory 01–10](#texture-memory-alternatives) · [Resource diagnostics 01–10](#resource-diagnostics-alternatives)

Texture memory and Resource diagnostics each have thirty options. Scene debugging has twenty. Automatic TV resolution and Touch controls each have ten. The gallery uses the selected artwork for each reviewed set. Positions, memory traces and counters illustrate the concepts. The TV dimensions show the actual starting resolution on Auto. Run `node docs/plans/2026-12-31-world-foundry-2-card-artwork/options.mjs` to regenerate these sheets and the Live object changes diagram.

## Automatic TV resolution alternatives

| | |
|---|---|
| **01 · Pixel sunset**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-01.svg" width="352" alt="Pixel sunset"> | **02 · Focus on the scene**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-02.svg" width="352" alt="Focus on the scene"> |
| **03 · Resolution dial**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-03.svg" width="352" alt="Resolution dial"> | **04 · Scene dimensions**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-04.svg" width="352" alt="Scene dimensions"> |
| **05 · A pixel under glass**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-05.svg" width="352" alt="A pixel under glass"> | **06 · Auto switch**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-06.svg" width="352" alt="Auto switch"> |
| **07 · Signal badge**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-07.svg" width="352" alt="Signal badge"> | **08 · Framing guides**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-08.svg" width="352" alt="Framing guides"> |
| **09 · Pixel type**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-09.svg" width="352" alt="Pixel type"> | **10 · Scene to screen (selected)**<br><img src="2026-12-31-world-foundry-2-card-artwork/resolution-10.svg" width="352" alt="Scene to screen"> |

## Scene debugging alternatives

| | |
|---|---|
| **01 · Actor under the lens**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-01.svg" width="352" alt="Actor under the lens"> | **02 · Live position**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-02.svg" width="352" alt="Live position"> |
| **03 · Watch a moving actor**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-03.svg" width="352" alt="Watch a moving actor"> | **04 · Inspect a paused frame**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-04.svg" width="352" alt="Inspect a paused frame"> |
| **05 · Follow the selection**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-05.svg" width="352" alt="Follow the selection"> | **06 · Debug bridge**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-06.svg" width="352" alt="Debug bridge"> |
| **07 · Two views of one actor**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-07.svg" width="352" alt="Two views of one actor"> | **08 · Watch a mailbox**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-08.svg" width="352" alt="Watch a mailbox"> |
| **09 · Frame by frame**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-09.svg" width="352" alt="Frame by frame"> | **10 · Locate in the world**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-10.svg" width="352" alt="Locate in the world"> |

## Scene debugging alternatives 11–20

The [debug bridge](../../engine/stubs/debug_server.cc#L1036) streams actor positions. These diagrams use example values to show how X, Y and Z change over time. The VTR buttons represent [resume, pause and step forward](../../engine/stubs/debug_server.cc#L378). The bridge’s `watch` command tracks mailboxes. The charts and controls here are artwork concepts.

| | |
|---|---|
| **11 · Watch the jump**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-11.svg" width="352" alt="Watch the jump"> | **12 · Three live variables**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-12.svg" width="352" alt="Three live variables"> |
| **13 · Step across the grid**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-13.svg" width="352" alt="Step across the grid"> | **14 · Position probe**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-14.svg" width="352" alt="Position probe"> |
| **15 · Single frame advance**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-15.svg" width="352" alt="Single frame advance"> | **16 · Paused on the trail**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-16.svg" width="352" alt="Paused on the trail"> |
| **17 · Track two axes**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-17.svg" width="352" alt="Track two axes"> | **18 · Watch the landing (selected)**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-18.svg" width="352" alt="Watch the landing"> |
| **19 · Frame log**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-19.svg" width="352" alt="Frame log"> | **20 · Transport and playhead**<br><img src="2026-12-31-world-foundry-2-card-artwork/debug-20.svg" width="352" alt="Transport and playhead"> |

## Texture memory alternatives

| | |
|---|---|
| **01 · Free the source**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-01.svg" width="352" alt="Free the source"> | **02 · Upload in three steps**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-02.svg" width="352" alt="Upload in three steps"> |
| **03 · Graphics chip**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-03.svg" width="352" alt="Graphics chip"> | **04 · Texture atlas**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-04.svg" width="352" alt="Texture atlas"> |
| **05 · One copy stays**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-05.svg" width="352" alt="One copy stays"> | **06 · Memory banks**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-06.svg" width="352" alt="Memory banks"> |
| **07 · Texture on a cube**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-07.svg" width="352" alt="Texture on a cube"> | **08 · After upload**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-08.svg" width="352" alt="After upload"> |
| **09 · Keep the pixels**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-09.svg" width="352" alt="Keep the pixels"> | **10 · Transfer timeline**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-10.svg" width="352" alt="Transfer timeline"> |

## Texture memory alternatives 11–30

Compare the handoff from CPU to GPU with the memory left in use after upload. The squares represent one example texture.

**Original for comparison**

<img src="2026-12-31-world-foundry-2-card-artwork/texture-memory.svg" width="352" alt="After upload the source slot clears and the GPU retains the texture.">

### Texture memory 11–20

| | |
|---|---|
| **11 · From chip to chip**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-11.svg" width="352" alt="From chip to chip"> | **12 · Release at upload**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-12.svg" width="352" alt="Release at upload"> |
| **13 · Hand off the pixels**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-13.svg" width="352" alt="Hand off the pixels"> | **14 · One texture in use**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-14.svg" width="352" alt="One texture in use"> |
| **15 · Texture sample**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-15.svg" width="352" alt="Texture sample"> | **16 · The CPU copy ends here**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-16.svg" width="352" alt="The CPU copy ends here"> |
| **17 · Unpin the source (selected)**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-17.svg" width="352" alt="Unpin the source"> | **18 · Free space returns**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-18.svg" width="352" alt="Free space returns"> |
| **19 · Pixel to polygon**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-19.svg" width="352" alt="Pixel to polygon"> | **20 · A single resident copy**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-20.svg" width="352" alt="A single resident copy"> |

### Texture memory 21–30

| | |
|---|---|
| **21 · Memory pulse**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-21.svg" width="352" alt="Memory pulse"> | **22 · Kept for drawing**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-22.svg" width="352" alt="Kept for drawing"> |
| **23 · Release the staging area**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-23.svg" width="352" alt="Release the staging area"> | **24 · Upload complete**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-24.svg" width="352" alt="Upload complete"> |
| **25 · Two rows become one**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-25.svg" width="352" alt="Two rows become one"> | **26 · Texture in the graphics card**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-26.svg" width="352" alt="Texture in the graphics card"> |
| **27 · End of the CPU lifetime**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-27.svg" width="352" alt="End of the CPU lifetime"> | **28 · Magnify the GPU copy**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-28.svg" width="352" alt="Magnify the GPU copy"> |
| **29 · Keep the surface**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-29.svg" width="352" alt="Keep the surface"> | **30 · The last copy**<br><img src="2026-12-31-world-foundry-2-card-artwork/texture-30.svg" width="352" alt="The last copy"> |

## Resource diagnostics alternatives

| | |
|---|---|
| **01 · Still open**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-01.svg" width="352" alt="Still open"> | **02 · Allocation history**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-02.svg" width="352" alt="Allocation history"> |
| **03 · Missing release**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-03.svg" width="352" alt="Missing release"> | **04 · Outstanding handles**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-04.svg" width="352" alt="Outstanding handles"> |
| **05 · After scene unload**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-05.svg" width="352" alt="After scene unload"> | **06 · Resource ledger**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-06.svg" width="352" alt="Resource ledger"> |
| **07 · Trace the owner**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-07.svg" width="352" alt="Trace the owner"> | **08 · Unreleased block**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-08.svg" width="352" alt="Unreleased block"> |
| **09 · Object lifetime**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-09.svg" width="352" alt="Object lifetime"> | **10 · Watch the baseline**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-10.svg" width="352" alt="Watch the baseline"> |

## Resource diagnostics alternatives 11–30

Option 22 shows the texture lifetime extending past the actor’s lifetime. An open circle marks allocation, a filled endpoint marks release and an arrow indicates a resource still live at the end of the example.

**Original for comparison**

<img src="2026-12-31-world-foundry-2-card-artwork/resource-diagnostics.svg" width="352" alt="Three illustrative resource lifetimes. The third remains open.">

### Resource diagnostics 11–20

| | |
|---|---|
| **11 · One line keeps going**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-11.svg" width="352" alt="One line keeps going"> | **12 · Past scene unload**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-12.svg" width="352" alt="Past scene unload"> |
| **13 · Three stops and a survivor**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-13.svg" width="352" alt="Three stops and a survivor"> | **14 · Open versus closed**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-14.svg" width="352" alt="Open versus closed"> |
| **15 · Overlapping lifetimes**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-15.svg" width="352" alt="Overlapping lifetimes"> | **16 · Spot the open handle**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-16.svg" width="352" alt="Spot the open handle"> |
| **17 · Where the texture stays**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-17.svg" width="352" alt="Where the texture stays"> | **18 · Lifetime key**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-18.svg" width="352" alt="Lifetime key"> |
| **19 · Time since allocation**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-19.svg" width="352" alt="Time since allocation"> | **20 · Two scene cycles**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-20.svg" width="352" alt="Two scene cycles"> |

### Resource diagnostics 21–30

| | |
|---|---|
| **21 · Resource lanes**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-21.svg" width="352" alt="Resource lanes"> | **22 · Texture outlives its owner (selected)**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-22.svg" width="352" alt="Texture outlives its owner"> |
| **23 · Allocation staircase**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-23.svg" width="352" alt="Allocation staircase"> | **24 · Created and freed**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-24.svg" width="352" alt="Created and freed"> |
| **25 · Lifetime brackets**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-25.svg" width="352" alt="Lifetime brackets"> | **26 · Live at this frame**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-26.svg" width="352" alt="Live at this frame"> |
| **27 · Resource waterfall**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-27.svg" width="352" alt="Resource waterfall"> | **28 · Missing partner**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-28.svg" width="352" alt="Missing partner"> |
| **29 · After cleanup**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-29.svg" width="352" alt="After cleanup"> | **30 · One texture still live**<br><img src="2026-12-31-world-foundry-2-card-artwork/resources-30.svg" width="352" alt="One texture still live"> |

## Touch controls alternatives

The current phone capture shows the directional stick, four action buttons and Settings. These diagrams explore how to make the gestures easier to see at card size.

**Engine view**

<img src="../release-2/media/touch-controls.webp" width="352" alt="Touch controls on the release page">

| | |
|---|---|
| **01 · Two thumbs on screen**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-01.svg" width="352" alt="Two thumbs on screen"> | **02 · Virtual gamepad (selected)**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-02.svg" width="352" alt="Virtual gamepad"> |
| **03 · Drag to steer**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-03.svg" width="352" alt="Drag to steer"> | **04 · Tap settings**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-04.svg" width="352" alt="Tap settings"> |
| **05 · Action button close-up**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-05.svg" width="352" alt="Action button close-up"> | **06 · Play on a phone**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-06.svg" width="352" alt="Play on a phone"> |
| **07 · Direction and tap**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-07.svg" width="352" alt="Direction and tap"> | **08 · Reach zones**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-08.svg" width="352" alt="Reach zones"> |
| **09 · Controller overlay**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-09.svg" width="352" alt="Controller overlay"> | **10 · Move and press together**<br><img src="2026-12-31-world-foundry-2-card-artwork/touch-10.svg" width="352" alt="Move and press together"> |

## Character lineup

Use **←**, **→** or **Space** to cycle through portraits in [the study](../../wflevels/spawn_study/README.md). Press **↓** for the whole cast. Each portrait uses the same template as its counterpart in the lineup.

| Gnome | Ember | Pepe | Chameleon | Lemur |
|---|---|---|---|---|
| ![Gnome](2026-12-31-world-foundry-2-card-artwork/characters/Gnome.webp) | ![Ember](2026-12-31-world-foundry-2-card-artwork/characters/Ember.webp) | ![Pepe](2026-12-31-world-foundry-2-card-artwork/characters/Pepe.webp) | ![Chameleon](2026-12-31-world-foundry-2-card-artwork/characters/Chameleon.webp) | ![Lemur](2026-12-31-world-foundry-2-card-artwork/characters/Lemur.webp) |

## Editor artwork

Approved for the gallery. Keep the selected actor close-up and the position diagram with its editor view.

Ember is the dragon from Character lineup. Its horns, wings and body form one editable actor. The close-up uses a scratch level in the browser editor. Select Ember in the outliner to see its properties. Keep the editor scratch level out of the demo list.

| Actor editing | Live object changes |
|---|---|
| <img src="../release-2/media/actor-editing.webp" width="352" alt="Ember selected in wf-edit"> | <img src="../release-2/media/live-object-changes-diagram.svg" width="352" alt="Moving the chameleon along X"> |

To recapture, build the web editor and levtree, then run these commands from the repository root with Playwright and Chrome installed. Pass `--editor` and `--levtree` for alternate build locations. Check the selection, properties and framing before refreshing the media lock.

```sh
D=docs/plans/2026-12-31-world-foundry-2-card-artwork
blender -b --factory-startup --python-exit-code 1 --python "$D/editor-actor.py"
WF_LEVEL_DIR="$PWD/build-docker/editor_actor" WF_LEVEL_OUT_DIR="$PWD/build-docker" bash wftools/wf_blender/build_level_binary.sh editor_actor
python3 "$D/capture-editor.py"
python3 docs/release-2/media.py
```

## Feature art list

Only visible cards appear below. To restore a hidden card, change its `enabled` flag in [sources.json](../release-2/sources.json) and [regenerate the gallery](../release-2/README.md#hiding-a-card).

### Graphics

| <a id="graphics"></a>Proof | Card and art direction |
|---|---|
| <img src="../release-2/media/impasto-shading.webp" width="352" alt="Light catches the ridges of gold and vermilion paint around the sun."> | **Impasto shading** · Engine capture<br>Light catches the ridges of gold and vermilion paint around the sun. |
| <img src="../release-2/media/particle-effects.webp" width="352" alt="Snow falls between the prayer flags and the illuminated clock tower in Cloudgate Gompa."> | **Particle effects** · Engine capture<br>Snow falls between the prayer flags and the illuminated clock tower in Cloudgate Gompa. |
| <img src="../release-2/media/light-filtering.webp" width="352" alt="The path through Færy Garden passes houses with individual porch lights."> | **Light filtering** · Engine capture<br>The path through Færy Garden passes houses with individual porch lights. |
| <img src="../release-2/media/aquarium_blue_shrimp.webp" width="352" alt="The tank floor shows through the blue shrimp."> | **Translucent materials** · Engine capture<br>The tank floor shows through the blue shrimp. |
| <img src="../release-2/media/mipmapping.webp" width="352" alt="Mipmaps smooth the distant terraces of Cloudgate Gompa at night."> | **Mipmapping** · Engine capture<br>Mipmaps smooth the distant terraces of Cloudgate Gompa at night. |
| <img src="../release-2/media/cel-shading.webp" width="352" alt="The yellow boxfish above the reef has distinct bands of light and shade."> | **Cel shading** · Engine capture<br>The yellow boxfish above the reef has distinct bands of light and shade. |
| <img src="../release-2/media/watercolor-wash.webp" width="352" alt="Watercolour softens the trees and rooftops around the clock in Under the Beech."> | **Watercolor wash** · Engine capture<br>Watercolour softens the trees and rooftops around the clock in Under the Beech. |
| <img src="../release-2/media/phong-highlights.webp" width="352" alt="The Baseline teapots show smooth lighting across curved surfaces."> | **Phong highlights** · Engine capture<br>The Baseline teapots show smooth lighting across curved surfaces. |
| <img src="../release-2/media/brushed-metal.webp" width="352" alt="Brushed metal catches directional light along the three cages of the tourbillon."> | **Brushed metal** · Engine capture<br>Brushed metal catches directional light along the three cages of the tourbillon. |
| <img src="../release-2/media/local-lamps.webp" width="352" alt="A narrow spotlight picks out part of the tourbillon."> | **Local lamps** · Engine capture<br>A narrow spotlight picks out part of the tourbillon. |
| <img src="../release-2/media/strip-lights.webp" width="352" alt="The strip lamp stretches the highlight across the tourbillon rings."> | **Strip lights** · Engine capture<br>The strip lamp stretches the highlight across the tourbillon rings. |
| <img src="../release-2/media/calculated-shadows-diagram.svg" width="352" alt="A sphere blocks light from a point lamp, casting a shadow on the floor."> | **Calculated shadows** · Diagram<br>A sphere blocks light from a point lamp, casting a shadow on the floor.<br>[Engine view](../release-2/media/calculated-shadows.webp) · The same instant on the tourbillon with ring shadows off on the left and on at right. |
| <img src="../release-2/media/ambient-light-from-blender-diagram.svg" width="352" alt="The same sphere under one key light, first without ambient light and then with blue ambient fill."> | **Ambient light from Blender** · Diagram<br>The same sphere under one key light, first without ambient light and then with blue ambient fill.<br>[Engine view](../release-2/media/ambient-light-from-blender.webp) · Ambient light fills the shadowed side of the clownfish in Idle Aquarium. |
| <img src="../release-2/media/key-lighting-diagram.svg" width="352" alt="Parallel rays brighten the faces turned toward the key light."> | **Key lighting** · Diagram<br>Parallel rays brighten the faces turned toward the key light.<br>[Engine view](../release-2/media/key-lighting.webp) · Directional lighting brings out the edges of the blocks and cabin in Snowgoons. |
| <img src="../release-2/media/backface-culling-diagram.svg" width="352" alt="The normal points towards the camera on the drawn triangle and away on the culled triangle."> | **Backface culling** · Diagram<br>The normal points towards the camera on the drawn triangle and away on the culled triangle.<br>[Engine view](../release-2/media/backface-culling.webp) · The practice pyramid with backface culling enabled. |
| <img src="../release-2/media/deformed-surfaces.webp" width="352" alt="Jellyfish bells flex as they swim. The engine updates the face normals with each deformation."> | **Deformed surfaces** · Engine capture<br>Jellyfish bells flex as they swim. The engine updates the face normals with each deformation. |

### Settings

| <a id="settings"></a>Proof | Card and art direction |
|---|---|
| <img src="2026-12-22-walden-pond/desktop/1200.png" width="352" alt="Time of day · Walden’s clock at noon. Compare the morning position using the same camera."> | **Time of day** · Capture<br>Walden’s clock at noon. Compare the [morning position](2026-12-22-walden-pond/desktop/0735.png) using the same camera.<br>**Brief** · Lock the Walden camera and split the pond between noon and sunset along the clock hand. |
| <img src="2026-12-31-japanese-maple/settings.png" width="352" alt="Live level settings · The Japanese Maple growth control and its five growth stages."> | **Live level settings** · Capture<br>The Japanese Maple growth control and its [five growth stages](2026-12-31-japanese-maple/growth.png).<br>**Brief** · Show the Japanese Maple age control between two growth stages from one camera. |
| <img src="../release-2/media/tv_picker.webp" width="352" alt="Level picker · Clocks navigation beside the selected clock preview."> | **Level picker** · Capture<br>Clocks navigation beside the selected clock preview.<br>**Brief** · Crop to the focused tile, its immediate neighbours and the transition between Clocks and Aquarium. |
| <img src="../release-2/media/object_picker.webp" width="352" alt="Runtime object picker · The on-device object list with a highlighted selection."> | **Runtime object picker** · Capture<br>The on-device object list with a highlighted selection.<br>**Brief** · Keep the selected object, highlight and corresponding property row together in one crop. |
| <img src="2026-10-06-runtime-colour-picker/evidence/colour-palette-phone.png" width="138" alt="Color picker · Phone palette with the custom colour view available for comparison."> | **Color picker** · Capture<br>Phone palette with the [custom colour view](2026-10-06-runtime-colour-picker/evidence/colour-custom-phone.png) available for comparison.<br>**Brief** · Show a picker selection beside the same object before and after the change. Keep the selected swatch visible. |
| <img src="../release-2/media/frame-rate.svg" width="352" alt="One minute of measured FPS on Chromecast 1 with full smoke detail in Walden Pond. Each dip marks a train crossing."> | **Frame rate** · Measured data<br>One minute of measured FPS on Chromecast 1 with full smoke detail in Walden Pond. Each dip marks a train crossing. |
| <img src="../diagnostics/about-pages-2026-12-21/monastery_village-landscape.png" width="352" alt="About sheets · Cloudgate Gompa’s information page with the scene name, artwork and description."> | **About sheets** · Capture<br>Cloudgate Gompa’s information page with the scene name, artwork and description.<br>**Brief** · Pair an Aquarium subject with its own open information sheet. Crop to its heading and first readable fact. |
| <img src="2026-12-31-world-foundry-2-card-artwork/readable-menus.svg" width="352" alt="Atkinson Hyperlegible Next distinguishes capital I, lowercase l, one, O and zero"> | **Atkinson Hyperlegible Next** · Type study<br>Outlined glyphs from the project’s Atkinson Hyperlegible Next SemiBold font, followed by a sample menu row.<br>**Brief** · Typeset similar glyphs such as I, l and 1 in the actual menu face at large scale above one real menu row. |
| <img src="2026-12-02-icelandic-cuckoo-village/loading-lava-p050-panel.png" width="352" alt="Loading progress · The loading bar from Yule Lads’ Cove. Compare early and late stages."> | **Loading progress** · Capture<br>The loading bar from Yule Lads’ Cove. Compare [early](2026-12-02-icelandic-cuckoo-village/loading-lava-p012-panel.png) and [late](2026-12-02-icelandic-cuckoo-village/loading-lava-p090-panel.png) stages.<br>**Brief** · Sample two points from one Clocks load. Keep the progress indicator and scene identity aligned. |
| <img src="2026-12-31-world-foundry-2-card-artwork/property-catalog.svg" width="352" alt="Two tanks share the Hold seconds field. Tank A holds for 600 seconds and Tank B for 120."> | **Per-object settings** · Diagram<br>Two Planted Tank objects share the same [field definition](../../wfsource/source/oas/plantedtanksettings.oas#L38). The [export test](../../tests/test_editable_objects_export.py#L148) gives them different hold times. |

### Platforms

| <a id="platforms"></a>Proof | Card and art direction |
|---|---|
| <img src="../release-2/media/browser_player.webp" width="352" alt="Moon · Site 01 running in WebGL with the joystick, fullscreen, menu, camera and action controls."> | **Browser player** · Engine capture<br>Moon · Site 01 running in WebGL with the joystick, fullscreen, menu, camera and action controls. |
| <img src="../release-2/media/4k-support.svg" width="352" alt="4K Ultra HD"> | **4K support** · Icon<br>The [Chromecast capture](../diagnostics/android-4k-baseline-2026-11-25/cast2-bamboo/input-frame-003.png) shows a 1920 × 1080 preview of the 3840 × 2160 output surface. See the [display log](../diagnostics/android-4k-baseline-2026-11-25/cast2-bamboo/logcat.txt) and [scene resolution](2026-12-22-chromecast-auto-resolution.md). |
| <img src="../release-2/media/automatic-tv-resolution.svg" width="352" alt="An 800 × 450 scene scales up to fill the TV screen."> | **Automatic TV resolution** · Diagram<br>[10 · Scene to screen](#automatic-tv-resolution-alternatives)<br>An 800 × 450 scene scales up to fill the TV screen. |
| <img src="../release-2/media/linux.svg" width="352" alt="A penguin on a Linux desktop monitor."> | **Linux** · Icon<br>A penguin on a Linux desktop monitor. |
| <img src="../release-2/media/macos.svg" width="352" alt="A Mac desktop with the macOS Dock."> | **macOS** · Icon<br>A Mac desktop with the macOS Dock. |
| <img src="../release-2/media/ios.svg" width="352" alt="An iPhone in front of an iPad."> | **iOS · iPhone and iPad** · Icon<br>An iPhone in front of an iPad. |
| <img src="../release-2/media/android-player.svg" width="352" alt="The Android robot in a landscape phone."> | **Android** · Icon<br>The Android robot in a landscape phone. |
| <img src="../release-2/media/chromecast-with-google-tv.svg" width="352" alt="Chromecast with Google TV and a directional remote."> | **Chromecast with Google TV** · Icon<br>Chromecast with Google TV and a directional remote. |
| <img src="../release-2/media/google-tv-screensavers.svg" width="352" alt="A television shows a clock over moonlit mountains and a lake."> | **Google TV screensavers** · Icon<br>A television shows a clock over moonlit mountains and a lake. |
| <img src="../release-2/media/touch-controls-diagram.svg" width="352" alt="A virtual stick controls movement on the left. Four action buttons sit on the right."> | **Touch controls** · Diagram<br>[02 · Virtual gamepad](#touch-controls-alternatives)<br>Choose **Engine view** to see the controls and Settings on an Android phone. |

### Editor

| <a id="editor"></a>Proof | Card and art direction |
|---|---|
| <img src="../release-2/media/coedit.webp" width="352" alt="Shared selections · A second session in the same Snowgoons world. A clearer shared selection would help."> | **Shared selections** · Capture<br>A second session in the same Snowgoons world. A clearer shared selection would help.<br>**Brief** · Frame two collaborators selecting different objects in the same viewport. Use test identities. |
| <img src="../release-2/media/browser_editor.webp" width="352" alt="Browser editing · The scene tree and inspector frame the web editor’s viewport. Move closer to the scene for the final capture."> | **Browser editing** · Capture<br>The scene tree and inspector frame the web editor’s viewport. Move closer to the scene for the final capture.<br>**Brief** · Keep the address bar, scene tree and selected actor visible. Use a clean local test session. |
| <img src="2026-12-31-world-foundry-2-card-artwork/shared-documents.svg" width="352" alt="A moved block and a new light from two edits appear together."> | **Real-time collaboration** · Diagram<br>A moved block and a new light from two edits appear together.<br>**Brief** · Split one room into two parallel edits, a moved chair and a new light. Reunite both in the merged room. |
| <img src="../release-2/media/editor.webp" width="352" alt="Play in the editor · The game running between the editor panels in Snowgoons."> | **Play in the editor** · Capture<br>The game running between the editor panels in Snowgoons.<br>**Brief** · Frame gameplay between the editor panels. Show a selected live actor alongside its inspector. |
| <img src="../release-2/media/video_call.webp" width="352" alt="Voice and video · Test video overlays in a shared scene."> | **Voice and video** · Capture<br>Test video overlays in a shared scene.<br>**Brief** · Keep the call controls beside a shared scene. Use consented test footage or avatars and remove private details. |
| <img src="../release-2/media/chat-diagram.svg" width="352" alt="Markdown input and the formatted chat message"> | **Markdown chat** · Diagram<br>Show the source and the bold word in context. [Editor view](../release-2/media/chat.webp) |
| <img src="2026-12-31-world-foundry-2-card-artwork/transform-gizmos.svg" width="352" alt="Three translation axes and a rotation about the upright axis."> | **Transform gizmos** · Diagram<br>Axis handles meet at the pivot. The arc shows a rotation around Z. Compare the [editor capture](../../tests/screenshots/wfedit_gizmo.png).<br>**Brief** · Wrap a selected mesh in labelled axis handles and a rotation arc. Ghost the starting pose and mark the pivot. |
| <img src="2026-12-31-world-foundry-2-card-artwork/undo-and-redo.svg" width="352" alt="Reverse and replay a change to the orientation of one object."> | **Undo and redo** · Diagram<br>Reverse and replay a change to the orientation of one object.<br>**Brief** · Draw three object poses along an edit history. Trace one undo and a forward redo with separate arrows. |
| <img src="../release-2/media/actor-editing.webp" width="352" alt="Ember selected in wf-edit with the transform gizmo and properties visible."> | **Actor editing** · Capture<br>Ember selected in wf-edit with the transform gizmo and properties visible. |
| <img src="../release-2/media/scene-debugging.svg" width="352" alt="A ring-tailed lemur pauses at landing with Z at zero, a dotted bounce path and playback controls."> | **Scene debugging** · Diagram<br>[18 · Watch the landing](#scene-debugging-alternatives-1120)<br>The debug bridge also supports mailbox writes.<br>A ring-tailed lemur pauses at landing with Z at zero, a dotted bounce path and playback controls. |

### Engine

| <a id="engine"></a>Proof | Card and art direction |
|---|---|
| <img src="../release-2/media/jolt-physics.webp" width="352" alt="A marble reaches the finish on the Astra course under Jolt physics."> | **Jolt Physics** · Engine capture<br>A marble reaches the finish on the Astra course under Jolt physics. |
| <img src="../release-2/media/static-mesh-culling-diagram.svg" width="352" alt="Only mesh groups inside the camera’s field of view are drawn."> | **Static mesh culling** · Diagram<br>Only mesh groups inside the camera’s field of view are drawn.<br>[Engine view](../release-2/media/static-mesh-culling.webp) · The camera passes a small part of the village along the Færy Garden route. |
| <img src="../release-2/media/static-mesh-batching-diagram.svg" width="352" alt="Three compatible meshes share a draw call. A fourth uses a separate call."> | **Static mesh batching** · Diagram<br>Three compatible meshes share a draw call. A fourth uses a separate call.<br>[Engine view](../release-2/media/static-mesh-batching.webp) · Repeated houses and flower beds line the river in Færy Garden. The [OpenGL renderer](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L2305) batches compatible visible triangles at runtime. |
| <img src="2026-12-31-world-foundry-2-card-artwork/explicit-engine-limits.svg" width="352" alt="An extra actor crosses the end of an occupied row of slots."> | **Explicit engine limits** · Diagram<br>An extra actor crosses the end of an occupied row of slots.<br>**Brief** · Fill a row of actor slots. Connect the next attempted insertion to a real limit name from a diagnostic. |
| <img src="../release-2/media/per-object-scale.webp" width="352" alt="Three instances of one pine mesh at 0.6×, 1× and 1.5× scale on identical bases."> | **Per-object scale** · Engine capture<br>Three instances of one pine mesh at 0.6×, 1× and 1.5× scale on identical bases. |
| <img src="../release-2/media/frame-stepping-diagram.svg" width="352" alt="Debug playback controls paused at frame 42"> | **Frame stepping** · Diagram<br>Pause, advance one frame and resume playback. [Engine view](../release-2/media/frame-stepping.webp) |
| <img src="../release-2/media/embedded-rendering.webp" width="352" alt="Moon Site 01 with its overview map during the countdown."> | **Embedded rendering** · Engine capture<br>Moon Site 01 with its overview map during the countdown. |
| <img src="../release-2/media/live-object-changes-diagram.svg" width="352" alt="Changing X moves the chameleon to the right. Editor view shows a platform being edited."> | **Live object changes** · Diagram<br>Changing X moves the chameleon to the right. Editor view shows a platform being edited. |
| <img src="../release-2/media/texture-memory.svg" width="352" alt="After upload, the CPU slot is empty and the GPU keeps the patterned texture."> | **Texture memory** · Diagram<br>[17 · Unpin the source](#texture-memory-alternatives-1130)<br>After upload, the CPU slot is empty and the GPU keeps the patterned texture. |
| <img src="../release-2/media/resource-diagnostics.svg" width="352" alt="The gnome’s lifetime ends while its texture remains live beyond the dotted line."> | **Resource diagnostics** · Diagram<br>[22 · Texture outlives its owner](#resource-diagnostics-alternatives-1130)<br>The gnome’s lifetime ends while its texture remains live beyond the dotted line. |
| <img src="2026-12-31-world-foundry-2-card-artwork/memory-checks.svg" width="352" alt="The first overrun crosses a buffer boundary into its guard."> | **Memory checks** · Diagram<br>The first overrun crosses a buffer boundary into its guard.<br>**Brief** · Draw a write crossing the end of a buffer into a patterned guard region. Flag the first invalid byte. |
| <img src="2026-12-31-world-foundry-2-card-artwork/level-memory-budgets.svg" width="352" alt="An override changes the video allocation without changing the other pool."> | **Level memory budgets** · Diagram<br>An override changes the video allocation without changing the other pool.<br>**Brief** · Compare the same level’s allocation bars before and after a video memory override. Label only verified sizes. |

### Tools

| <a id="tools"></a>Proof | Card and art direction |
|---|---|
| <img src="../release-2/media/blender_round_trip.webp" width="352" alt="Blender round trip · The same lighthouse moves from wireframe to shaded form and back. Editable drawing."> | **Blender round trip** · Illustration<br>The same lighthouse moves from wireframe to shaded form and back. [Editable drawing](../release-2/blender_round_trip.svg).<br>**Brief** · Keep the paired wireframe and shaded lighthouse. Preserve both arrows and labels. |
| <img src="2026-12-31-world-foundry-2-card-artwork/release-checks.svg" width="352" alt="A release package is checked for a signature, alignment and required assets."> | **Release checks** · Diagram<br>A release package is checked for a signature, alignment and required assets.<br>**Brief** · Route a release APK through named checks from the build log. Mark the first failed check on an example branch. |
| <img src="../release-2/media/containerized-android-builds.svg" width="352" alt="The Android robot inside an open container with an APK output."> | **Containerized Android builds** · Diagram<br>The Android robot inside an open container with an APK output. |
| <img src="2026-12-31-world-foundry-2-card-artwork/rust-compilers.svg" width="352" alt="Two Rust compilers handle text chunks and level data."> | **Rust compilers** · Diagram<br>Two Rust compilers handle text chunks and level data.<br>**Brief** · Show iffcomp and levcomp on separate paths from real source file types to their respective outputs. |
| <img src="2026-12-31-world-foundry-2-card-artwork/room-bounds-warnings.svg" width="352" alt="A single actor sits beyond the edge of its assigned room."> | **Room bounds warnings** · Diagram<br>A single actor sits beyond the edge of its assigned room.<br>**Brief** · Draw adjacent wireframe rooms in plan view. Flag one misplaced actor beyond its assigned boundary. |
| <img src="../release-2/media/blender-add-ons.svg" width="352" alt="Blender logo with a plus badge for add-ons."> | **Blender add-ons** · Icon<br>Blender logo with a plus badge for add-ons. |
| <img src="../release-2/media/blender-in-a-container.svg" width="352" alt="The Blender icon inside an open container with a level output."> | **Blender in a container** · Diagram<br>The Blender icon inside an open container with a level output. |
| <img src="../release-2/media/baseline.webp" width="352" alt="Baseline level · The controllable player and measuring grid."> | **Baseline level** · Capture<br>The controllable player and measuring grid.<br>**Brief** · Frame the player on the measuring grid from a low angle that makes the grid spacing obvious. |
| <img src="../release-2/media/asset-browser.webp" width="352" alt="A chair search in the WF Asset Browser with a Poly Haven model selected and its CC0 licence visible."> | **Asset browser** · Screenshot<br>A chair search in the WF Asset Browser with a Poly Haven model selected and its CC0 licence visible. |
| <img src="../release-2/media/video-capture-diagram.svg" width="352" alt="A golden ball traces an arc across a tilted filmstrip"> | **Video capture** · Diagram<br>The arc from 05 runs across the filmstrip from 06. [Recorded frame](../release-2/media/video-capture.webp) |
| <img src="../release-2/media/debian-packages.svg" width="352" alt="The Debian swirl beside packages for the command line tools and Blender add-on."> | **Debian packages** · Diagram<br>The Debian swirl beside packages for the command line tools and Blender add-on. |
| <img src="2026-12-31-world-foundry-2-card-artwork/level-recreation.svg" width="352" alt="The mesh, texture and script combine into a scene."> | **Level recreation** · Diagram<br>The mesh, texture and script combine into a scene.<br>**Brief** · Trace a mesh, texture and script from their authoring files into one rebuilt scene. Match each source to a visible detail. |
| <img src="../release-2/media/incremental-builds.svg" width="352" alt="Rebuild Level 2, reuse Levels 1 and 3, then repack cd.iff with all three levels."> | **Incremental builds** · Diagram<br>Only Level 2 changed. [Reuse unchanged levels](../../scripts/levels-build.py) and [repack the full bundle](../../scripts/build-main-cd.py) when its inputs change. |

### Scripting

| <a id="scripting"></a>Proof | Card and art direction |
|---|---|
| <img src="2026-12-31-world-foundry-2-card-artwork/live-script-changes.svg" width="352" alt="A live script edit changes the next segment of an actor’s path."> | **Live script changes** · Diagram<br>A live script edit changes the next segment of an actor’s path.<br>**Brief** · Trace one moving actor before and after a live script swap. Put the edit at the bend in its path. |
| <img src="2026-12-31-world-foundry-2-card-artwork/neural-forth.svg" width="352" alt="Overlapping fuzzy distance sets feed the low-health flee rule."> | **neural-forth** · Diagram<br>The curves use the distance thresholds from the [fuzzy NPC example](../../engine/neural-forth/examples/mamdani-npc.fth). Close range plus low health gives a strong impulse to flee.<br>**Brief** · Plot overlapping near and far distance curves. Feed distance and health into a flee decision from the fuzzy NPC example. |
| <img src="2026-12-31-world-foundry-2-card-artwork/math-words.svg" width="352" alt="A rotating unit vector projects to the matching sample of a sine wave."> | **Math words** · Diagram<br>A rotating unit vector projects to the matching sample of a sine wave.<br>**Brief** · Project a rotating unit vector onto a sine wave. Align its height with the marked sample. |
| <img src="2026-12-31-world-foundry-2-card-artwork/per-script-language.svg" width="352" alt="Each script selects its own language handler."> | **Per-script language** · Diagram<br>Each script selects its own language handler.<br>**Brief** · Fan three actual script declarations into their selected interpreters. Keep the language name readable on each route. |
| <img src="2026-12-31-world-foundry-2-card-artwork/lua-debugger.svg" width="352" alt="A breakpoint pauses execution while the current value is inspected."> | **Lua debugger** · Diagram<br>A breakpoint pauses execution while the current value is inspected.<br>**Brief** · Pair the current Lua line and one watched value with the affected actor in the running scene. |
| <img src="2026-12-31-world-foundry-2-card-artwork/remote-input.svg" width="352" alt="Holding right and pressing up produces a right-angle path."> | **Remote input** · Diagram<br>Holding right and pressing up produces a right-angle path.<br>**Brief** · Translate a short press, hold and release sequence into a path through a top-down room. |
| <img src="2026-12-31-world-foundry-2-card-artwork/actor-mailboxes.svg" width="352" alt="An actor requests a mailbox from another actor, which returns a value."> | **Actor mailboxes** · Diagram<br>An actor requests a mailbox from another actor, which returns a value.<br>**Brief** · Trace a read from actor A to a highlighted slot on actor B. Point the value arrow back to A. |
| <img src="2026-12-31-world-foundry-2-card-artwork/collision-reports.svg" width="352" alt="Two actors touch at a shared contact point."> | **Collision reports** · Diagram<br>Two actors touch at a shared contact point.<br>**Brief** · Freeze two touching shapes. Mark the contact point and connect each actor to its recorded collision fields. |
| <img src="../release-2/media/spawn-templates.webp" width="352" alt="A gnome, a dragon, Pepe, a chameleon and a lemur share a glowing badge template."> | **Spawn templates** · Engine capture<br>A gnome, a dragon, Pepe, a chameleon and a lemur share a glowing badge template. |
| <img src="2026-12-31-world-foundry-2-card-artwork/display-dimensions.svg" width="352" alt="One control stays pinned to the bottom right as screen dimensions change."> | **Display dimensions** · Diagram<br>One control stays pinned to the bottom right as screen dimensions change.<br>**Brief** · Draw the same anchored control inside portrait and landscape frames. Indicate the queried width and height. |

### Languages

| <a id="languages"></a>Proof | Card and art direction |
|---|---|
| <img src="2026-12-31-world-foundry-2-card-artwork/forth.svg" width="352" alt="The value is below the destination index on the Forth stack."> | **Forth** · Diagram<br>The value is below the destination index on the Forth stack.<br>**Brief** · Illustrate the data stack just before the mailbox store. Match the operand order to the sample. |
| <img src="2026-12-31-world-foundry-2-card-artwork/lua-5-4.svg" width="352" alt="The same local name in two different actor environments."> | **Lua 5.4** · Diagram<br>The same local name in two different actor environments.<br>**Brief** · Put two actors beside their own variable slots. Show the same local name holding two different values. |
| <img src="2026-12-31-world-foundry-2-card-artwork/pilot.svg" width="352" alt="Matching a response follows the success branch. A miss returns to the prompt."> | **PILOT** · Parked · Diagram<br>Matching a response follows the success branch. A miss returns to the prompt.<br>**Brief** · Draw a prompt with a matching response following one branch and a retry looping to the prompt. Keep the demo link. |
| <img src="2026-12-31-world-foundry-2-card-artwork/fennel.svg" width="352" alt="A nested expression compiles into a Lua call."> | **Fennel** · Diagram<br>A nested expression compiles into a Lua call.<br>**Brief** · Unfold a nested expression tree into the generated Lua mailbox call. |
| <img src="2026-12-31-world-foundry-2-card-artwork/javascript.svg" width="352" alt="A QuickJS generator yields and resumes on another update."> | **JavaScript** · Diagram<br>A QuickJS generator yields and resumes on another update.<br>**Brief** · Trace a generator pausing at a yield and resuming on a later actor update. Label the QuickJS example. |
| <img src="2026-12-31-world-foundry-2-card-artwork/wren.svg" width="352" alt="The active fiber passes control to a second fiber and later resumes."> | **Wren** · Diagram<br>The active fiber passes control to a second fiber and later resumes.<br>**Brief** · Draw two fibre timelines with a handoff and return. Tie each lane to its actor. |
| <img src="2026-12-31-world-foundry-2-card-artwork/webassembly.svg" width="352" alt="A module reaches the host through imported read and write functions."> | **WebAssembly** · Diagram<br>A module reaches the host through imported read and write functions.<br>**Brief** · Route the two imported mailbox calls across the module boundary into the host. Keep the WebAssembly excerpt labelled. |

<a id="demo-review"></a>

## Demo review

All **71 demos** have a selected picture in the [demo gallery](../release-2/demos.js). A visible FPS counter alone is fine.

### Clocks · 27

| Preview | Preview |
|---|---|
| **The Midnight Painters**<br><img src="../release-2/media/midnight_painters.webp" width="394" alt="The Midnight Painters"><br>**Keep** · The painted sky frames the lit clock face and café. | **Walden Pond**<br><img src="../release-2/media/walden_pond.webp" width="394" alt="Walden Pond"><br>**Keep** · Watch the seasons turn around a clock on the water. A squirrel, kingfisher and doe mark the quarter hours. |
| **Færy Garden**<br><img src="../release-2/media/faery_garden.webp" width="394" alt="Færy Garden"><br>**Keep** · Follow a fairy down the river past flower beds and mushroom houses to a clock set in a tree. | **Cloudgate Gompa**<br><img src="../release-2/media/monastery_village.webp" width="394" alt="Cloudgate Gompa"><br>**Keep** · The monastery clock stands out against the snowy peaks. |
| **Pier Boogie**<br><img src="../release-2/media/mondriaan_cuckoo_village.webp" width="394" alt="Pier Boogie"><br>**Keep** · Primary colours separate the pier, buildings and clock. | **Winter on the Ice**<br><img src="../release-2/media/bruegel_winter.webp" width="394" alt="Winter on the Ice"><br>**Keep** · Watch skaters cross a frozen village pond beneath the clock tower. |
| **Shackleton Shift**<br><img src="../release-2/media/shackleton_shift_cuckoo_village.webp" width="394" alt="Shackleton Shift"><br>**Keep** · The clock sits clearly between the polar station modules. | **Under the Beech**<br><img src="../release-2/media/gnome_cuckoo_village.webp" width="394" alt="Under the Beech"><br>**Keep** · The snowy clearing makes the tree clock easy to find. |
| **Walden Ducks**<br><img src="../release-2/media/walden_ducks.webp" width="394" alt="Walden Ducks"><br>**Keep** · Follow a brood of ducklings across the water. | **Yule Lads' Cove**<br><img src="../release-2/media/iceland_cuckoo_village.webp" width="394" alt="Yule Lads&#x27; Cove"><br>**Keep** · Daylight brings out the façades and clock. |
| **Tide Harbour**<br><img src="../release-2/media/tide_harbour.webp" width="394" alt="Tide Harbour"><br>**Keep** · The harbour clock and tide display are visible together. | **Cuckoo Village**<br><img src="../release-2/media/cuckoo_village.webp" width="394" alt="Cuckoo Village"><br>**Keep** · The main clock anchors the village street. |
| **Dutch Cuckoo Village**<br><img src="../release-2/media/dutch_cuckoo_village.webp" width="394" alt="Dutch Cuckoo Village"><br>**Keep** · The rooftops frame the central clock tower. | **Lantern Bridge**<br><img src="../release-2/media/lantern_bridge.webp" width="394" alt="Lantern Bridge"><br>**Keep** · The bridge leads the eye toward the clock. |
| **Minute Machine**<br><img src="../release-2/media/minute_machine.webp" width="394" alt="Minute Machine"><br>**Keep** · The mechanism and time display fit in one view. | **Triple-axis Tourbillon**<br><img src="../release-2/media/triple_axis_tourbillon.webp" width="394" alt="Triple-axis Tourbillon"><br>**Keep** · The dark background separates the nested metal rings. |
| **Lighthouse**<br><img src="../release-2/media/lighthouse.webp" width="394" alt="Lighthouse"><br>**Keep** · The striped tower stands out against the dark water. | **Train Loops**<br><img src="../release-2/media/train_loops.webp" width="394" alt="Train Loops"><br>**Keep** · The overhead view shows the whole track layout. |
| **Globe in a 24-hour Sun Ring**<br><img src="../release-2/media/globe_sun_ring.webp" width="394" alt="Globe in a 24-hour Sun Ring"><br>**Keep** · The gold ring outlines the globe in shadow. | **Lava lamp**<br><img src="../release-2/media/lava_lamp.webp" width="394" alt="Lava lamp"><br>**Keep** · The glowing lamp has a clear silhouette. |
| **Bamboo Tipper and Pond**<br><img src="../release-2/media/bamboo_tipper_pond.webp" width="394" alt="Bamboo Tipper and Pond"><br>**Keep** · The overhead view shows the pond and its surrounding garden. | **Metronome Forest**<br><img src="../release-2/media/metronome_forest.webp" width="394" alt="Metronome Forest"><br>**Keep** · The diagonal view makes the repeated rows easy to follow. |
| **Moon Lantern**<br><img src="../release-2/media/moon_lantern.webp" width="394" alt="Moon Lantern"><br>**Keep** · The frame and suspended moon are visible together. | **Hour Tree**<br><img src="../release-2/media/hour_tree.webp" width="394" alt="Hour Tree"><br>**Keep** · The branching canopy stands out against the sky. |
| **Anamorphic Shards**<br><img src="../release-2/media/anamorphic_shards.webp" width="394" alt="Anamorphic Shards"><br>**Keep** · The digits line up clearly against the dark background. | **Mirror and Haze**<br><img src="../release-2/media/mirror_haze.webp" width="394" alt="Mirror and Haze"><br>**Keep** · The circular dial stays distinct against the dark background. |
| **The Corolla Gauge**<br><img src="../release-2/media/corolla_gauge.webp" width="394" alt="The Corolla Gauge"><br>**Keep** · The flower and its readout fit in the same frame. |   |

### Aquarium · 14

| Preview | Preview |
|---|---|
| **Clownfish & Sea Anemone**<br><img src="../release-2/media/aquarium.webp" width="394" alt="Clownfish &amp; Sea Anemone"><br>**Keep** · Watch a clownfish circle its host among the tentacles. | **Blue Shrimp**<br><img src="../release-2/media/aquarium_blue_shrimp.webp" width="394" alt="Blue Shrimp"><br>**Keep** · Look for tiny shrimp among submerged branches and plants. |
| **Calm Betta**<br><img src="../release-2/media/aquarium_betta.webp" width="394" alt="Calm Betta"><br>**Keep** · Long fins flow behind a betta as it swims through the tank. | **Jellyfish**<br><img src="../release-2/media/aquarium_jellyfish.webp" width="394" alt="Jellyfish"><br>**Keep** · Watch translucent bells pulse against deep water. |
| **Lionfish**<br><img src="../release-2/media/aquarium_lionfish.webp" width="394" alt="Lionfish"><br>**Keep** · The striped bodies stand out against the open water. | **Planted Tank**<br><img src="../release-2/media/aquarium_plants.webp" width="394" alt="Planted Tank"><br>**Keep** · The wider view includes the tank floor and separate rows of plants. |
| **Asian Arowana**<br><img src="../release-2/media/aquarium_arowana.webp" width="394" alt="Asian Arowana"><br>**Keep** · The tighter crop shows the fish in profile. | **Tiger Barbs**<br><img src="../release-2/media/aquarium_tiger_barbs.webp" width="394" alt="Tiger Barbs"><br>**Keep** · The school fills the upper corner of the tank. |
| **Gulf of Thailand Reef**<br><img src="../release-2/media/aquarium_thai_reef.webp" width="394" alt="Gulf of Thailand Reef"><br>**Keep** · The wide view shows the reef arches and sandy floor. | **Gulf of Thailand Reef - Anime**<br><img src="../release-2/media/aquarium_thai_reef_anime.webp" width="394" alt="Gulf of Thailand Reef - Anime"><br>**Keep** · The bright coral makes the style change easy to compare. |
| **Sea Stars**<br><img src="../release-2/media/aquarium_sea_stars.webp" width="394" alt="Sea Stars"><br>**Keep** · The tank floor and rock shelters are in view. | **Discus**<br><img src="../release-2/media/aquarium_discus.webp" width="394" alt="Discus"><br>**Keep** · The school fills the centre of the tank. |
| **Crabs**<br><img src="../release-2/media/crabs.webp" width="394" alt="Crabs"><br>**Keep** · The underwater view shows the crab among the plants. | **Seahorse Grid**<br><img src="../release-2/media/seahorse_grid.webp" width="394" alt="Seahorse Grid"><br>**Keep** · A detail of the grid makes each silhouette larger. |

### Studies · 11

| Preview | Preview |
|---|---|
| **Japanese Maple**<br><img src="../release-2/media/japanese_maple.webp" width="394" alt="Japanese Maple"><br>**Keep** · The red canopy stands out against the measuring grid. | **Wind Orchard**<br><img src="../release-2/media/wind_orchard.webp" width="394" alt="Wind Orchard"><br>**Keep** · Fly over a field of independently turning paper pinwheels. |
| **World Foundry baseline**<br><img src="../release-2/media/baseline.webp" width="394" alt="World Foundry baseline"><br>**Keep** · The player and grid establish the scale of the scene. | **PILOT demo**<br><img src="../release-2/media/pilot_demo.webp" width="394" alt="PILOT demo"><br>**Keep** · The player stands on the test platform. The script changes gold internally. |
| **Marigold Plaza**<br><img src="../release-2/media/mexican_cuckoo_village.webp" width="394" alt="Marigold Plaza"><br>**Keep** · Watch four skeleton performers parade through a lakeside plaza as the clock strikes the hour. | **Yak gait**<br><img src="../release-2/media/yak_gait_study.webp" width="394" alt="Yak gait"><br>**Keep** · Check a yak’s four-leg walking sequence against striped ground. |
| **Idle aquarium**<br><img src="../release-2/media/aquarium_idle.webp" width="394" alt="Idle aquarium"><br>**Keep** · Observe how the clownfish moves without player input. | **Impasto study**<br><img src="../release-2/media/impasto_study.webp" width="394" alt="Golden sun above blue waves"><br>**New** · [Recreate the study](../../wflevels/impasto_study/README.md) with a moving light and adjustable relief. |
| **Character lineup**<br><img src="../release-2/media/spawn_study.webp" width="394" alt="Five characters on illuminated plinths"><br>Use the [World Foundry study](../../wflevels/spawn_study/README.md) to switch between the full cast and five individual portraits. | |
| **Modeled reef · anime**<br><img src="../release-2/media/style_geom_anime.webp" width="394" alt="Modeled reef · anime"><br>**Keep** · See illustrated textures on reef geometry. | **Modeled reef · realistic**<br><img src="../release-2/media/style_geom_realistic.webp" width="394" alt="Modeled reef · realistic"><br>**Keep** · Compare realistic textures on the modeled reef. |

### Scenes · 5

| Preview | Preview |
|---|---|
| **Advent 24 Buildings**<br><img src="../release-2/media/advent_24_buildings.webp" width="394" alt="Advent 24 Buildings"><br>**Keep** · Open a 3D Advent calendar and inspect individual houses up close. | **Signal Cathedral**<br><img src="../release-2/media/signal_cathedral.webp" width="394" alt="Signal Cathedral"><br>**Keep** · The repeated arches lead toward the centre of the tunnel. |
| **Crab Choir**<br><img src="../release-2/media/crab_choir.webp" width="394" alt="Crab Choir"><br>**Keep** · The dark background separates the rows of colourful crabs. | **Lunar South Pole**<br><img src="../release-2/media/moon_site01.webp" width="394" alt="Lunar South Pole"><br>**Keep** · The rocket clears the launch pad after the countdown. |
| **Condo walkthrough**<br><img src="../release-2/media/condo_639_640.webp" width="394" alt="Condo walkthrough"><br>**Keep** · The tour follows the player through the open patio doors. |   |

### Games · 10

| Preview | Preview |
|---|---|
| **Snowgoons**<br><img src="../release-2/media/snowgoons.webp" width="394" alt="Snowgoons"><br>**Keep** · The player, cabin and nearby props are all visible. | **Snowgoons in Blender**<br><img src="../release-2/media/snowgoons-blender.webp" width="394" alt="Snowgoons in Blender"><br>**Keep** · The player and house are clear of foreground branches. |
| **Q\*bert practice**<br><img src="../release-2/media/qbert_practice.webp" width="394" alt="Q*bert practice"><br>**Keep** · The full pyramid fits in the frame. | **Marble Madness**<br><img src="../release-2/media/marble-madness.webp" width="394" alt="Marble Madness"><br>**Keep** · The ball is visible on the first slope. |
| **Marble Madness 2**<br><img src="../release-2/media/marble-madness-2.webp" width="394" alt="Marble Madness 2"><br>**Keep** · The tighter view shows the shape of the course. | **Marble Madness 3D (Astra)**<br><img src="../release-2/media/marble-madness-3d-astra.webp" width="394" alt="Marble Madness 3D (Astra)"><br>**Keep** · Test Jolt physics on the Astra terrain. |
| **World 1-1**<br><img src="../release-2/media/smb_w1_1.webp" width="394" alt="World 1-1"><br>**Keep** · The player is clearly visible on the first platform. | **World 1-2**<br><img src="../release-2/media/smb_w1_2.webp" width="394" alt="World 1-2"><br>**Keep** · The underground course ends with a burst of fireworks. |
| **World 1-3**<br><img src="../release-2/media/smb_w1_3.webp" width="394" alt="World 1-3"><br>**Keep** · The treetops frame the player in mid-course. | **World 1-4**<br><img src="../release-2/media/smb_w1_4.webp" width="394" alt="World 1-4"><br>**Keep** · The player stands at the start of the castle route. |

### Data views · 4

| Preview | Preview |
|---|---|
| **Spatial file browser**<br><img src="../release-2/media/filesys.webp" width="394" alt="Spatial file browser"><br>**Keep** · Walk through a directory tree laid out as a landscape. | **Sunburst**<br><img src="../release-2/media/filelight.webp" width="394" alt="Sunburst"><br>**Keep** · The crop isolates the sunburst from the surrounding panels. |
| **Treemap**<br><img src="../release-2/media/treemap.webp" width="394" alt="Treemap"><br>**Keep** · Compare file sizes by the area each file takes up in a rectangle. | **Planetarium dome**<br><img src="../release-2/media/dome.webp" width="394" alt="Planetarium dome"><br>**Keep** · Explore the filesystem projected onto a dome. |

## Source tracking and delivery

Use device illustrations for the five native platform cards. Keep the browser player capture with its controls visible. The [browser icon](2026-12-31-world-foundry-2-card-artwork/browser_player.svg) remains an alternative. Show both iPhone and iPad on the iOS card. Use the same open shipping container for the Android and Blender builds. The [Blender icon](2026-12-31-world-foundry-2-card-artwork/blender.svg) and [Debian swirl](2026-12-31-world-foundry-2-card-artwork/debian-logo.png) come from the installed Blender application and Debian desktop artwork. The Android robot is drawn in the project palette.

For an enlarged view, run `python3 docs/plans/2026-12-31-world-foundry-2-card-artwork/preview.py` with Python Markdown installed. Open the printed HTML file and select any picture. Escape closes it.

The [original impasto reference](2026-12-31-world-foundry-2-card-artwork/impasto-shading.webp) guided the stroke layout. The feature detail and study preview use the same desktop engine capture with Sweep light off, Sun bearing at 155 degrees and Surface relief at 100. Recapture both from the same frame after changing the generator or standalone level. The proof uses local files. The [SVG generator](2026-12-31-world-foundry-2-card-artwork/draw.mjs), [Blender scenes](2026-12-31-world-foundry-2-card-artwork/render.py) and [font outline script](2026-12-31-world-foundry-2-card-artwork/type_sample.py) sit beside the outputs. Regenerate from the repository root with Node, Blender 5.0 and Python with fontTools. The optional name after `--` limits Blender to one study. Omit the separator and name for all ten.

```sh
art=docs/plans/2026-12-31-world-foundry-2-card-artwork
node "$art/draw.mjs"
python3 "$art/type_sample.py"
blender -b --factory-startup -t 4 --python-exit-code 1 -P "$art/render.py" -- phong-highlights
```

![sRGB swatches for the drawings and type study](2026-12-31-world-foundry-2-card-artwork/swatches.svg)

The browser capture comes from the local worldfoundry.org build at `/v2/play/?level=moon_site01-standalone`. Capture the whole `.browser-game-player` element in Chrome, including the controls. The asset browser uses the [manual’s screenshot](../wf-asset-browser.md) cropped just below the import button.

To recreate the per-object scale capture, build the [three-tree scene](2026-12-31-world-foundry-2-card-artwork/scale.py) from the repository root. Use the desktop debug bridge to capture the frame at 1280 × 720.

```sh
out=$(mktemp -d)
blender -b --factory-startup --python-exit-code 1 -P docs/plans/2026-12-31-world-foundry-2-card-artwork/scale.py -- "$out/scalecard"
WF_LEVEL_DIR="$out/scalecard" WF_LEVEL_OUT_DIR="$out" bash wftools/wf_blender/build_level_binary.sh scalecard
LD_LIBRARY_PATH=engine/libs engine/wf_game "-L$out/scalecard-standalone.iff" -width=1280 -height=720 --debug-bind 127.0.0.1 --debug-port 19971
```

![Pine scene colours with approximate sRGB previews of linear RGB](2026-12-31-world-foundry-2-card-artwork/scale-swatches.svg)

### Release page integration

1. Give every feature a stable artwork key in [features.js](../release-2/features.js). Keep the level IDs for demos. Reuse an approved source when useful and give different crops or overlays their own recipes. Keep one editable source per drawing, plus any generator, scene, camera preset and referenced assets needed to regenerate it.
2. Extend [sources.json](../release-2/sources.json) and [media.py](../release-2/media.py) to track those inputs, the recipe, renderer version and output digest in the [lock file](../release-2/media-lock.json). A changed shared mesh should flag every dependent view. Rebuild deterministic diagrams and renders selectively. Mark affected manual captures for review until a replacement or an explicit visual recheck is recorded. Keep full render tools out of the static preview.
3. Update the gallery to show an enlargeable graphic on every card. Keep language code below the image. Supply concise alternative text and a useful expanded caption per use. Replace the universal lower-edge crop in the dialog with full artwork after cleaning source images. Reserve space for zoom and close buttons.
4. Replace the current gallery placeholders in reviewed groups. Keep the existing artwork pipeline for captures. Verify and commit each batch, then remove unused symbols and update the [maintenance guide](../release-2/README.md).

## Release page acceptance checks

- Compare the live catalog with the art list. Extend [gallery tests](../../tests/test_release_gallery.py) to require an image and description for every card, preserve all seven samples and check that changing a shared input flags only its dependents.
- Run `python3 docs/release-2/media.py --check` and `python3 -m pytest -q tests/test_release_gallery.py`. Open the local page offline and verify image decoding, search, filters, keyboard activation and enlarged views.
- Inspect contact sheets and the real 1.95∶1 cards at viewport widths of 320, 375, 768 and 1440 pixels. Check labels, normals, axis directions, contrast and controls. Keep critical details visible at every crop. Review the complete enlarged picture separately.
- Require a distinct, readable composition on every feature, an approved visual on every demo, and no stale dependencies. Record the final counts against the catalog at review time.
