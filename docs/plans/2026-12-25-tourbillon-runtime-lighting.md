# Runtime lighting study on the Triple-axis Tourbillon

**Status:** planned, nothing built. Phases 2 to 4 change the engine's shaders and wait for your yes. · **Asked:** "ship the codex version until we've developed a real runtime replacement"

## Context

The clock's metal looks like metal because the light is painted into its textures. The [Codex set](2026-12-24-tourbillon-textures.md#a-second-set-painted-by-codex) paints it strongly; the code-painted set does the same thing more weakly. Painted light has one flaw this clock shows more than any other level: it turns with the part. Three rings rotate at once, and every glint goes round with its ring instead of staying toward the light.

What the engine can do today:

| | Today | Where |
|---|---|---|
| Matte light, per face or per pixel (Phong) | Yes. One sun, two spare directional lights and an ambient level | [`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc) |
| Highlights on ordinary materials | No | The impasto paint shader has a glint; nothing else does |
| Relief (light catching small bumps) | Only for impasto | `RLF` input in the [material shaders](2026-12-20-material-shaders.md) |
| Reflections of surroundings | Flat water and floors only | [Planar reflections](../howto/shaders.md#planar-reflections) |

The Codex set ships in WF Clocks now and is the look to beat. In the full pack it runs at 43.5, 49.5 and 50.1 fps on cast1 over three launches (32.7, 43.7 and 34.7 in the earlier test pack), against our usual floor of 30.

## What each step should look like

[![The three rings with the lighting settings](2026-12-25-tourbillon-runtime-lighting/lighting.png)](2026-12-25-tourbillon-runtime-lighting/lighting.html)

The page above is a sketch with its own shader, not the engine. The rings have their real sizes and the painted maps are the ones that ship; the flat maps, the relief and the reflected room are stand-ins. The panel holds the settings the study would add. Watch it moving: with **Painted light** the glints travel round with the rings, with **Runtime light** they stay put.

![The same moment at each step](2026-12-25-tourbillon-runtime-lighting/steps.png)

Three things the sketch and the code already say:

- **Smooth normals will not help the rings.** Each ring is a flat washer, so its face has one direction. The existing Phong setting only helps the caps and the drum behind the dial.
- **An ordinary highlight lights a flat ring all at once,** then goes out. A **brushed** highlight, stretched across the grain, gives a bright wedge that slides round the ring as it turns. That is what real brushed brass does.
- **As a still, the painted version is still ahead.** Its edges, settings and screws carry detail that relief has to earn back. The runtime version has to win in motion.

## Approach

Add one new material shader, `METL` (metal), through the engine's existing per-material registry. Levels that do not use it keep the programs they have. It reuses the relief input that impasto already has, and its way of finding the grain's direction from the texture corners.

```mermaid
flowchart LR
    P["textures.py<br/>flat colour + relief"] --> G["generate.py<br/>METL on the metal parts"]
    G --> T["Textile<br/>colour and relief pages"]
    G --> M["Level meshes<br/>shader, gloss, grain"]
    S["Level settings<br/>Metal, Highlights,<br/>Relief, Reflections"] --> D["Director<br/>writes mailboxes"]
    T --> E["METL shader"]
    M --> E
    D --> E
    L["Sun and ambient<br/>Time of day"] --> E
    R["Small room picture"] --> E
    E --> V["cast1: look and fps"]
```

### Phases

| Phase | Work | Engine change | Done when |
|---|---|---|---|
| **0 · Baseline** | Fixed test view and lap of the shipped clock on cast1, with GPU and CPU cost. Check whether relief stored at five bits a channel shows steps. | No | Numbers and captures recorded |
| **1 · Flat maps** | `textures.py` paints a third set with colour, grain and cut-outs only, and a matching relief map. | No | No light left in the flat set: turning a tile changes nothing |
| **2 · Highlights** | `METL` with Blinn–Phong, GGX and brushed highlights, on the three rings first. Also try brushed highlights **over the painted maps**, the cheap hybrid. | **Yes** | All settings work live; other levels render the same pixels as before |
| **3 · Relief** | Bevels, screws, jewel domes and settings catch the light. Then the wheels, caps, arms, plate and dial. | **Yes** | Edges read at the clock's size on the TV without sparkling |
| **4 · Reflections** | A small blurred room picture reflected in the metal. | **Yes** | It adds to the look at a cost we can afford |
| **5 · Decide** | Painted, runtime and hybrid side by side on the TV, moving. | No | You pick one; the losers leave the level |

```mermaid
flowchart TD
    A["Phases 0 and 1"] --> Q1{"Your yes to<br/>engine changes?"}
    Q1 -->|yes| B["Phase 2: highlights"]
    Q1 -->|no| K["Keep the Codex set"]
    B --> Q2{"30 fps on cast1 and<br/>better than painted in motion?"}
    Q2 -->|promising| C["Phase 3: relief"]
    Q2 -->|hybrid wins| H["Ship painted maps<br/>with live highlights"]
    Q2 -->|no| K
    C --> D["Phase 4: reflections"]
    D --> F["Phase 5: your pick"]
```

### Settings

New live rows in the clock's Level Settings, defaulting to what ships:

| Row | Values | Default |
|---|---|---|
| Metal | Painted light, Runtime light | Painted light |
| Highlights | Off, Blinn–Phong, GGX, Brushed | Off |
| Relief | 0 to 100% | 0% |
| Reflections | 0 to 100% | 0% |

After Phase 5 only the rows worth keeping stay.

### Details that could go wrong

- **Texture room.** One set of the 14 textures is 368,640 texels and the sky is 133,120. Painted, flat and relief together come to 1,239,040, more than the 1024 × 1024 page holds. The study build uses 2048 × 1024 slots, as the Færy Garden test packs do on cast1. The final clock carries only the winner.
- **Grain direction.** On the ring bands the grain follows the texture's long side. On wheels, caps and the dial it runs in circles round the centre. Each material says which.
- **Sparkle.** Cut-out materials have no mipmaps, and sharp highlights on small gears will flicker. Widen the highlight as a part gets smaller on screen. The painted Codex gears are already patchy at 64 × 64, so flat ones may be calmer.
- **Night.** The sun is dim then, so highlights nearly vanish. Reflections have to carry the metal at Night, dimmed to match.
- **Colour maths.** The engine multiplies light in display space. The study keeps that, so its results compare with every other level.

## Decisions for you

| I plan to | Because | If not |
|---|---|---|
| **Change the shaders in Phases 2 to 4**, as a separate material | It is the study; ordinary materials keep their programs | Phases 0 and 1 still give us clean maps |
| **Reflect a workshop**, the concept picture's warm lamp and window, though the clock floats in stars | Metal needs something bright to reflect, and a night sky is nearly black | Reflect the sky, and rely on highlights |
| **Start with GL on cast1**; Metal and the web only if runtime wins | It answers the question soonest | Every phase costs more |
| **Hold the 30 fps floor** for all three launches | Our usual floor, and the painted set manages it | Accept a lower rate for this clock |

## Critical files

[`textures.py`](../../wflevels/triple_axis_tourbillon/textures.py) and [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) for the maps and materials; [`tourbillonsettings.oas`](../../wfsource/source/oas/tourbillonsettings.oas) for the settings; [`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [`rendobj3.cc`](../../wfsource/source/gfx/rendobj3.cc) for the shader and its inputs. The [shader HOWTO](../howto/shaders.md) covers adding a material. `task build-clocks-tourbillon-test-apk` already packs versions side by side.

This also answers two items on the [curves and shaders list](../../TODO.md): Blinn–Phong against GGX (**Ceramic glaze**) and normal mapping (**Later shader comparisons**).

## Out of scope

Shadows from the rings on the base; bloom around the highlights; point lights; changing the clock's shapes.

## Verification

1. `scripts/in-linux-container.sh python3 -m pytest tests/test_tourbillon_textures.py tests/test_tourbillon_joints.py tests/test_tourbillon_sky.py tests/test_triple_axis_tourbillon.py tests/test_material_shaders.py`: all pass, including new checks that the flat set has no painted light, that relief matches the cut-outs, and that every new setting reaches the shader.
2. Desktop engine, new settings at their defaults: captures match the shipped clock pixel for pixel, by Day and at Night.
3. Desktop engine, three other levels (Baseline, Færy Garden, Midnight Painters): captures match the build before `METL` pixel for pixel.
4. Desktop engine, one ring stopped at eight angles: the highlight stays toward the sun with Runtime light, and turns with the ring with Painted light.
5. cast1, each step: three launches with the install checked by hash, fps and GPU cost recorded beside the painted set in the same pack. At least 30 fps in all three.
6. cast1, a 30-second moving recording of the small gears at each step: no sparkle that the painted set does not have.
7. On the TV, moving: which one looks most like the concept picture. That is your call.

### Checklist

- [ ] **Tests.**
- [ ] **Baseline failures.**
- [ ] **Generated files.**
- [ ] **Real target.**
- [ ] **Evidence.**
- [ ] **Shared state restored.**
- [ ] **Docs.**
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** nothing has been built; the pictures here are a sketch.
