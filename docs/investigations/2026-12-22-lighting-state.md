# What should a light remember?

**World Foundry · 22 December 2026 · Design review at `d7e5e8d1b`**

An artist doubles a lantern’s power in Blender. A script makes it flicker. The player turns it off, leaves the room and returns. **The lantern should still be off. When relit, it should flicker at the new brightness.** Three decisions determine whether that works.

| Order | Decision | Status |
|---|---|---|
| 1 · [#5](#persistence) | Keep live mesh values on the actor across room changes. | Reset path found in source. Two-room reproduction pending. |
| 2 · [#3](#power) | Give the artist the base intensity and the director a multiplier. | Duplicate power values confirmed in the generator. |
| 3 · [#6](#registration) | Register shared lighting settings explicitly. | Label-based discovery confirmed. Collision test pending. |

The [original mailbox investigation](2026-12-22-lighting-mailboxes.html) covers all six findings. Færy Garden now reads porch positions from actors, separates emission from illumination and attaches the wick to its prop. The three remaining proposals below require separate approval for engine work. This document describes a design, with no implementation changes.

## 5 · Preserve the actor’s live state {#persistence}

Imagine two lanterns sharing one mesh. Extinguish the left lantern with a single script write. If the room is unloaded to free graphics memory, the actor can outlive its render object. Which value should the replacement render object receive?

| Event | Existing code, predicted | Proposed behaviour |
|---|---|---|
| Create both actors | Both use emission scale 1 | Both use emission scale 1 |
| Set the left scale to 0 | Left dark, right glowing | Left dark, right glowing |
| Evict the room’s render assets | Actors retain their fields | Actors retain their fields |
| Bind the same actors again | Left can reset to 1 | Left stays at 0, right stays at 1 |
| Destroy and recreate the left actor | Authored default | Authored default unless saved state restores it |

The [room manager](../../wfsource/source/room/actrooms.cc) unbinds stationary objects when a room leaves the active set. On re-entry, [Actor::BindAssets](../../wfsource/source/game/actor.cc) reads `Emission scale` and `Receive local light` from the Mesh OAD again when scene lighting is active. This can discard both a previous runtime override and a write made before the first bind. A director rewriting every tick can mask the problem.

**Proposed lifecycle.** Follow the existing actor-scale pattern. Initialization must be independent of which room first activates the lighting pass.

<!-- lifecycle -->

1. **Construct.** Read the authored values once into the actor. Defaults are 1 for emission scale and enabled for reception.
2. **Write.** Update the actor immediately. If it has a render object, forward the values to that instance.
3. **Bind or rebind.** Apply the actor’s current values to the new render object. Keep the shared mesh and material unchanged.
4. **Unbind.** Release graphics resources. Keep the actor fields until the actor itself is destroyed.

This concerns the lifetime of one actor. Saving across a restart is a separate feature. No new mailboxes are needed.

**Acceptance test.** Use two stationary actors sharing a mesh and a second room far enough away to trigger actual eviction. Set the first actor’s scale to 0.25 and disable reception once. Confirm unbinding occurred, return and read both actors before another script write. Expect 0.25/off and 1/on. Capture both in the same view. Repeat with a pre-bind write and with a newly created actor.

## 3 · Keep Blender in charge of base power {#power}

![The lantern carrier and the pool of light on the boards in the Under the Beech desktop study](../plans/2026-12-22-gnome-cuckoo-village/checks/lantern-on.png)

*Under the Beech desktop study. The wick’s visible glow belongs to the mesh. The orange light on the boards comes from a Point.*

The [current level generator](../../wflevels/gnome_cuckoo_village/generate.py) sets native Blender energy to 4π times the intended engine intensity. The [exporter](../../wftools/wf_blender/export_level.py) converts that energy back to engine units. The duplication happens when the director writes absolute power every tick. Editing only the authored lantern from 1.5 to 2.5 therefore lasts until the first enabled tick.

| Point | Authored intensity | Director output today | Suggested base for visual parity |
|---|---:|---|---:|
| Carrier and trail lanterns | 1.5 each | 1.5 × enabled | 1.5 each |
| Fireplace | 2.8 | (2.76 ± 0.2185) × reveal × enabled | 2.76 |
| Room fill | 0 | 3 × darkness × reveal × enabled | 3 |
| Porch | 0 | 4 × window factor | 4 |
| Perch | 0 | 0.66 × window factor | 0.66 |

The [window factor](../../wflevels/gnome_cuckoo_village/performance.py) already includes darkness, the window switch and a gain of 0.87. Retain that gain once. The fire’s current mean is 1.2 × 2.3 = 2.76 at full reveal. Preserving its motion calls for a relative amplitude of 0.095 / 1.2, about 7.92%. Choosing 2.8 as the new mean would brighten the fire by about 1.45%.

**Migration detail.** Three points start at zero. Multiplying those zeros would leave them permanently dark. Give each a nonzero base and initialize its animation gate before the first visible frame. Check for a flash on startup and resume. Use the same approach for the garden’s wick and porch points, whose current peak powers are 14 and 3.8.

### Three ways to avoid duplicate constants

| Approach | Engine change | Trade-off |
|---|---|---|
| Generate script constants from the authored lights | No | One authoring source. Runtime edits still disappear at the next absolute write. |
| Read the base once into a local user cell per actor | No | Needs allocated storage and initialization. Later base edits leave the cached value stale. |
| Add `POINT_POWER_SCALE` as a local system mailbox | Yes | Base and animation remain independently editable. Requires a defined read/write contract and tests. |

**Recommendation.** Keep `POINT_POWER` (3052) as the readable and writable base, initialized from the OAD. Default the proposed actor-local `POINT_POWER_SCALE` to 1. Multiply the two once while gathering lights. Use the effective value for the fixture budget and rendering. Never feed the previous frame’s product back into the next frame.

<!-- power-demo -->

For example, 2.5 × 0.8 gives 2.0. A scale of zero turns off the pool without erasing the base. A director can compute a single scale from switch × daylight gate × flicker. Give that product one writer so competing scripts cannot overwrite each other. Keep visible emission independent through `EMISSION_SCALE`. No mailbox number has been reserved for the proposal.

**Acceptance test.** Set one lantern to twice the other’s base. Toggle both off and on, edit the brighter base while off, then relight. Verify the new ratio, a time jump, a room rebind and a long flicker sequence without cumulative drift. Compare against the existing default at matched clock times.

## 6 · Register the lighting settings explicitly {#registration}

[Level::ReadLightingControls](../../wfsource/source/game/level.cc) currently recognizes a settings holder by finding one stored field whose key equals `Bloom intensity`. It then converts every stored field on that holder to an integer and puts it in a map keyed by name. The render loop consults that map for each view.

A rename can prevent discovery. Two matching holders can overwrite each other’s values in load or edit order. Unrelated fields are copied even though the renderer consumes only lighting values. These are source-level risks. No conflicting live level has been demonstrated, and no performance cost has been measured.

**Proposal.** Let the settings registry declare an optional lighting group. Each level designates one provider. Resolve stable field identifiers at registration, validate types and units, and refresh a typed settings structure on load or relevant edits. Reject duplicate providers with both actor names. Use renderer defaults when no provider exists.

<!-- registry -->

[Under the Beech](../../wfsource/source/oas/beechsettings.oas) and [Level Render Settings](../../wfsource/source/oas/levelrendersettings.oas) include [scenelighting.inc](../../wfsource/source/oas/scenelighting.inc). [Færy Garden](../../wfsource/source/oas/faerysettings.oas) declares its own fields interleaved with garden controls. Share the definition while preserving the garden’s default bake, reflection and live switches. Verify saved field IDs and regenerate the settings catalogue. The provider examples are alternatives for a level.

### What belongs in the typed settings?

| Group | Fields and types |
|---|---|
| Bloom | Enabled (bool), intensity, radius, threshold and softness (floats), quality (integer) |
| Image | Exposure and emission (floats), scene bloom and conserve energy (bools) |
| Surface effects | Baked light and reflection (bools) |
| Rendering | Scene resolution and lighting view (enums), compact composite and distant light culling (bools) |

Convert percentages to factors once at the settings boundary. Keep this structure inside the engine. A new invisible Blender actor would add another object to maintain without supplying any light positions or material properties.

**Acceptance test.** Load a plain room, a point-only room and an emission-only room with no provider. Verify ordinary pass bypass and automatic activation respectively. Then test one valid provider, an unrelated field called Bloom intensity, a renamed display label and two competing providers. Compare all live settings before and after migration in both villages.

## Which values deserve a mailbox?

| Value | Owner and interface |
|---|---|
| Colour, range, shadow and base power | Light actor, local system mailboxes |
| Power multiplier | Light actor, proposed local system mailbox |
| Emission scale and local light reception | Mesh actor, existing local system mailboxes |
| Intentional fade across every emitter | Level, global system mailbox `SCENE_EMISSION` (1939) |
| Bloom, exposure, debug view and resolution | Registered settings. Consider an exposure mailbox only if scripts need animation. |

**Order of work.** Fix the lifetime problem first. Then establish the base-power contract and migrate both villages. Finally, prove explicit registration with lighting before generalizing it to WATERCOLOR, Impasto or hemisphere fill. Each change has its own acceptance test and can be reviewed independently.

[Scripted controls](../reference/scripted-light-controls.md) · [Lighting HOWTO](../howto/lighting.md) · [Garden measurements and comparison](2026-12-22-lighting-mailboxes.html#probe)
