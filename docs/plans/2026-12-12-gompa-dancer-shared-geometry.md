# Shared geometry for Cloudgate Gompa's dancers

**Status:** parked 2026‑12‑17 (Will); proposed for review 2026‑12‑12, nothing built. **Purpose:** determine whether the existing shared-model-geometry work can reduce the cost of the six dancers while preserving their individual appearance and the hour show.

## Why this scene

The six exported dancer models each contain 614 vertices. Their vertex positions, face data and `LRIG` payloads are byte-identical; their per-vertex UV/colour data differ. Each model is about 30 KB. The director supplies a different dark/light robe palette for each dancer. Their construction is in [`town.py`](../../wflevels/monastery_village/town.py), palette rig setup in [`generate.py`](../../wflevels/monastery_village/generate.py), and palette assignments in [`director.py`](../../wflevels/monastery_village/director.py).

The unmerged `feat/shared-model-geometry` branch (`c368eac6d`) was developed for texture variants in Finding Your Way, including a pair of Temple piers. It separates shared positions and faces from each appearance's UV/colour and materials; it also handles static Jolt collision meshes. It is not on `2026-new-level`. A 2026-12-12 merge assessment found conflicts in `rendobj3.cc`, `rendobj3.hp` and `levcomp-rs/src/main.rs`.

The branch rejects shared models carrying `LRIG` or `DFRM` because those paths can write vertices or face normals. Gompa's dancers use `LRIG` for their per-instance costume palettes, with zero position weights. The current mainline supports those dancers; the restriction is in the unmerged shared-geometry implementation. Identical exported data establish a candidate, not an expected FPS gain or a measured memory saving.

```mermaid
flowchart LR
    subgraph Today
        A["Dancer 0: positions, faces, UV/colour, rig"]
        B["Dancer 1–5: their own positions, faces, UV/colour, rig"]
    end
    subgraph Candidate
        G["One shared immutable geometry: positions + faces"]
        P0["Dancer 0: own appearance + palette"]
        P1["Dancers 1–5: own appearances + palettes"]
        G --> P0
        G --> P1
    end
    A -. investigation .-> G
    B -. investigation .-> G
```

The palette path is the unresolved part: a shared model currently cannot carry `LRIG`. The diagram is a proposed arrangement, not an implemented design.

## Decisions and authorization

- **Approach to palette-only rigs:** investigate whether a validated palette-only `LRIG` can safely coexist with shared immutable faces, or whether a separate per-instance palette mechanism is cleaner. Trace every write and lifetime, including copies, room unload/reload, material changes and renderer backends. Describe tradeoffs and choose based on evidence; do not assume zero authored weights make every rig operation safe.
- **Engine permission:** Will's permission for the existing branch carries through for merging those same changes. Any new engine changes beyond that branch and ordinary conflict resolution need a concrete proposal and explicit permission before editing engine code. This plan does not grant that permission. Asset, script and tool investigation can proceed independently.
- **Performance comparison:** each independently tested feature must be switchable through a live level setting in the same running build. Keep the camera and other settings fixed, show FPS, record setting values and measurement windows, and preserve normal defaults. If shared versus unshared geometry cannot be switched with the existing engine, document the limitation and seek engine permission before implementing a switch. Do not present separate builds as satisfying this requirement.

## Rig investigation and proposed engine change

**Read-only finding, 2026-12-12:** the dancers' director calls `lion-pose` once per actor with four zero pose channels and two costume colours. The existing `LionDeformer::Pose` nevertheless walks and writes every actor vertex, recomputes and writes every face normal, then calls `SetLionPalette`. Zero weights alone are not a general proof of no deformation: the lion rig's trunk calculation includes a gape-dependent operation that does not multiply by weight. Gompa currently supplies zero gape, but another caller need not. A shared-face model in the old branch explicitly refuses writable faces and rejects any `LRIG` at load, so simply permitting zero-weight rigs would be unsafe. See [`mesh_deformer.cc`](../../wfsource/source/renderassets/mesh_deformer.cc), [`lionfish_deform.h`](../../wfsource/source/renderassets/lionfish_deform.h), and [`director.py`](../../wflevels/monastery_village/director.py).

`SetLionPalette` changes the dark and light colours on palette-enabled materials, which the renderer reads per material. A normal on-disk model constructs its own materials, but the render-object copy path can share material storage; it creates a separate material array when `LRIG` is present. Sharing the geometry must preserve that per-instance isolation, including copy construction and any static-render cache. The old branch shares an immutable face array and keeps its own vertex array per appearance; it must not allow a deformation path to write that shared face array.

