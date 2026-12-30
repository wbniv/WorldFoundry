# Lighting a World Foundry scene

Start with the surface you want to see. A lantern needs a bright wick, a pool of light on the boards and sometimes a soft halo. Each has its own control. A clock face beside it should stay readable when the lantern passes.

| Lantern on | Point power and emission scale at zero |
|---|---|
| ![Amber wick, lit hand and pool on the boards](../plans/2026-12-22-gnome-cuckoo-village/checks/lantern-on.png) | ![Same camera, painted wick and neutral boards](../plans/2026-12-22-gnome-cuckoo-village/checks/lantern-off.png) |

These are desktop GL captures of **Under the Beech**. Frame counters in this guide are startup samples. The [village plan](../plans/2026-12-22-gnome-cuckoo-village.md#firelight-below-the-beech) also shows the hearth comparison.

## Choose what to author

| Desired result | Where to edit | First check |
|---|---|---|
| Readable shaded faces | Ambient Light actor | Inspect the side turned away from the sun. |
| Sunlight with a direction | Directional Light actor | Rotate it and check the face normals. |
| Warm patch on a nearby wall | Blender Point with Light OAD | Move it sideways and watch the patch follow. |
| A lamp that stands somewhere, on any material, even in a dark room | [Light actor of type Lamp](#lamps-in-a-place) | Set the ambient light to zero. The lamp still shows. |
| Shadows from turning rings, discs, balls and rods | [Light actors of type Blocker](#lamps-in-a-place) | Switch the lamp's shadows off and on. |
| A luminous wick inside a dark cage | Wick material slot, `EMIS` and `ESTR` | Inspect the emission view. Keep the bars opaque. |
| Soft fringe around a visible wick | Shared bloom settings | Inspect filtered bloom with **Scene bloom** off. |
| Fixed indirect light under an arch | Baked irradiance, `LMAP` and UV2 | Compare the same view with **Baked light** off and on. |
| Reflection of the primary light on a pond | Horizontal water slot, `WATR` | Move the lamp with reflection enabled. |

Start with the [base lighting recipe](../level-building.md#lighting--every-level-needs-directional-and-ambient). One ambient and up to three directional sources form the base. Prelit surfaces retain their authored colour under this lighting. Local illumination has a separate receiver flag. For baked surfaces, unwrap a second, non-overlapping UV set and rebake after changing static geometry. Keep moving props out of the bake. See [shader authoring](shaders.md) for material constraints and bake commands.

## Build a lantern in Blender

1. **Model the visible parts.** Give the wick its own material slot. In **Material Properties → World Foundry Shader**, select **Emission** and set **Emission power** to 2.25 for the beech example. Use a warm base colour that reads well without bloom. Keep the frame on Standard.
2. **Add a Point.** Attach the World Foundry Light schema to a native Blender Point. Position it just outside the wick where it can illuminate the hand. Use the native colour, power and custom distance. For the beech, start with 18.85 W and a cutoff of 3 world units. One unit here represents 10 cm.
3. **Attach it.** Parent the point to the exported lantern object, or select the point in the lantern actor’s **Linked light** field. Both methods can name the same owner. The exporter records the relative offset. The runtime applies the owner’s position and rotation. Multiple owners, missing references and bone parenting fail export. Use a separate moving actor for the prop.
4. **Protect the dial.** Leave **Receive local light** enabled on the boards and disable it on the dial and hands. Split the case into another actor if it should catch the light. **Emission scale** starts at 1 and applies to all emitting slots on that instance.
5. **Choose a primary source.** Reserve **Primary light** for the moving lantern if it needs a reflection or shadow. To block its light, assign **Light blocker** to a solid actor whose world bounding box fits the obstruction. A blocker also requests the primary slot. Check the box at both ends of the motion.
6. **Test separately.** Set **Point power scale** to zero to inspect the luminous wick alone. Restore the scale to 1 and set emission scale to zero to inspect the pool alone. Switch both off to extinguish the lamp. The painted surface remains visible. See [scripted controls](../reference/scripted-light-controls.md) for live changes.

The [exporter](../../wftools/wf_blender/export_level.py) divides native Point energy by 4π. A power of 18.85 W becomes approximately 1.5 in the engine. Custom distance is copied in scene units and defaults to 7 when disabled. The supported intensity range is 0–1024 and the cutoff range is 0.01–1024. The shader softens falloff near the source and fades to zero at the cutoff. Treat the conversion as a starting point for tuning. Use an explicit Ambient actor for fill. A native Point now exports as Point.

Leave the base power in Blender. Give a lamp that starts dark a **Point power scale** of 0 so it cannot flash before its first script update. Combine the switch, time of day and flicker into one multiplier and write it to the Point actor. A scale of 1 restores the authored brightness. Rebuild levels with Point actors after updating the Light schema.

## Compare Blender and runtime

An artist adjusting a lantern in Blender should be able to judge how bright the wick looks, where the light falls and whether the clock remains readable. Preserving the numeric power through export is only the first check.

1. Choose a representative pose and time of day. Match camera position, field of view, aspect ratio and scene scale. Record Blender’s render engine, view transform and exposure alongside the runtime settings.
2. Compare the Blender render and the runtime frame side by side. Start with bloom off. Check the colour and brightness on the same nearby surface, the falloff across the floor and the shadow under the handle. Then compare the finished look with the intended effects enabled.
3. Change one lamp’s power in Blender and export again. Verify that the same surface responds in the same direction and by a comparable amount, including after the director starts. Repeat with the lamp moving or flickering at a matched phase.

World Foundry’s range cutoff, box blocker and bloom can differ visibly from Blender’s rendering. Record any important mismatch with the paired views. Prefer a shared export conversion or a Blender preview adjustment over an unexplained per-level correction in the director.

## Choose the mailbox scope

The engine defines both local and global lighting controls. From a director, use an actor index for a local system mailbox. The same ID addresses a different value on each instance. A global system mailbox has one value for the level.

| Intent | zForth write | Scope |
|---|---|---|
| Turn off the lantern’s pool of light | `0 INDEXOF_POINT_POWER_SCALE wick write-actor-mailbox` | Local to the Point |
| Turn off the wick’s emission | `0 INDEXOF_EMISSION_SCALE lantern write-actor-mailbox` | Local to the mesh actor |
| Halve the scene emission multiplier from its default | `0.5 INDEXOF_SCENE_EMISSION write-mailbox` | Global to the level |

Here `wick` and `lantern` supply actor indices. The global multiplier leaves point power unchanged. See [mailbox scope rules](../level-building.md#mailbox-scope-rules) for direct reads and writes from another actor.

## Lamps under the viewer's control

The [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md) lets the viewer choose and move its lamps, from its settings form or with the arrow keys. Everything is in its director, [`lighting.py`](../../wflevels/triple_axis_tourbillon/lighting.py), so another level can copy it. The parts to know:

- **Aim a directional light by turning its actor.** Its light travels along the actor's own +X. For a lamp at bearing *b* (0° from the viewer, 90° from the right) and height *h*, write (b + 90) ÷ 360 to `INDEXOF_ROTATION_C` and h ÷ 360 to `INDEXOF_ROTATION_B`.
- **Colour and strength are one thing:** mailboxes 3048 to 3050 on the light actor, red, green and blue, each stopping at 1. Scale all three together when one would pass 1, or a bright warm lamp turns white.
- **Spare lamps start black.** A room takes three lights of type Directional or Lamp together. Place the extra ones after every other actor, so no actor number moves.
- **Leave room.** At full ambient light no lamp shows. The clock's scenes use 15 to 34% ambient and lamps that add up to at most 1 with it.
- **A script can write a setting.** `property! ( value actor field -- status )` does what the form does with a row. Status is 0 when the row does not exist, is locked, or the value is out of range. The arrow keys use it, so the form shows where the keys left the lamp.
- **`aim-dial ( x y z opacity -- )`** draws the small dial for one frame: where the lamp is, seen from the viewer (x right, y away, z up). It dims when the lamp is behind.
- **Rows named Turn and Raise on a sheet named Lighting lock themselves** while a row named Movement is on its fourth choice or later ([`lighting_settings.hp`](../../wfsource/source/game/lighting_settings.hp)). A locked row is dimmed with a padlock, and its help says why.

To let the viewer see the lamps while changing them, give the level [a form that stands in the scene](../level-building.md#a-form-that-stands-in-the-scene).

## Lamps in a place

A Directional light is a sun: the same direction everywhere. A **Lamp** has a place, so its light grows stronger towards it and its highlight moves across a surface. Unlike a Point, it works on ordinary, impasto and [metal](shaders.md#metal) materials, uses smooth normals, and lights a surface that has no other light. It takes one of the room's three light slots. The [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md) uses it for Distance, Spread, Lamp shape and Ring shadows.

Give a Light actor **lightType** Lamp. It shines along its own +X, like a Directional light.

| Field | What it does |
|---|---|
| Lamp reach | Where its light ends. **0 is a sun**, and then the renderer uses the programs it always used |
| Lamp power, Lamp limit | The light is power ÷ (d² + power ÷ limit) at distance d, faded to zero at the reach. The limit is the most it comes to however close, so a near surface does not burn out |
| Lamp cone | Degrees across the beam. 0 shines all round |
| Lamp length | A strip along its own Y, for long highlights. Matte light and shadows stay those of a point at its middle |
| Lamp shadows, Lamp size | Whether Blockers stop its light, and its radius: a larger lamp has softer shadows |

**Shadows are worked out, not drawn.** A Light actor of type **Blocker** gives no light. It stands for a simple solid: a Ring or Disc facing along its own Z, a Sphere, or a Capsule along its Z. A room takes four. Set **Light parent** to the moving part it stands for, and it turns with it. A ring with slots still casts a solid shadow, and parts without a Blocker cast none.

From a script, on the Lamp's actor: `POINT_POWER`, `POINT_RANGE` (the reach), `POINT_SHADOW`, `LAMP_CONE`, `LAMP_LENGTH`, and `X_POS` to `Z_POS` ([reference](../reference/scripted-light-controls.md)).

- **Keep the lamp inside the room.** An actor that leaves every room is removed, and the next write to it stops the engine.
- **Keep the brightness while you move it.** With a limit of 1.5, a power of 3 d² keeps the light at distance d the same as the sun's.
- **Each kind of lamp has its own programs,** linked the first time they are drawn: with or without a beam, a strip, and each set of blockers. Expect a short stop when a viewer first switches one on.
- **What it costs on a weak device** is in the [engine lighting plan](../plans/2026-12-25-engine-lighting.md#what-each-costs-on-cast1). A Chromecast HD holds 30 fps with one lamp and ring shadows at 900 rows, not at 1080: a script asks for fewer by writing `DISPLAY_HEIGHT`, and 0 gives the full size back. Measure before you turn one on by default.

These draw a Lamp as a sun: Apple Metal, which logs `Lamp unavailable for this backend, treating it as a sun` once; scene lighting (glow and Points); mirrors; mattes; and reloaded custom shaders.

## Follow one frame

| Stage | Data and owner |
|---|---|
| Export | [Light fields](../../wfsource/source/oas/light.oas) carry the source and references. [Mesh fields](../../wfsource/source/oas/mesh.inc) carry instance controls. The shared model owns the material slots. |
| Update | Scripts change the light actor or the receiver. [Level](../../wfsource/source/game/level.cc) resolves the parent transform and blocker, then gathers one primary and up to eight additional sources. |
| Draw | The [renderer](../../wfsource/source/gfx/renderer_backend.hp) receives a snapshot for the view. Each draw carries its own emission multiplier and receiver flag. A shared mesh can appear at two brightnesses. |
| Resolve | The renderer filters the visible emission, composites bloom and applies exposure before the HUD. A solid cage can hide the wick. Blocking its light on the floor requires a blocker or a shorter range. |

A point or an emitting mesh requests scene lighting. Whole-scene bloom and non-neutral exposure can also request the pass. A plain room with default settings bypasses it. No special lighting actor or reserved director address range is needed. Use [the shared settings group](../../wfsource/source/oas/scenelighting.inc) in a settings holder for live image controls. Choose one provider per level from BeechSettings, FaerySettings and LevelRenderSettings. For a new type, register its generated layout in Level’s settings switch. The [binding code](../../engine/scene_lighting_settings.hpp) validates offsets, field types and ranges and caches IDs. Display labels can change freely. Duplicate providers fail at load with both names.

**Check the camera style.** Modern GL and Metal can combine scene lighting with underwater absorption, caustics and [WATERCOLOR](shaders.md#camera-styles-and-watercolor). [Cel bands](shaders.md#cel-shading) adjust directional shading on participating materials and leave scene lighting active. For submerged emitters, distance attenuates the surface and its bloom source once. See the [underwater checks](shaders.md#underwater-lighting).

The primary slot stays reserved even at zero power. Additional points at zero effective power (base × scale) consume no fixture slot. Competing primary sources and excess fixtures are skipped in registration order with a capacity warning. Choose active lights in the director when there are more candidates. Distance culling reduces shader work after selection. A point just outside the camera can still illuminate a visible surface.

## Choose which lights a draw needs

The director chooses which sources are active in the scene. The shared GL and GLES renderer can then reduce the work for each draw. A light outside the camera view still matters if its **range** overlaps a visible surface.

| Rendering control | Færy Garden default | When it helps |
|---|---|---|
| Skip unreachable lights | On | When no local light can contribute to a draw, the renderer can use a simpler shader. |
| Filter lights per draw | Off | When only some secondary lights might reach a static draw, the existing shader receives a shorter list. The primary light stays separate. |
| Specialize vertex lighting | On | Surfaces using interpolated lighting can use a dedicated shader. This choice is independent of how many lights reach them. |

For example, one mesh might need fixtures 1 and 4 while another needs 4 and 6. If the renderer batches them, it uploads 1, 4 and 6 once each in their original order. The shader still checks the exact distance at each fragment. The meshes keep their own transforms. A large floor that overlaps every light can still need the full list.

![Two meshes share fixture 4. Their batch uses three fixtures and keeps both transforms.](../plans/2026-12-24-per-draw-light-selection/batch.svg)

Filtering works with light skipping on or off. Streamed draws and draws with unreliable bounds retain the full list. A primary reflection can remain visible on water beyond the light's ordinary range. Keep that reflection when checking a scene in motion. See [how to expose the controls in another level](../level-building.md#enable-per-draw-light-selection).

## Inspect the result

| Lighting view | What to look for |
|---|---|
| 0 · Final | Hands and numbers remain distinct as exposure changes. |
| 1 · Emission | With **Scene bloom** off, only authored luminous surfaces contribute. Check the wick behind the bars. |
| 2 · Filtered bloom | Adjust radius for spread and intensity for brightness. With whole-scene bloom, check threshold and softness against pale walls. |
| 3 · Local lighting | Move the point. Check its range, blocker and receiver flags independently of the halo. |

If a wall stays dark or the light appears on the wrong side, use the [troubleshooting checks](../level-design-troubleshooting.md#local-lights-and-bloom). Compare the same view with the pass disabled on an unsupported renderer before relying on a glow for legibility.

## Three working examples

### Færy Garden

![Desktop garden with the moving light and porch lights](lighting/garden.png)

The [director](../../wflevels/faery_garden/director.py) moves the lantern prop, controls the bridge shadow and reads sixteen porch positions to choose up to eight nearby fixtures. The wick follows its parent. Changing Emission leaves point power unchanged. See the [lighting investigation](../investigations/2026-12-22-lighting-mailboxes.md). Inspect [the generator](../../wflevels/faery_garden/generate.py) for the baked scenery and the [original performance study](../diagnostics/faery-garden-2026-12-21/README.md) for the earlier implementation.

On cast1, [both orders of the moving night test](../diagnostics/faery-garden-lap-2026-12-22/fixture-orders.svg) improved average FPS with filtering on. The slowest 15 seconds stayed at 19.93 FPS across all four 800 × 450 laps. The [detailed comparison](../plans/2026-12-24-faery-garden-light-filter-validation.md) explains why filtering remains optional.

### Under the Beech

![Three flames below the small mantel clock](../plans/2026-12-22-gnome-cuckoo-village/checks/hearth-on.png)

The [preview generator](../plans/2026-12-22-gnome-cuckoo-village/preview.py) moves three flame shapes at different rates and varies one warm point. The travelling lantern owns the primary slot. Hold camera 2 for the home or 3 for the lantern. Run from the repository root with the desktop player built.

```sh
v=docs/plans/2026-12-22-gnome-cuckoo-village
bash "$v/build_preview.sh"
bash "$v/run_preview.sh" 17 --property=BeechSettings.Camera=2
```

#### Compare ground lighting in the playable village

In [Under the Beech](../../wflevels/gnome_cuckoo_village/README.md#adaptive-ground-on-gl), force Winter and hold a camera. Three controls affect different parts of the work.

| Control | What it changes |
|---|---|
| Rendering → Adaptive winter ground | Switches between the original winter mesh and a fixed grid with smaller cells near the lantern. Woodland terrain stays unchanged. |
| Rendering → Skip unreachable lights | Lets GL select a simpler program for a whole draw when no active local light can reach it. |
| Lighting → Cull distant lights | Checks distance per pixel inside the full lighting program. |

All three default to on in this village. To isolate subdivision, toggle only **Adaptive winter ground**. To isolate whole-draw rejection, hold the layout fixed and toggle only **Skip unreachable lights**. Keep the lantern lit in both comparisons. See the [tile maps and Cast1 results](../investigations/2026-12-22-beech-light-coverage.html#ground) and [mesh authoring steps](../level-building.md#subdivide-large-surfaces-around-local-lights).

### A plain room with two copies of one mesh

Both lamps use `left.iff`. The [study generator](../plans/2026-12-22-gnome-cuckoo-village/light_study.py) places the point independently of the visible material. The seven runs below use the same camera and no level-specific lighting script.

| Change | Desktop GL capture | Expected result |
|---|---|---|
| Start | ![Warm left lamp](lighting/study_lit.png) | Amber spill on the left. Only the left lamp emits. |
| Move the point | ![Light on the right](lighting/study_move.png) | Spill moves right. The left lamp still glows. |
| Change colour | ![Blue spill](lighting/study_blue.png) | Blue light on the wall, amber wick. |
| Enable both emitters | ![Both glowing](lighting/study_both.png) | The second lamp gains a halo. The first keeps its brightness. |
| Disable wall reception | ![Neutral wall](lighting/study_reject.png) | The wall loses the warm patch. The halo remains. |
| Delete the point | ![Emission only](lighting/study_emission.png) | The luminous material still activates the pass. |
| Remove emission too | ![Ordinary material](lighting/study_plain.png) | Both painted surfaces remain. The log shows no lighting pass. |

Recreate these checks with Blender, the level build environment, a desktop display and Python with Pillow. The [checker](../plans/2026-12-22-gnome-cuckoo-village/check_study.py) checks shared mesh references, samples the captured pixels and checks pass activation in each log.

```sh
v=docs/plans/2026-12-22-gnome-cuckoo-village
bash "$v/build_preview.sh" --study
python3 "$v/check_study.py" /tmp/beech-study --capture
```

## Choose the scene resolution

**Auto renders at 800 × 450 on Chromecast HD and Chromecast 4K** for all levels using the modern GL scene lighting pass. The scene is scaled to the output viewport. The camera framing, UI, FPS overlay and display mode stay unchanged. Other devices retain their existing Auto behavior.

At 800 × 450 a widescreen scene has square samples. In a fixed Færy Garden comparison, cast1 gained 56% more scene pixels for about 0.8 FPS less than its previous 640 × 360 default. Cast2 gained 8 FPS compared with 1280 × 720. The [decision and measurements](../plans/2026-12-22-chromecast-auto-resolution.md) cover the test conditions and the tradeoff for other scenes.

![Mean FPS in the fixed Færy Garden comparison at six resolutions. Auto selects 800 × 450 on both Chromecasts.](../diagnostics/faery-garden-gpu-2026-12-22/auto-resolution.svg)

Leave **Scene resolution** at **Auto** to inherit the shared policy. Full, Half and Third explicitly select a divisor of each viewport dimension. An authored choice such as Under the Beech’s Full takes precedence. For a one-launch GL comparison, pass `--scene-size=640x540` or a comma-separated list of sizes. This diagnostic option overrides the level value and enables frame profiling. Check the `Scene lighting` log entry for the allocated scene dimensions and `surface=` for the output.

## Measure and release

Replay the same moving route with the same starting time, population, resolution, exposure and animation phase. Show FPS and hide the settings panel. Change one live setting at a time in the same build. Compare rolling five-second FPS, the slowest 15 seconds, long presentation gaps and the complete lap. Revisit each setting's slowest stretch in both runs. Repeat in reverse order before changing defaults.

Record the device, backend, settings and active light count. For the Beech diagnostic use off → on → off, settle for five seconds after each change and record three complete 30-second windows. Use fixed views to check image differences. The seven separate room builds above check correctness only.

**Verification on 22 December 2026.** The migrated garden, village preview and seven room variants rendered on desktop GL. Recheck GLES, WebGL 2, Metal, fallback appearance, context recovery and sustained device performance before claiming parity. Earlier garden captures describe the earlier renderer path.
