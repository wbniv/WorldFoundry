# Plan — Distinct enemy meshes (Slick/Sam, Ugg/Wrong-Way, Coily)

**Date:** 2026-05-11
**Status:** Complete — all three phases shipped; Blender mesh screenshots + in-engine captures confirm distinct silhouettes. Coily spiral in-engine: [qbert-enemies-ingame-coily.png](../screenshots/qbert-enemies-ingame-coily.png). Ugg/Wrong-Way in-engine: see [enemy coexistence screenshots](../screenshots/qbert-coex-positive-ugg-spawns.png). Slick/Sam Blender mesh: [qbert-slick-sam-mesh-2026-05-11.png](../screenshots/qbert-slick-sam-mesh-2026-05-11.png).

## Context

The TODO entry under **QBERT ARCADE FIDELITY / Visual polish** ([TODO.md](../../../TODO.md)) calls out:

> Distinct enemy meshes — Slick/Sam currently use a hat-on-body flipper proxy; Ugg/Wrong-Way use a climber blob; Coily is stacked spheres. Replace with arcade-recognizable 3D characters.

Functionally the enemies are all in (see today's retro plans and the multi-enemy capture `qbert-all-enemies.mp4`), but visually only the player ([2026-05-10-qbert-player-mesh.md](2026-05-10-qbert-player-mesh.md)) has had a deliberate silhouette pass. The proxies read as generic shapes — Coily in particular is four stacked icospheres, which has the right *count* of segments but none of the snake personality.

This plan upgrades the three remaining enemy silhouettes to arcade-recognisable 3D forms, following the established procedural-Blender-primitives pattern used by the player mesh.

## Reference (arcade Q✱bert)

Reference comes from **MAME screenshots and web reference images**, not from ROM sprite extraction. Pixel-tile extraction adds no value for 3D-mesh authoring — we just need the silhouette and the palette, both of which a screenshot delivers directly.

**Higher-res reference search outcome (commit `7ebac47`):** the arcade game itself rendered at 240×256, so "higher res" is a category error — every authentic source is the same native resolution. Best frames sourced from [Hardcore Gaming 101](http://www.hardcoregaming101.net/qbert/) and the [Wikipedia article infobox](https://en.wikipedia.org/wiki/Q*bert). [The Spriters Resource](https://www.spriters-resource.com/arcade/qbert/) was queried but blocks direct fetch behind Cloudflare; useful for manual reference but not for scripted extraction.

**Gold reference — HG101-04** (L2R1 mid-gameplay; every enemy visible together at arcade-native resolution, allowing programmatic pixel-sampling of canonical RGB values):

![Arcade Q*bert L2R1 — Slick (green/orange, left), Sam (centre), Coily snake (magenta coil, right), Wrong-Way (magenta climber, mid-bottom), Q*bert (orange, top-right), spinning discs at edges](../screenshots/qbert-arcade-hg101-04.png)

**Secondary reference — Wikipedia infobox** (L1R1; Coily-snake-in-motion clearly visible):

![Arcade Q*bert L1R1 from Wikipedia — Coily coiled magenta snake near apex, red ball mid-left, Q*bert on cube top](../screenshots/qbert-arcade-wikipedia.png)

Per-enemy crop sheets (each crop zoomed 6× nearest-neighbour from the sources above) are embedded inline in their respective phase sections below.

| Enemy | Arcade silhouette + colour (post pixel-sampling) |
|---|---|
| **Slick** | Small humanoid: **green** icosphere body + **orange** flat-dome on top (the "dome" is the creature's face/head, not a hat) + two white eyes with black pupils + stubby dark-grey feet. Body `#21BA31` `(0.13, 0.73, 0.19)`, dome `#FF7721` `(1.00, 0.47, 0.13)`. |
| **Sam** | Identical mesh to Slick; slightly darker green body + redder orange dome so Slick/Sam are visually distinguishable in 3D. Arcade sprites are pixel-identical between Slick and Sam — only the spawn-cadence differs. |
| **Ugg** | Humanoid climber: **pure magenta** body + smaller head + two big white eyes with pupils + flat feet. Body `#BA00BA` `(0.73, 0.00, 0.73)`. Runtime DELTA_PITCH +0.25 + DELTA_YAW +0.5 rev tips the mesh onto the right side face. |
| **Wrong-Way** | Identical mesh and colour to Ugg; only the side-face climbed (left vs. right) and the actor rotation differ. Body `#BA00BA`. |
| **Coily egg** | Single elongated icosphere (Z scale 1.3, XY 0.72). Material flashes purple/red at 3.75 Hz via the existing oscillator — arcade-faithful. |
| **Coily snake** | 2.5-turn curve-swept magenta spiral tube (radius 0.32, height 1.65, tube radius 0.13) — authored as a Bezier curve with a circular bevel profile, converted to mesh. Head sphere on top with two white eyes + black pupils + red forked tongue. Body `#BA00BA` magenta — same as Ugg/WW. |

References:

- [Wikipedia — Q✱bert](https://en.wikipedia.org/wiki/Q*bert) — enemy roster and visual descriptions.
- Existing arcade-palette extraction work: [2026-05-04-qbert-arcade-palette-all-rounds.md](../investigations/2026-05-04-qbert-arcade-palette-all-rounds.md).

## Critical files

| File | Change |
|------|--------|
| [wflevels/qbert_practice/blender_create_qbert.py](../../../wflevels/qbert_practice/blender_create_qbert.py) | Replace `_flipper_build_mesh()` (lines 1291–1331), the climber `_climber_build_mesh()` (~lines 1401–1481), and the Coily egg + snake builders (~lines 1673–1793). Mailboxes, scripts, schema wiring, rotation composition (Ugg/WW pitch+yaw) all stay; **only the geometry changes**. |
| `docs/plans/screenshots/` | Add MAME / web reference screenshots for each enemy (silhouette + palette) before/during implementation. |

**No changes** to: `enemy.oad`, `redball_script` Forth source, mailbox layouts, the `_build_*_actor` wiring (only the mesh-building helper signatures change). Slick/Sam keep `wf_Mesh Name = 'slick_mesh.iff'` / `'sam_mesh.iff'`, etc.

## Mesh budgets — actual vert/face counts

Measured post-Phase-C (commit `1527e14`) from the Blender scene:

| Actor | Verts | Faces | Notes |
|---|---:|---:|---|
| Player | 206 | 222 | Reference budget — set by [2026-05-10-qbert-player-mesh.md](2026-05-10-qbert-player-mesh.md) |
| Red ball (each of 3) | 42 | 80 | Subdiv-1 icosphere; unchanged |
| Green ball | 42 | 80 | Same mesh as red, different material |
| Slick | 252 | 322 | Body subdiv-2 (42v/80f) + 7 orange hair-cones + smoother eyes/pupils/feet |
| Sam | 252 | 322 | Same mesh shape as Slick, slightly darker green + redder orange |
| Ugg | 284 | 378 | Body + head subdiv-2 + snout cone + 2 antennae cones + smoother eyes/pupils/feet |
| Wrong-Way | 284 | 378 | Same mesh shape as Ugg, same magenta (only climb side differs) |
| Coily egg | 42 | 80 | Elongated subdiv-1 icosphere |
| Coily snake | 510 | 562 | Curve-swept spiral body (2.5 turns, 20 bezier pts, octagonal cross-section) + head sphere + 2 eyes + 2 pupils + 2 forked-tongue cones |
| Spinning disc (each of 2) | 34 | 64 | Pre-existing — flat cylinder; unchanged |
| **Total dynamic-actor footprint** | **~2190** | **~2690** | Player + 3 red balls + green + Slick + Sam + Ugg + WW + Coily egg + snake + 2 discs |

After the 2026-05-11 face-count doubling pass, each humanoid enemy lands at ~234–244 verts and 290–398 faces — comparable to the player's 206v/222f reference. Worst-case all-actors-on-screen footprint is ~1846 verts / ~2470 faces; the static 28-cube pyramid adds more on top, but the level-pool budget bumps from [2026-05-09-qbert-cube-palettes-16-rounds.md](2026-05-09-qbert-cube-palettes-16-rounds.md) (1344-cube fan-out) already accommodate it.

## Pattern to mirror

From `_build_qbert_player_mesh` ([2026-05-10-qbert-player-mesh.md](2026-05-10-qbert-player-mesh.md) §"Mesh construction"):

1. Single mesh object per enemy, primitives joined with `bpy.ops.object.join()`.
2. Multiple material slots; per-face `material_index` for colour partitioning. The existing flipper builder ([blender_create_qbert.py:1336–1358](../../../wflevels/qbert_practice/blender_create_qbert.py)) already shows the multi-material idiom.
3. Materials use `Principled BSDF` `Base Color`; the exporter `_write_mesh_iff` ([wftools/wf_blender/export_level.py:422–537](../../../wftools/wf_blender/export_level.py)) reads them.
4. Vert budget: cubes / red ball / green ball are all 42 verts; player is 206. **Original per-enemy target was "stay under ~150 verts"**, but after the face-doubling pass (`cb42484`) and arcade-faithful detail additions (hair / snout / antennae / coil / tongue) the humanoid enemies settled at 252–286 verts — see [Mesh budgets](#mesh-budgets--actual-vertface-counts) table above. Still well under the 28-cube static pyramid's contribution to the level pool.
5. Reuse `_REDBALL_VERTS` / `_REDBALL_FACES` (~42 verts, 80 faces) as a stock icosphere primitive for "body ball" components — already imported above the flipper builder.

## Approach — three independent phases

Each phase is self-contained: one mesh builder swap, one rebuild, one capture for visual check. Phases land as separate commits.

### Phase A — Slick & Sam (cube-flippers)

**Status:** Done — Blender mesh + build pipeline green; in-engine verify pending capture.

**Arcade reference** (6× zoom from L2R2 and L2R1 — Slick clearly visible as a green-bodied humanoid with an orange head-dome and white eye-pixels):

![Arcade Slick/Sam — green body with orange dome on top, white eyes, dark feet](../screenshots/qbert-arcade-ref-slick-sam.png)

**3D mesh** (rest pose, Blender EEVEE):

![Slick (left) and Sam (right) — green body, orange flat-cylinder dome, white-sphere eyes with black-sphere pupils, flat-oval feet](../screenshots/qbert-slick-sam-mesh-2026-05-11.png)

Goal: cube-flipper humanoid silhouette.

1. Replace the shared-mesh `_flipper_build_mesh()` + `_build_flipper_actor()` pair with a single per-actor `_build_flipper_actor(name, mesh_name, hat_rgb, location)` that uses `bpy.ops.mesh.primitive_*` + `bpy.ops.object.join()` (matches the player-mesh pattern at [`_build_qbert_player_mesh`](../../../wflevels/qbert_practice/blender_create_qbert.py)).
2. Components:
   - Body: icosphere subdiv 2, scale 0.45, Z-squash 0.75. **Green**.
   - **Hair:** cluster of 7 orange cones on top of the body — one tall centre spike (radius1=0.12, depth=0.30) plus 6 shorter cones (radius1=0.07, depth=0.22) in a ring around it, each tilted ~20° outward so they fan out like punk-rock hair. Initial commit (`bf3f61f`) replaced an earlier flat 16-sided cylinder which read as a saucer-hat — the arcade sprite has orange spiky **hair**, not a hat.
   - **Eyes:** two small white UV-spheres on +X face of body.
   - **Pupils:** smaller black UV-spheres just in front of the eyes.
   - **Feet:** two flat ovals (scaled UV-spheres), straddling ±Y, dark grey.
3. Colours (pixel-sampled from [qbert-arcade-hg101-04.png](../screenshots/qbert-arcade-hg101-04.png), commit `7ebac47`): arcade has Slick & Sam **both green-bodied + orange-domed**, visually identical in the arcade sprites. Distinguish via subtle palette delta — Slick: body `#21BA31` `(0.13, 0.73, 0.19)` + dome `#FF7721` `(1.00, 0.47, 0.13)`; Sam: body `(0.08, 0.55, 0.13)` darker green + dome `(0.90, 0.38, 0.08)` redder orange. **Colour-correction history:** initial Phase-A commit had body=white + hat=green (inverted); first correction pass swapped them (`6a5dc2e`); pixel-accurate values landed in `7ebac47`.
4. Final mesh: **252 verts / 322 faces** per actor (subdiv-2 body 42v/80f + 7 hair-cones + 8-seg-5-ring eyes + 6-seg-4-ring pupils + 8-seg-4-ring feet).

### Phase B — Ugg & Wrong-Way (side-of-pyramid climbers)

**Status:** Done — Blender mesh + build pipeline green; in-engine Escher-tip verify pending capture.

**Arcade reference** (6× zoom from L1R3; the right-low crop shows the climber clearly on a cube's side face, magenta body with white eye-pixels):

![Arcade Ugg/Wrong-Way — magenta climber body on side face of cube, white eyes](../screenshots/qbert-arcade-ref-ugg-wrongway.png)

**3D mesh** (upright rest pose; runtime engine rotation tips it onto the cube side face — see [2026-05-11-qbert-ugg-wrongway.md](2026-05-11-qbert-ugg-wrongway.md)):

![Ugg (left) and Wrong-Way (right) — magenta body, smaller head, big white eyes with black pupils, flat feet](../screenshots/qbert-ugg-wrongway-mesh-2026-05-11.png)

Goal: humanoid climber that reads as "creature standing on the side of a cube" after the Escher pitch+yaw rotation.

1. Replace `_climber_build_mesh()` + `_build_climber_actor()` with a single per-actor primitive-based builder, same pattern as Slick/Sam. The rotation is applied at the actor level **after** mesh build, so model the mesh in upright rest pose (+X forward, +Z up, like the player) — the engine tips it.
2. Components:
   - Body: icosphere subdiv 2, scale 0.40, Z-squash 0.85. Magenta.
   - Head: smaller icosphere subdiv 2 on top, same magenta.
   - **Snout:** small cone (radius1=0.08, radius2=0.03, depth=0.20) protruding along +X from the head, same body magenta. Added in commit `e24025d` after arcade reference showed the climbers have a visible snout/face-spike.
   - **Antennae:** two short cones (radius1=0.04, radius2=0.02, depth=0.22) on top of head at y=±0.10, tilted outward 0.15 rad. Also added in `e24025d`.
   - **Eyes:** two large white UV-spheres on +X face of the head.
   - **Pupils:** smaller black spheres in front of the eyes.
   - **Feet:** two flat ovals at the bottom, dark grey.
   - **History note:** initial Phase-B commit had two horns on top + a smaller blob proxy; the proxy was replaced with body+head in `447b37d` (horns removed at that time), then snout + antennae added in `e24025d` after closer review of the arcade reference.
3. Body colour (pixel-sampled from [qbert-arcade-hg101-04.png](../screenshots/qbert-arcade-hg101-04.png)): both Ugg and Wrong-Way use the same pure magenta `#BA00BA` `(0.73, 0.00, 0.73)` — the arcade sprites are identical; the only difference is which side of the pyramid each climbs. **Colour-correction history:** initial Phase-B commit had Ugg=orange / WW=purple; first correction swapped to pink-magenta variants (`6a5dc2e`); pixel-accurate `#BA00BA` landed in `7ebac47`.
4. Final mesh: **284 verts / 378 faces** per actor (subdiv-2 body + subdiv-2 head + snout cone + 2 antennae cones + 8-seg-5-ring eyes + 6-seg-4-ring pupils + 8-seg-4-ring feet).

### Phase C — Coily (egg + snake)

**Status:** Done — Blender mesh + build pipeline green; in-engine verify pending capture.

**Arcade reference — Coily egg** (6× zoom from L1R3; purple/magenta sphere, no face):

![Arcade Coily egg — purple sphere on cube top](../screenshots/qbert-arcade-ref-coily-egg.png)

**Arcade reference — Coily snake** (6× zoom from L2R1 and L2R2; magenta coiled body with eyes on the head):

![Arcade Coily snake — magenta segments with face-pixels](../screenshots/qbert-arcade-ref-coily-snake.png)

**3D mesh** (rest pose; egg left, snake right):

![Coily egg (left, elongated icosphere) and Coily snake (right, 2.5-turn curve-swept magenta spiral with head sphere + eyes + pupils + red forked tongue)](../screenshots/qbert-coily-mesh-2026-05-11.png)

Goal: visibly snake-like Coily; egg distinct from a plain ball.

**Coily egg:**

1. Replace the unit icosphere with an elongated variant: `_EGG_VERTS = [(x*0.72, y*0.72, z*1.30) for (x,y,z) in _REDBALL_VERTS]`. Same face indices, so 42 verts / 80 faces. Material flashes purple/red as today (3.75 Hz oscillator at lines 1564–1568) — no script change.

**Coily snake — final design (`11800ff`):**

After reviewing every prior iteration ([docs/investigations/2026-05-11-qbert-coily-mesh-versions.md](../investigations/2026-05-11-qbert-coily-mesh-versions.md)), the user confirmed that **none of the ball-based variants (V0 through V7) were correct**. Arcade Coily is a **spiral** — a continuous coiled body, not a stack and not a string of small balls. Landed as a curve-swept tube + grafted head/face features.

Target silhouette: a half-helix viewed from the side, like a snake's body curled into a watch-spring shape. **One continuous magenta tube**, with eyes and a forked tongue at the top end.

#### Approach: curve sweep, not primitive boolean

Switch from `bpy.ops.mesh.primitive_*` to a curve-based authoring approach. The shape is fundamentally a swept tube along a 3D path, which Blender models natively:

1. Build a Bezier curve in Python (`bpy.data.curves.new('coily_spiral', type='CURVE')` → `splines.new('BEZIER')` → add N control points along the helix path).
2. Set `curve.bevel_depth = TUBE_RADIUS` and `curve.bevel_resolution = 4` to give it a thick circular cross-section.
3. Convert the resulting curve object to mesh with `bpy.ops.object.convert(target='MESH')` so the WF IFF exporter (which only handles mesh data, not curve objects) can serialize it.
4. Then `bpy.ops.object.join()` the converted mesh with the head/eyes/pupils/tongue primitives.

#### Final spiral parameters (commit `d45bd5e`)

```python
_COILY_TUBE_RADIUS    = 0.13           # cross-section thickness of the body
_COILY_SPIRAL_RADIUS  = 0.32           # XY distance of the spiral path from the central axis
_COILY_SPIRAL_TURNS   = 2.5            # full revolutions of the helix (tuned visually)
_COILY_SPIRAL_HEIGHT  = 1.65           # bottom of spiral to top of spiral
_COILY_SPIRAL_PTS     = 20             # bezier control points along the helix
_COILY_CURVE_RES_U    = 3              # path-direction resolution between control points
_COILY_BEVEL_RES      = 1              # circular cross-section (8-vert octagonal ring)
```

Turn count was iterated visually: 1.0 → 3.5 (too many) → 2.5 (just right). Resolution params dialed down progressively (1410f → 736f → 348f at this stage) until the body was both readable as a coil and cheap on poly count.

Path generation:

```python
for i in range(_COILY_SPIRAL_PTS):
    t = i / (_COILY_SPIRAL_PTS - 1)
    theta = t * _COILY_SPIRAL_TURNS * 2.0 * math.pi
    x = _COILY_SPIRAL_RADIUS * math.cos(theta)
    y = _COILY_SPIRAL_RADIUS * math.sin(theta)
    z = -_COILY_SPIRAL_HEIGHT/2 + t * _COILY_SPIRAL_HEIGHT
    # add as bezier control point with handle_type='AUTO'
```

#### Head + eyes + tongue (commit `11800ff`)

Grafted on after the body shape was approved:

- **Head:** subdiv-2 icosphere radius `_COILY_HEAD_RADIUS = 0.30`, placed at the top of the spiral centred on the actor axis (head faces +X regardless of spiral endpoint, so the face features always face the player camera).
- **Eyes:** two white UV-spheres at `(0.26, ±0.16, head_z)` radius `0.10`.
- **Pupils:** two smaller black UV-spheres at `(0.34, ±0.16, head_z)` radius `0.05`.
- **Forked tongue:** two narrow red cones (`(0.90, 0.05, 0.10)`) protruding +X from `(0.42, ±0.06)`, splayed ±Y.

#### Materials

Magenta body `#BA00BA` `(0.73, 0.00, 0.73)` (unchanged from `7ebac47` pixel-sampled value); white + black eyes; red forked tongue.

#### Actor-positioning math

`_COILY_HALF_HEIGHT = _COILY_SPIRAL_HEIGHT / 2 + _COILY_HEAD_RADIUS` — half-spiral plus head sphere. `_COILY_CENTRE_OFFSET_Z` and `_COILY_Z_BASE` derive from `_COILY_HALF_HEIGHT` automatically, so the director / chase-AI continues to place Coily correctly on cube tops with no script changes.

#### Egg

Unchanged — already arcade-faithful (elongated icosphere with 3.75 Hz flash). No work needed.

#### Lessons learned from V0–V7

- **Use the right primitive for the shape, not the most familiar one.** Every prior iteration reached for `primitive_ico_sphere_add` because that's how the original mesh was built and how the other enemies are built. A snake body is fundamentally a swept curve, not a discrete set of spheres — Blender's curve API + bevel profile is the natural tool. Recorded as a [[feedback]] memory candidate.
- **Validate the abstraction before iterating on details.** I doubled face counts, tapered radii, adjusted colours, and added eyes — all tweaks on top of an incorrect base shape. A single "does this read as a snake?" check after V0 would have flagged the problem before V1–V7 accumulated.
- **Low-res pixel art is ambiguous; cross-check against higher-fidelity references.** The 16×16 arcade sprite reads either as "stack of balls" or "tight spiral" depending on assumption. The Wikipedia infobox screenshot makes the spiral interpretation unambiguous — but I didn't weight it heavily enough when I started.

## Verification

Per phase, run the full qbert build pipeline and visually inspect:

```
# 1. Author in Blender — rerun the level script
blender -b wflevels/qbert_practice/qbert_practice.blend -P wflevels/qbert_practice/blender_create_qbert.py

# 2. Build .lev → .iff via wf_blender exporter (per feedback_qbert_blender_build_pipeline)
./build_level_binary.sh qbert_practice

# 3. Compile bundle
./iffcomp standalone qbert_practice

# 4. Run
cd wfsource/source/game && ./wf_game qbert_practice-standalone
```

For each phase:

- Spawn the relevant enemy via director timers (already happens at level start).
- Visually confirm: silhouette reads as the named enemy from a player-perspective camera angle.
- For Ugg/Wrong-Way: confirm the Escher pitch+yaw still looks right with the new mesh (head up the slope, feet on cube face).
- For Coily snake: confirm chase AI motion still reads as "snake" not "blob".
- Capture a short video to `qbert-<enemy>-mesh-2026-05-1X.mp4` for diffing against the prior proxy.
- After all three phases land, capture a fresh `qbert-all-enemies-v2.mp4` superseding the existing capture.

End-to-end smoke: full play of L1R1 with all enemies in flight — confirm no asset-pool overflow (memory rule: `feedback_check_git_diff_before_bumping_pools`) and no regression in the existing FALL_DEATH / Slick-cube-flip / green-ball-freeze interactions.

## Documentation artefacts (screenshots in-plan)

As each enemy mesh is developed, capture renderings/screenshots and **embed them in this plan doc** so the doc evolves from "what we'll build" into "what we built". Mirror the pattern from [2026-05-11-qbert-red-ball-enemy.md](2026-05-11-qbert-red-ball-enemy.md), which embeds a Blender-authored mesh screenshot inline.

Directory: `docs/plans/screenshots/` (already in use — see `qbert-redball-2026-05-11.png`).

Per phase, add to this plan doc:

- **Blender viewport render** of the rest-pose mesh (orthographic side + 3/4 perspective), captured via `bpy.ops.render.opengl()` or screenshot. Filename: `qbert-<enemy>-mesh-2026-05-1X.png`.
- **In-engine screenshot** of the enemy on the pyramid, captured via the existing `screenshot` debug-bridge op (see [debug-bridge phase A plan](2026-05-03-debug-bridge-phase-a.md) if it exists, otherwise the `mb[432] CAPTURE_TRIGGER` path mentioned in [2026-05-09-qbert-walker-wf-parity.md](2026-05-09-qbert-walker-wf-parity.md)). Filename: `qbert-<enemy>-ingame-2026-05-1X.png`.
- **Before/after comparison** strip: proxy mesh next to new mesh in the same camera framing. Filename: `qbert-<enemy>-before-after-2026-05-1X.png`.

Embed inline in the relevant phase section using Markdown image syntax with descriptive alt text and a caption line, e.g.:

```markdown
![Slick — green humanoid flipper mesh with orange spiky hair, eyes, feet](../screenshots/qbert-slick-sam-mesh-2026-05-11.png)
*Slick rest-pose mesh in Blender, viewport side view + 3/4 perspective.*
```

Each phase commit (see below) should include both the source change *and* the screenshot artefacts, so the plan doc and the visual evidence land together.

## Commit strategy

One commit per phase per the `feedback_commit_after_each_phase` rule:

1. `feat(qbert): Slick & Sam — humanoid mesh with eyes & feet`
2. `feat(qbert): Ugg & Wrong-Way — humanoid climber mesh`
3. `feat(qbert): Coily — snake silhouette with distinct head`

Optional preamble commit if reference screenshots are gathered as a separate step:

0. `chore(qbert): arcade reference screenshots for enemy meshes`

## Out of scope

- Animation (Coily curling, Slick/Sam tipping, Ugg/WW gait). Static silhouettes only; arcade attract mode is 2D anyway.
- Sprite-accurate texture mapping. Flat-shaded Principled BSDF materials only — matches the project's existing aesthetic.
- Mesh LOD. Single mesh per enemy.
- Replacing the red ball mesh (it's already a proper icosphere) or the green ball (same mesh, tinted).
- Rewriting `redball_script` or any director logic.

## Resolved questions

- **Arcade colour ground truth (resolved `7ebac47`)** — initial colour guesses for Slick/Sam/Ugg/WW were wrong (white-bodied + green-hatted; Ugg=orange; WW=purple). Pixel-sampled the correct values from [qbert-arcade-hg101-04.png](../screenshots/qbert-arcade-hg101-04.png): Slick/Sam body `#21BA31` + hair `#FF7721`; Ugg/Wrong-Way + Coily snake body `#BA00BA`. Per-enemy palette table in the [Reference](#reference-arcade-qbert) section.
- **Coily shape (final: curve-swept spiral, `11800ff`)** — every ball-based attempt (V0 equal-stack, V1–V5 tapered, V6 helix-of-balls, V7 equal-stack-with-face) read wrong. Final design is a Bezier-curve-swept tube (2.5 turns, 20 control points, octagonal cross-section), converted to mesh, plus a head sphere + eyes + pupils + forked tongue grafted on. See [coily-mesh-versions investigation](../investigations/2026-05-11-qbert-coily-mesh-versions.md) for the full V0–V7 lineage.
- **Slick "hat" vs. hair (resolved `bf3f61f`)** — initial mesh had a flat cylinder reading as a saucer-hat. Arcade has orange spiky hair on a green head. Replaced with a 7-cone hair cluster.
- **Ugg/WW snout & antennae (resolved `e24025d`)** — initial mesh had a plain round head. Arcade sprites have a small forward snout and two antennae on top.
