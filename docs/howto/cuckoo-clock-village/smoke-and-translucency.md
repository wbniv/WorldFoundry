# Smoke, steam, cloud and translucency

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for everything see-through or soft in a village: chimney smoke and steam, cloud seas and drifting clouds, snow, translucent sheets (glass, shades, falling water), and the depth rules that stop faces from flickering. Its attached resources are in [`smoke-and-translucency/`](smoke-and-translucency/) ([README](smoke-and-translucency/README.md)); a plan copies or imports them rather than linking to older plans. Water itself is in [Water](water.md); cloth with holes is in [Cloth on strings](cloth-and-flags.md).

**Use it when** a village has smoke, steam, cloud, snow, glass or any material with `wf_opacity` below 1, and always for the depth checks.

## The standard

1. **Smoke and steam are translucent and light.** A puff is a few spheres or two crossed cards on a material with `wf_opacity` below 1 (0.45 to 0.82 shipped), lighter than the sky behind it at night; it is lit (not prelit) unless it must glow.
2. **Smoke moves as a function of the clock**, a whole actor at a time: it sways, or it rises, drifts, grows and fades over a period that divides the hour. It shows only with its house (the Houses count) and only at the hours a fire burns, and has a live On/Off setting.
   Align the smoke's starting point with the actual chimney opening in world space, including house rotation and roof height. Check the lowest visible geometry as well as the actor pivot, and review a close-up over a complete animation cycle. A rising puff may drift away after emission; that is a visual choice, not an alignment error.
3. **A cloud sea is translucent layers over a deeper floor, never an opaque disc.** Two or more mist discs below 1 opacity, through which the cliff fades, over an opaque floor that ends the view. An opaque sea may remain as a setting's option, not as the default.
4. **One translucent face where the thing has one.** A pane of glass, a shade or a sheet is one double-sided face, not two faces or a thin box; layers add up (two at 0.32 read as 0.54).
5. **No two differently coloured faces share a plane where they overlap**, in any opaque model; **no flat layer lies less than 3 cm over another** it overlaps, across models. Both are checked by test, not by eye.
6. **Solid models are single-sided**; loose flat faces seen from both sides (cards, flakes, sheets, wings) take `wf_double_sided`.
7. **Lights and the dial stay lit at night** with `wf_prelit`; smoke and cloud take the light unless the plan says why not.

### Separate plume animation from drawing

Give the stack and the cylinder jets independent controls. In [Walden Pond](../../../wflevels/walden_pond/railway.py), **Smoke** controls the stack updates. **Draw smoke** controls visibility. Measure the same moving crossing with both on, then with drawing disabled, then with Smoke off. Leave the rest of the train visible throughout. Count how many puffs are actually updated and how many transparent layers overlap. Changing visibility alone can leave the script doing all its work.

For a lower count, keep the lifetime of the trail and spread the remaining puffs across that interval. Let the youngest puffs linger near the chimney. Tilt cards along the direction of travel so the next puff overlaps the previous one. Check a moving sequence for gaps and a frozen frame for hard edges. The [Walden comparison](../../plans/2026-12-24-walden-smoke.md) shows the same plume with two and four contours per puff.

### What it costs

