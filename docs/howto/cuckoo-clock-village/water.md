# Water: canals, lakes, pools, waterfalls, fountains, glints and boats

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for water in a village: the surface, what floats on it (glints, painted reflections, rain rings, wakes), boats, and falling water (waterfalls, fountain sheets). Its attached resources are in [`water/`](water/) ([README](water/README.md)); a plan copies or imports them rather than linking to older plans. Translucency, `wf_opacity` and the depth rules the water leans on are in the sibling [Smoke, steam, cloud and translucency](smoke-and-translucency.md).

**Use it when** a village has any water the camera sees.

## The standard

1. **The water is one face.** A canal, basin and lake are a single convex face (or one flat board) under the land, which stands above it, so the water shows only where the land is open. Never a grid of abutting quads: a grid of 2 m and 3 m cells with T-junctions left hairline cracks on cast1 at 25 m, with the sky showing through.
2. **Nothing lies within a centimetre of the water.** Glints, wakes, rain rings and painted reflections stand **3 to 4.5 cm** above the surface; a second water surface is level with the first, never just under it. Layers 1 cm apart flickered on cast1.
3. **Motion is a function of the clock**, with a period that divides the minute or the hour: the glints sway, boats bob, a falling sheet slides. A village that accumulates its phase from the frame time instead (for a speed slider, or the Lighthouse's sea) says in its plan that it departs from HOWTO T2.
4. **A falling sheet flows, it does not pulse:** layers slide down at a steady speed and wrap by exactly one spacing behind an opaque brink; nothing writes their opacity.
5. **Reflections are painted:** glowing boards on the water that sway, shown by the same cell as the light they mirror. The engine has no real-time reflection.
6. **Every water effect with a cost has a live On/Off setting** (waterfall, its streaks, a fountain, a moving sea), so it can be measured A/B/A on cast1.
7. **Nothing stands in the water** that is not meant to: a test fails when anything but the boats, bridges, landings and the water's own decals reaches over the water below a set height.

### What it costs

| What was measured | How | Result |
|---|---|---|
| Gompa waterfall, original (3 layers × 7 streak columns) against simplified (3 × 3 wider columns) | cast1, fixed view, one APK switching the live **Simplified waterfall** setting, five-second engine windows (`--frame-profile`) | Original 18.87 to 19.58 FPS, 284 to 287 draws, 26 to 29 ms render CPU; **simplified 19.74 to 20.00 FPS, 225 to 234 draws, 22 to 24 ms**. Both looked continuous; the simplified one is Gompa's default. |
| Gompa waterfall streaks and foam layers off | Same method, **Waterfall streaks** setting | About 300 draws to about 125; 18.42 to 19.24 FPS to 19.90 to 20.00; render CPU 28 to 30 ms to 19 to 21. Diagnostic only: the waterfall mostly disappears. |
| Gompa whole waterfall off | Same method, **Waterfall** setting, flags off | About 117 draws and 18 to 19 ms render CPU, against 286 to 311 draws and 25 to 28 ms with it on; FPS about 19.5 to 20 both ways (the level was capped by its terraces, not the water). |
| Lighthouse moving sea, wake and glints on against off | Desktop engine, one `--frame-profile` window each | 36 032 against 35 062 triangles a frame; 25.16 against 23.78 ms p95 CPU. **Single PC samples, not a cast1 figure.** |
| Dutch rain rings | Triangle count of the build | 9 600 of the level's 65 000 triangles (120 impacts × 5 rings × 8 segments). No time measured. |

**Not measured, so assumed or open:** the cast1 cost of glints, painted reflections, rain rings and boats; a translucent fountain; GPU time of any water. The waterfall's draw count is large for its triangle count; the likely cause is that translucent triangles are sorted one by one by depth, so the interleaved streak and sheet layers break into many small batches ([how the engine draws translucency](smoke-and-translucency.md#how-the-engine-draws-it)). That is an **inference from the source, not a measurement**. A new waterfall or fountain starts from the simplified layout and measures its own A/B/A.

## How it works

```mermaid
flowchart LR
    S["water_disc<br/>one face under the land"] --> G["generator (bpy)<br/>one actor a part"]
    D["scatter_glints, rain_rings<br/>3 to 4.5 cm up"] --> G
    F["streak_layer x 3<br/>+ sheets + opaque brink"] --> G
    G --> E["exporter + textile<br/>wf_opacity, wf_prelit"]
    T["timeline / director<br/>water_sway, bob,<br/>scroll_offset, ring frame"] --> R["engine: actor x, z, a, b, c;<br/>visibility cells"]
    E --> R
    R --> P["frame: opaque first,<br/>then translucent, sorted"]
```

The engine side, from the source:

- **Moving water is moving actors.** Glints, boats, wakes and streak layers move by their actor's position and rotation mailboxes, and rain frames by visibility cells. The engine has **no UV-scroll mailbox** ([mailbox.inc](../../../wfsource/source/mailbox/mailbox.inc) lists none; the test checks it), so a "scrolled" water sheet is a layer of quads that slides, as Gompa's waterfall does.
- **A deforming surface** uses a mesh deformer word: the Lighthouse poses its sea with `fish-deform` ([scripting_zforth.cc](../../../engine/stubs/scripting_zforth.cc)), which displaces the mesh's **local Y**; the disc is authored in the local XZ plane and the actor turned 90° about X, so local Y is world Z. The deformer is anchored at one side and gives a directional swell, not a two-dimensional wave field.
- **Opacity at run time** is mailbox 3051 (`MATERIAL_OPACITY`), which sets the opacity of the actor's **material slot 0 only** ([actor.cc](../../../wfsource/source/game/actor.cc)). Details and the slot pitfall are in [the translucency sub-HOWTO](smoke-and-translucency.md#how-the-engine-draws-it).

## The recipe

### 1. The surface

Build the water with [`water.water_disc`](water/water.py) (Lantern Bridge: radius 33 m, 48 sides, at `WATER_Z` −1.2) or, for a rectangular town, one flat board (the Dutch village: a single 0.15 m box whose top is the water at z 0). Make it big enough to pass the farthest open water the camera sees. The land is solid blocks standing above it; the quay coping sits on the land with a lip, not centred on the quay edge half over the water.

A second water level (a raised pool, a fountain basin) is its own face at its own height, well clear of anything around it: Lantern Bridge's carp pool is a quad at 0.15 m inside a stone rim, its carp hidden below it.

### 2. What floats on it

| Decal | Shipped example | Height over the water | Motion |
|---|---|---|---|
| Glints | Dutch: 64 boards 0.20 to 0.56 m long, 2.8 cm across, 5 mm thick, scattered (seed 592) on the main canal ([`scatter_glints`](water/water.py)). Lantern Bridge: 46 quads 1.2 to 2.2 m by 5 cm. | 3 cm | The whole actor sways along x: **0.13 m × sin(t / 12 rev)** in both villages ([`water_sway`](water/water.py)) |
| Painted lamp reflections | Dutch: 8 actors × 5 tapering glow boards under the quay lamps. Lantern Bridge: 5 quads under each canal lantern, 3 under each canal-side window. | Dutch 4.5 cm, Lantern Bridge 7 cm | Dutch 0.075 m × sin(t / 6 + 0.123 i rev); Lantern Bridge 0.06 m × sin(t / 5 rev). Shown by the same cell that lights the lamp. |
| Wake | Dutch: four timber strokes in a V behind the barge | 3.5 cm | Follows the boat's x; shown only while it moves (seconds 4 to 24 of the show) |
| Rain rings | Dutch: 8 frame actors; 120 impacts, each 5 growing rings of 8 segments, 1.2 cm wide, 8.5 to 16 cm at full size ([`rain_rings`](water/water.py)) | 4 cm | The director shows frame `floor(frac(second) × 8)` while the shower runs: an impact grows over 5/8 s and rests 3/8 s |

Glints 1 cm over the water and a lake 1 cm under a canal both flickered on cast1; decals at 1 to 2 cm were raised to the heights above for the same reason. A village test asserts the heights; the coplanar and stacked-face checks are in [`smoke-and-translucency/zfight.py`](smoke-and-translucency/zfight.py).

![The worked example: a canal from above with one water face, 24 glints and rain frame 0; all eight rain frames by colour; the waterfall's three simplified layers at two moments beside the brink](water/example-water.png)

The [worked example](water/example_water.py): a 12 × 3 m canal with 24 glints and 30 rain impacts, and a three-layer simplified waterfall (counts in [example-water.json](water/example-water.json)).

### 3. Boats

Model a hull about its bow or centre with the waterline at local z 0, so the bob is a small z around the water height. Numbers shipped (t in seconds; `sin` in revolutions):

| Village | Heave | Roll | Other |
|---|---|---|---|
| Lantern Bridge | 0.03 m × sin(t / 3.1) | none | One round trip every 600 s: moored, under the bridge, turn, back; clears the arch by 0.88 m |
| Tide Harbour | 0.06 m × sin(0.2 t + 0.137 i), on the tide height | 0.008 rev × sin(0.15 t + 0.31 i) | Moored boats swing 0.012 rev × sin(t / 90 + phase); mooring ropes re-aimed each frame |
| Lighthouse | 0.045 × scale × sin(phase) | 0.003 and 0.002 rev | Stops when **Water motion** is Off; a V wake follows the boat's position and heading |
| Dutch village | none (the barge glides) | none | Crosses between berths at the hour while the bridge is up; the wake shows while it moves |

Use [`water.bob`](water/water.py) for the reference model. Check the boat clears every bridge and arch along its whole route, as a test.

### 4. Falling water: waterfalls and fountain sheets

Gompa's waterfall is the pattern, with the numbers it ships ([`streak_layer`](water/water.py), [`scroll_offset`](water/water.py), [`wrap_is_hidden`](water/water.py)):

| Part | What it is | Material |
|---|---|---|
| Lip | One opaque face behind everything, 2.4 m down from the top, so a wrap never shows the cliff | `water` |
| Foam ledge | A box over the top edge, standing in front of the streaks, hiding their top | `foam` |
| Back sheet | One continuous face under the streaks: the water reads as one curtain | `wf_opacity` 0.4, prelit |
| Streak layers | 3 layers, 1 cm apart in depth; each **3 columns 0.62 m wide** (simplified, the default) or 7 columns 0.28 m wide; quads 1.5 m tall repeating every **2.4 m**; alternate columns water and foam | `wf_opacity` **0.55**, prelit |
| Front sheet | Foam bands 1 m tall every 2.0 m, in front of the streaks | `wf_opacity` 0.4, prelit |
| Brink | Opaque glassy water bending over the lip, in front of every moving layer, **2.5 m** tall (more than either spacing), with six thin foam lines | opaque, prelit |
| Spray | Four ellipsoids at the foot, scale pulsing 0.85 + 0.25 × sin(t / 0.72) | `wf_opacity` 0.82; actor opacity 0.7 by mailbox |

The director moves each layer: `z = −frac(t / period + g / 3) × spacing`, periods **0.9, 1.05 and 1.2 s** for the three streak layers and 1.1 s for the front sheet (phase 0.5). One spacing per period, steady, wrapping behind the brink at the top and inside the spray at the foot. A fade-in and fade-out per layer was tried and read as pulsing; the test asserts no opacity is written.

A smaller, opaque variant: Yule Lads' Cove's waterfall is one actor of 10 rows × 3 white streak quads (0.45 × 0.3 m, a row every 0.75 m) that slides one row a second and wraps by exactly one row, with no translucency at all.

A **fountain** has not been built. Marigold Plaza proposes an opaque stone basin and two or three water sheets "scrolled as a function of the clock"; since the engine cannot scroll UVs, build them as streak layers (a short, curved version of the above), with an opaque lip or bowl edge hiding the wrap, behind a **Fountain** On/Off setting.

### 5. A surface that moves

Three ways have been tried:

| Way | Where | Result |
|---|---|---|
| A flat surface; motion only in glints, decals and boats | Dutch village, Lantern Bridge | The standard. Cheap and seam-free. |
| A flat surface with moving foam lines | Yule Lads' Cove: the sea is one quad; 3 foam-line actors (broken quads 1 to 3.4 m long) slide ±0.45 m across the beach on a 6 s swell, each a third of a swell behind the last, at 6 cm ± 5 cm over the sea | Cheap; reads as surf at the held view. At the bottom of each swell the lines are **1 cm** over the sea's *rest* height, but the sea swells with them in the same phase (both 0.05 m × sin(t / 6 rev)), so they stay **6 cm** over the moving sea all the time (checked 2026‑12‑12). Where they run up the beach (sand rising 15 cm a metre) they sink as far as 12 cm into it; within 1 cm of the sand is a band about 7 cm wide where they cross it, the one place a flicker could show; not checked on the device. |
| A tessellated disc posed by `fish-deform` | Lighthouse: 16 rings × 64 segments, radius 8.2 m; amplitude 0.008, phase accumulated from the frame time (12 s cycle, frame time clamped to 0 … 0.1 s) | A smooth directional swell on the desktop; no cast1 figure. Freezes when **Water motion** is Off. |
| Rigid bars that heave | Tide Harbour: 36 bars, deeper with distance, overlapping 18 %, two opposite waves (0.11 and 0.07 Hz), amplitude 0.03 to 0.17 m, each nearer bar 1 cm higher so no two share a plane | The Lighthouse plan reports visible bands from rigid water bars; not a standard for a new village. |

### 6. The settings

| Setting | Type | What it does | Status |
|---|---|---|---|
| **Waterfall** | live checkbox, default On | Hides the whole fall (lip, ledge, brink, sheets, flume, spray) | Standard for a village with a waterfall |
| **Waterfall streaks** | live checkbox, default On | Hides only the moving streak and foam layers | Diagnostic; Gompa keeps it |
| **Simplified waterfall** | live checkbox, default On | 3 wide columns a layer instead of 7 | Gompa's; a new village builds only the simplified one |
| **Water motion** | live checkbox, default On | Freezes the sea; stops glints, wake and boat bob | Lighthouse; standard for a moving sea |
| **Fountain** | live checkbox, default On | Hides the fountain's water | Proposed (Marigold Plaza) |

**Rain** (live checkbox, default On) hides the Dutch village's falling rain, rain rings and runoff (added 2026‑12‑12); a new village with rain gives it one.

## Materials

- **Opaque water by default.** The surface, the lip and the brink are opaque. Gompa's falling water (streaks, sheets and brink) is prelit (`wf_prelit`), so it keeps its colour at night; its lip and ledge, the Dutch canal and Lantern Bridge's water take the light.
- **Translucent sheets** take `wf_opacity` below 1 on their own material: 0.55 for streaks, 0.4 for sheets, 0.82 for spray (Gompa). Remember that stacked layers add: three layers at 0.55 give `1 − 0.45³` ≈ 0.91 where they overlap ([`effective_opacity`](smoke-and-translucency/translucency.py)).
- **A water texture tiles, and is minified at a grazing angle.** Marigold Plaza's water map still measures a faint seam; a lake seen at a grazing angle is minified about 5 to 10 times (an estimate) and wants mip levels (HOWTO "Minified surfaces"). Its Phase 0 measures it.
- **Single-sided** for solid water (faces wound up). Loose flat faces seen from both sides (a sheet seen from behind) take `wf_double_sided`.

## Verification

1. **Geometry tests** (plain Python, the Linux container): the water is one face; every decal is at least 3 cm over the water ([`zfight.stacked_problems`](smoke-and-translucency/zfight.py)); nothing stands in the water but what is allowed (the Dutch village's `test_nothing_stands_in_the_canals` is the pattern); boats clear their bridges; a falling sheet's wrap is hidden ([`test_water.py`](water/test_water.py) shows each).
2. **The VM test.** Run the director in the real zForth VM against `timeline.py`, and compare the sway, bob and fall modulo their periods (Gompa's `test_the_waterfall_flows_and_its_wraps_hide_behind_the_brink`).
3. **The cost, A/B/A on cast1** for every water setting: On, Off, On, same camera, frame time, draws and triangles, five-second windows.
4. **Capture checklist** (desktop engine under Xvfb, then cast1): the water at the far edge from the held view (no cracks, no sky); every decal from a grazing Journey keyframe (no flicker); a boat at each end of its route and under each bridge; the waterfall top (no gap) and foot over a whole period; rain on the water; dusk and night (reflections lit with their lamps).

## Pitfalls

- **A grid of water quads** cracks on the device even when the desktop render looks clean (Lantern Bridge's desktop capture showed no cracks; the TV did).
- **Decals a centimetre up** flicker; so does a lake a centimetre under a canal.
- **A fading streak layer pulses.** Keep opacity fixed and slide the layer.
- **A layer's wrap** shows as a gap unless an opaque brink taller than the spacing stands in front of it.
- **The opacity mailbox reaches slot 0 only.** A water actor with several materials fades only the first.
- **No UV scrolling:** a plan that says "scrolled" must say which moving geometry does it.
- **Phase from seconds since midnight** loses precision in a 32-bit float; use seconds since the hour or the minute, or an accumulator that wraps.
- **Nothing in the water:** houses, quay coping and shed legs once stood in the Dutch canals; the test now finds them.

## Open items

- The cast1 cost of glints, reflections, rain rings and boats; of a translucent fountain; of a deformed sea.
- Whether the waterfall's draw count comes from sorted translucent layers breaking batches (the inference above).
- A fountain built and measured (Marigold Plaza).
- The cast1 A/B/A cost of the Dutch village's rain (its Rain setting exists since 2026‑12‑12).
- The depth precision of cast1 at a given distance: the 1 cm and 3 cm figures are what failed and what worked, not a measured threshold.

---

Provenance: the Dutch village plan (`docs/plans/2026-11-24-dutch-cuckoo-village.md`), the Lantern Bridge plan and its water fix (`docs/plans/2026-12-02-chinese-water-town-cuckoo-village.md`, `docs/plans/2026-12-04-lantern-bridge-water-from-dutch-village.md`), the Lighthouse water plan (`docs/plans/2026-11-24-lighthouse-water-motion.md`), the Gompa texture review and 30 fps summary (`docs/plans/2026-12-05-gompa-texture-review-and-flags.md`, `docs/investigations/2026-12-12-gompa-30-fps-and-snow-summary.md`) and the Marigold Plaza plan; the code is `wflevels/dutch_cuckoo_village` (`town.py`, `director.py`), `wflevels/lantern_bridge` (`town.py`, `director.py`), `wflevels/monastery_village` (`town.py`, `layout.py`, `timeline.py`, `generate.py`), `wflevels/tide_harbour` and `wflevels/lighthouse/generate.py`.
