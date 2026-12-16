# Mesh mattes: sky domes become the engine's background, and the colour matte works

**Status:** approved 2026‑12‑16 (D1 yes; D2: no setting, every Mesh matte centred on the camera, Will: "yes"; D3 leave); **done 2026‑12‑16**, iOS not compiled. · **Asked:** "fold" (Will, 2026‑12‑16: fold the backdrop material flag into the matte class). · **Follows:** [Gompa layout 3, step 7](2026-12-15-gompa-village-climb.md) (the dusk measurements) · **Engine:** yes; Will's permission is this request.

## In short

- **A new Matte Type, Mesh.** A matte actor that draws a mesh: a sky dome, a cloud layer, a distant mountain ring. Every Mesh matte is drawn **behind the world, farthest first (Distance), never depth‑sorted and never written to depth**.
- **It stays on the GPU.** A Mesh matte is drawn from the static‑mesh cache even when it is part‑transparent, with its **opacity applied at draw time**. Fading it costs nothing extra, and a fade no longer forces the cached copy to be rebuilt.
- **The colour matte works.** Every level's `Background Color` has been ignored: the game never calls `SetBackgroundColor`, so every level clears to black. From now on each frame clears to the level's matte colour, on GL and on Metal.
- **The backdrop material flag goes away.** `Material::BACKDROP` and `wf_backdrop` (commit `2e2678950`) are replaced by the matte class; the sky layers built by `sky_dome.build` become Mesh mattes.
- **Expected on cast1:** Gompa at dusk from 20 to about 27 fps. That is the measured upper bound: the same domes drawn solid ran at 27.65 fps, with Day at 29.18. **Measured:** 27.18 fps (median of three launches), Day 29.41.

[![One Gompa frame at dusk, drawn in order: today and after](2026-12-16-mesh-mattes/frame-layers.png)](2026-12-16-mesh-mattes/frame-layers.html)

## Why

Gompa at dusk runs at 11 fps on cast1 against 29 for Day. Step 7 of the [Gompa plan](2026-12-15-gompa-village-climb.md) found the cause: the part‑transparent day and warm sky domes. Two measured steps since:

| cast1 at Dusk (08:07) | fps | render p50 | draws | uploaded a frame |
|---|---:|---:|---:|---:|
| before (J‑caccd70340f0) | 11.15 | 77.1 ms | 810 | 1.93 MB |
| backdrop flag, `2e2678950` (J‑a662ed2dcd23, 3 launches) | 19.99 | 38.7⁠–⁠41.7 ms | 253⁠–⁠302 | 1.93 MB |
| the same domes drawn solid (J‑44b8be1f77d1, 3 launches) | 27.65 | 23.3⁠–⁠26.9 ms | 258⁠–⁠307 | 0.59 MB |
| Day (J‑da2c486bde21) | 29.18 | 22.4 ms | 273 | 0.58 MB |

The flag fixed the draw count. What remains is **streaming**: part‑transparent triangles never go into the static‑mesh cache, so the domes' vertices are sent every frame. The blending itself costs little (the solid row). **Only half right, as verification 7 shows:** with the streaming gone Dusk gained 1 fps, because the GPU was also blending sky that the world then covered. Both had to go.

Will asked how to keep them on the GPU generically, then how the backdrop flag relates to the engine's `matte` class. The answer: "drawn behind everything, never sorted against the world" is a property of the whole object, which is the matte's definition, so the flag belongs in the class.

## What is there today