**Recommended design to review:** introduce an explicit palette-only per-actor operation, separate from `lion-pose`, which updates the actor's own palette-enabled materials without binding a deformer, writing vertices or requesting writable faces. Author the dancers to use it and omit their palette-only `LRIG`; keep rejecting actual `LRIG`/`DFRM` on shared geometry until independently supported. Integrate the existing shared-geometry branch first in a reviewable candidate, preserving its validation and lifetime rules. Verify whether a copy must detach materials before a palette update and how each backend and static cache observes palette changes; do not assume either. This is a proposal, not an implemented or tested design. It changes engine scripting/actor/render paths and needs Will's explicit permission before those new changes are made.

The proposal needs tests for independent actor and copied-object palettes, repeated colour updates, shared geometry immutability and lifetime across unload/reload, both rendering paths, and rejection of a genuinely deforming shared rig. Compare the six dancer appearances and the hour show with the original. A live shared/unshared switch may itself require additional engine support: investigate and propose it separately before implementation. No live switch or device performance result has yet been established.

## Work and gates

1. **Inventory and baseline.** Confirm the six committed cooked models and record hashes, per-chunk byte sizes, positions, faces, UV/colours, material and rig data. Verify palette changes, movement, spin, visibility and hour-show timing. Record the current desktop and cast1 appearance with the same chosen camera and time; capture all six costumes. Establish how much data is duplicated on disk, in engine allocations and on the GPU, distinguishing measured from calculated values.
2. **Review the branch against mainline.** Preserve the original branch and its fixtures. Inspect all merge conflicts and changes since its October base. Run its exporter/compiler, malformed-input, loader, lifetime and Jolt tests after a reviewable integration. Check whether current authoring tools produce the shared format; document any missing exporter work. Exercise room unload/reload, repeated level transitions, actor destruction, copies and existing ordinary models. Record the branch's known untested copy-constructor path and establish a valid test or a specific blocker.
3. **Resolve palette support.** Trace the `lion-pose` palette update and rig deformation paths to determine what mutates and when. Prepare a concrete proposal covering the selected design, affected engine files and backends, validation of unsupported rigs, ownership and tests. Obtain explicit permission for new engine changes before implementing them. A successful implementation must keep all six independent palettes and reject or safely handle rigs that deform shared data; it must not silently share mutable state.
4. **Build a controlled comparison.** Put shared geometry on a live level setting with the current scene as the default, if the existing engine supports it. If it does not, describe the needed change and seek permission as above. Freeze the APK and verify its actual bundled level and settings. Use coordinator-owned sessions only, preserve the installed APK and device settings, and restore and verify them after testing.
5. **Measure on cast1.** At a fixed hour-show moment and fixed camera, compare shared off → on → off in the same running build. Keep dancers, palettes, animation, display mode and all other settings fixed; read settings back, show FPS and record warm-up, timestamps, sample windows, mean and weakest five-second FPS for each phase. Record total PSS and GL mtrack as whole-app snapshots, engine allocation and asset sizes separately, and peak memory only if actually measured. Capture each costume and the animation before and after; test switching repeatedly and room/level transitions. If the live switch cannot be built without unapproved engine work, stop the performance comparison and report that limitation.
6. **Decide.** Report measured memory and FPS changes, visual or behavioral differences, implementation complexity and remaining risks. Recommend merge, revision or retaining the branch. Complete applicable device and backend tests before claiming the feature ready; no benefit is assumed from matching geometry alone.

```mermaid
flowchart TD
    A["Inventory models and trace palette writes"] --> B["Review branch and resolve existing conflicts"]
    B --> C{"Does safe palette support need new engine code?"}
    C -- Yes --> D["Prepare proposal and obtain permission"]
    C -- No --> E["Build and verify candidate"]
    D --> E
    E --> F{"Can a live setting switch shared geometry?"}
    F -- No --> H["Document limitation; propose engine change and obtain permission"]
    H --> F
    F -- Yes --> I["Cast1: off → on → off, fixed camera and settings"]
    I --> J["Compare FPS, memory and appearance; restore device"]
    J --> K["Decide whether to integrate"]
```

## Acceptance

- The six dancers preserve their individual colours and look, motion and visibility through the hour show and after repeated changes and reloads.
- The comparison uses a single running build and a live switch for the feature, with camera, other settings and measurement windows recorded; any inability to do so is explicitly reported.
- The original APK and device state are restored and verified. Evidence identifies the frozen build, level bytes and coordinator jobs.
- Correctness, lifetime and collision tests cover the integrated format, including malformed input and relevant supported backends. Any remaining untested path is named.
- A decision about merging is based on observed benefit and maintenance cost; this plan itself changes no engine code.
