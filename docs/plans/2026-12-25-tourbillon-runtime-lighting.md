# Runtime lighting study on the Triple-axis Tourbillon

**Status:** Phases 0 and 1 done 2026‑12‑25 ([results](#results-of-phases-0-and-1)); the clock that ships is unchanged. Phase 2 approved and under way. Phase 3, control of the lighting, was added on 2026‑12‑25 and its options are [below](#phase-3-control-of-the-lighting); the later phases moved up by one. · **Asked:** "ship the codex version until we've developed a real runtime replacement"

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

The page above is a sketch with its own shader, not the engine. The rings have their real sizes and the painted maps are the ones that ship; the flat maps and the relief are stand-ins. Its sun is also better placed than the clock's own directional light, which [has never been aimed](#phase-3-control-of-the-lighting). The panel holds the settings the study would add. Watch it moving: with **Painted light** the glints travel round with the rings, with **Runtime light** they stay put.

![The same moment at each step](2026-12-25-tourbillon-runtime-lighting/steps.png)

Three things the sketch and the code already say:

- **Smooth normals will not help the rings.** Each ring is a flat washer, so its face has one direction. The existing Phong setting only helps the caps and the drum behind the dial.
- **An ordinary highlight lights a flat ring all at once,** then goes out. A **brushed** highlight, stretched across the grain, gives a bright wedge that slides round the ring as it turns. That is what real brushed brass does.
- **As a still, the painted version is still ahead.** Its edges, settings and screws carry detail that relief has to earn back. The runtime version has to win in motion.

## Approach

Add one new material shader, `METL` (metal), through the engine's existing per-material registry. Levels that do not use it keep the programs they have. It reuses the relief input that impasto already has, and its way of finding the grain's direction from the texture corners.

```mermaid
flowchart LR
    P["metal.py<br/>flat colour + relief"] --> G["generate.py<br/>METL on the metal parts"]
    G --> T["Textile<br/>colour and relief pages"]
    G --> M["Level meshes<br/>shader, gloss, grain"]
    S["Level settings<br/>Metal, Highlights, Lighting,<br/>Relief, Reflections"] --> D["Director<br/>writes mailboxes"]
    T --> E["METL shader"]
    M --> E
    D --> E
    D --> L
    L["Lamps and room light<br/>Phase 3, Time of day"] --> E
    E --> V["cast1: look and fps"]
```

### Phases

| Phase | Work | Engine change | Done when |
|---|---|---|---|
| **0 · Baseline** | Fixed test view and lap of the shipped clock on cast1, with GPU and CPU cost. Check whether relief stored at five bits a channel shows steps. | No | Numbers and captures recorded |
| **1 · Flat maps** | `metal.py` paints a third set with colour, grain and cut-outs only, and a matching relief map. | No | No light left in the flat set: turning a tile changes nothing |
| **2 · Highlights** | `METL` with Blinn–Phong, GGX and brushed highlights, on the three rings first, then the other metal. Also try brushed highlights **over the painted maps**, the cheap hybrid. Every reasonable option is a level setting, including which shader each group of parts uses. | **Yes** | All settings work live; other levels render the same pixels as before |
| **3 · Lighting control** | You choose, place, move and steer the lamps, through a [settings form with depth and opacity](#the-form-depth-and-opacity) that no longer hides the clock. [Options below](#phase-3-control-of-the-lighting). | The form's depth, opacity and not pausing; none for the lamps. New kinds of lamp come second, from the [engine lighting plan](2026-12-25-engine-lighting.md) | Each row changes the picture live, with the form open; the defaults still match the shipped clock |
| **4 · Relief** | Bevels, screws, jewel domes and settings catch the light. Then the wheels, caps, arms, plate and dial. | **Yes** | Edges read at the clock's size on the TV without sparkling |
| **5 · Reflections** | The lamps' own light, reflected as soft pools in the metal. Pure light: no room, window or lamp to see. | **Yes** | It adds to the look at a cost we can afford |
| **6 · Decide** | Painted, runtime and hybrid side by side on the TV, moving. | No | You pick one; the losers leave the level |

```mermaid
flowchart TD
    A["Phases 0 and 1"] --> Q1{"Your yes to<br/>engine changes?"}
    Q1 -->|yes| B["Phase 2: highlights"]
    Q1 -->|no| K["Keep the Codex set"]
    B --> Q2{"30 fps on cast1 and<br/>better than painted in motion?"}
    Q2 -->|promising| L["Phase 3: lighting control"]
    Q2 -->|hybrid wins| H["Ship painted maps<br/>with live highlights"]
    Q2 -->|no| K
    L --> C["Phase 4: relief"]
    C --> D["Phase 5: reflections"]
    D --> F["Phase 6: your pick"]
    V["Engine lighting plan"] -.->|new kinds of lamp| L
```

### Settings

New live rows in the clock's Level Settings. The clock's own look defaults to what ships. Will, 2026‑12‑25: "for this level specifically, and in large part because it is a study, offer all reasonable options as level settings (including which shader(s) to use)".

| Row | Values | Default |
|---|---|---|
| Metal | Painted light, Runtime light | Painted light |
| Highlights | Off, Blinn–Phong, GGX, Brushed | Off |
| Phase 2's other choices: shader per group of parts, maps, strength, sharpness, stretch, metal colour | Being worked out in Phase 2 | What ships |
| Lighting, Turn, Raise, Brightness, Warmth, Room light, Movement | [Phase 3](#phase-3-control-of-the-lighting) | What ships |
| Form depth, Form opacity | [Phase 3](#the-form-depth-and-opacity) | About 50% and 70% |
| Relief | 0 to 100% | 0% |
| Reflections | 0 to 100% | 0% |

After Phase 6 only the rows worth keeping stay.

### Details that could go wrong

- **Texture room.** One set of the 14 textures is 368,640 texels and the sky is 133,120. Painted, flat and relief together come to 1,239,040, more than the 1024 × 1024 page holds. The study build uses 2048 × 1024 slots, as the Færy Garden test packs do on cast1. The final clock carries only the winner.
- **Grain direction.** On the ring bands the grain follows the texture's long side. On wheels, caps and the dial it runs in circles round the centre. Each material says which.
- **Sparkle.** Cut-out materials have no mipmaps, and sharp highlights on small gears will flicker. Widen the highlight as a part gets smaller on screen. The painted Codex gears are already patchy at 64 × 64, so flat ones may be calmer.
- **Night.** The sun is dim then, so highlights nearly vanish. From Phase 3 the lamps can carry the metal at Night.
- **Colour maths.** The engine multiplies light in display space. The study keeps that, so its results compare with every other level.

## Phase 3: control of the lighting

**Added 2026‑12‑25.** Will: "add phase between 2 and 3 […] for user control of the lighting in the level. i'm not sure what that looks like. give me some ideas and options".

[![One lamp on the three rings, with the proposed settings](2026-12-25-tourbillon-runtime-lighting/light.png)](2026-12-25-tourbillon-runtime-lighting/light.html)

The page above is a sketch you can use: pick an idea at the bottom, then change the rows. It shows the rings with Phase 2's brushed highlight.

**Three facts from the code shape this phase:**

- **One of the clock's two lights has never been aimed.** The ambient light has no direction and needs none. The other, an actor called `Sun`, is a directional light with a colour but no rotation, so it shines dead level from the left. With painted light that hardly shows; a runtime highlight needs a better place to come from.
- **By Day the ambient light is already at 100%,** so a lamp has almost no room to show. Any useful control has to turn that down too. The settings call it Room light.
- **On a TV the settings form hides the clock completely, and pauses it.** It paints a solid sheet over the whole screen, and the level's script stops until it closes. A lamp moved there would not be seen, or even move. The [see-through form](#the-form-depth-and-opacity) fixes that.

### Ideas

| | What you do | Good | Less good |
|---|---|---|---|
| **A · Scenes** | Choose from ready-made sets of lamps | One row, works with a remote, every choice checked | No fine control |
| **B · Place the lamp** | Sliders for direction, height, brightness, warmth and room light | Full control | Blind on the TV without the see-through form |
| **C · Moving light** | The lamps circle slowly or swing | Shows off brushed metal: the bright wedges slide even on a still ring | Another thing moving |
| **D · Light that tells time** | The light comes from where the minute hand points, or follows the day's sun from left to right | Belongs to a clock, and changes through the day by itself | At half past, the light comes from below |
| **E · Steer it live** | Arrow keys move the lamp with no form in the way; a small dial shows where it is | The most direct | Two more things to learn: which keys, and the dial |

![The six ready-made sets](2026-12-25-tourbillon-runtime-lighting/scenes.png)

![Ideas B to E](2026-12-25-tourbillon-runtime-lighting/ideas.png)

### Recommended: all five

They fit together: a scene sets the lamps, the sliders or the arrow keys adjust that scene, and Movement moves the result. Steering changes the same Turn and Raise values as the sliders, so it is saved with them.

| Row | Values | Default |
|---|---|---|
| Lighting | As now, One lamp, Two lamps, Showcase, From behind, Candlelight | As now |
| Turn | −180° to 180° | 0° |
| Raise | −90° to 90° | 0° |
| Brightness | 0 to 200% | 100% |
| Warmth | −100 to 100 | 0 |
| Room light | 0 to 100% | 100% |
| Movement | Still, Slow circle, Swing, Minute hand, Follow the day | Still |

- **All of this uses lights the engine already has:** three directional lamps, whose colour and direction can change live, and the ambient light, whose colour can. The clock's director script does the rest, so it should work on GL, Metal and the web alike, and even with today's painted maps.
- **Turn and Raise grey out** while the time aims the lamp.
- **At Night,** the lamps of the five new scenes stay lit, and only the sky and the room light dim. "As now" keeps today's Night.

```mermaid
flowchart LR
    A["Lighting<br/>picks a scene"] --> R["Director script,<br/>every frame"]
    B["Turn, Raise, Brightness,<br/>Warmth, Room light"] --> R
    C["Movement"] --> R
    K["Arrow keys,<br/>form closed"] --> B
    T["Clock time and<br/>Time of day"] --> R
    R --> L["Three lamps:<br/>direction and colour"]
    R --> M["Ambient light:<br/>level and colour"]
    L --> E["Metal shader and<br/>ordinary materials"]
    M --> E
```

### The form: depth and opacity

Will, 2026‑12‑25: "i like the idea of a z-depth for the level settings dialog box / perhaps also opacity?"

[![The settings form standing among the rings](2026-12-25-tourbillon-runtime-lighting/form.png)](2026-12-25-tourbillon-runtime-lighting/form.html)

Today the form is painted flat over everything. With a **depth** it stands at a place in the scene, so whatever is nearer passes in front of it; the rings would turn through it. With **opacity** its background thins out and the clock shows behind. The sketch above does both: use the arrow keys, and **Display** for the two new rows.

![Today, opacity alone, depth alone, and both](2026-12-25-tourbillon-runtime-lighting/forms.png)

| Row | Values | Default |
|---|---|---|
| Form depth | 0 to 100%: nearest the viewer to behind everything | 50% |
| Form opacity | 0 to 100% | 70% |

- **The words never fade.** Opacity changes the backgrounds only.
- **The backgrounds must not stack.** The form paints a dark sheet, then the panel, then each row. Made see-through one by one, 70% would hide about 97% of the clock behind a row. Each point gets one background, so 70% means 70%.
- **The row you are on, and its help line, stay in front and solid.** Otherwise a ring could cover the very setting you are changing.
- **Depth does not resize the form.** It stays the same size on screen and readable from the sofa; only what covers it changes.
- **The clock keeps running behind the form.** The engine pauses the level today, so nothing would turn and no lamp would move. This clock asks to keep running; other levels keep the pause, because in a game it is what you want.

```mermaid
flowchart TD
    S["Scene drawn,<br/>with its depths"] --> P["Form backgrounds,<br/>at Form depth and opacity"]
    P --> W["Form words,<br/>at Form depth, always solid"]
    W --> F["Focused row and help,<br/>always in front"]
    R["Level script keeps running<br/>while the form is open"] --> S
```

**Work.** The engine draws the form's panel and words through separate paths, and only the glyph path can test depth now. The panel path needs the same test on GL and Metal. Levels with bloom or reduced resolution draw the scene to a separate target, so its depths have to be made available there; this clock does not use that, so it comes first. Drawing the clock behind an open form also costs frames, to be measured on cast1.

**Defaults (Will agreed, 2026‑12‑25).** This clock opens its form among the rings, at about 50% depth and 70% opacity; the exact numbers are settled on the TV. The clock itself still looks as it ships. Every other level keeps today's solid form in front, 0% and 100%.

**Where the rows go.** On this clock first. If you like them on the TV, they move to the Display sheet that every level shares, with each level choosing its own defaults.

### What the engine could add

Will, 2026‑12‑25: "i am more than open to extending engine's lighting capabilities". The [survey](../investigations/2026-12-25-lighting-capabilities-survey.md) of six other engines is done, and the [engine lighting plan](2026-12-25-engine-lighting.md) takes its first three gaps as the second half of this phase:

[![A sun, a close lamp, a spot, a strip, and ring shadows](2026-12-25-engine-lighting/lamps.png)](2026-12-25-tourbillon-runtime-lighting/light.html?idea=new)

| Row | What it does here |
|---|---|
| **Distance** | Brings a lamp close, so each ring catches it at its own angle and the glints stop moving in step |
| **Spread** | Narrows it to a spot |
| **Lamp shape: Strip** | Long smooth streaks in the brass, as in watch photographs. This is also the pure light that Phase 5 asks for |
| **Ring shadows** | The rings shade each other and the dial as they turn |

The Room light slider rules out the engine's present point lights: their light goes out with the room light. Patterned light comes later in that plan.

## Results of Phases 0 and 1

![The shipped clock beside the flat one, by day and at night](2026-12-25-tourbillon-runtime-lighting/phase1.png)

**The flat clock looks like plain plastic,** which is the point: no picture holds any light, so everything a runtime highlight adds will be its own. Below, five of the fourteen textures: Codex's above, the flat colour in the middle, the relief at the bottom.

![Five textures: shipped, flat and relief](2026-12-25-tourbillon-runtime-lighting/maps.png)

**What cast1 can spare.** Nine launches of one pack, taking turns, each a full 60-second camera lap by day. The columns are the lap's six 10-second legs.

| Version | Mean presented fps | 0–10 s | 10–20 s | 20–30 s | 30–40 s | 40–50 s | 50–60 s | CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| shipped | 42.4 | 49 | 49 | 31 | 30 | 47 | 50 | 9.07 |
| flat | 42.3 | 49 | 48 | 31 | 31 | 47 | 50 | 9.03 |
| untextured | 18.0 | 18 | 18 | 18 | 18 | 18 | 18 | 49.71 |

- **Flat costs the same as shipped,** as it should: same shapes, same number of textures.
- **The close-up, 20 to 40 seconds into the lap, is the tight spot.** The clock already runs at our 30 fps floor there, so a dearer shader shows there first. Phase 2 is judged on that leg, not on the lap's average.
- **The processor has room, about 9 ms a frame.** The untextured clock's 57,638 triangles kept it busy for 50 ms, which is why that one ran at 18 fps.
- **The graphics chip's own time cannot be read directly.** cast1's GPU timer stops before most of the drawing; it read a flat 1.4 ms at every frame rate. The study goes by presented frames.

**Relief fits in five bits a channel.** Under a sharp highlight from sixteen directions the median error is 0 of 255 and 95% of the picture is within 11; the largest errors sit on hard edges. I saw no steps at three times size ([`five_bits.py`](2026-12-25-tourbillon-runtime-lighting/five_bits.py)). Dithering the slopes made highlights slightly rougher, so there is none.

![A highlight on the outer ring's relief: eight bits above, five bits below](2026-12-25-tourbillon-runtime-lighting/five-bits.png)

**Found on the way.** The clock's build did not notice an edited Codex picture, and used the code-painted set without a word when one was missing. It now tracks all fourteen and stops if one is gone.

To repeat: `TOURBILLON_MAPS=flat bash wflevels/triple_axis_tourbillon/build.sh` builds the flat clock, `scripts/tourbillon-lighting-probe.sh` makes the pack, and [`laps.py`](2026-12-25-tourbillon-runtime-lighting/laps.py) makes the tables.

## Decisions for you

| I plan to | Because | If not |
|---|---|---|
| **Change the shaders in Phases 2, 4 and 5**, as a separate material | It is the study; ordinary materials keep their programs | Phases 0 and 1 still give us clean maps |
| ~~Reflect a workshop~~ **Reflect only light** (decided 2026‑12‑25) | Will: "no actual lamp or workshop to show. just lamp(s)' lighting in the abstract / pure light only" | |
| **Build Phase 3 as all five ideas, A to E** | They share the same few values, and steering works as well as the form does | Any of them alone |
| **Keep the focused row in front and solid**, whatever the form's depth | A ring could otherwise hide the setting you are changing | The whole form takes its place in depth, the focused row included |
| **Start with GL on cast1**; Metal and the web only if runtime wins | It answers the question soonest | Every phase costs more |
| **Hold the 30 fps floor** for all three launches | Our usual floor, and the painted set manages it | Accept a lower rate for this clock |

## Critical files

[`metal.py`](../../wflevels/triple_axis_tourbillon/metal.py) and [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) for the maps and materials; [`tourbillonsettings.oas`](../../wfsource/source/oas/tourbillonsettings.oas) for the settings; [`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [`rendobj3.cc`](../../wfsource/source/gfx/rendobj3.cc) for the shader and its inputs. The [shader HOWTO](../howto/shaders.md) covers adding a material. `task build-clocks-tourbillon-test-apk` already packs versions side by side.

This also answers two items on the [curves and shaders list](../../TODO.md): Blinn–Phong against GGX (**Ceramic glaze**) and normal mapping (**Later shader comparisons**).

## Out of scope

Bloom around the highlights; changing the clock's shapes; bringing the engine's lighting level with other engines, which has [its own plan](2026-12-25-engine-lighting.md). Point lights and shadows from the rings were out of scope and are now candidates for Phase 3.

## Verification

1. `scripts/in-linux-container.sh python3 -m pytest tests/test_tourbillon_textures.py tests/test_tourbillon_metal.py tests/test_tourbillon_joints.py tests/test_tourbillon_sky.py tests/test_triple_axis_tourbillon.py tests/test_material_shaders.py`: all pass, including new checks that the flat set has no painted light, that relief matches the cut-outs, and that every new setting reaches the shader.

    2026‑12‑25, after Phase 1 (`test_tourbillon_metal.py` is this phase's addition to the command):

    ```console
    $ scripts/in-linux-container.sh python3 -m pytest tests/test_tourbillon_textures.py tests/test_tourbillon_metal.py tests/test_tourbillon_joints.py tests/test_tourbillon_sky.py tests/test_triple_axis_tourbillon.py tests/test_material_shaders.py
    tests/test_tourbillon_textures.py ......                                 [ 10%]
    tests/test_tourbillon_metal.py ......                                    [ 21%]
    tests/test_tourbillon_joints.py ...............                          [ 47%]
    tests/test_tourbillon_sky.py ............                                [ 68%]
    tests/test_triple_axis_tourbillon.py ...                                 [ 73%]
    tests/test_material_shaders.py ..............s                           [100%]
    ======================== 56 passed, 1 skipped in 41.29s ========================
    exit 0
    ```

    **PASS** for Phase 1. That every setting reaches the shader is checked in Phase 2: there are no new settings yet.

2. Desktop engine, new settings at their defaults: captures match the shipped clock pixel for pixel, by Day and at Night.

    2026‑12‑25, after Phase 1: not run yet, as nothing new is in the engine. The default build is byte for byte the clock that ships:

    ```console
    $ cmp codex-standalone.iff <(git show HEAD:wflevels/triple_axis_tourbillon-standalone.iff) && echo identical
    identical
    ```

3. Desktop engine, three other levels (Baseline, Færy Garden, Midnight Painters): captures match the build before `METL` pixel for pixel.
4. Desktop engine, one ring stopped at eight angles: the highlight stays toward the sun with Runtime light, and turns with the ring with Painted light.
5. cast1, each step: three launches with the install checked by hash, fps and GPU cost recorded beside the painted set in the same pack. At least 30 fps in all three.

    2026‑12‑25, Phases 0 and 1:

    | Version | Job | Pack | Presented fps | Median frame ms | Slowest 5 s, engine fps | CPU ms a frame | Triangles |
    |---|---|---|---:|---:|---:|---:|---:|
    | shipped (triple_axis_tourbillon) | J‑9ac47fe54783 | ce3ead56 | 41.4 | 16.7 | 30.0 | 9.31 | 9504 |
    | flat (tourbillon_flat) | J‑9b1ad9abecdd | ce3ead56 | 43.1 | 16.7 | 30.0 | 8.92 | 9504 |
    | untextured (tourbillon_untextured) | J‑e081c98ec025 | ce3ead56 | 17.8 | 50.1 | 17.6 | 50.14 | 57638 |
    | shipped (triple_axis_tourbillon) | J‑2737e0edcc30 | ce3ead56 | 43.0 | 16.7 | 30.0 | 9.07 | 9504 |
    | flat (tourbillon_flat) | J‑7db80d0f4f5c | ce3ead56 | 42.8 | 16.7 | 30.0 | 9.03 | 9504 |
    | untextured (tourbillon_untextured) | J‑3346e62fc170 | ce3ead56 | 18.0 | 50.1 | 17.7 | 49.64 | 57638 |
    | shipped (triple_axis_tourbillon) | J‑9185e79ba98a | ce3ead56 | 42.9 | 16.7 | 30.0 | 9.03 | 9504 |
    | flat (tourbillon_flat) | J‑acfa4655b93d | ce3ead56 | 41.1 | 16.7 | 30.0 | 9.10 | 9504 |
    | untextured (tourbillon_untextured) | J‑b62eb04ce932 | ce3ead56 | 18.1 | 50.1 | 17.9 | 49.71 | 57638 |

    **PASS** for the baseline and the flat clock: at least 41 fps over the lap, and no 5 seconds under 30.

6. cast1, a 30-second moving recording of the small gears at each step: no sparkle that the painted set does not have.
7. On the TV, moving: which one looks most like the concept picture. That is your call.
8. Desktop engine, Phase 3: each Lighting scene, each end of every slider and each Movement at two moments gives a different picture, and a lamp turned right lights the clock's right side.
9. Desktop engine, Phase 3, form open: at depth 0% and opacity 100% it matches today's form pixel for pixel; at 50% depth a ring crosses in front of it, and the focused row is never covered; the clock goes on turning, and a changed lamp shows at once.
10. cast1, Phase 3, form open over the close-up: fps recorded at 100% and 70% opacity, at depth 0% and 50%; Baseline still pauses while its form is open.

### Checklist

- [ ] **Tests.** Phases 0 and 1: 56 passed, 1 skipped (step 1); 24 in the dependency tests, 15 in the profile reader’s.
- [ ] **Baseline failures.**
- [ ] **Generated files.** Phase 1 changes none that ship: the default level is byte for byte the same.
- [ ] **Real target.** Phases 0 and 1: nine launches on cast1.
- [ ] **Evidence.**
- [ ] **Shared state restored.** After Phases 0 and 1: the full pack is back on cast1, checked by hash, with its clock on Random.
- [ ] **Docs.** Phase 1: level README, the painted textures and cast1 measuring guides.
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** the relief in the engine (nothing draws it until Phase 4; its up and down direction is checked then); the flat clock at Night on the TV; the pictures under "What each step should look like" are still a sketch, with its own stand-in maps.