| What was measured | How | Result |
|---|---|---|
| Walden Pond on Cast1 at 1080p in rain with sixteen ducks | [Matched crossing](../../diagnostics/walden-smoke-2026-12-24/README.md) during seconds 3–8 of a 20-second replay | Full 20.80 FPS, Full animated but hidden 28.40 FPS, smoke off 28.13 FPS and Balanced 28.04 FPS. |
| Yule Lads' Cove: historical 13 smoke actors (39 small spheres) opaque, then at `wf_opacity` 0.45 | Frame counters from the level's cost runs, day and night | Draws **fell** from 113 to 101 by day and 127 to 115 by night. This predates the textured-card animation and does not measure the current smoke. |
| Gompa: chimney smoke off, then snow off too | cast1, fixed view, live settings, five-second windows | 18.5 to 19.8 FPS, then 19.3 to 19.9, then 18.7 to 20.0: **neither is the limit** (the level was capped by its terraces). |
| Gompa: original snow (560 flakes, 1 120 triangles, prelit, untextured) against textured cards (160 cards, 320 triangles, 128-pixel image, alpha cutout, double-sided) | cast1, Journey, five-second windows, separate runs | 17.9 to 22.5 FPS against 18.5 to 23.9; the camera positions differed, so **no speed difference is established**. The original was kept for its look. |
| Gompa: textured snow cards and textured smoke wisps both visible | cast1, post-startup windows | 19.1 to 29.9 FPS; no matched run without them. |
| Lantern Bridge: double-sided material (14 000 triangles, no back-face culling) against single-sided | cast1, front view held, two runs each | 47.2 against **52.8** FPS (with all three sky layers). With only the needed dome layers too: 56.6 FPS held, 57.1 on the Journey, up from 43.7. |
| Dutch village: single-sided and only the needed dome layers | cast1, front view held, 45 s runs | 32.6 FPS before, **43.8** after; 44.0 on the Journey. |
| Condo: glass and shade made translucent (0.12 and 0.32) | cast1, same engine, one 12 s run each after 10 s warm-up | 29.97 FPS both, median 33.37 ms: no change measured at the opening pose. |
| Shrimp colony, translucent shells | cast1, 126 intervals | Median 83.42 ms (about 12 FPS) with opacity as a uniform, which split batches; **33.37 ms (about 30 FPS)** once opacity travelled in the vertex data. Samples, not a controlled baseline. |

**Not measured, so assumed or open:** the GPU cost of a translucent sheet in front of the world on cast1 (level-building.md warns they add pixel work). **Behind** the world it is measured: Gompa's three full-screen sky layers, two of them part-transparent, cost about 6 fps at Dusk when they were also blended where the world then covered them (21.0 against 27.2 fps, medians of three launches, 2026‑12‑16); steam, which no village has built (the HOWTO lists it among the effects to spike first); a matched snow comparison.

## How the engine draws it

```mermaid
flowchart LR
    A["Blender material<br/>wf_opacity, wf_prelit,<br/>wf_double_sided, wf_alpha_cutout"] --> X["exporter<br/>MATL flags 8 / 4 / 16,<br/>OPAC 16.16 per slot"]
    X --> L["RenderObject3D<br/>material opacity"]
    M["director: mailbox 3051<br/>(slot 0 only)"] --> L
    L --> O{"opacity"}
    O -->|"1"| P["opaque: drawn at once,<br/>depth written, may be baked"]
    O -->|"0"| N["skipped"]
    O -->|"0 to 1"| Q["queued in eye space<br/>(at most 8192 a frame)"]
    Q --> S["sorted far to near by<br/>triangle centroid, then drawn:<br/>blend on, depth test on,<br/>depth write off"]
```

From the source (the tests read each of these, so a change fails there first):