| | Where | State |
|---|---|---|
| `matte` class | [`matte.oas`](../../wfsource/source/oas/matte.oas), [`matte.cc`](../../wfsource/source/game/matte.cc) | Default Model Type **None**, so a matte actor draws nothing. 20 levels declare one. |
| Matte Type **Color** | [`mesh.inc`](../../wfsource/source/oas/mesh.inc) `Background Color` | **Ignored.** Nothing in the game calls `Display::SetBackgroundColor`; GL clears to its default black and Metal clears to a fixed `MTLClearColorMake(0, 0, 0, 1)`. Also `display.hpi` divides red by 256 and green and blue by 255. **Never wired, as far as the history goes:** in the oldest commit (`a2784f6ef`, the 2010 import) only the test programs and the menu call `SetBackgroundColor`, nothing reads the matte's `Background Color`, and the PlayStation display clears to whatever colour it was given. The earlier history is in [the project's SourceForge CVS](https://sourceforge.net/p/wf-gdk/code/) (`wf-gdk`, every revision from 1999‑11‑19 to 2010‑05‑21, [snapshot](https://sourceforge.net/code-snapshots/cvs/w/wf/wf-gdk.zip)): no revision of any game file reads `Background Color`; the only callers of `SetBackgroundColor` are the same test programs, the menu, and the `stripper` tool. If the colour matte ever worked, it was before the 1999 GPL release. |
| Matte Type **Image** | [`rendmatt.cc`](../../wfsource/source/gfx/rendmatt.cc) `ScrollingMatte` | A PlayStation‑era scroller of 16‑pixel tiles, offset by the camera's turn and tilt. No level uses it; whether it still draws on today's renderers is unchecked. Out of scope. |
| `Material::BACKDROP` | [`backend_factory.cc`](../../wfsource/source/gfx/glpipeline/backend_factory.cc) | Added in `2e2678950`: draws a material's see‑through faces first, in submission order. Nothing checks that the material really is behind everything. |
| Static‑mesh cache | [`static_mesh.cc`](../../wfsource/source/gfx/glpipeline/static_mesh.cc) | Bakes opaque runs only. A material's opacity is part of the bake: a change re‑bakes, and a second change demotes the object to streaming for good (`STATIC_CHURN`). GL's compact layout already takes opacity as a per‑draw constant (`glVertexAttrib1f(4, _batchOpacity)`); the older layout stores it in every vertex. Metal has no static meshes and streams everything. |

Sky domes are built by [`sky_dome.build`](../../wflevels/clock_common/sky_dome.py) in four levels: Cloudgate Gompa (`monastery_village`), Iceland, Dutch and Lantern Bridge cuckoo villages. Advent 24 Buildings uses only its helpers, for one opaque dome; it is unaffected.

## Design

### The matte in Blender

[![A matte actor in Blender: Color, Mesh and Image](2026-12-16-mesh-mattes/matte-property-sheet.png)](2026-12-16-mesh-mattes/matte-property-sheet.html)

- `Matte Type` gains a fourth value, **Mesh**: `None|Color|Image|Mesh`.
- A Mesh matte is drawn **centred on the camera**: the camera's turn and tilt move it, its position never does (D2).
- A Mesh matte uses the existing `Mesh Name` field (its show condition widened to Model Type Matte) and the existing **Distance** field (until now Image mattes only; its show condition widens to Image or Mesh). **Mesh mattes draw farthest first; equal Distances keep level order.** Will, 2026‑12‑16: an explicit rank "seems fragile and hard to determine"; Distance "seems perfect". It says what the matte is (how far away), both fields are already in the layout so no level needs rebuilding, and `sky_dome.build` sets Night farthest, then Day, then Warm (today's 1.0, 0.997 and 0.994 dome scales say the same).
- Visibility and opacity keep using the mailboxes every actor has: `Visibility Mailbox` and `EMAILBOX_MATERIAL_OPACITY` (3051), which the sky scripts already write.

### Where the sky is (D2)

[![Gompa from above, to scale: the dome fixed in the world, and centred on the camera](2026-12-16-mesh-mattes/matte-placement.png)](2026-12-16-mesh-mattes/matte-placement.html)

There are two ways a Mesh matte could sit in the world. The mockup shows both, to scale, for Gompa's 88 m dome and two cameras: A, the wide shot, and B, a camera near the village's north‑east edge.

| | Fixed in the world (today's domes) | Centred on the camera (decided) |
|---|---|---|
| What moves the sky in view | the camera's position, turn and tilt | the camera's turn and tilt only |
| Sky straight ahead (east), from A / from B | 74 m / 21 m away | 88 m / 88 m |
| A peak painted due north, seen from A / from B | 357°, 7° wide / 308°, 13° wide | 0°, 10° wide / 0°, 10° wide |
| The dome's size | matters: the camera must stay well inside it, and it must stay inside the far clip | does not matter |
| Cloud layers at different heights | a little parallax | none: they move as one |

Today's domes are the left picture: from B the sky is 21 m away and its painted peaks have slid 50° round and grown. A matte means the background at infinity, as the Image matte already behaves (it scrolls with the camera's turn and tilt only), so the right picture is the design.

### Drawing order

```mermaid
flowchart TD
    A["Frame starts"] --> B["Clear to the level's matte colour<br/>(black when the level has no Color matte)"]
    B --> D{"For each active room"}
    D --> E["Room pass: opaque world<br/>static meshes and streamed faces"]
    E --> C["Matte pass, first room only<br/>every visible Mesh matte, farthest first,<br/>only where the screen is still empty"]
    C --> F["Translucent queue for the room<br/>depth-sorted per face, as today"]
    F --> D
    D --> G["Overlays, page flip"]
```

The matte pass runs inside the first room's `RenderBegin`/`RenderEnd`, after that room's solid faces and before its translucent ones, in [`level.cc`](../../wfsource/source/game/level.cc). The backend pins every matte pixel to the far end of the depth range and writes no depth, so the sky lands only where nothing solid was drawn, whatever its distance, and later rooms draw over it. The compositor is in **matte mode**: see‑through matte triangles are drawn immediately instead of being queued for the sort, and world faces already queued stay queued, so smoke and clouds go over the sky. A Mesh matte is drawn whatever room the camera is in, so the sky no longer needs `Moves Between Rooms`.

**Changed 2026‑12‑16 after measuring.** The first version drew the mattes before the world with the depth test off, and Gompa at Dusk stayed at 21 fps on cast1. Drawn after the world it runs at 27 (verification 7).

### How a Mesh matte comes to be drawn

```mermaid
sequenceDiagram
    participant L as Level load
    participant M as Matte actor
    participant R as RenderActorMatteMesh
    participant F as Each frame
    participant B as Backend (GL / Metal)
    L->>M: construct (Matte Type)
    alt Color
        M->>B: Display::SetBackgroundColor(Background Color)
    else Mesh
        M->>R: load the mesh named in Mesh Name
        M->>L: register in the level's matte list, by Distance
    end
    F->>B: clear to the background colour
    F->>B: SetMattePass(true)
    loop every registered matte that is visible
        F->>R: Render: static mesh when it can, else stream
        R->>B: SetOpacity(mailbox opacity), DrawStaticTriangles
    end
    F->>B: SetMattePass(false)
    F->>B: room passes as today
```

A matte registers itself when it is constructed; the engine never scans for actor types at runtime. The exporter checks the rules when the level is built and fails the build otherwise: **at most one Color matte per level**, and a Mesh matte must name a mesh.

### Opacity at draw time (generic, every object)

```mermaid
stateDiagram-v2
    direction LR
    state "Today" as T {
        [*] --> Baked
        Baked --> Rebaked: opacity changes
        Rebaked --> Streaming: opacity changes again
        Streaming --> Streaming: for good (STATIC_CHURN)
    }
    state "After" as A {
        [*] --> Baked2
        Baked2 --> Baked2: opacity changes (draw-time constant)
    }
```

- Opacity leaves the bake: it stops being part of `StaticMeshGroup`'s staleness test. The older GL vertex layout reads opacity from a constant attribute at draw time, as the compact layout already does.
- In the world (outside the matte pass), part‑transparent runs are still streamed into the per‑face sort, exactly as today; only their opacity changes no longer churn the bake.
- In the matte pass, part‑transparent runs are drawn from the cache: that is what removes the 1.93 MB a frame.
- Metal has no static‑mesh cache. There Mesh mattes stream, but still skip the sort.

### The colour matte fix

[![What each level clears to, today and after](2026-12-16-mesh-mattes/background-colours.png)](2026-12-16-mesh-mattes/background-colours.html)

- `Matte` applies its `Background Color` through `Display::SetBackgroundColor` when it is constructed (Color type only, whatever its Model Type, since the levels leave Model Type at None).
- `display.hpi` divides all three channels by 255.
- Metal's three render passes take their `clearColor` from the display's background colour instead of fixed black.
- A level with no Color matte keeps clearing to black.
- **Visible change:** the colour shows wherever nothing else covers the screen. For the four sky‑dome levels it sits behind the dome; for the dark clocks (Lava Lamp, Mirror Haze, Moon Lantern) it is near black. The verification captures each of the 20 levels before and after.

### The sky levels move over

- `sky_dome.build` makes each layer (Night, Day, Warm) a `matte` actor with Matte Type Mesh and Distances Night > Day > Warm, instead of a `platform`. `backdrop=` and `wf_backdrop` go away, and so do `Material::BACKDROP` and the compositor's backdrop ordering. The queue test's backdrop case becomes a matte‑pass test.
- The four levels are rebuilt. Their scripts already address the sky actors by object number for visibility and opacity, and the numbers come from object order, so they must not move: the build compares the level's object list before and after.

## Decisions for Will

- **D1. Clear colour for all 20 levels.** Proposal: yes, honour what each level declares, and accept the visible change; before‑and‑after captures of each are part of verification. Alternative: honour it only in the sky levels. **Will, 2026‑12‑16: "sure".**
- **D2. Follow Camera.** **Dropped as a setting. Will, 2026‑12‑16: "why? that's meaningless."** The question showed two pictures of a matte: a mesh fixed in the world that the camera moves inside, or the background at infinity. Will left the choice to me ("you're the one that asked me the question"). **Decided: a matte is the background at infinity.** Every Mesh matte is drawn centred on the camera: the camera's turn and tilt move it, its position never does, as the Image matte already behaves. The dome can never be clipped, its size stops mattering, and the sky looks the same from anywhere on the route; the cloud layers lose their slight parallax.
- **D3. Image matte.** Proposal: leave it as it is (unused, unchecked); a separate item if a level ever wants it. **Will, 2026‑12‑16: "yeah, pretty much".**

## Steps

1. Colour matte: `Matte` applies `Background Color`; the 255 fix; Metal clear colour; the exporter refuses a second Color matte. Captures of all 20 levels before and after, on desktop.
2. Opacity at draw time: out of the bake's staleness test; the older GL layout reads it as a constant attribute. Test: an object faded twice stays baked.
3. Matte Type Mesh: `mesh.inc` (the `Mesh` label, the widened `Mesh Name` and `Distance` conditions; no layout change), `oas` rebuild, `RenderActorMatteMesh`, matte registration, the matte pass in `level.cc`, the compositor's matte mode (GL and Metal), part‑transparent static runs drawn in that mode.
4. Remove `Material::BACKDROP`, `wf_backdrop`, `backdrop=`; convert `tests/test_translucent_queue.py`'s backdrop case to a matte‑pass case.
5. `sky_dome.build` makes Mesh mattes; rebuild Gompa, Iceland, Dutch and Lantern Bridge; object numbers unchanged.
6. Measure Gompa on cast1 at Dusk and Day, three launches each; check the other three sky levels on desktop.
7. Docs (Will, 2026‑12‑16: "update docs, level authoring guides, faqs, troubleshooting, etc."): [`docs/level-building.md`](../level-building.md) (the matte class: Color, Mesh, Image; Distance; one Color matte; camera‑centred), [`docs/level-design-troubleshooting.md`](../level-design-troubleshooting.md) (the repository's troubleshooting and FAQ page: "my background is black", "the sky draws over the world", "two Color mattes refused", "the sky layers are in the wrong order", "a fading object streams every frame"), [`docs/2026-05-03-oas-actor-types.md`](../2026-05-03-oas-actor-types.md) (the matte class), the cuckoo‑village HOWTOs [day, night and sky](../howto/cuckoo-clock-village/day-night-and-sky.md) and [smoke and translucency](../howto/cuckoo-clock-village/smoke-and-translucency.md) (sky domes are Mesh mattes; the backdrop flag is gone), the Baseline level's [README](../../wflevels/baseline/README.md) and [scene contract](../../wflevels/baseline/docs/scene-contract.md), the measuring HOWTO if a command changes, and this plan's record.
8. Baseline sky (Will, 2026‑12‑16: "update baseline level to include a skydome based on clock time of day and overridable with level settings"): the [Baseline level](../../wflevels/baseline/README.md) gets a `sky_dome.build` sky of three Mesh mattes, chosen by the time of day of the device clock, with a **Time of day** level setting (the clocks' shared field, [`clocktime.inc`](../../wfsource/source/oas/clocktime.inc): Local, Dawn, Day, Dusk, Night; default Local, which follows the device clock) that overrides it, as the cuckoo villages do. It lives on the clocks' **Time** settings page, which `clocktime.inc` brings with it: a small settings class (`BaselineSettings`, a trivial engine holder like the villages' `…Settings`) that includes `clocktime.inc`, since neither of Baseline's two settings owners (Field types, Runtime settings) is about the scene.

    [![The Baseline sky mockup: the Level Settings form's Time page with Time of day, the sky each choice gives, and the three 3 × 6 textures with their stats](2026-12-16-mesh-mattes/baseline-sky.png)](2026-12-16-mesh-mattes/baseline-sky.html)

    Baseline is the reference every new level starts from, so this is the worked example of a Mesh matte. A mockup of its settings page and the sky at each setting goes in this plan's bundle before it is built. **Tiny textures** (Will: "the baseline skydome should use TINY textures … how small can you make it?? :)"): each layer is one column of pixels, horizon to zenith, stretched round the dome by bilinear filtering; the target is 1×4 pixels a layer (12 bytes of colour). The floor is whatever the texture tool and the VRAM atlas accept, found by trying smaller until one refuses, and recorded here. The textures themselves go in the docs (Will: "be sure to embed baseline skydome textures to docs (and stats)"): the Baseline README shows each layer's image, enlarged with nearest‑neighbour so every pixel is visible, beside its stats: pixel size, bytes in the `.tga`, bytes in the level, and the VRAM it takes.

    **Built 2026‑12‑16. The floor is 3×6 pixels a layer** (72‑byte `.tga`, 36 bytes of VRAM), not 1×4. `CalcVRAMuv` in [`material.cc`](../../wfsource/source/gfx/material.cc) keeps only the whole part of `u·(w−1)` and `v·(h−1)`, and the filter blends the texels that meet at that corner. Corner 0 blends in the atlas neighbour. The last corner needs a coordinate of 1, and a triangle whose three corners all have 1 is wrapped back to 0. So n colour stops take 3 × (n+2) pixels. 1×4 and 2×8 were tried and came out flat and dark. The level has its own dome (rings on the four stops) instead of `sky_dome.build`, whose domes use painted textures and are not affected: they keep v within 0.02–0.95. The textures and stats are in the [Baseline README](../../wflevels/baseline/README.md#the-sky); [`test_baseline_sky.py`](../../tests/test_baseline_sky.py) guards the sampling rule.

## Verification

1. **Colour matte, unit.** The engine's material/GL tests build and pass, plus a new test that constructs a Color matte and reads back `Display`'s background colour (all three channels, 255 scale).

    ```
    $ scripts/in-linux-container.sh python3 -m pytest -q /src/tests/test_color_matte.py
    5 passed in 0.70s
    $ # the same tests with the six changed files put back to their HEAD^ versions
    FAILED test_exporter_finds_color_mattes_only / test_exporter_refuses_a_second_color_matte /
    test_matte_type_enum_matches_mesh_inc / test_display_scales_every_channel_by_255 /
    test_level_load_applies_the_colour_on_gl_and_metal
    5 failed in 0.79s
    $ # clean build (build dir removed), WF_DESIGNER_CHEATS=ON, then:
    $ cmake --build . --target wf_opaque_material_gl_test wf_prelit_material_flags_test wf_prelit_vertex_gl_test
    $ xvfb-run -a ctest -R "opaque_material|prelit_material_flags|prelit_vertex_gl"
    100% tests passed, 0 tests failed out of 3
    $ cmp build-docker/wf-game/src/engine/wf_game build-docker/wf_game.after
    clean build == after-capture engine
    ```

    The display's colour is read back in the pixels rather than by a C++ test: step 2 finds each level's exact colour, red channel included. An earlier GL run failed 2 of 3 on a build that mixed objects from before and after the patch (re‑copying the sources gave them older times than the objects); the clean build above is the record.

    **PASS.**

2. **Captures.** Desktop engine (`linux-test` container), each of the 20 levels with a Color matte, the same fixed time, one frame before and after: saved in this plan's bundle. Expected: only the cleared background differs.

    ```
    $ scripts/in-linux-container.sh python3 /src/docs/plans/2026-12-16-mesh-mattes/capture_backgrounds.py capture /build/wf_game.before /build/mattes/before1 --timeout 120   # and before2
    $ … capture /build/wf_game.after /build/mattes/after --timeout 120
    57 of 57 "ok" (19 levels × 3 runs)
    $ … capture_backgrounds.py compare /build/mattes/before1 /build/mattes/after --md /build/mattes/compare.md
    ```

    | Level | Background Color | pixels changed | black → colour | other changes | colour on screen after |
    |---|---|---:|---:|---:|---:|
    | anamorphic_shards | #101828 | 224162 | 223878 | 284 | 97.2 % |
    | bamboo_tipper_pond | #20342C | 2624 | 0 | 2624 | 0.0 % |
    | baseline | #172028 | 28818 | 28818 | 0 | 12.5 % |
    | corolla_gauge | #151E19 | 220432 | 145963 | 74469 | 63.5 % |
    | dutch_cuckoo_village | #869D9D | 62 | 0 | 62 | 0.0 % |
    | globe_sun_ring | #101828 | 200281 | 199983 | 298 | 86.8 % |
    | hour_tree | #526E80 | 61 | 0 | 61 | 0.0 % |
    | iceland_cuckoo_village | #9FB8C8 | 51 | 0 | 51 | 0.0 % |
    | lantern_bridge | #A9C4D4 | 68 | 0 | 68 | 0.0 % |
    | lava_lamp | #07050B | 466 | 0 | 466 | 0.0 % |
    | lighthouse | #080F1C | 186721 | 185188 | 1533 | 80.4 % |
    | metronome_forest | #15100D | 184897 | 184657 | 240 | 80.1 % |
    | mexican_cuckoo_village | #C8D4E0 | 97191 | 97160 | 31 | 42.2 % |
    | mirror_haze | #030507 | 195851 | 178054 | 17797 | 77.4 % |
    | monastery_village | #9CC2EA | 228822 | 0 | 228822 | 0.0 % |
    | moon_lantern | #080E1A | 207792 | 191716 | 16076 | 83.2 % |
    | train_loops | #101828 | 192887 | 192649 | 238 | 83.6 % |
    | triple_axis_tourbillon | #21180F | 203144 | 202960 | 184 | 88.1 % |
    | yak_gait_study | #9CC2EA | 40320 | 40320 | 0 | 17.5 % |

    [![Every level with a Color matte, before and after](2026-12-16-mesh-mattes/backgrounds-before-after.png)](2026-12-16-mesh-mattes/backgrounds-before-after.png)

    19 levels, not 20: `cuckoo_village_assets` and `flag_spike` declare a Color matte but have no built level. Both engines are Release builds with `WF_DESIGNER_CHEATS=ON` (the GL `--capture-frame` is compiled only with it); "before" is the same tree with commit `2619ac04a` reversed. Frame 120, wall clock frozen at 12:00:00, 640×360.

    - **Run‑to‑run noise.** The same engine twice (before1 against before2) changes 0 to 3919 pixels a level from animation, and 14 984 to 222 698 in Moon Lantern, Corolla Gauge and Cloudgate Gompa, whose scenes move continuously.
    - **The colour shows where nothing covers the screen.** In 12 levels almost every changed pixel went from black to exactly the level's colour (the red channel included, which tests the /255 fix). Mexican Cuckoo Village's sky goes from black to pale blue‑grey; Yak Gait Study fills its empty bottom band.
    - **7 levels show no change beyond noise** (Bamboo Tipper Pond, Dutch, Hour Tree, Iceland, Lantern Bridge, Lava Lamp, Cloudgate Gompa): their "before" frames hold no black pixel at all, so the scene covers the whole screen.
    - **Other changes beyond noise** are translucent surfaces now seen over a colour instead of black: Mirror Haze's glass wall (17 702 pixels, median channel change 7); Moon Lantern and Corolla Gauge stay within their noise.

    **PASS.**

3. **Opacity does not churn.** A test object whose material opacity changes three times stays baked: the `static-churn` counter is 0 and `static-draws` is unchanged.

    The engine has no churn counter; the evidence is the frame profile's `static-excluded-objects` (objects the cache refuses: churned, or "no opaque run") and `static-bakes`, plus a GL check of the draw‑time constant.

    ```
    $ # Cloudgate Gompa, desktop, WF_WALL_CLOCK=08:07:00 running, 75 s, --frame-profile, the old engine against step 2
    $ # (Dusk: --property="MonasterySettings.Time of day=3"); mean of the 12 one-second windows after warm-up
                     Day: before  step 2     Dusk: before  step 2
    static-excluded-objects   26      14              28      14
    static-objects             -       -            75.2    89.1
    static-bakes              0       0               0       0
    upload-bytes          0.585   0.585 MB         1.928   1.928 MB
    static-gpu-bytes                                4.40    4.96 MB
    static-cpu-bytes                                1.36    1.52 MB
    $ xvfb-run -a ctest -R "mesh_index|opaque_material|prelit_material_flags|prelit_vertex_gl"
    100% tests passed, 0 tests failed out of 5
    $ # the same with backend_modern.cc at HEAD (opacity baked into the older layout)
    mesh_index_shared ... Failed   static_mesh_index_gl: wrong opacity from compact per-draw constant
    $ # (message since made specific: "legacy static mesh did not take the draw's opacity")
    $ xvfb-run -a python3 tests/static_mesh_check.py --check bake|cull|soa --frames 120 --level …
    qbert_practice: PASS (bake, cull, soa), old engine and step 2 alike
    monastery_village: PASS (bake, soa), step 2: object-draws=10096 triangle-mismatches=0
    ```

    Fourteen more Gompa objects (the fading and the always part‑transparent ones) now stay in the cache instead of being refused, and none re‑bakes. Uploads do not move yet: at Dusk the domes are part‑transparent, so in the world they still stream through the sorted queue; the matte pass (step 3) draws them from the cache. The cache grows by 0.56 MB on the GPU (translucent runs are baked too).

    **Baseline failures, not this change:** ctest's `mesh_bake`, `mesh_cull`, `static_cull_soa` and `static_cull_path` fail in this build copy because `scripts/build-wf-game-container.sh` copies no level files (the engine exits on the missing level); run by hand under Xvfb, `snowgoons-blender.iff` exits 1 with both engines (its CMake path, `wflevels/snowgoons-blender/snowgoons-standalone.iff`, is outside this sparse checkout).

    **PASS** (with the counter substituted, as above).

4. **Matte pass ordering.** `tests/test_translucent_queue.py` (or its successor): two nested part‑transparent Mesh mattes are drawn first, farthest first (Distance), before any world triangle, and a world triangle at a greater depth still draws over them. Fails with the matte pass taken out.

    ```
    $ python3 -m pytest -q tests/test_translucent_queue.py        # the new matte-pass block
    .                                                             [100%]
    1 passed in 1.42s
    $ # the same with backend_factory.cc at HEAD (no matte pass)
    queue.cc:109: int main(): Assertion `r.MattePass() && backend.matte && backend.draws.size()==matteStart+1 && backend.draws[matteStart].x==4' failed.
    1 failed in 1.47s
    ```

    The block: a world face queued before the pass drains first; inside it two part‑transparent mattes (the farther first, its faces nearer than the second's) are drawn at once in submission order with the backend told; after it a world face at depth −500, farther than both, still draws after them. Distance order itself is the level's (`Level::AddMeshMatte`, farthest first, ties in level order; `tests/test_mesh_matte.py`). **PASS**.

    **PASS.** The order changed later the same day (verification 7): the mattes now come after the solid world, and the test now checks that a queued world face waits until after them and lands over the sky. `test_mattes_land_only_where_nothing_solid_was_drawn` checks that both backends pin the pass to the far depth.

5. **Exporter rules.** Building a level with two Color mattes fails with a message naming both; a Mesh matte with no mesh fails.

    ```
    $ python3 -m pytest -q tests/test_mesh_matte.py tests/test_color_matte.py
    .............                                                 [100%]
    13 passed in 3.00s
    ```

    Two Color mattes: refused naming both (`test_exporter_refuses_a_second_color_matte`, step 1). A Mesh matte with no faces: refused naming it (`meshless_mesh_matte_names`, `test_exporter_refuses_a_mesh_matte_with_no_faces`); the engine also asserts a Mesh Name. A Mesh matte exports as Model Type Matte (5), Matte Type Mesh (3). **PASS**.

6. **Sky levels: look compared.** Gompa, Iceland, Dutch and Lantern Bridge on desktop at 08:07 Dusk and 12:00 Day: frames before and after compared side by side. Expected differences: only the sky's placement, now centred on the camera (D2), and the clear colour behind the dome; any other difference fails. Object numbers of every actor unchanged.

    ```
    $ python3 docs/plans/2026-12-16-mesh-mattes/capture_backgrounds.py pairs /build/wf_game.after /build /build/wf_game.step3 /build/mattes/sky-pairs
    monastery_village-12-before.png: ok          … 16 of 16 ok
    $ # actor names in level order, HEAD's .lev against the rebuilt one
    monastery_village: 223 actors, same order
    iceland_cuckoo_village: 194 actors, same order
    dutch_cuckoo_village: 131 actors, same order
    lantern_bridge: 78 actors, same order
    $ python3 …/capture_backgrounds.py capture /build/wf_game.step3 /build/mattes/step3-all; … compare /build/mattes/after /build/mattes/step3-all
    every level without a sky: 0–3,027 pixels changed (Corolla 76,418, Moon Lantern 15,556: within step 1's run-to-run noise)
    the four sky levels: 50,490–200,038 (the sky moved)
    ```

    [![The four sky levels at 12:00 and 18:40, frame 240: the old engine and level on the left, Mesh mattes on the right](2026-12-16-mesh-mattes/sky-before-after.png)](2026-12-16-mesh-mattes/sky-before-after.png)

    The sky's horizon now follows the camera's eye (D2): Gompa and Lantern Bridge show more of their mountains, Iceland's day shows its mountain band rather than the clouds above it, Dutch's tree line sits lower. The world is unchanged; Gompa's 18:40 pair is a slightly different moment of its camera route (frame timing is not locked to the frozen clock). Gompa at Dusk, desktop, after step 4 (no backdrop flag): upload bytes 0.585 MB a frame (1.93 MB before, Day 0.585), three matte draws. **PASS**.

7. **cast1.** Gompa probe at Dusk and Day, three launches each (`task chromecast:profile`, `WF_CC_RUNS=3`), installed hash checked: Dusk upload bytes within 10 % of Day's, Dusk fps reported against the 27.65 bound.

    ```
    Dusk J-4a5f90c707fa installed 57e93bd34d86  fps 21.74 19.99 20.97
    Day  J-bee812a839d0 installed 2759d7b6dad7  fps 29.92 29.41 28.68
    ```

    | Gompa on cast1 | Job | fps, each launch | CPU ms a frame | render ms | uploads a frame |
    |---|---|---|---:|---:|---:|
    | Dusk, before any fix | J‑caccd70340f0 | 11.15 | 82.7 | 77.0 | 1.928 MB |
    | Dusk, backdrop flag | J‑a662ed2dcd23 | 19.66, 20.27, 19.99 | 43.7–45.6 | 39.2–41.6 | 1.928 MB |
    | **Dusk, Mesh mattes** | J‑4a5f90c707fa | 21.74, 19.99, 20.97 | 28.0–29.4 | 23.0–24.2 | 0.585 MB |
    | Dusk, sky layers opaque (the bound, test only) | J‑44b8be1f77d1 | 26.16, 28.89, 27.65 | 28.3–31.8 | 23.3–26.9 | 0.585 MB |
    | Day, before | J‑da2c486bde21 | 29.18 | 26.9 | 22.4 | 0.583 MB |
    | **Day, Mesh mattes** | J‑bee812a839d0 | 29.92, 29.41, 28.68 | 23.1–28.5 | 19.3–22.6 | 0.583 MB |

    **PASS on the criterion:** Dusk uploads are within 1 % of Day's. **The frame rate did not follow:** Dusk's median is 20.97 fps against the 27.65 bound, with the same CPU time as the bound. So the difference is most likely GPU work in the two part‑transparent layers; GPU time itself was not measured. **Why they cost that much is open.** One idea, **not tested**: the matte pass draws all the layers over the whole screen before the world, including where the mountain and houses then cover them. Day counts against part of it: its one opaque layer is drawn first too, and Day did not slow down (29.41 fps, 29.18 before). The blending itself, on the sky that stays visible, may be the cost instead.

    **Then the sky was drawn after the solid world**, only where nothing covers it:

    ```
    Dusk J-87ef4aa63cc6 installed f7be7e52ce2b  fps 25.32 27.18 27.39
    ```

    | Gompa on cast1, Dusk | fps, each launch | Median | p95 ms, each launch | CPU ms a frame |
    |---|---|---:|---|---:|
    | Sky drawn first | 21.74, 19.99, 20.97 | 20.97 | 67, 50, 50 | 28.0–29.4 |
    | **Sky drawn after the world** | 25.32, 27.18, 27.39 | **27.18** | 67, 67, 67 | 27.8–28.3 |

    The same CPU work and uploads, and 6 fps more, close to the 27.65 bound: most of the gap was sky that the world then covered. The 95th‑percentile frame did not improve. Day was not measured again with this order.

    It looks the same. On the desktop at 12:00, 18:00 and 00:00, Iceland, Lantern Bridge and Dutch differ from the earlier order by at most 72 of 230,400 pixels; two runs of one engine differ by at most 75. In Baseline, more pixels differ than between repeats, 83 to 249 of them by more than 2 steps. Gompa's camera moves between runs, so its frames were compared by eye.

    The probe is the Clocks app `d5eac20ea` with this branch's engine library and a one‑level pack of Gompa, its Time of day default set to Dusk or Day. `wf.log` on the device keeps every earlier session, so the figures above read only the last session of each run's log.

    Building the probe found two faults of step 3, both fixed: the engine did not compile for Android (`257ba0f8a`), and the four rebuilt sky levels had lost the screensaver rotation timer (`9e7e94365`).
8. **Shipped app restored.** cast1 back on the Clocks APK (installed hash `8234a776…`) and its saved clock read back.

    ```
    J-73e746afbe24 install: installed_sha256 8234a77650df6616c1bced53c4dfcb79be088cf75069df8b0f10f911a2d46c7b
    J-e073e04ab5f4 setting: value iceland_cuckoo_village, previous_value iceland_cuckoo_village
    after the second Dusk run:
    J-30fe43ed7289 install: installed_sha256 8234a77650df6616c1bced53c4dfcb79be088cf75069df8b0f10f911a2d46c7b
    J-bf579a412cac setting: value iceland_cuckoo_village, previous_value iceland_cuckoo_village
    ```

    **PASS.**
9. **Baseline sky.** Desktop captures of Baseline at 06:00, 12:00, 18:00 and 00:00 with Local, and at 12:00 with each override: the sky matches the setting; the Baseline contract and settings tests (`task` baseline checks) pass; the docs of step 7 describe it.

    ```
    $ python3 docs/plans/2026-12-16-mesh-mattes/capture_backgrounds.py baseline /build/wf_game.step8 /build/mattes/baseline7
    baseline-local-06.png: ok
    baseline-local-12.png: ok
    baseline-local-18.png: ok
    baseline-local-00.png: ok
    baseline-dawn-12.png: ok
    baseline-day-12.png: ok
    baseline-dusk-12.png: ok
    baseline-night-12.png: ok
    Local, clock 06:00: sky (178, 153, 129)
    Local, clock 12:00: sky (220, 228, 236)
    Local, clock 18:00: sky (178, 153, 129)
    Local, clock 00:00: sky (28, 40, 64)
    Dawn, clock 12:00: sky (202, 193, 184)
    Day, clock 12:00: sky (220, 228, 236)
    Dusk, clock 12:00: sky (156, 134, 116)
    Night, clock 12:00: sky (28, 40, 64)
    $ python3 wflevels/baseline/verify.py      # the contract
    139 checks True
    exit 0
    $ python3 -m pytest -q <the test-baseline suites, test_global_level_settings, test_audit_level_settings, test_mesh_matte, test_color_matte, test_translucent_queue>
    42 failed, 236 passed, 3 skipped in 197.68s (0:03:17)
    ```

    ![Baseline at four clock times with Local, and at 12:00 with each override](2026-12-16-mesh-mattes/baseline-sky-captures.png)

    The sky matches each clock time and each override. No earlier actor changed its index (33 actors; the new four are 30–33). The world below the sky is the same in all 16 captures to within 2 steps of 255 on at most 344 pixels. **PASS** for Baseline. None of the 42 test failures come from this change: 41 need levels or files outside this sparse checkout (the aquariums, Mario, three clock levels, one SVG), and `test_no_settings_holder_declares_an_on_off_setting_as_off_on_radio_buttons` fails on `balconysettings.oas`, which this change does not touch. Not checked: the settings form itself on a TV or phone; `--property` set the overrides.

### Checklist

- [x] **Steps recorded.** Verifications 1–9 above.
- [x] **Tests.** pytest in the `linux-test` container, the 14 test files for Baseline, mattes, translucency and settings: 237 passed, 42 failed, 3 skipped, the same 42 by name as before the last change. `test_rotation_timer.py`'s new test passes. The whole suite cannot be collected in this sparse checkout (46 files need missing levels) and was not run.
- [x] **Regression guard.** The far‑depth test above; a committed clock without the rotation timer now fails `test_rotation_timer.py`. The Android compile break has no test: only an Android build shows it.
- [x] **Baseline failures.** 41 of the 42 need levels or files left out of this checkout; `test_no_settings_holder_declares_an_on_off_setting_as_off_on_radio_buttons` fails on `balconysettings.oas`, which this plan did not touch. Nine tests of the village HOWTOs fail too, the same nine on the code from before this plan: some need files missing here, the rest are levels that moved on from the shared modules (own TODO item).
- [x] **Generated files fresh.** `.oad` files and headers rebuilt in steps 3 and 8, the four sky levels and Baseline too. Matte Type's help text now says "behind the world" in `mesh.inc` and all 70 `.oad` files.
- [x] **Real target.** cast1: J‑4a5f90c707fa, J‑bee812a839d0, J‑87ef4aa63cc6.
- [x] **Before and after evidence.** In this plan's bundle: the background captures, the sky pairs and the Baseline sheet.
- [x] **Shared state restored.** Verification 8.
- [x] **Docs.** Step 7, and the new draw order in the level‑building guide, the actor types, the HOWTOs (sky, translucency, measuring, the pack steps), troubleshooting, Baseline's README and scene contract, the builder's and exporter's comments, the mockups, and the Gompa plan.
- [x] **TODO.** Moved to Done; compiling the Metal side is its own item.
- [x] **Commits.** `2619ac04a`, `3e70d2b52`, `e124f16f8`, `257ba0f8a`, `9e7e94365`, `c77d4295e`, `52a68bf5a` and the one that carries this line, on `2026-new-level`.
- [x] **Cleanup.** Probe APKs, test packs and scratch captures deleted. The worktree stays for Gompa layout 3.

**Deployed 2026‑12‑17.** Will: "yes, update cast1. deploy everywhere, actually". One release WF Clocks app with all 19 clocks, built from `4e301e50d` (SHA‑256 `d716a71120cc…`). Before installing, all 19 clocks started on the desktop engine and drew a full frame, and the app held the same file names as the one it replaces.

| Device | Job | State at 00:48 |
|---|---|---|
| cast1 (Chromecast HD) | J‑6ac6c7ccbebb | Installed, the installed copy's hash matches, its tile is on the home screen |
| cast2 (Chromecast 4K) | J‑7e28077f44d3 | Installed, the installed copy's hash matches. The home‑screen tile check waits for the personal‑use hold to end |
| Pixel 8 Pro | J‑dfb4655224a3 | Queued: not reachable |
| Lenovo tablet | J‑98e388af8f12 | Queued: its debugging connection does not answer |

The frame rates above come from a test app. No clock from this one has been started on a device by these jobs, and Gompa has not been measured in it.

**iOS, 2026‑12‑17.** Will: "sure, make iOS work again on codemagic.io". Two `ios-simulator-debug` builds, both passing on the iPhone and iPad simulators:

- `6b22ca648f4a550021a7eaa1` (`39f1f18ed`): the Metal side of the mattes compiles. On the iPhone, Baseline, Lantern Bridge, Gompa and Yule Lads' Cove show their sky behind the world, the same as desktop captures at the same clock time. The Dutch picture has no sky in view.
- That comparison also showed Yule Lads' Cove's chimney smoke in dark squares. It was not caused by this plan: the Metal backend never handled `ALPHA_CUTOUT`. Fixed with a shader variant of its own (`WF_CUTOUT`, compiled on first use). `6b22d31b9cb90f24690aba29` (`9a66dd44d`) shows the smoke without the squares.

![On the iPhone simulator: Baseline, Lantern Bridge and Gompa at dusk, then the Yule Lads' smoke before and after the cutout fix](2026-12-16-mesh-mattes/ios-simulator.png)

**Not verified:** a real iPhone or iPad, and macOS. The Dutch village's sky on iOS. The settings form for Baseline on a TV or phone. GPU time on cast1.

## Mockups

Built by [`make_mockups.py`](2026-12-16-mesh-mattes/make_mockups.py), which reads the level colours from each `generate.py`.

- [frame-layers.html](2026-12-16-mesh-mattes/frame-layers.html): one Gompa frame, today and after.
- [matte-property-sheet.html](2026-12-16-mesh-mattes/matte-property-sheet.html): the matte in Blender, Color, Mesh and Image.
- [background-colours.html](2026-12-16-mesh-mattes/background-colours.html): what each of the 20 levels clears to, today and after.
- [matte-placement.html](2026-12-16-mesh-mattes/matte-placement.html): where the sky is, fixed in the world or centred on the camera (D2), to scale.
