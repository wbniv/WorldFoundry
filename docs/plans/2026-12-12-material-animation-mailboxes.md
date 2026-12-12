# Engine feature request: animate a material's texture coordinates and any material slot's opacity from a mailbox

**Status:** request, written 2026‑12‑12 for Will's decision. **Needs Will's permission before any engine work** (engine changes are not allowed without it). **Rank:** T4 (a rendering change that touches the actor, the render object, the backend shaders and the exporter, on every backend).

## Why

Two gaps surfaced while writing the village sub-HOWTOs and the Marigold Plaza plan. Both are small in the engine and expensive to work around in every level.

1. **There is no way to scroll a material's UVs.** Water, waterfalls, fountains, streaming glints, conveyor-like belts and smoke textures all want a texture that slides. Every village fakes it with **moving geometry**: layers that slide one spacing per period and wrap behind an opaque brink, at fixed opacity ([water sub-HOWTO](../howto/cuckoo-clock-village/water.md)). That costs triangles, draw calls and sorting: the Gompa waterfall's large draw count is probably translucent layers breaking batches (an inference from the batching code, not measured), and translucent triangles go through a queue of 8192 triangles and 64 states.
2. **The opacity mailbox reaches only material slot 0.** `EMAILBOX_MATERIAL_OPACITY` (3051) is handled at `wfsource/source/game/actor.cc:1625` as `_renderActor->SetMaterialOpacity(0, value)`, a hard-coded slot 0. Cloudgate Gompa's smoke cards use slot 1 (a source reading of `generate.py`, which appends the plain `Gompa-cloud` material first), so the director's fade never reaches them. **Will has seen that the smoke does not fade** (2026‑12‑12). The same limit shapes every level that wants to fade a textured material that is not first.

## What exists today

| Piece | Where | Behaviour |
|---|---|---|
| Opacity mailbox | `actor.cc:1624` (write), `actor.cc:1302` (read returns zero: write-only) | Calls `SetMaterialOpacity(0, v)` |
| Setter | `wfsource/source/gfx/rendobj3.cc:405` | Takes any `idx`, clamps to 0..1, rounds to 1/255, returns if unchanged, otherwise `ApplyMaterials()`, which re-bakes the primitive list |
| Colour setter | `rendobj3.cc` (the function above it) | Also indexed by material, also re-bakes |
| UV scroll | none | Checked against the source by a test in the water and smoke sub-HOWTOs |

So the opacity half is mostly plumbing: the render object already addresses any slot.

## Proposal

### A. Slot-addressed opacity (small)

Add mailboxes for material slots 1 to 3 (for example `MATERIAL_OPACITY_1` to `MATERIAL_OPACITY_3`, next free ids after 3051; the mailbox enum is `EMAILBOX_*`), each calling `SetMaterialOpacity(slot, value)`. Keep 3051 as slot 0, unchanged. Alternative: one `MATERIAL_SLOT` selector mailbox that the next opacity write addresses. The explicit mailboxes are simpler to read in Forth and need no hidden state. Cost: re-baking the primitives when a value changes; the existing 1/255 rounding keeps that rare.

### B. Per-material UV offset (the real feature)

Add `MATERIAL_UV_U` and `MATERIAL_UV_V` (slot 0, with slot-addressed variants as in A) that move a material's texture coordinates by an offset, with wrap.

- **Do it in the shader, not the bake.** Re-baking every primitive every frame (what `SetMaterialOpacity` does on change) is too expensive for a value that changes each frame. Pass the offset as a uniform per material draw (the modern backend, `gfx/glpipeline/backend_modern.cc`, already has per-draw uniforms such as `u_alpha_cutout`).
- **Wrap inside the atlas cell.** Levels pack many images into one perm page, so a plain `fract(uv + offset)` would wrap across the page. The shader needs the cell's origin and size (from the material's texture rectangle) and wraps inside it. The Gompa "shader repeat inside a packed tile" spike ([renderer spikes](../investigations/2026-12-06-gompa-renderer-spikes/README.md)) is the starting point; it is the same wrap. Mip levels at the cell edge need care (the packed-atlas bleed noted in the minified-surfaces standard).
- **Fixed-point precision:** keep the offset in a float uniform and bound it per period so it stays precise over hours (a pure function of the clock, like every other motion, HOWTO T2).
- **Backends:** the modern GL backend (Linux, Android) first. **Metal (iOS, macOS) should strive for parity, but parity is not strictly required** (Will, 2026‑12‑12): where Metal is behind, the new mailboxes are documented as ignored there, not blocking. Any fixed-function path needs the same explicit rule. This request does not check which backends carry the other mailboxes, which is the first question for the implementer.

### C. Exporter and docs

Add nothing to the exporter if the offset is purely a mailbox; document mailboxes 3048 to 3051 and the new ones in `docs/level-building.md` (they are undocumented today) and in the water and smoke sub-HOWTOs, and change those sub-HOWTOs' "no UV scroll" statement.

```mermaid
flowchart LR
    D["Level director<br/>(zForth, clock function)"] -->|"write mailbox"| A["Actor::WriteMailbox<br/>actor.cc"]
    A -->|"A: slot-addressed<br/>SetMaterialOpacity(slot, v)"| R["RenderObject3D<br/>rendobj3.cc"]
    A -->|"B: SetMaterialUVOffset(slot, u, v)"| R
    R -->|"A: re-bake on change"| P["Primitive list"]
    R -->|"B: material state only,<br/>no re-bake"| M["Material"]
    M -->|"uniform per draw"| S["Fragment shader:<br/>wrap inside the atlas cell"]
```

## Benefits, in numbers to be measured

| Today (moving geometry) | With B |
|---|---|
| A waterfall or fountain is several sheets of triangles sliding and wrapping behind a brink, fixed opacity, translucent so they sort and break batches | One sheet per fall or fountain, texture slides, and opacity can still vary |
| Counted against the 8192-triangle, 64-state translucent queue | One or a few triangles per sheet |
| Lake and fountain "scrolled" proposals in the Marigold Plaza plan must be rebuilt as geometry | They can be authored as the plan first wrote them |

Measure on cast1 before and after for the Gompa waterfall (draws, triangles, frame time A/B/A, [measuring on cast1](../howto/cuckoo-clock-village/measuring-on-cast1.md)), and say so in the result. No number here is measured yet.

## Plan

1. **Spike (desktop engine, container):** add A and B behind a build flag in a branch; draw a textured quad scrolling inside an atlas cell; check the cell-edge wrap and a mip level.
2. **Tests:** a unit test that each new mailbox reaches the right material slot (mock render object); a render comparison that an unused build is byte-identical to today's frames (every existing level, no change); the zForth VM host recording the new writes (the existing hosts stub them).
3. **Port Gompa's smoke** to A and check that the smoke fades (it should, once its slot is addressed), with a before and after capture. Port the Gompa waterfall to B as the cost test, and take the cast1 A/B/A.
4. **Backends and docs:** Metal strives for parity, with a documented "ignored" rule if it is not ready (not a blocker), and the same rule for any fixed-function path; update `level-building.md`, the sub-HOWTOs and the Marigold Plaza plan.
5. **Approval gate:** Will approves before step 1, because it changes the engine.

**Verification:** the existing engine test suites pass unchanged; the unused-build frame comparison is identical; Gompa's smoke fades on the desktop engine and on cast1; the waterfall's draw and triangle counts and frame time are recorded A/B/A.

*No mockup: this is an engine-internal change with no screen of its own. The first thing anyone sees is the Gompa smoke fading and the waterfall sheet sliding, which are the verification captures.*
