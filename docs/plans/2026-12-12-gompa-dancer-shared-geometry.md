# Shared geometry for Cloudgate Gompa's dancers

**December 21, 2026 · Live comparison built.** [Implementation and evidence](../investigations/2026-12-20-material-overrides.md#live-comparison-in-gompa). Use the existing exporter and ordinary models. Shared is the default. Keep Original for live comparisons in Gompa alone. Earlier captures label Shared as Split. The [22-clock audit and reconstruction](../investigations/2026-12-20-material-overrides.md) supersede the December 12 proposal to merge `feat/shared-model-geometry` for this level. No engine changes are required for the split experiment.

## Level implementation

```mermaid
flowchart LR
    Body["One body model with neutral rig"] --> Actors["Six independent body actors"]
    Palette["Six existing robe palettes"] --> Actors
    Motion["One pose per dancer"] --> Actors
    Motion --> Masks["Six rigid mask actors"]
    Tiles["Six original mask tiles"] --> Masks
    Cells["Group or solo visibility"] --> Actors
    Cells --> Masks
```

1. In [town.py](../../wflevels/monastery_village/town.py), extract the mask ellipsoid from `dancer()`. Build one body with `Town.shared` and place it six times with `Town.place`. Keep each mask at its original local coordinates about the body origin. Keep the existing orange, yakpale, horn, green, yellow and blue tile assignments. Leave Mesh Name blank. Never force unequal payloads under one name.
2. In [generate.py](../../wflevels/monastery_village/generate.py), give the six bodies the same neutral rig metadata as today. Use an explicit role or name set for rigged actors. A broad Dancer prefix would also rig the masks. Keep body names compatible with brocade selection in [texture_selection.py](../../wflevels/monastery_village/texture_selection.py). Masks are ordinary unrigged, non-colliding render actors. Place both at the same initial doorway pivot. Keep the original actor indices stable by appending comparison actors.
3. In [director.py](../../wflevels/monastery_village/director.py), set the same dark and light robe colors once on each body, including the comparison bodies. Preserve the drummer and cymbalist. The mask has no palette operation. Ordinary model loads keep private writable data. Do not alias mutable face normals through a render-object copy.
4. In [timeline.py](../../wflevels/monastery_village/timeline.py), compute x, y, z and heading once per dancer. Send exactly those values to body and mask in the same tick, including vertical bounce and the quarter-to solo. Avoid a one-frame lag from reading back another actor's transform.
5. For a comparison build, add a live **Dancer models** radio setting on MonasterySettings with Original and Shared (default). Regenerate the schema, capabilities and Android settings. Keep the existing group and solo conditions, each gated by the selected mode, with separate cells for the two sets. Dancer 0 and mask 0 also appear at :45. Keep inactive actors hidden. Initialize both sets of palettes once. Write the current pose to the active set on the same tick as its visibility, including a switch mid-spin.
6. Inspect the resulting asset map by room. The split set must have one packed body and six mask models. Compare against the [offline result](../investigations/2026-12-20-material-overrides/variants.csv). Record actual package sizes from separate single-mode builds. The comparison build deliberately contains both sets.

## Acceptance and measurement

- First verify all six body references, independent robe colors and masks after reload. Test an hour show, entry and return, the solo, the hidden interval, a time jump and repeated switches. Compare matched desktop frames at close range with identical camera, lighting and clock. Check the mask edges, lighting and attachment during motion.
- Use the coordinator for cast1. Freeze one comparison APK. Set a fixed camera and repeatable hour-show moment, show FPS and record settings readback, build hashes and job evidence. Run Original → Split → Original in one process. Record FPS over time in six complete five-second windows per leg following warm-up. Keep all other settings fixed. Report actor and draw counts alongside FPS. Do not claim a speedup from file size.
- Both sets may remain resident when hidden. A visibility switch measures rendering and update cost only. Record memory of the combined build separately. Use isolated builds for footprint accounting and label them separately. Actual live buffer sharing or load/unload measurement needs a separate engine design and approval if existing facilities cannot switch it.
- Restore the original settings and device state. Ship the split only if the extra actors and draws are worthwhile and the appearance matches. Remove the unused comparison assets from a production build or the storage saving disappears.

## If the extra actors cost too much

A smaller alternative would bind a per-actor atlas tile to an explicitly identified mask region. The [offline proof](../investigations/2026-12-20-material-overrides.md#exact-reconstruction-of-the-six-masks) verifies the required offsets. Keep one complete mesh. Resolve a validated, authored UV region and target tile at load time on private vertices before primitive construction. Reject mixed triangles and out-of-range tiles. Derive UVs from immutable source values to avoid accumulating shifts. No runtime duplicate search is needed.

That option needs explicit engine approval before implementation. It would affect actor metadata and binding, model loading in `gfx/rendobj3.cc`, validation in the exporter and compiler, and cache invalidation if selection becomes live. Test copy isolation, unload/reload, unchanged collision and bounds, cached and dynamic rendering across GL, Android, WebGL and Metal. Keeping the current neutral rig avoids changing palette semantics. A future independent palette setter and resident geometry sharing are separate proposals.
