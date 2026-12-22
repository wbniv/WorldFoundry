# Who owns a light?

**World Foundry · Lighting investigation · 22 December 2026 · Revision `6671e338a`**

**Keep the mailbox ranges. Change who writes the values.** The engine already gives each light its own power and each mesh its own emission. Færy Garden ties them together again in its director. At night, setting Emission to zero also turns off the light on eight doorsteps.

**Follow-up · Garden script corrected.** The findings below describe the original revision. Changes 1, 2 and 4 are now implemented in the garden. Its director reads the sixteen porch actors’ live positions and uses the clock fade independently of the Emission slider. The lantern prop carries the wick at a local Z offset of −0.52. The beech and engine recommendations remain open.

The [corrected sweep](2026-12-22-lighting-mailboxes/corrected.csv) held the wick at **14** with **eight** porches active at night and **2.9736** with **four** active at dusk throughout 100% → 50% → 0% → 100%. At 23:00:04 the desktop GL local-light captures at [100%](2026-12-22-lighting-mailboxes/local-100.png) and [0%](2026-12-22-lighting-mailboxes/local-0.png) matched outside the FPS digits. The [regression test](../../tests/test_faery_garden.py) also moves an unselected porch into the foreground and checks that the director selects it on the next tick.

## Original behaviour at 6671e338a

![Færy Garden on desktop GL, with the keeper and the cottage lights](../howto/lighting/garden.png)

*Færy Garden, desktop GL. This image identifies the scene. The readings below come from the director running in the zForth test host.*

The **Emission** slider controls luminous surfaces. **Lantern light** and **Cottage spill** control the pools of light. A useful test is to turn down the luminous surfaces while keeping both pools on. The original director changed all three.

<!-- measurements -->

| Local time | Emission | Scene multiplier | Wick power | Active porches | Highest porch power |
|---|---:|---:|---:|---:|---:|
| 17:58:26 | 100% | 0.2124 | 2.9736 | 4 | 0.8071 |
| 17:58:26 | 50% | 0.2124 | 1.4868 | 4 | 0.4036 |
| 17:58:26 | 0% | 0.2124 | 0 | 0 | 0 |
| 23:00:04 | 100% | 1.0000 | 14 | 8 | 3.8 |
| 23:00:04 | 50% | 1.0000 | 7 | 8 | 1.9 |
| 23:00:04 | 0% | 1.0000 | 0 | 0 | 0 |

**The global mailbox stayed constant at each time.** In [the garden director](../../wflevels/faery_garden/director.py), `mc-density` computes the night factor as `(1 - daylight)^2` and sends it to `SCENE_EMISSION`. It also multiplies that factor by the Emission percentage and stores the result in global user cell 593. The wick and porch power calculations both read 593. At night, 100 × 0.14 gives 14 for the wick and 100 × 0.038 gives 3.8 for a fully lit porch. At zero, both products vanish.

**Proposed result.** At 23:00:04, changing only Emission should leave the wick at 14 and eight porches active, with a peak power of 3.8. The luminous surfaces and their halos should change. Preserve the existing dusk fade and default appearance.

## System and actor describe different things

**System** tells the author who defines the mailbox behaviour. **Actor** tells the script whose value it addresses. The same number can identify a system control on thousands of actors. A local system control uses the actor’s own implementation and requires no allocated user cell.

| Scope | Engine-defined system mailbox | Script-defined user storage |
|---|---|---|
| Level | `SCENE_EMISSION` (1939) applies one multiplier to all emitters. | Cell 593 currently holds the garden’s combined dimmer. The renderer has no contract with that cell. |
| Actor | `POINT_POWER` (3052) on a Point or `EMISSION_SCALE` (3053) on a mesh. | Local cells beginning at 2000, allocated on the actor when a script needs private state. |

![Proposed ownership. Blender supplies defaults to actors. The director writes actor controls and an optional global fade. The renderer reads actor and scene state for the frame.](2026-12-22-lighting-mailboxes/ownership.svg)