- **Opacity is per material slot.** The exporter writes `wf_opacity` as an `OPAC` chunk, one 16.16 value a slot, only when some slot is below 1 ([export_level.py](../../../wftools/wf_blender/export_level.py)). `wf_double_sided` sets material flag 8 (no back-face culling), `wf_prelit` flag 4 (unlit: vertex colours final), `wf_alpha_cutout` flag 16 (zero texels discarded).
- **Opacity 1 is opaque** and drawn at once with depth writes; a static mesh draws such runs from the GPU cache. A run that is translucent when it is drawn leaves the cache for the sorted queue ([static_mesh.cc](../../../wfsource/source/gfx/glpipeline/static_mesh.cc)), so translucent triangles are streamed every frame. The exception is a Mesh matte (a [sky dome](day-night-and-sky.md)): it is drawn behind the world and never sorted, so it stays in the GPU cache while it fades.
- **Opacity 0 is not drawn at all** (the triangle is dropped before the queue): a zero-opacity material hides faces that must stay for collision, as the condo's door boxes do.
- **Opacity between** queues the triangle in eye space with its lighting, fog and cutout state; at the end of the camera's pass the queue is **sorted by the triangle's centroid depth**, farthest first, submission order breaking ties, and drawn with source-over blending, the depth test on and **depth writes off** ([backend_factory.cc](../../../wfsource/source/gfx/glpipeline/backend_factory.cc), [backend_modern.cc](../../../wfsource/source/gfx/glpipeline/backend_modern.cc)). The queue holds **8192 triangles and 64 state snapshots**; more is an assertion.
- **Consequences.** Intersecting or cyclically overlapping translucent triangles can sort wrongly; it is not order-independent transparency. Adjacent compatible triangles batch after sorting, so interleaved materials split batches (the waterfall's draw count, [Water](water.md#what-it-costs)). Coplanar translucent faces do not z-fight (no depth writes) but their order can swap as the camera moves.
- **Mailbox 3051 (`MATERIAL_OPACITY`) sets the opacity of material slot 0 only** ([actor.cc](../../../wfsource/source/game/actor.cc)). The value is clamped to 0 … 1 and rounded to 1/255; since 2026‑12‑16 it is read when the object is drawn, so a change re-bakes nothing. Reading 3051 returns 0. The sky domes fade with it (HOWTO, "Day and night recipe").
- **Metal** has the matching blend pipeline, and since 2026‑12‑17 the same cutout rule as GL, in its own shader variant. Before that each smoke card drew as a dark square on iOS. Seen on the iPhone simulator, not on a real iPhone.

![The worked example: a chimney whose stack top shares the cap's plane (found by the check) beside the fix; one smoke puff's opacity and rise over its 9 s cycle; stacked opacity for one to four layers; a cloud sea in section](smoke-and-translucency/example-translucency.png)

The [worked example](smoke-and-translucency/example_translucency.py), drawn from the module's own numbers ([example-translucency.json](smoke-and-translucency/example-translucency.json)).

## The recipe

### 1. Chimney smoke

Two shipped forms; pick by the camera's distance and the look:

| | Yule Lads' Cove: crossed cards in a turning wind | Cloudgate Gompa: crossed cards |
|---|---|---|
| Mesh | 2 crossed vertical cards 1.6 × 2.2 m, extending 0.37 m below the cap ([`crossed_cards`](smoke-and-translucency/translucency.py)) | 2 crossed vertical cards 1.6 × 2.2 m ([`crossed_cards`](smoke-and-translucency/translucency.py)) |
| Material | 128-pixel smoke texture, `wf_alpha_cutout`, `wf_opacity` **0.45**, lit and double-sided | 128-pixel smoke texture, `wf_alpha_cutout`, `wf_opacity` **0.82**, double-sided |
| Motion | Every 9 s (phase 0.31 i): as Gompa's, peaking at 0.45 opacity, but the drift follows one wind shared by all chimneys, which turns once in 300 s, and each puff leans downwind ([`smoke_pose`](smoke-and-translucency/translucency.py) with `wind`) | Every 9 s (phase 0.31 i): drifts 1.6 m, rises 2.4 m, scales 0.5 to 1.7, opacity 0.75 × ease-in over the first fifth × ease-out over the last 45 % by mailbox 3051 ([`smoke_pose`](smoke-and-translucency/translucency.py)) |
| Shown | With its house (the house's cell) | Mornings 05:00 to 10:00 and evenings 16:00 to 22:00, when its house is present and **Chimney smoke** is On ([`smoky`](smoke-and-translucency/translucency.py)) |

**Check the packed smoke against the cap.** Yule Lads’ Cove uses the full height of a 128 × 128 tile. The bottom 21 rows are transparent after packing. At the authored size they span `2.2 × 21 / 128 = 0.361 m`. The lower edge of the mesh sits 0.37 m below the pivot, so the lowest nonzero row reaches the chimney cap within one texel. The source PNG contains faint alpha that the [texture converter](../../../wftools/textile-rs/src/bitmap.rs) discards. Measuring the source image alone gives a different boundary.

After cropping a texture or changing its UVs, rebuild the standalone and run [the smoke test](smoke-and-translucency/test_translucency.py). It reads the packed tile, maps the bottom of the last nonzero row through the exported UVs and verifies the cap alignment for both wisps at all 19 chimneys. If the lower margin disappears, adjust the mesh origin or UVs so the smoke still starts at the cap. Review the motion separately.

**Colour.** Yule's former untextured spheres used (226, 228, 230) at 0.45 after a darker grey nearly vanished at night. The current cards reuse Gompa's smoke texture; review them against both day and night skies.

**Check the slot.** Gompa's director fades the cards with mailbox 3051, which reaches slot 0 only. Before the 2026‑12‑13 fix, its generator appended the plain `Gompa-cloud` material first and the textured smoke material second, and every card face takes the textured one (`texture_selection.texture_for` maps the smoke's `cloud` faces to `chimney-smoke`), so the fade landed on a slot the cards did not use and they showed at a constant 0.82. **A desktop capture confirms it** (2026‑12‑12, HEAD's level, frozen clock, Houses 1 so only chimney 0 smokes, each frame against the same frame with Chimney smoke Off): with the director's 3051 at 0.005 and 0.0 the card still changed 74 and 68 pixels by a median 165 and 168 (RGB sum), against 300 pixels and 181 at 0.75; it does not fade, and it pops in and out at the wrap ([frames](../../diagnostics/smoke-module-2026-12-12/gompa-smoke-fade-houses1-houses2.png): rows Houses 1 on/off, Houses 2 on/off; columns 07:00:00.090, 04.500, 08.955). The generator now puts the textured material in slot 0; the rebuilt mesh confirms the order. Matched desktop captures with one house and snowfall off show median RGB-sum changes above 20 of 52 and 35.5 near the cycle ends, versus 171 at the midpoint, in the chimney region ([smoke on](../../diagnostics/gompa-smoke-fade-2026-12-13/matched-on/07-00-04.500-still.png), [smoke off](../../diagnostics/gompa-smoke-fade-2026-12-13/matched-off/07-00-04.500-still.png)); Cast1 job J‑ad202ff0d725 verified the on/off/on control in the full bundle; recording J‑bfcf0af88a42 then captured repeated smoke fade cycles with the camera still and snowfall off ([video](../../diagnostics/gompa-smoke-video-2026-12-13/capture-001.mp4), approximately 78–98 seconds). A village that fades smoke by mailbox puts the faded material in slot 0 and checks the fade in an engine capture.

### 2. Steam

No village has built steam. Build it as smoke: the same forms, whiter, faster and shorter-lived, translucent and lit; spike its cost on cast1 first (HOWTO, "Spike what is risky first").

### 3. Cloud seas and drifting clouds

[`cloud_sea`](smoke-and-translucency/translucency.py) builds the standard: mist discs (20 sides, 140 m) at the cloud top and 2.5 m below, each **0.42** opacity (together about 0.66), over an opaque floor 6 m under the top. The rock runs down through the layers to below the floor, so it fades into the cloud rather than standing on a plate. The rim must lie outside every view: Gompa's was 75 m until its raised Still view saw past it (2026‑12‑15); pass `radius` for another size. Gompa keeps the first release's single opaque disc as the **Cloud sea** setting's second choice (Translucent, the default; Opaque).

Drifting puffs over the sea (Gompa: 3 actors of 7 flat 12-sided puffs each on the `wf_opacity` 0.82 cloud material) sway 4 m along x and 2 m along y on periods of 150 to 220 s. A summit plume (Gompa: 2 actors of 2 ellipsoids) drifts 7 m and rises 1.2 m over 10 s, opacity 0.8 eased in and out by mailbox 3051, scale 0.6 to 2.0.

### 4. Snow

[`snow_group`](smoke-and-translucency/translucency.py) builds a group of flakes, each two crossed upright triangles 0.07 to 0.12 m half-wide and 1.6 times as tall, on a prelit white double-sided material. Gompa: 8 groups × 70 flakes over the whole village, one generator seeded 41. The director moves each **group**, never a flake ([`snow_drop`](smoke-and-translucency/translucency.py)): it falls 40 m from 36 m over 13, 15.5 or 18 s (by group), swaying 3 m on a 17 s period and drifting 8 m downwind each fall. **Snowfall** is the standard weather setting: Winter months (December to February by the local date, the default), On, Off.

Larger textured cards with three soft flecks were tried and rejected on look; the small triangles stay.

### 5. Translucent sheets: glass, shades, falling water

- **One sheet, two-sided**, where the real thing has one surface; keep collision faces in the same actor on a zero-opacity material so actor indices do not move (the condo).
- **Overlaps add** ([`effective_opacity`](smoke-and-translucency/translucency.py)): stacked real panes may tint more, but a doubled surface or overlapping strips on one pane must not. Shipped values: condo glass 0.12, shade 0.32; Gompa waterfall streaks 0.55, water sheets 0.4.
- **Texture alpha does not blend.** `wf_opacity` is one value for the whole material; texture alpha only cuts holes, and only with `wf_alpha_cutout` (pure black texels; level-building.md, "Materials and Cast1 performance").
- **Dimming the whole view** at dusk with translucent veils is in [level-building.md](../../level-building.md#changing-the-look-at-run-time-without-light-control-translucent-veils).

### 6. Coplanar faces and stacked layers

Two failures look alike on the TV:

| Failure | Cause | Fix | Check |
|---|---|---|---|
| **Coplanar faces** shimmer as the camera moves | Two overlapping outward faces share a plane, even if their paint matches | Trim the panel at the rail, split the strip or omit a hidden face | [`zfight.check_scene`](smoke-and-translucency/zfight.py) before export |
| **Stacked layers** flicker or show gaps | Two flat layers a centimetre apart, closer than the device separates at 25 m (glints 1 cm over water, a lake 1 cm under a canal, paving 1 cm over its block, a stair landing flush with a terrace) | Lift the upper layer **3 cm or more** (water decals 3 to 4.5 cm, paving 5 cm, doors 5 cm proud of their plinth) | [`zfight.stacked_problems`](smoke-and-translucency/zfight.py) across models, from `upward_faces` |

In the generator, put this directory on the Python import path and check all opaque parts together after placement. For a scene storing `(mesh, origin, visibility)` per model, use the following pattern.

```python
import zfight

zfight.check_scene(
    (name, mesh, origin)
    for name, (mesh, origin, _) in scene.models.items()
    if name in opaque_names_for_this_pose
)
```

The check raises `ValueError` with model names, face indices, materials and coordinates. Inputs are convex planar polygons or triangles in metres. Apply scale and rotation before passing the world origin. Test mutually exclusive poses separately. Matching colours and undersides count. Edge contact and opposing normals at an internal joint are allowed. The plane tolerance is 0.0001 m and the minimum projected overlap is 0.000001 m^2. This test cannot certify visibility, screen-space depth precision, or motion between sampled poses.

For horizontal layers, also pass the lower and upper surfaces to `stacked_problems`. The 3 cm gap reflects cast1 observations. Layers 1 to 2 cm apart flickered at distance. Use each model’s world origin and distinct name with `upward_faces`.

The historical single-mesh `coplanar_overlaps` survey below skips matching colours and by default skips downward faces. Its counts cover fewer cases than the export check.

**Run on the shipped villages** (opaque and translucent models alike; translucent layers do not depth-fight, so their pairs are harmless):

| Village | Overlapping coplanar pairs | Largest |
|---|---|---|
| Yule Lads' Cove | 54 | each lad's sleeves against his hands, 4 × 31.5 cm²; the jetty, 2 × 30 cm² (known, left as small) |
| Dutch village | 37 | `Bicycles` (18 pairs, 207 cm² in all), `Coffeeshop` glass against varnish (7 pairs, 179 cm²), one window against its green frame on each of several gables (72 cm²) |
| Lantern Bridge | 96 | `BackWall` (28 pairs, about 7.9 m²: tile against ridge, white against red and stone), the house rows' tile against ridge (0.11 to 0.23 m² a row), dragon segments, the lions' heads |
| Cloudgate Gompa | 277 | `Rock`: rock against dark rock, 13 pairs, about 27 m²; the waterfall's streak columns overlap by design (translucent, harmless) |

**On cast1 neither listed first flickered** (2026‑12‑12, the installed Clocks pack, a 90 s Journey record of each at night, jobs `J‑8b302c10ab6c` and `J‑cd1938c4559c`): consecutive frames of Gompa's dark rock pillars against the pale rock ([frames](../../diagnostics/smoke-module-2026-12-12/cast1-gompa-rock-consecutive-23s.png)) and of Lantern Bridge's back roofs ([frames](../../diagnostics/smoke-module-2026-12-12/cast1-lantern-backwall-consecutive-36s.png)) hold their colours, and desktop frames of both show no interleaving. The pairs were not located face by face on screen and no daylight run was made, so they stay candidates, not cleared faults.

### 7. The settings

| Setting | Type | What it does | Status |
|---|---|---|---|
| **Chimney smoke** | live checkbox, default On | Shows or hides chimney smoke | Standard for a village with smoke (Gompa) |
| **Snowfall** | live radio: Winter months / On / Off | Snow by the local date, always, or never | Standard weather shape (HOWTO) |
| **Cloud sea** | live radio: Translucent / Opaque | Mist layers over a floor, or the old single disc | Gompa; the default must be Translucent |

A device-dependent default (smoke off on cast1 only) is not possible today: the level-settings interface gives the director no device tier, and adding one is an engine change.

#### Smoke controls and wind

Put smoke controls on a **Smoke** page of the level's settings object and connect them to the live director and its reference model. Yule Lads' Cove exposes the smoke toggle, changing wind and its cycle, wisp cycle and chimney staggering, sideways drift and rise, opacity, starting size, growth, and fade-in and fade-out timing. Defaults should reproduce the reviewed appearance. Cycle choices should divide the hour when the animation is driven by time within the hour, so the hour boundary does not produce a direction or phase jump.

The cove's shared wind turns slowly; all chimneys use the same direction while their wisps keep independent phases. Each wisp also leans in that direction; the lean follows the drift control and becomes upright at zero drift. Turning changing wind off holds a steady direction; it does not stop wisps rising, drifting away and fading. Keep the smoke pivot at the chimney cap and use the house's rotation and position when calculating that pivot. A detached-looking plume can also come from a real chimney hidden by a nearer roof, a cliff or the camera angle. Check the source in the main view and along the Journey, at different house counts; prefer adjusting chimney placement or the layout to lifting houses on visible plinths. Check the motion at several wind directions, not only one still.

The smoke controls feed the same animation in the level director and the reference model:

```mermaid
flowchart LR
    S[Smoke settings] --> W[Shared wind direction]
    S --> P[Per-chimney phase]
    W --> D[Sideways drift and lean]
    P --> D
    P --> R[Rise, growth and fade]
    C[Chimney cap in world space] --> O[Wisp pose]
    D --> O
    R --> O
```

Viewed from the side, each wisp begins at the cap, then rises, leans and drifts with the wind while fading. This is a sequence of positions for one wisp, not a rigid pipe:

```text
                         .  faded wisp
                    .  /     wind →
                .  /
             .  /
          .  /
       [chimney cap]
       /\  turf roof
      /  \__________
```

Yule Lads' Cove also uses a short smoke trace anchored at each cap, so a drifting wisp does not leave the chimney completely bare. The trace shares the house's smoke visibility cell and follows the opacity setting. Check it in motion: an anchored trace cannot make a chimney visible when another object blocks it.

Test each live control against the actual director as well as the reference model. A fully transparent wisp may reset to its chimney between frames; compare its opacity at that boundary and do not treat its invisible positional reset as a visible jump. Do not relax continuity checks while the wisp is visible.

## Materials: the four properties

| Property | Exported as | Use it for | Do not |
|---|---|---|---|
| `wf_opacity` (0 to 1) | `OPAC` chunk, per slot | smoke, steam, mist, glass, shades, falling water; 0 to hide collision faces | expect texture alpha to blend; put two of them where the thing has one surface |
| `wf_prelit` | flag 4 | lit windows, lamps, the dial at night, snow, falling water | use it on smoke that must darken at night |
| `wf_double_sided` | flag 8 | cards, flakes, sheets, wings, cloth: loose flat faces seen from both sides | use it on solid models (single-sided gained 5.6 FPS at Lantern Bridge) |
| `wf_alpha_cutout` | flag 16 | holes from pure black texels (cloth, smoke wisps) | expect soft edges |

The documented export list in level-building.md names `wf_texture_palette`, `wf_prelit`, `wf_alpha_cutout` and `wf_opacity`; the guide describes `wf_double_sided` separately, under winding.

## Verification

1. **Geometry tests** (plain Python, the Linux container): `check_scene` passes for each visible set of opaque models; `stacked_problems` returns nothing for decals, paving and sills; only the intended models take a translucent material (Yule Lads' Cove's `test_the_smoke_alone_is_translucent` is the pattern); the faded material is slot 0. [`test_translucency.py`](smoke-and-translucency/test_translucency.py) shows each.
2. **The VM test.** Compare the smoke, snow and cloud poses modulo their periods with `timeline.py` in the real zForth VM.
3. **The cost, A/B/A on cast1** for each setting (smoke, snow, cloud sea): frame time, draws, triangles, five-second windows; read the draw counters before and after making something translucent.
4. **Capture checklist** (desktop engine under Xvfb, then cast1): smoke by day, dusk and night against sky and roof; a smoke fade over a whole period; the cloud sea from the held view and the lowest Journey point (the rock fades into it); snow in front of a dark wall and the sky; every chimney top and plinth from a grazing view (no flicker); glass from both sides.

## Pitfalls

- **A stack flush with its cap** (or any part flush with the part on it) flickers; end it inside.
- **Decals and paving a centimetre up** flicker on the TV at 25 m even when a desktop render looks clean.
- **The opacity mailbox fades slot 0 only**; a second material is untouched.
- **Grey smoke at night** reads green over turf and disappears; use a light grey.
- **An opaque cloud sea** looks like a plate; the standard is translucent layers over a floor.
- **Two faces for one pane** double its tint: 0.32 becomes 0.54.
- **More than 8192 translucent triangles a frame** stops the engine at an assertion; count them (a sphere puff of 7 × 5 is about 60 triangles).
- **Double-sided solid models** cost frame rate for nothing; wind faces outward and keep them single-sided.
- **A fading world object** is translucent, so its triangles are sorted and sent every frame. Since 2026‑12‑16 the fade itself re-bakes nothing. A background fades from the GPU cache as a Mesh matte.

## Open items

- The opaque coplanar pairs listed above: none seen flickering on cast1 at night (Gompa's `Rock`, Lantern Bridge's `BackWall`); a daylight look at each pair located on screen would settle them.
- The GPU cost of large translucent sheets and veils in front of the world on cast1.
- Steam: no village yet; spike it.
- A matched snow comparison (original, cards, off) in one build and one camera.
- Cloudgate Gompa builds and poses its smoke cards, cloud sea and snow with the module. Yule Lads' Cove builds textured smoke cards with its own director and wind controls; the Dutch village and Lantern Bridge use the module only in its tests.

---

Provenance: the "Chimneys and smoke" and cost sections of the Yule Lads' Cove plan (`docs/plans/2026-12-02-icelandic-cuckoo-village.md`) and `tests/test_iceland_cuckoo_village_faces.py`; the Gompa texture review and 30 fps summary (`docs/plans/2026-12-05-gompa-texture-review-and-flags.md`, `docs/investigations/2026-12-12-gompa-30-fps-and-snow-summary.md`) and the renderer spikes (`docs/investigations/2026-12-06-gompa-renderer-spikes/`); the condo translucency plan (`docs/plans/2026-10-02-condo-translucency.md`); the Lantern Bridge and Dutch village plans' device fixes; level-building.md's material and veil sections; the code is `wflevels/iceland_cuckoo_village` (`scene.py`, `layout.py`, `generate.py`, `materials.py`, `timeline.py`), `wflevels/monastery_village` (`town.py`, `layout.py`, `timeline.py`, `generate.py`, `texture_selection.py`) and the engine files linked above.