The [zForth host](../../engine/stubs/scripting_zforth.cc) selects the current actor for `write-mailbox` and the specified actor for `write-actor-mailbox`. [ActorMailboxes](../../wfsource/source/game/actor.cc) handles local system IDs. Global system IDs reach [LevelMailboxes](../../wfsource/source/game/mailbox.cc). A director can read and write another actor directly. The write reaches its handler immediately. A script that already ran reacts on its next update.

In this example `wick`, `hearth` and `lantern` push actor indices. The first two lines copy half the wick’s intensity to a different light. The last two demonstrate progressively wider scope.

```forth
INDEXOF_POINT_POWER wick read-actor-mailbox
0.5 * INDEXOF_POINT_POWER hearth write-actor-mailbox
0 INDEXOF_EMISSION_SCALE lantern write-actor-mailbox
0.5 INDEXOF_SCENE_EMISSION write-mailbox
```

Keep colour (3048–3050), power (3052), range (3055) and shadow (3056) on the light. Keep emission scale (3053) and local reception (3054) on the mesh instance. Reserve 1939 for an intentional scene-wide fade. Bloom, exposure and resolution belong to the view. The [script reference](../reference/scripted-light-controls.md) lists ranges and examples.

## Six changes worth making

### 1. Let the porch actors supply their positions

**Finding from source.** The [generator](../../wflevels/faery_garden/generate.py) places sixteen points. The director’s `spill_words` independently calculates their positions, fills 48 global user cells (1400–1447) and sets flag 1448. A moved lamp can illuminate its new doorstep while the director ranks it using its old position.

**Proposal.** Read `X_POS`, `Y_POS` and `Z_POS` from each unparented porch actor with `read-actor-mailbox`. Keep the window gates, camera test, nearest-eight selection and ninth-candidate fade in the director. Only the duplicate coordinates and initialization flag go away. These reads are suitable for the stationary porch actors. For a parented light, the renderer computes a world position from its parent and offset.

**Check.** Move a lit porch across the eighth-place boundary without changing the site table. The selected actors must follow the actual move. Exercise 0, 7, 8, 12 and 16 houses. Compare the cost of live reads before claiming a performance gain.

### 2. Separate the wick’s glow from the light it casts

**Measured in the garden.** The shared dimmer in cell 593 makes independent comparisons impossible. The [plain room study](../howto/lighting.md) already demonstrates that the renderer can move the pool without moving the luminous material.

| Point by the left lamp | Point moved right |
|---|---|
| ![Left lamp emits and the wall is lit on the left](../howto/lighting/study_lit.png) | ![Left lamp still emits while the wall is lit on the right](../howto/lighting/study_move.png) |

**Proposal.** Apply the Emission percentage only to visible emission. Use the same clock-derived night factor for point lights, multiplied by their own power, visibility gates and selection fades. The existing **Lantern light** and **Cottage spill** controls remain independent.

**Check.** Repeat the recorded sweep. Then turn off only Lantern light. The wick should still glow, and the porches should stay lit. Turn off Cottage spill separately and verify the reverse.

### 3. Respect Blender’s authored intensity

**Finding from source.** The [beech preview](../plans/2026-12-22-gnome-cuckoo-village/preview.py) sets both lanterns to 1.5 and the hearth to 1.2 in Blender. Its director writes those same constants every tick. An artist can change a Point and see that edit disappear on the first update.

**Proposal.** Keep `POINT_POWER` as an absolute intensity. First try generating the script’s base values from the same authored data the [exporter](../../wftools/wf_blender/export_level.py) uses. Apply the switch and flicker to that fixed base. Never multiply last frame’s output repeatedly. If several independent controllers need to compose at runtime, evaluate a separate actor-local multiplier then.

**Check.** Author one lantern at twice the other’s intensity. Toggle both off and on, jump the clock and reload. The ratio should return to 2:1. Verify that the fire oscillates about the edited base without drift.

### 4. Attach the garden light to the lantern

**Finding from source.** The garden animates `Tool5`, then repeats the swing calculation to place `WickLight` with three position writes. The beech already exports a light attached to the carrying actor.

**Proposal.** Give the garden point a `Light parent` referencing `Tool5` and measure the wick offset in prop coordinates. Animate the prop once. Keep the bridge blocker and primary slot. Preserve the existing power gate when the prop is hidden. The [level renderer](../../wfsource/source/game/level.cc) already applies the parent transform. This is an object attachment. Bone attachment remains outside the current exporter.

**Check.** Compare the wick centre against the existing motion at both swing extremes and under the bridge. Test the keeper’s absence, the handoff and a camera cut. Check for a detached pool or light from a hidden lantern.

### 5. Preserve live values when render assets reload

**Risk identified in code.** [Actor::BindAssets](../../wfsource/source/game/actor.cc) reads emission scale and reception from the Mesh OAD when lighting is active. [Active room management](../../wfsource/source/room/actrooms.cc) unbinds and rebinds stationary actors. Rebinding can overwrite a live mailbox edit. The single-room desktop captures do not exercise this path.

**Proposed engine change.** Initialize both values once on the actor from its OAD. On each bind, copy the current actor values into the new render object, as the engine already does with actor scale. Preserve writes made before a render object exists. A newly created actor starts from its authored defaults.

**Check.** On one of two actors sharing a mesh, write 0.25 to emission scale and disable reception once. Leave the room far enough to evict its assets, then return without another script write. Read back both mailboxes and capture both instances. The neighbour must remain unchanged.

### 6. Identify scene lighting settings explicitly

**Risk identified in code.** [Level::ReadLightingControls](../../wfsource/source/game/level.cc) discovers a settings holder by looking for the label `Bloom intensity`. It then copies every stored field into a map keyed by name. A second settings holder can overwrite a value according to load or edit order.

**Proposed engine change.** Declare one owner for the shared [lighting settings](../../wfsource/source/oas/scenelighting.inc) through the settings registry. Bind only the known lighting fields by stable identifiers. Diagnose duplicate ownership. Preserve automatic lighting for scenes containing points or emitters without a settings holder. A separate invisible `SceneLighting` actor would add no useful state.

**Check.** Load a bare room, a room with one Point, a room with emission alone, a level with a valid settings holder and one with an unrelated field called Bloom intensity. Verify live edits, duplicate-owner diagnostics and the ordinary scene’s pass bypass.

## Implementation order

| Step | Work | Evidence needed |
|---|---|---|
| 1 · Level scripts | Separate emission and point power, then replace the porch coordinate cache. | Repeat the zForth sweep and move one porch across the selection boundary. |
| 2 · Authoring | Derive base power from authored values and attach the garden wick to its prop. | Edited power survives toggles. The light follows the swing and remains blocked by the bridge. |
| 3 · Engine review | Preserve actor state through rebinding, then register the scene controls explicitly. | Two-room regression and settings isolation tests. Obtain separate engine approval before implementation. |
| 4 · Renderer comparison | Use the same camera, time, exposure and light state for Standard and WATERCOLOR. | Compare appearance and FPS over time only after the controls operate independently. |

## Reproduce the measurements

Run the [probe](2026-12-22-lighting-mailboxes/probe.py) from the repository root with Python and the C/C++ compilers used by the [garden test](../../tests/test_faery_garden.py). It compiles the clock test host in a temporary directory. It reads the garden’s actor map and settings, runs the generated director and records the last power write to each point per tick.

```sh
python3 docs/investigations/2026-12-22-lighting-mailboxes/probe.py
```

The current probe reads the authored porch locations into the test host. Compare its output with the corrected sweep above. To reproduce the original failure, run the probe from revision `20543e909` with that revision’s director. The [baseline CSV](2026-12-22-lighting-mailboxes/baseline.csv) includes the return to 100%. Both times reproduced their initial readings. The run used 16 houses, six residents and enabled Window lights, Lantern light and Cottage spill. The test host supplies director defaults for the remaining properties. The readings describe script output before rendering. They establish neither perceived brightness nor a frame-rate change.
