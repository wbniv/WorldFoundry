# Runtime lighting study on the Triple-axis Tourbillon

**Status:** Done, 2026‑12‑31. Will picked the mix for this clock on 2026‑12‑30; it ships as the default ([Phase 6](#phase-6-the-mix-ships)), and every runtime light is open to other levels ([Phase 7](#phase-7-every-runtime-light-open-to-any-level)). The new pack `ed587b7c` is on cast1 at 30 fps. · **Asked:** "ship the codex version until we've developed a real runtime replacement"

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
    S["Level settings"] -->|"Metal, Highlights: read by<br/>the engine, by name"| E
    S -->|"Lighting"| D["Director<br/>writes mailboxes"]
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
| **2 · Highlights** | `METL` with Blinn–Phong, GGX and brushed highlights, on the three rings first, then the other metal. Also try brushed highlights **over the painted maps**, the cheap hybrid. Every reasonable option is a level setting, including which shader each group of parts uses. **Done 2026‑12‑25**, on all four groups at once. | **Yes** | All settings work live; other levels render the same pixels as before |
| **3 · Lighting control** | You choose, place, move and steer the lamps, through a [settings form with depth and opacity](#the-form-depth-and-opacity) that no longer hides the clock. [Options below](#phase-3-control-of-the-lighting). | The form's depth, opacity and not pausing; none for the lamps. New kinds of lamp come second, from the [engine lighting plan](2026-12-25-engine-lighting.md) | Each row changes the picture live, with the form open; the defaults still match the shipped clock |
| **4 · Relief** | Bevels, screws, jewel domes and settings catch the light. Then the wheels, caps, arms, plate and dial. | **Yes** | Edges read at the clock's size on the TV without sparkling |
| **5 · Reflections** | The lamps' own light, reflected as soft pools in the metal. Pure light: no room, window or lamp to see. | **Yes** | It adds to the look at a cost we can afford |
| **6 · Ship the mix** | Decided 2026‑12‑30: painted pictures with live brushed highlights and reflections. Make it the clock's default and take the other picture sets out. | No | The Clocks pack on cast1 has the mix, at 30 fps or close to it |
| **7 · Open to any level** | Shared settings sheets for the metal shaders, relief and reflections, with each level's own names for its parts. | **Yes**, the settings reader only | A second level uses all of it without touching the engine |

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
    D --> F["Phase 6: the mix ships"]
    F --> G["Phase 7: open to any level"]
    V["Engine lighting plan"] -.->|new kinds of lamp| L
```

### Settings

New live rows in the clock's Level Settings. The clock's own look defaults to what ships. Will, 2026‑12‑25: "for this level specifically, and in large part because it is a study, offer all reasonable options as level settings (including which shader(s) to use)".

| Row | Values | Default |
|---|---|---|
| **Metal** | Painted light, Painted in code, Runtime light | Painted light |
| **Rings**, **Wheels**, **Base and arms**, **Dial**: one row each | Plain, Phong, Cel, Watercolor, Blinn‑Phong, GGX, Brushed | Plain |
| **Highlight strength** | 0 to 200% | 100% |
| **Highlight size** | 5 to 100: polished to satin | 35 |
| **Brushed stretch** | 0 to 100 | 70 |
| **Grain** | As made, Crossways | As made |
| **Metal colour** | 0 to 100: a white highlight, or one in the metal's colour | 70 |
| **Steady small parts** | Off, On | On |
| **Cel bands** | 2 to 8 | 3 |
| **Watercolor wash** | 0 to 100% | 100% |
| **Lighting** | As now, One lamp, Two lamps, Showcase, From behind, Candlelight | As now |
| **Turn** | −180 to 180° | 0 |
| **Raise** | −90 to 90° | 0 |
| **Brightness** | 0 to 200% | 100% |
| **Warmth** | −100 to 100 | 0 |
| **Room light** | 0 to 100% | 100% |
| **Movement** | Still, Slow circle, Swing, Minute hand, Follow the day | Still |
| **Form depth** | 0 to 100% | 50% |
| **Form opacity** | 0 to 100% | 70% |
| **Relief** | 0 to 100% | 0% |
| **Reflections** | 0 to 100% | 0% |

After Phase 6 the clock loses the **Metal** and **Relief** rows, whose pictures leave, and [seven defaults change](#phase-6-the-mix-ships).

The rows in bold work now: Metal to Watercolor wash from Phase 2, Lighting to Form opacity from Phase 3. Each row's help line says which shader it needs.

[![The Metal and Highlights sheets](2026-12-25-tourbillon-runtime-lighting/settings-sheet.png)](2026-12-25-tourbillon-runtime-lighting/settings-sheet.html)

**Left out of Phase 2, and why:** Impasto refuses cut‑out pictures and needs a relief picture for each part, so it waits for Phase 4 with Relief; Reflections wait for Phase 5; everything about the lamps is Phase 3.

Phase 3's two sheets, **Lighting** and **Form**, photographed in the engine:

![The Lighting and Form sheets, standing among the rings](2026-12-25-tourbillon-runtime-lighting/phase3-settings.png)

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

### Approved: all five (Will, 2026‑12‑26)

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

### How it is built

| Part | Chosen | Turned down |
|---|---|---|
| Lamps | All in the clock's director. Two more directional lights, black until a scene lights them, placed after every other actor so no number moves | The engine reading the rows: another rule only this clock needs |
| Steering | The director reads the arrow keys and writes the rows through a new word, `property!` | A second place to keep the lamp, which the form would not show |
| One background per point | The backgrounds are drawn front to back at one depth and leave it behind, so each point keeps the first | Working out the overlaps on the CPU, or a stencil buffer the Android window does not ask for |
| What 50% depth means | The form's place between the nearest and farthest point of the outer ring, worked out each frame | A fixed distance: the camera drifts, and the rings would leave it |
| Changes while the form is open | Each one goes to the level at once. Cancel takes them all back | Waiting for Apply, as other levels do: the lamp would not move while you look |

**The arrow keys were free.** The clock's script never read them, so they did nothing before this phase. Holding OK for a second still opens the form.

**Room for the next four rows.** Distance, Spread, Lamp shape and Ring shadows go after Movement on the same sheet. In [`lighting.py`](../../wflevels/triple_axis_tourbillon/lighting.py) each lamp already has its own block of values, so a distance or a shape is one more value in it.

### What the engine could add

Will, 2026‑12‑25: "i am more than open to extending engine's lighting capabilities". The [survey](../investigations/2026-12-25-lighting-capabilities-survey.md) of six other engines is done, and the [engine lighting plan](2026-12-25-engine-lighting.md) takes its first three gaps as the second half of this phase:

Built and checked on the desktop 2026‑12‑26, all four rows off by default ([results and pictures](2026-12-25-engine-lighting.md#results-of-steps-1-to-3-on-the-desktop)). On cast1 near lamps and beams hold 30 fps; ring shadows and the strip do not ([numbers](2026-12-25-engine-lighting.md#what-each-costs-on-cast1)). The sketch that came first:

Built and checked on the desktop 2026‑12‑26, all four rows off by default ([results and pictures](2026-12-25-engine-lighting.md#results-of-steps-1-to-3-on-the-desktop)). On cast1 near lamps and beams hold 30 fps; ring shadows and the strip do not ([numbers](2026-12-25-engine-lighting.md#what-each-costs-on-cast1)). The sketch that came first:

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

To repeat: `TOURBILLON_SETTINGS='Metal=Runtime light' bash wflevels/triple_axis_tourbillon/build.sh` builds the flat clock (Phase 2 replaced the `TOURBILLON_MAPS` switch with the Metal row), `scripts/tourbillon-lighting-probe.sh` makes the pack, and [`laps.py`](2026-12-25-tourbillon-runtime-lighting/laps.py) makes the tables.

## Results of Phase 2

**Highlights work, they run on cast1, and nothing that ships has changed.** The clock has 13 new live rows on two sheets, **Metal** and **Highlights**. All start at today's look.

![Every choice on all four groups, under the test light](2026-12-25-tourbillon-runtime-lighting/phase2-choices.png)

**Every picture marked "test light" uses a sun the clock does not have:** from the upper left, with the room light lowered to 30%. It exists only for judging the shader, through `TOURBILLON_TEST_LIGHT=aimed`.

### What we learned

- **The clock's own light hides almost everything.** By Day the room light is already at 100%, so lit metal is at or near white and a highlight has nowhere to go. The two right‑hand pictures below have Brushed on everything. Phase 3 has to come before anyone can judge these highlights on the shipped clock.

  ![The clock's own light, without and with highlights](2026-12-25-tourbillon-runtime-lighting/phase2-own-light.png)

- **A flat ring needs Brushed.** Over one full turn in 60 steps, under the test light, GGX lit the outer ring in only 18 steps, in short bursts. Brushed lit it in 44, and in 39 of those as a wedge covering part of the ring, sliding round as it turned. That is what the plan expected, except that the camera's perspective keeps GGX from ever lighting the whole ring at once: 79% was the most.

- **Brushed light stays toward the lamp; painted light goes round with the ring.**

  ![The outer ring at eight angles, painted, GGX and Brushed](2026-12-25-tourbillon-runtime-lighting/phase2-eight-angles.png)

- **The best looking version is the hybrid:** the painted pictures with Brushed over them. It keeps the painted edges, screws and settings and adds light that moves properly. Runtime light alone still looks plain without relief, which is Phase 4.

  ![The hybrid on the TV, under the test light](2026-12-25-tourbillon-runtime-lighting/phase2-tv.png)

### What it costs on cast1

Three launches of each, taking turns, the installed pack checked by hash each time. The close‑up is 20 to 40 seconds.

| Version | Mean fps | 0–10 s | 10–20 s | **20–30 s** | **30–40 s** | 40–50 s | 50–60 s | CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| As it ships | 42.2 | 51 | 49 | **31** | **30** | 46 | 49 | 9.15 |
| Hybrid: painted light, Brushed on everything | 30.2 | 30 | 30 | **30** | **30** | 31 | 30 | 10.77 |
| Hybrid with Blinn‑Phong instead | 30.3 | 30 | 30 | **30** | **30** | 31 | 30 | 10.70 |
| Runtime light, Brushed on the rings only | 38.0 | 43 | 39 | **30** | **30** | 42 | 43 | 10.04 |
| Runtime light, Brushed on everything | 30.3 | 30 | 30 | **30** | **30** | 31 | 31 | 10.96 |
| Runtime light, GGX on everything | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 10.97 |
| Hybrid, aimed test light | 30.2 | 30 | 30 | **30** | **30** | 30 | 31 | 10.76 |
| Hybrid, two test lamps | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 10.77 |
| Painted light, Cel on everything | 25.1 | 30 | 26 | **18** | **20** | 27 | 30 | 10.68 |
| Painted light, Watercolor on everything | 13.2 | 15 | 14 | **9** | **9** | 15 | 16 | 11.91 |
| Runtime light, a different shader on each group, Cel and Watercolor among them | 17.5 | 20 | 18 | **15** | **15** | 18 | 20 | 12.34 |

- **All three highlights hold the 30 fps floor,** in the close‑up too, and a second lamp does not break it. Outside the close‑up the clock drops from about 50 fps to 30.
- **How much room is left is not known.** The TV shows each frame for whole screen refreshes, so 30.0 can mean "just fits" or "fits easily". Relief was measured afresh in Phase 4.
- **Cel and Watercolor miss the floor.** They are the engine's existing painting styles, not part of the new shader. From the code, using one on any part puts its extra work into every other shader too, the sky's included, which would explain the last row; I did not measure that by itself. They stay in the form for comparison.
- **Memory:** the clock's level file grows from 6.4 to 9.7 MB, because it now carries all three sets of pictures. Dropping the losers in Phase 6 gives that back.

**The first version was too slow** and was rewritten. It worked out the metal's grain at every pixel and ran the hybrid at 21.7 fps, 15 in the close‑up. The grain now comes with the model, one direction for each corner, and most of the sum is done there too. The two versions look the same except on about 1,500 to 2,900 of 921,600 pixels.

### Choices I made

- **All three sets of pictures are in one texture,** and the Metal row moves the lookup from one to another. The shipped set stays exactly where it was, which is what keeps the default picture identical. I rejected three copies of every part, switched on and off: three times the parts to keep in step, and no way to mix shaders freely.
- **The engine reads the rows itself,** so they change the picture as soon as the form closes, with no script involved.
- **Apple Metal does not have the shader yet.** It draws the ordinary surface instead and says so once in its log. The web build shares the GL shader but has not been run.

### To repeat

The scripts behind steps 2 to 6 are in [`phase2-checks`](2026-12-25-tourbillon-runtime-lighting/phase2-checks/shots.py). Copy them to `build-docker/`; they expect the engine from before this phase in `build-docker/before/`, and `variants.sh` builds the level under the test lights.

### Found on the way

- **A help line longer than about 88 letters runs into the text beside it** in the form. That is how the form already behaves, "Night sky" included; I kept the new lines short.
- **Steady small parts does not measurably calm anything in this view.** It changes the picture, but the count of one‑frame flashes is the same with it on or off (step 6).
- **Phong on the base and arms does nothing you could see** under the clock's own light: one level of 255.

## Results of the first half of Phase 3

**You can now choose the lamps, move them, and watch them move behind the settings form.** The clock still opens looking exactly as it ships: As now is the default, and only the form itself has changed.

![The six scenes, painted metal with Brushed over it](2026-12-25-tourbillon-runtime-lighting/phase3-scenes.png)

- **One lamp, Two lamps and Showcase are the ones to start with.** They keep the metal's colours and leave a highlight room to show, which As now does not.
- **From behind and Candlelight are dark on purpose.** One edges the rings in light; the other sits low, is orange, and flickers a little.
- **The runtime metal gains the most.** Under As now it is flat and near white; under a lamp it has shape.

![The same six with Runtime light](2026-12-25-tourbillon-runtime-lighting/phase3-scenes-runtime.png)

![The same six at Night, painted metal](2026-12-25-tourbillon-runtime-lighting/phase3-scenes-night.png)

### The form among the rings

![The settings form with a ring in front of it and another behind](2026-12-25-tourbillon-runtime-lighting/phase3-form.png)

The clock goes on turning, and a lamp moves as you move its slider. Cancel puts everything back.

![Four choices of depth and opacity](2026-12-25-tourbillon-runtime-lighting/phase3-form-choices.png)

- **At 50% depth a ring can cover the name of a row you are not on.** That is what you asked for; the row you are on never is. Form depth 0 stops it.
- **Every other level's form is the same to the pixel,** and still pauses its level.

### Steering

With the form closed, left and right turn the lamp and up and down raise it, 60° a second. The dial shows where the lamp is, seen from your side, and goes away two seconds after you let go. The arrow keys did nothing in this clock before.

![Before, and with the right arrow held](2026-12-25-tourbillon-runtime-lighting/phase3-steering.png)

**Under As now, steering moves the clock's one weak lamp,** so little changes by Day. Choose a scene first.

### What the lamps and the form cost on cast1

Every launch is one camera lap of 60 seconds, with the installed pack checked by hash. The close‑up is 20 to 40 seconds.

**With the form closed,** any of the lamp scenes with highlights holds 30 fps, three lamps included. As now costs what it did.

| Version | Launches | Mean fps | 0–10 s | 10–20 s | **20–30 s** | **30–40 s** | 40–50 s | 50–60 s | CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Phase 2's clock, taking turns with the next row | 3 | 40.9 | 47 | 43 | **30** | **31** | 47 | 47 | 9.28 |
| As now, at every default | 3 | 40.9 | 47 | 43 | **30** | **32** | 47 | 47 | 9.32 |
| One lamp, Brushed on everything | 3 | 30.1 | 30 | 30 | **30** | **30** | 31 | 30 | 10.98 |
| Two lamps, Brushed on everything | 3 | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 10.98 |
| Showcase (three lamps), Brushed on everything | 3 | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 10.95 |
| Showcase, Runtime light, Brushed on everything | 3 | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 11.11 |

**With the form open** over the running clock:

| Version | Launches | Mean fps | 0–10 s | 10–20 s | **20–30 s** | **30–40 s** | 40–50 s | 50–60 s | CPU ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| As now, depth 0, opacity 100 | 2 | 51.8 | 58 | 55 | **39** | **43** | 55 | 58 | 8.69 |
| As now, depth 0, opacity 70 | 2 | 35.6 | 40 | 37 | **30** | **30** | 36 | 40 | 9.80 |
| As now, depth 50, opacity 100 | 2 | 49.0 | 56 | 52 | **38** | **42** | 53 | 55 | 8.95 |
| As now, depth 50, opacity 70 | 2 | 36.1 | 40 | 38 | **30** | **30** | 37 | 41 | 9.66 |
| Showcase and Brushed, depth 0, opacity 100 | 2 | 40.6 | 46 | 46 | **30** | **30** | 44 | 48 | 9.62 |
| Showcase and Brushed, depth 0, opacity 70 | 3 | 29.9 | 30 | 30 | **29** | **30** | 30 | 30 | 10.65 |
| Showcase and Brushed, depth 50, opacity 100 | 3 | 36.1 | 41 | 36 | **30** | **30** | 38 | 42 | 9.81 |
| Showcase and Brushed, depth 50, opacity 70 | 3 | 29.9 | 30 | 30 | **30** | **30** | 30 | 30 | 10.72 |
| One lamp and Brushed, depth 50, opacity 70 | 3 | 30.0 | 30 | 30 | **30** | **30** | 30 | 30 | 10.76 |
| Showcase, plain metal, depth 50, opacity 70 | 3 | 35.7 | 40 | 36 | **30** | **30** | 37 | 40 | 9.62 |

- **Every combination of depth and opacity holds our 30 fps floor**, but for a dip to 29 in the heaviest scene at depth 0, opacity 70. That was the risk in letting the clock run on behind the form.
- **It did not at first.** Showcase with Brushed fell to 20 to 22 fps in the close‑up with the form open. The form's backgrounds went through the shader made for letters, which stops the GPU from skipping points it need not draw. They now have a plain one; the picture is the same to the pixel.
- **A solid form makes the clock faster than no form,** because the GPU skips what the form hides.
- **How much room is left under 30 is still not known,** for the reason given in Phase 2.

![Screen captures from the TV: a lamp scene, and the form standing in it](2026-12-25-tourbillon-runtime-lighting/phase3-tv.png)

### Checked again before merging

2026‑12‑26, by the session that merged it, on an engine built from scratch from the committed source. I read the engine, settings and lamp code first, not every test and document.

| Check | Result |
|---|---|
| Step 1, the clock's tests | 75 passed, 1 skipped |
| Step 1 and step 8, every Metal, Highlights and Lighting row, on the final engine | All 68 change the picture |
| Step 2, defaults against Phase 2 | 0 of 921,600 pixels differ, all four moments |
| Step 3, Baseline, Færy Garden and Midnight Painters | 0 pixels differ outside the frame‑rate counter, all six pictures |
| Step 9, the form and the steering | PASS, every line |

**Not run again:** the frame rates, and Baseline's pause on cast1. cast1 has been out of reach since 15:39 that day. The PC that runs the device coordinator lost its Wi‑Fi at 15:38:36, and at 16:00 cast1 and cast2 both answered for casting but refused the debugging connection. Wireless debugging has to be switched on again at the TV.

**Later that day** cast1 came back. The pack for you ran there for a minute at 39.3 fps, one launch, with the shipped settings (J‑e4ff7d01dbd6). Baseline with its form open did not get past the loading screen; that is fixed, and written up under step 10.

### To repeat it

The scripts are in [`phase3-checks`](2026-12-25-tourbillon-runtime-lighting/phase3-checks/pictures.py): `s2.py` for step 2, `s9.py` and `steer.py` for step 9, `cast-variants.sh` for the builds of step 10, `pictures.py` then `sheets.py` for the pictures above. Phase 2's engine and level go in `build-docker/before2/`.

## Results of Phase 4

**Relief works, is off by default, and holds 30 fps on cast1.** The bare metal gets its rims, slots, screw heads and cut jewels back, and they are lit from wherever the lamp is.

![The clock and one jewel: painted as it ships, Brushed without relief, Brushed with relief](2026-12-25-tourbillon-runtime-lighting/phase4-relief.png)

- **One new row, Relief,** 0 to 100% on the Highlights page. It needs Blinn-Phong, GGX or Brushed on the group.
- **As a still, the painted set is still brighter and richer.** Which one wins on the TV is Phase 6.
- **It does not sparkle:** 28 and 31 lone flashes a frame, against 153 and 564 for the painted set (step 13).
- **Relief with ring shadows is too slow:** 25 fps in the worst 20 seconds. Use one or the other on a Chromecast HD.

How it is built:

- **The slopes are stored along and across the grain,** which every corner already carries, so the shader needs one more texture read and no tangent.
- **Hidden metal is not lit.** The first version dipped to 28 fps with the rings filling the screen. Relief now uses the depth pass that ring shadows brought, and does its sums after the holes are cut.
- **The relief pictures lie apart on the page.** Beside the colours they bled into the metal as pink pixels. Textile now puts them in free space below, each with a border and a blank ring.
- **A level from before this row keeps its other metal settings.** The engine first ignored them all.

The scripts behind steps 12 and 13 are in [`phase4-checks`](2026-12-25-tourbillon-runtime-lighting/phase4-checks/sparkle.py); they expect the level from before in `build-docker/x/ship.iff` and the new one in `build-docker/x/new.iff`.

**Not verified:** relief on Apple Metal, which has no metal shader yet; on the web; sparkle on the TV itself, where the recorder is too slow.

## Results of Phase 5

**Reflections work, are off by default, and hold 30 fps on cast1,** with relief too. Each lamp appears a second time in the metal as a wide, soft pool of light, in the metal's own colour. There is no room, window or lamp to see.

![Painted as it ships, the hybrid with reflections, runtime light with relief and reflections](2026-12-25-tourbillon-runtime-lighting/phase5-candidates.png)

- **One new row, Reflections,** 0 to 100% on the Highlights page. It needs Blinn-Phong, GGX or Brushed on the group.
- **The hybrid gains the most:** the rings glow where the lamp catches them, and the painted edges stay.
- **The pool ignores Highlight size,** so a small sharp highlight can sit in a wide glow. A strip lamp draws the pool out too.
- **It costs no picture and no extra vector.** It is a second lobe from the same half vector, in programs of its own, so a clock without it runs what it ran before.

**Not verified:** reflections on Apple Metal, which has no metal shader yet; on the web; with three lamps or with ring shadows on cast1; sparkle on the TV itself.

## Phase 6: the mix ships

**Decided (Will, 2026‑12‑30):** "for this level in particular, use mixed in order to hit the 30 fps (or close to it) but ofc make all runtime lights available for other levels to opt-in to use all". Will picked from the [side-by-side still](2026-12-25-tourbillon-runtime-lighting/phase5-candidates.png), not on the TV.

The mix is the painted Codex pictures with the lamp's own light on top. It held 30.0 fps on cast1 in three launches, 29.95 in the slowest 20 seconds (step 17). Full runtime light came to 29.8 to 30.0 in the same test, so both make the floor; the mix has the steadier numbers and keeps the painted detail.

| Row | Default now | Default in the mix |
|---|---|---|
| Rings, Wheels, Base and arms, Dial | Plain | Brushed |
| Lighting | As now | One lamp |
| Reflections | 0% | 100% |
| Ring shadows | Off | Off |

1. **Change the defaults** in `tourbillonsettings.oas` and rebuild the schema, the level and the phone settings.
2. **Take out the pictures that lost:** the code-painted set, the set with no light, and their relief pictures. The **Metal** and **Relief** rows go with them. The texture page should go back from 2048 × 1024 to 1024 × 1024. Phase 7's reader comes first, because today's ignores the whole sheet when the Metal row is missing.
3. **Keep the painted clock within reach:** Plain on all four groups, As painted, and Reflections 0% still give today's picture.
4. **Settings people saved win over new defaults.** If cast1 has saved values for these rows, the new defaults do not show there. Check, and say so before changing any.
5. **Rebuild the WF Clocks pack,** measure the clock three times on cast1, and leave the pack there.

## Phase 7: every runtime light, open to any level

The engine draws all of it for any level already. Lamps can be used today. The metal settings cannot be used cleanly: the engine looks for the clock's own row names.

| Light | Can another level use it today? | Phase 7 |
|---|---|---|
| Lamp in a place: distance, spot, strip | Yes, on any Light actor ([HOWTO](../howto/lighting.md#lamps-in-a-place)) | Nothing |
| Ring shadows | Yes: `Lamp shadows` and Blocker actors | Nothing |
| Phong, Cel, Watercolor, Blinn‑Phong, GGX, Brushed, per group of parts | Only with rows named Rings, Wheels, Base and arms, and Dial | The level names its own groups |
| Reflections | Only with every other Metal and Highlights row present | A row of its own |
| Relief | The same, and with a relief picture for each part | A row of its own; the picture tool becomes shared |

```mermaid
flowchart LR
    I["highlights.inc<br/>shared rows"] --> A["Clock's settings<br/>Rings, Wheels, Base and arms, Dial"]
    I --> B["Another level's settings<br/>one to four groups, its own names"]
    A --> R["metal_settings.hp"]
    B --> R
    R --> M["METL shader"]
    N["Level without these rows"] --> O["Ordinary programs,<br/>same pixels as before"]
```

1. **One shared file of rows,** `highlights.inc`, beside `watercolor.inc`. A level's schema includes it and gets strength, size, stretch, grain, colour, steadiness, relief, reflections, cel bands and wash. The clock uses it too, less Relief.
2. **Groups by order, not by name.** The first to the fourth shader row on a level's **Metal** sheet drive groups 0 to 3, whatever they are called. The picture-set row (**Metal**) becomes optional.
3. **Every row optional.** A missing one takes its default, and relief and reflections default to 0. A level that leaves a row out pays nothing for it.
4. **`along_grain` moves out of the clock** into the Blender tools, so any level can make relief pictures.
5. **A small test level uses everything:** two groups with their own names, a lamp with a spot and a strip, blockers, relief and reflections. It also keeps relief under test once the clock drops it.
6. **HOWTO:** "Use the runtime lights in your level" in [shaders.md](../howto/shaders.md#metal): the rows, the pictures, and what each light costs on cast1, including that relief with ring shadows is too slow there (28 fps mean, 25 at worst).

**Opt-in means no change for anyone else.** Existing levels keep their programs and pixels until their own schema and materials ask.

**Left with the clock:** the **Lighting** sheet's ready-made scenes, movements and arrow-key steering. They are the clock's own script, placed round its centre. They move to a shared place when a second level wants them.

**Order:** Phase 7's points 1 to 4 first, then Phase 6, then the test level and HOWTO.

### Results of Phases 6 and 7

**The clock opens as the mix, and any level can opt in to every light** (2026‑12‑31). The new default is the measured mix to the pixel, by day, by night and with the camera moving; Plain, As painted and Reflections 0% give the old clock to the pixel.

![The test level: Brushed and GGX under one lamp; with relief; with relief, reflections and a ring's shadow](../howto/shaders/runtime-lights.png)

- **The level shrank by a third,** from 9.8 to 6.6 MB, and its texture page is 1024 × 1024 again.
- **The test level** is [`tests/runtime_lights`](../../tests/runtime_lights/generate.py): a shield and three beads under one lamp. It borrows the tourbillon's settings type with a schema of its own, so the engine has no code for it.
- **Phong and Cel need corner normals** (`wf_normal`), even on a flat part. The test level showed it; the HOWTO says so.
- **“As now” is now “As painted”.**
- **At Night the clock no longer goes dark.** One lamp stays lit at Night, by the choice made for the new scenes in Phase 3. That was optional then and is the default now.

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

    2026‑12‑25, after Phase 2, the same command with the two test files that cover the new rows, then the shader compile test and the engine check that each row changes the picture:

    ```console
    $ scripts/in-linux-container.sh python3 -m pytest tests/test_tourbillon_textures.py tests/test_tourbillon_metal.py tests/test_tourbillon_joints.py tests/test_tourbillon_sky.py tests/test_triple_axis_tourbillon.py tests/test_material_shaders.py tests/test_metal_settings.py tests/test_level_schema_inputs.py
    tests/test_tourbillon_textures.py ......                                 [  8%]
    tests/test_tourbillon_metal.py ......                                    [ 17%]
    tests/test_tourbillon_joints.py ...............                          [ 39%]
    tests/test_tourbillon_sky.py ............                                [ 57%]
    tests/test_triple_axis_tourbillon.py ...                                 [ 61%]
    tests/test_material_shaders.py .................s                        [ 88%]
    tests/test_metal_settings.py .....                                       [ 95%]
    tests/test_level_schema_inputs.py ...                                    [100%]

    =================== 67 passed, 1 skipped in 71.86s (0:01:11) ===================
    exit 0
    ```

    ```console
    $ scripts/in-linux-container.sh xvfb-run -a python3 -m pytest -q tests/test_style_shader_compile.py
    2 passed in 39.29s
    ```

    ```console
    $ scripts/in-linux-container.sh xvfb-run -a python3 wflevels/triple_axis_tourbillon/settings_pc.py
    metal-1 against day: 108758 pixels change, by up to 241
    metal-2 against day: 108530 pixels change, by up to 241
    group0-1 against day: 1377 pixels change, by up to 48
    group0-2 against day: 3531 pixels change, by up to 63
    group0-3 against day: 23546 pixels change, by up to 102
    group0-4 against day: 2802 pixels change, by up to 213
    group0-5 against day: 3581 pixels change, by up to 206
    group0-6 against day: 3594 pixels change, by up to 206
    group1-1 against day: 801 pixels change, by up to 44
    group1-2 against day: 1046 pixels change, by up to 68
    group1-3 against day: 2876 pixels change, by up to 78
    group1-4 against day: 868 pixels change, by up to 58
    group1-5 against day: 885 pixels change, by up to 49
    group1-6 against day: 886 pixels change, by up to 68
    group2-1 against day: 246 pixels change, by up to 1
    group2-2 against day: 1007 pixels change, by up to 29
    group2-3 against day: 70671 pixels change, by up to 88
    group2-4 against day: 1130 pixels change, by up to 123
    group2-5 against day: 1396 pixels change, by up to 122
    group2-6 against day: 1468 pixels change, by up to 143
    group3-1 against day: 345 pixels change, by up to 13
    group3-2 against day: 368 pixels change, by up to 42
    group3-3 against day: 15797 pixels change, by up to 86
    group3-4 against day: 337 pixels change, by up to 105
    group3-5 against day: 344 pixels change, by up to 105
    group3-6 against day: 347 pixels change, by up to 105
    highlight-strength against ggx: 4447 pixels change, by up to 76
    highlight-size against ggx: 5376 pixels change, by up to 80
    metal-colour against ggx: 3680 pixels change, by up to 136
    steady-small-parts against ggx: 4908 pixels change, by up to 114
    brushed-stretch against brushed: 4100 pixels change, by up to 72
    grain against brushed: 4653 pixels change, by up to 78
    cel-bands against cel: 2617 pixels change, by up to 51
    watercolor-wash against wash: 112869 pixels change, by up to 85
    PASS: all 34 change the picture
    ```

    **PASS.** Two rows can do very little under the clock's own light: Phong on the base and arms changes 246 pixels by one level, and Phong on the dial 345 pixels by up to 13.

    2026‑12‑26, after the first half of Phase 3, with this phase's own tests added:

    ```console
    $ scripts/in-linux-container.sh python3 -m pytest -q tests/test_tourbillon_textures.py tests/test_tourbillon_metal.py tests/test_tourbillon_joints.py tests/test_tourbillon_sky.py tests/test_triple_axis_tourbillon.py tests/test_material_shaders.py tests/test_metal_settings.py tests/test_level_schema_inputs.py tests/test_standing_form.py tests/test_screensaver_overlay.py
    75 passed, 1 skipped in 104.32s (0:01:44)
    $ scripts/in-linux-container.sh python3 wflevels/triple_axis_tourbillon/settings_pc.py metal
    PASS: all 34 change the picture
    ```

    **PASS.** The first run failed six times, all for one reason: the small Forth machine the tests use did not know the two new words. It does now.

2. Desktop engine, new settings at their defaults: captures match the shipped clock pixel for pixel, by Day and at Night.

    2026‑12‑25, after Phase 1: not run yet, as nothing new is in the engine. The default build is byte for byte the clock that ships:

    ```console
    $ cmp codex-standalone.iff <(git show HEAD:wflevels/triple_axis_tourbillon-standalone.iff) && echo identical
    identical
    ```

    2026‑12‑25, after Phase 2. `old` is the engine and level from before this phase, `rep` the same again, `new` this phase's engine and level:

    ```console
    $ scripts/in-linux-container.sh python3 build-docker/s1.py
    old-1008000-day vs new-1008000-day: 0 of 921600 pixels differ, max 0
    old-1008000-night vs new-1008000-night: 0 of 921600 pixels differ, max 0
    old-1009000-day vs new-1009000-day: 0 of 921600 pixels differ, max 0
    old-1009000-night vs new-1009000-night: 0 of 921600 pixels differ, max 0
    old-1010000-day vs new-1010000-day: 0 of 921600 pixels differ, max 0
    old-1010000-night vs new-1010000-night: 0 of 921600 pixels differ, max 0
    old-1011000-day vs new-1011000-day: 0 of 921600 pixels differ, max 0
    old-1011000-night vs new-1011000-night: 0 of 921600 pixels differ, max 0
    old-local vs new-local: 0 of 921600 pixels differ, max 0
    ```

    **PASS.** The Debug engine, with its asserts and memory checks on, also draws the default, GGX, Brushed and a mix without a complaint.

    2026‑12‑26, after the first half of Phase 3. `p2` is Phase 2's engine and level, which matched the clock that ships; `p3` is this phase's:

    ```console
    $ scripts/in-linux-container.sh python3 build-docker/p3s2.py
    p2-day vs p3-day: 0 of 921600 pixels differ, max 0
    p2-night vs p3-night: 0 of 921600 pixels differ, max 0
    p2-dawn vs p3-dawn: 0 of 921600 pixels differ, max 0
    p2-close vs p3-close: 0 of 921600 pixels differ, max 0
    ```

    **PASS.**

3. Desktop engine, three other levels (Baseline, Færy Garden, Midnight Painters): captures match the build before `METL` pixel for pixel.

    2026‑12‑25, after Phase 2. Both engines are stopped at the same level time and photographed; the small on‑screen frame‑rate counter is left out, because it differs between two runs of the old engine too:

    ```console
    $ scripts/in-linux-container.sh python3 build-docker/s6.py; python3 build-docker/s6c.py
    baseline at 4 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (398 inside its 57x26 box)
    baseline at 10 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (381 inside its 57x26 box)
    faery_garden at 4 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (178 inside its 57x26 box)
    faery_garden at 10 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (409 inside its 57x26 box)
    midnight_painters at 4 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (379 inside its 57x26 box)
    midnight_painters at 10 s: old engine vs METL engine: 0 of 920118 pixels differ outside the frame-rate counter (247 inside its 57x26 box)
    ```

    **PASS.**

    2026‑12‑25, my review of Phase 2. The captures above use level files that were already built, so they say nothing about the **texture packer**, which every level build shares and which Phase 2 changed. The packer from before the phase and the one after it, on the same inputs:

    ```console
    $ scripts/in-linux-container.sh bash build-docker/packer.sh
    faery_garden: old exit 0, new exit 0, 12 files, 12198656 bytes, SAME
    midnight_painters: old exit 0, new exit 0, 12 files, 16917536 bytes, SAME
    baseline: old exit 0, new exit 0, 8 files, 500120 bytes, SAME
    lava_lamp: old exit 0, new exit 0, 8 files, 8440 bytes, SAME
    cuckoo_village: old exit 0, new exit 0, 8 files, 7349112 bytes, SAME
    hour_tree: old exit 0, new exit 0, 8 files, 74232 bytes, SAME
    ```

    **PASS.** The review also ran steps 1 and 2 again (67 passed, 1 skipped; 0 of 921,600 pixels differ in all nine pictures) and the packer’s 7 tests. It removed one leftover: the packer still accepted a `GRAN` field that the engine refuses and nothing writes.

    2026‑12‑26, this phase's engine against the engine from before `METL`:

    ```console
    $ scripts/in-linux-container.sh python3 build-docker/s6.py; python3 build-docker/s6c.py
    baseline at 4 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (156 inside its 57x26 box)
    baseline at 10 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (161 inside its 57x26 box)
    faery_garden at 4 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (79 inside its 57x26 box)
    faery_garden at 10 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (177 inside its 57x26 box)
    midnight_painters at 4 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (395 inside its 57x26 box)
    midnight_painters at 10 s: old engine vs Phase 3 engine: 0 of 920118 pixels differ outside the frame-rate counter (380 inside its 57x26 box)
    ```

    **PASS.**

4. Desktop engine, one ring stopped at eight angles: the highlight stays toward the sun with Runtime light, and turns with the ring with Painted light.

    2026‑12‑25, after Phase 2, under a **test light only** (from the upper left, room light lowered). The outer ring, Brushed: where its brightest place is on the screen, and which part of the ring that is.

    ```console
    $ python3 build-docker/where.py aimed 60; python3 build-docker/stay.py
    ring turned | faces camera | brushed: mean light added, brightest at (clock position on screen / place on the ring)   | GGX, Blinn-Phong: least..most 
       0 deg | 0.99 |  10.7, 11.0 o'clock / 118 deg,  65.4 | 0.0..5.3, 0.0..4.3
      45 deg | 0.58 |   0.1,  5.3 o'clock / 284 deg,   3.3 | -2.4..3.1, -2.4..0.3
      90 deg | 0.17 |  16.1,  8.1 o'clock / 106 deg,  51.5 | 0.0..51.1, -1.4..46.0
     135 deg | 0.81 |  22.2,  7.7 o'clock / 132 deg,  69.7 | 0.0..17.0, -0.4..18.9
     180 deg | 0.99 |  10.8, 11.0 o'clock / 242 deg,  65.6 | 0.0..5.2, 0.0..4.3
     225 deg | 0.58 |  -0.0,  6.9 o'clock / 108 deg,   4.6 | -2.4..4.6, -2.4..4.0
     270 deg | 0.17 |  17.9,  9.5 o'clock / 126 deg,  57.7 | 0.0..57.7, -1.4..56.0
     315 deg | 0.81 |  23.2,  7.6 o'clock / 230 deg,  69.4 | 0.0..17.1, -0.4..19.4

    0 and 45 deg, same face: same place on the ring painted 0.25, brushed 0.11
    315 and 0 deg, same face: same place on the ring painted 0.53, brushed -0.41
    135 and 180 deg, same face: same place on the ring painted 0.46, brushed -0.39
    180 and 225 deg, same face: same place on the ring painted 0.40, brushed -0.03
    45 deg: 251 pixels brighten only with the second lamp, mean RGB added [31.  5.  3.], mean x 644; first lamp only: 3082, mean x 636
    90 deg: 1037 pixels brighten only with the second lamp, mean RGB added [49.  7.  4.], mean x 641; first lamp only: 2908, mean x 621
    135 deg: 511 pixels brighten only with the second lamp, mean RGB added [36.  5.  2.], mean x 574; first lamp only: 6469, mean x 623
    315 deg: 801 pixels brighten only with the second lamp, mean RGB added [40.  6.  3.], mean x 614; first lamp only: 13200, mean x 638
    ```

    **PASS** under the test light. Half a turn apart (0° and 180°, 135° and 315°) the brightest place is at the same clock position on the screen and on a different part of the ring. At 90° and 270° the ring is nearly edge on and the two differ by about an hour; at 45° and 225° it faces away from the lamp and adds almost nothing. Between neighbouring angles, the painted glints keep their place on the ring (0.25 to 0.53) and the brushed ones do not (−0.41 to 0.11).

    **Under the clock's own light this can hardly be seen:** Brushed adds 0 to 0.9 of 255 on average round the ring, and 16.5 at its brightest place, when the ring is nearly edge on.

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

    2026‑12‑25, Phase 2, all in packs from one engine build. The frame rates by leg are in [Results of Phase 2](#what-it-costs-on-cast1). The graphics chip's own time cannot be read on cast1, as Phase 0 found.

    | Version | Job | Pack | Presented fps | Median frame ms | Slowest 5 s, engine fps | CPU ms a frame | Triangles |
    |---|---|---|---:|---:|---:|---:|---:|
    | shipped (metl_shipped) | J‑5d1483d2931f | 8ca69403 | 42.2 | 16.7 | 29.9 | 9.41 | 9504 |
    | shipped (metl_shipped) | J‑3e9ed31a6d55 | 8ca69403 | 42.4 | 16.7 | 30.0 | 9.15 | 9504 |
    | shipped (metl_shipped) | J‑3661274f11a6 | 8ca69403 | 42.1 | 16.7 | 30.0 | 9.11 | 9504 |
    | hybrid (metl_hybrid) | J‑095c6203f5bd | 8ca69403 | 30.0 | 33.4 | 29.9 | 10.72 | 9504 |
    | hybrid (metl_hybrid) | J‑42da2b8c1536 | 8ca69403 | 30.5 | 33.4 | 29.9 | 10.85 | 9504 |
    | hybrid (metl_hybrid) | J‑0f5b6f0af2a9 | 8ca69403 | 30.0 | 33.4 | 29.9 | 10.77 | 9504 |
    | rings (metl_rings) | J‑040b7a09b3c7 | 8ca69403 | 37.9 | 33.4 | 30.0 | 10.50 | 9504 |
    | rings (metl_rings) | J‑57adb3371431 | 8ca69403 | 38.0 | 33.4 | 30.0 | 10.04 | 9504 |
    | rings (metl_rings) | J‑1c08a1a2ac93 | 8ca69403 | 38.0 | 33.4 | 30.0 | 9.99 | 9504 |
    | brushed (metl_brushed) | J‑7e69b5ef38b8 | 8ca69403 | 30.5 | 33.4 | 29.9 | 11.06 | 9504 |
    | brushed (metl_brushed) | J‑e0c36952cfd2 | 8ca69403 | 30.2 | 33.4 | 29.9 | 10.87 | 9504 |
    | brushed (metl_brushed) | J‑66026bd49997 | 8ca69403 | 30.2 | 33.4 | 29.9 | 10.96 | 9504 |
    | ggx (metl_ggx) | J‑09972ee47ba7 | 8ca69403 | 30.0 | 33.4 | 29.9 | 11.04 | 9504 |
    | ggx (metl_ggx) | J‑491c031c8226 | 8ca69403 | 30.1 | 33.4 | 29.9 | 10.97 | 9504 |
    | ggx (metl_ggx) | J‑d47376a9f1db | 8ca69403 | 30.0 | 33.4 | 29.9 | 10.94 | 9504 |
    | mixed (metl_mixed) | J‑3d8c7abf6561 | 8ca69403 | 17.4 | 50.1 | 14.0 | 12.82 | 9504 |
    | mixed (metl_mixed) | J‑8303970fdf65 | 8ca69403 | 17.6 | 50.1 | 14.2 | 12.31 | 9504 |
    | mixed (metl_mixed) | J‑dee4b744eb7d | 8ca69403 | 17.6 | 50.1 | 14.4 | 12.34 | 9504 |
    | cel (metl_cel) | J‑55c374e7b9e4 | dd65caad | 25.1 | 33.4 | 16.3 | 11.04 | 9504 |
    | wash (metl_wash) | J‑35793dbc05ca | dd65caad | 13.2 | 66.7 | 8.2 | 12.19 | 9504 |
    | bphybrid (metl_bphybrid) | J‑e825724f60fb | dd65caad | 30.3 | 33.4 | 29.9 | 10.82 | 9504 |
    | bphybrid (metl_bphybrid) | J‑dfd4591e0cda | dd65caad | 30.5 | 33.4 | 30.0 | 10.70 | 9504 |
    | wash (metl_wash) | J‑390f38bc8cd4 | dd65caad | 13.1 | 66.7 | 8.1 | 11.85 | 9504 |
    | cel (metl_cel) | J‑65d43a26e29b | dd65caad | 25.2 | 33.4 | 17.4 | 10.68 | 9504 |
    | cel (metl_cel) | J‑5ba89eae42dd | dd65caad | 25.1 | 33.4 | 16.1 | 10.57 | 9504 |
    | wash (metl_wash) | J‑90bd9c99d93b | dd65caad | 13.2 | 66.7 | 8.5 | 11.91 | 9504 |
    | bphybrid (metl_bphybrid) | J‑9552c62e5b1c | dd65caad | 30.3 | 33.4 | 30.0 | 10.69 | 9504 |
    | twolamps (metl_twolamps) | J‑e45cbc44c234 | 63043a02 | 30.0 | 33.4 | 29.9 | 10.77 | 9504 |
    | aimed (metl_aimed) | J‑e7dd153caf04 | 63043a02 | 30.3 | 33.4 | 29.9 | 10.76 | 9504 |
    | aimed (metl_aimed) | J‑713e8056cedd | 63043a02 | 30.1 | 33.4 | 29.9 | 10.76 | 9504 |
    | twolamps (metl_twolamps) | J‑2cc2ecb64f29 | 63043a02 | 30.0 | 33.4 | 29.9 | 10.75 | 9504 |
    | twolamps (metl_twolamps) | J‑1184e4d50d5f | 63043a02 | 30.0 | 33.4 | 29.9 | 10.78 | 9504 |
    | aimed (metl_aimed) | J‑fddccd7b62bb | 63043a02 | 30.2 | 33.4 | 29.9 | 10.64 | 9504 |

    **PASS** for the clock as it ships and for every version with Blinn‑Phong, GGX or Brushed, one lamp or two: 30 fps or more over the lap and in the close‑up, in all three launches. A few 5‑second windows read 29.9, the same as the clock that ships.

    **FAIL** for Cel (16 to 17 fps in its slowest 5 seconds), Watercolor (8 to 9) and the mix that uses both (14).

    The first version of the shader, before the rewrite. The clock as it ships was fine; every version with highlights **failed**:

    | Version | Job | Pack | Presented fps | Median frame ms | Slowest 5 s, engine fps | CPU ms a frame | Triangles |
    |---|---|---|---:|---:|---:|---:|---:|
    | shipped (metl_shipped) | J‑b02732f444a1 | 631b74f3 | 42.8 | 16.7 | 30.0 | 8.98 | 9504 |
    | hybrid (metl_hybrid) | J‑744f7361193e | 631b74f3 | 21.6 | 50.0 | 15.0 | 10.89 | 9504 |
    | rings (metl_rings) | J‑229f33241607 | 631b74f3 | 27.4 | 33.4 | 20.6 | 11.03 | 9504 |
    | brushed (metl_brushed) | J‑0b3c5d465c8c | 631b74f3 | 21.7 | 50.0 | 14.9 | 11.02 | 9504 |
    | ggx (metl_ggx) | J‑1e8a8c75dbf1 | 631b74f3 | 26.0 | 33.4 | 19.9 | 10.93 | 9504 |
    | mixed (metl_mixed) | J‑25529fb58292 | 631b74f3 | 14.3 | 66.7 | 10.0 | 12.83 | 9504 |
    | shipped (metl_shipped) | J‑10b9c1522024 | 631b74f3 | 43.0 | 16.7 | 30.0 | 8.89 | 9504 |
    | hybrid (metl_hybrid) | J‑b9d8054c74af | 631b74f3 | 21.7 | 50.0 | 15.0 | 11.24 | 9504 |
    | rings (metl_rings) | J‑c1b0a3d90bbc | 631b74f3 | 27.4 | 33.4 | 20.0 | 10.84 | 9504 |
    | brushed (metl_brushed) | J‑3c98c7654b49 | 631b74f3 | 21.9 | 50.0 | 14.9 | 11.01 | 9504 |

6. cast1, a 30-second moving recording of the small gears at each step: no sparkle that the painted set does not have.

    2026‑12‑25, Phase 2. **The recording on cast1 cannot answer this.** One minute each of the shipped clock (J‑7d332d706739), the hybrid (J‑7fb98c8a5cf5), Runtime light with Brushed (J‑0d489c10d63a) and the hybrid under the test light (J‑ca404580be03): recording shares the graphics chip with the clock, and saved only about 6 frames a second.

    ```console
    $ ffprobe -count_frames … capture.mp4      # seconds, frames
    shipped  57.18, 313
    hybrid   57.53, 352
    brushed  57.50, 350
    ```

    The frames show the gears drawn as expected, but not whether they flicker. So the desktop engine drew 30 frames in a row, a thirtieth of a second apart, from the same moments of the close‑up. A flash is a pixel at least 48 levels brighter, or darker, than in both the frame before and the frame after:

    ```console
    $ python3 build-docker/flash_sum.py       # unsteady: hybrid with Steady small parts off
    light    version   | flashes a frame: whole picture | balance and its gears | gears on the base
    own      painted   |   7071 (0.77%) |    446 (0.93%) |    339 (1.13%)
    own      hybrid    |   6055 (0.66%) |    346 (0.72%) |    334 (1.11%)
    own      runtime   |   1589 (0.17%) |    149 (0.31%) |     80 (0.27%)
    own      unsteady  |   6176 (0.67%) |    370 (0.77%) |    335 (1.12%)
    test     painted   |   5368 (0.58%) |    303 (0.63%) |    336 (1.12%)
    test     hybrid    |   5354 (0.58%) |    302 (0.63%) |    339 (1.13%)
    test     runtime   |   1444 (0.16%) |    138 (0.29%) |    135 (0.45%)
    test     unsteady  |   5350 (0.58%) |    297 (0.62%) |    339 (1.13%)
    ```

    ![The small gears, painted, hybrid and runtime](2026-12-25-tourbillon-runtime-lighting/phase2-gears.png)

    **PASS on the desktop:** the hybrid flashes no more than the painted set and Runtime light between a fifth and a half as much. **Not proven on cast1:** the recorder is too slow there, so whether the TV sparkles is for your eye.

7. On the TV, moving: which one looks most like the concept picture. That is your call.
8. Desktop engine, Phase 3: each Lighting scene, each end of every slider and each Movement at two moments gives a different picture, and a lamp turned right lights the clock's right side.

    2026‑12‑26, by Day with the painted, plain metal. `lamp` is One lamp with nothing else changed; `later` is 20 seconds on:

    ```console
    $ scripts/in-linux-container.sh python3 wflevels/triple_axis_tourbillon/settings_pc.py lighting
    lighting-1 against day: 114517 pixels change, by up to 209
    lighting-2 against day: 114517 pixels change, by up to 217
    lighting-2 against lighting-1: 114507 pixels change, by up to 90
    lighting-3 against day: 114517 pixels change, by up to 207
    lighting-3 against lighting-1: 114517 pixels change, by up to 148
    lighting-3 against lighting-2: 113364 pixels change, by up to 136
    lighting-4 against day: 114517 pixels change, by up to 228
    lighting-4 against lighting-1: 114517 pixels change, by up to 191
    lighting-4 against lighting-2: 114517 pixels change, by up to 204
    lighting-4 against lighting-3: 114517 pixels change, by up to 205
    lighting-5 against day: 114517 pixels change, by up to 232
    lighting-5 against lighting-1: 114517 pixels change, by up to 200
    lighting-5 against lighting-2: 114517 pixels change, by up to 205
    lighting-5 against lighting-3: 114517 pixels change, by up to 220
    lighting-5 against lighting-4: 114504 pixels change, by up to 193
    turn-90 against lamp: 64283 pixels change, by up to 151
    turn90 against lamp: 64404 pixels change, by up to 148
    turn-180 against lamp: 65779 pixels change, by up to 171
    turn180 against lamp: 65779 pixels change, by up to 171
    raise-90 against lamp: 74397 pixels change, by up to 174
    raise90 against lamp: 65779 pixels change, by up to 171
    brightness0 against lamp: 109173 pixels change, by up to 174
    brightness200 against lamp: 109090 pixels change, by up to 58
    warmth-100 against lamp: 108927 pixels change, by up to 39
    warmth100 against lamp: 108933 pixels change, by up to 33
    room-light0 against lamp: 114517 pixels change, by up to 80
    movement-1 against lamp: 65716 pixels change, by up to 174
    movement-1-later against lamp-later: 58478 pixels change, by up to 151
    movement-2 against lamp: 63970 pixels change, by up to 80
    movement-2-later against lamp-later: 57055 pixels change, by up to 30
    movement-3 against lamp: 111145 pixels change, by up to 162
    movement-3-later against lamp-later: 111318 pixels change, by up to 170
    movement-4 against lamp: 109618 pixels change, by up to 80
    movement-4-later against lamp-later: 106998 pixels change, by up to 84
    lamp on the left: left corner 51.0, lamp on the left: right corner 39.4, lamp on the right: left corner 44.1, lamp on the right: right corner 46.9
    PASS: all 34 change the picture
    ```

    **PASS.** The right and left sides are read from the two corners cut off the base, one facing each way. Comparing the halves of the whole picture, my first test, failed: the inner faces of a ring look the other way, so the two halves came out almost equal (0.935 and 0.932). One earlier run of this script stopped with an error from the capture helper and no message, while other jobs loaded the machine; the same command passed before it and after it. I did not find the cause; the script now prints the exit code and output if it happens again.

9. Desktop engine, Phase 3, form open: at depth 0% and opacity 100% it matches today's form pixel for pixel; at 50% depth a ring crosses in front of it, and the focused row is never covered; the clock goes on turning, and a changed lamp shows at once.

    2026‑12‑26. "Today's form" is the engine from before this phase, with the same buttons pressed. The four lines about a level's clock are that level's own seconds, before the form opened and while it was open:

    ```console
    $ scripts/in-linux-container.sh python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/phase3-checks/s9.py solid depth live others
    ok   solid, press 0: 0 pixels differ from the earlier form
    ok   solid, press 1: 0 pixels differ from the earlier form
    ok   solid, press 2: 0 pixels differ from the earlier form
    ok   solid, press 3: 0 pixels differ from the earlier form
    ok   solid, press 4: 0 pixels differ from the earlier form
    ok   solid, press 5: 0 pixels differ from the earlier form
    ok   solid, press 6: 0 pixels differ from the earlier form
    ok   solid, press 7: 0 pixels differ from the earlier form
    ok   solid, press 8: 0 pixels differ from the earlier form
    ok   solid, press 9: 0 pixels differ from the earlier form
    ok   solid, press 10: 0 pixels differ from the earlier form
    ok   solid, press 11: 0 pixels differ from the earlier form
    ok   the presses move the form: 8 different pictures
    ok   at half depth the clock stands in front of 152035 pixels of the form
    ok   at full depth, of 258073
    ok   focused row 1: 49 lines of it, none covered at half depth
    ok   its help: 1001 pixels of words, none covered
    ok   focused row 2: 75 lines of it, none covered at half depth
    ok   its help: 1323 pixels of words, none covered
    ok   focused row 3: 74 lines of it, none covered at half depth
    ok   its help: 1281 pixels of words, none covered
    ok   focused row 4: 75 lines of it, none covered at half depth
    ok   its help: 638 pixels of words, none covered
    ok   focused row 5: 74 lines of it, none covered at half depth
    ok   its help: 753 pixels of words, none covered
    ok   focused row 6: 74 lines of it, none covered at half depth
    ok   its help: 1323 pixels of words, none covered
    ok   the clock turns behind the open form: 339566 pixels change
    ok   back to As now in the form: 0 pixels differ from never having left it
    ok   the lamp turned from the form: 43869 pixels change outside the panel
    baseline old clock 3.10 to 4.25 before, 0.00 more behind the open form
    baseline new clock 3.10 to 4.25 before, 0.00 more behind the open form
    faery_garden old clock 3.10 to 4.20 before, 0.00 more behind the open form
    faery_garden new clock 3.05 to 4.20 before, 0.00 more behind the open form
    ok   baseline, press 0: 0 pixels differ from the earlier form
    ok   baseline, press 1: 0 pixels differ from the earlier form
    ok   baseline, press 2: 0 pixels differ from the earlier form
    ok   baseline, press 3: 0 pixels differ from the earlier form
    ok   baseline, press 4: 0 pixels differ from the earlier form
    ok   baseline: the form is open
    ok   faery_garden, press 0: 0 pixels differ from the earlier form
    ok   faery_garden, press 1: 0 pixels differ from the earlier form
    ok   faery_garden, press 2: 0 pixels differ from the earlier form
    ok   faery_garden, press 3: 0 pixels differ from the earlier form
    ok   faery_garden, press 4: 0 pixels differ from the earlier form
    ok   faery_garden: the form is open
    PASS
    $ scripts/in-linux-container.sh xvfb-run -a python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/phase3-checks/steer.py
    ok   the lamp moved: 31318 pixels of the clock change
    ok   the dial shows while steering and is gone two seconds later: 4872 pixels
    ok   nothing is left where the dial was
    ok   the lamp stays where it was put
    ok   while the minute hand aims the lamp the arrows do not
    ok   but the dial shows where it is
    PASS
    ```

    **PASS.** `live` and the steering also ran on the Debug engine with its asserts and memory checks on, with no complaint.

10. cast1, Phase 3, form open over the close-up: fps recorded at 100% and 70% opacity, at depth 0% and 50%; Baseline still pauses while its form is open.

    2026‑12‑26. No key was pressed on the TV: each test pack opens its form by itself (`--open-form`). In the names, `d` is Form depth and `o` Form opacity. `lamp3` is Showcase and has Brushed on every part, like `lamp1` and `lamp2`; `ship` is the default clock. `_new` and `_fin` are the engine with the faster form, the others the one before it:

    ```console
    $ python3 docs/plans/2026-12-25-tourbillon-runtime-lighting/laps.py ~/tmp/wf-clocks-codex/probe …
    | Version | Job | Pack | Presented fps | Median frame ms | Slowest 5 s, engine fps | CPU ms a frame | Triangles |
    |---|---|---|---:|---:|---:|---:|---:|
    | lamp1 (lamp1) | J-194ed41188a0 | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.98 | 9504 |
    | lamp2 (lamp2) | J-c43b0fce237a | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.99 | 9504 |
    | lamp3 (lamp3) | J-4b7a124a2530 | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.97 | 9504 |
    | lamp3rt (lamp3rt) | J-45c1f79fb1de | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 11.11 | 9504 |
    | ship_d0_o100 (ship_d0_o100) | J-82212ccff376 | 552868d0 | 30.0 | 33.4 | 29.9 | 10.47 | 9504 |
    | ship_d0_o70 (ship_d0_o70) | J-067c921c0598 | 552868d0 | 30.0 | 33.4 | 30.0 | 10.11 | 9504 |
    | ship_d50_o100 (ship_d50_o100) | J-2b8d26b3b415 | 552868d0 | 30.0 | 33.4 | 29.9 | 10.10 | 9504 |
    | ship_d50_o70 (ship_d50_o70) | J-fc29ebc571b8 | 552868d0 | 30.0 | 33.4 | 29.9 | 10.20 | 9504 |
    | lamp3_d0_o70 (lamp3_d0_o70) | J-aa41303351e6 | 552868d0 | 26.5 | 33.4 | 20.0 | 10.53 | 9504 |
    | lamp3_d50_o100 (lamp3_d50_o100) | J-db1caab00f9f | 552868d0 | 26.9 | 33.4 | 20.0 | 10.50 | 9504 |
    | lamp3_d50_o70 (lamp3_d50_o70) | J-1eec07a75a2e | 552868d0 | 26.9 | 33.4 | 20.0 | 10.55 | 9504 |
    | lamp1 (lamp1) | J-49031dbbb949 | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.98 | 9504 |
    | lamp2 (lamp2) | J-5cd4559c36ef | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.98 | 9504 |
    | lamp3 (lamp3) | J-6d0d7028c2ee | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.95 | 9504 |
    | lamp3rt (lamp3rt) | J-17391f43c2a5 | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 11.05 | 9504 |
    | baseline (baseline) | J-6d00afa8abe4 | a90fa632 | 30.0 | 33.4 | 29.9 | 16.11 | 54282 |
    | lamp3_d0_o100 (lamp3_d0_o100) | J-b9835646eeed | 552868d0 | 29.3 | 33.4 | 23.3 | 10.70 | 9504 |
    | lamp3_d0_o70 (lamp3_d0_o70) | J-15359ac1af15 | 552868d0 | 26.7 | 33.4 | 20.0 | 10.67 | 9504 |
    | lamp3_d50_o100 (lamp3_d50_o100) | J-4fadc8fd1545 | 552868d0 | 26.9 | 33.4 | 20.0 | 10.60 | 9504 |
    | lamp3_d50_o70 (lamp3_d50_o70) | J-f1101001d686 | 552868d0 | 27.0 | 33.4 | 20.0 | 10.68 | 9504 |
    | lamp1 (lamp1) | J-d4bcc6e6a127 | b3e9ddb0 | 30.3 | 33.4 | 29.9 | 11.09 | 9504 |
    | lamp2 (lamp2) | J-5a397cca13df | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.95 | 9504 |
    | lamp3 (lamp3) | J-bba28464a6df | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 10.89 | 9504 |
    | lamp3rt (lamp3rt) | J-b66f3e6936c7 | b3e9ddb0 | 30.0 | 33.4 | 29.9 | 11.19 | 9504 |
    | phase2 (phase2) | J-d8021c3deab9 | 6f05d5af | 40.6 | 16.7 | 29.9 | 9.61 | 9504 |
    | ship_ab (ship) | J-5c38fd8b755d | 6f05d5af | 40.8 | 16.7 | 30.0 | 9.43 | 9504 |
    | phase2 (phase2) | J-04e75d6e7170 | 6f05d5af | 41.6 | 16.7 | 30.0 | 9.19 | 9504 |
    | ship_ab (ship) | J-f28f3de97ad7 | 6f05d5af | 40.9 | 16.7 | 30.0 | 9.32 | 9504 |
    | phase2 (phase2) | J-250f25175a89 | 6f05d5af | 40.5 | 16.7 | 30.0 | 9.28 | 9504 |
    | ship_ab (ship) | J-6e3ad4ef0a16 | 6f05d5af | 41.0 | 16.7 | 29.9 | 9.29 | 9504 |
    | lamp3_d0_o100_new (lamp3_d0_o100) | J-54f91aa73b84 | f13c53d7 | 28.4 | 33.4 | 20.9 | 10.58 | 9504 |
    | lamp3_d50_o70_new (lamp3_d50_o70) | J-69ee50837e39 | f13c53d7 | 29.9 | 33.4 | 29.0 | 10.72 | 9504 |
    | lamp3_d50_o100_new (lamp3_d50_o100) | J-f9df4ec4272a | f13c53d7 | 36.4 | 33.4 | 30.0 | 9.80 | 9504 |
    | lamp3_d0_o70_new (lamp3_d0_o70) | J-ab602fe7216b | f13c53d7 | 29.9 | 33.4 | 29.8 | 10.56 | 9504 |
    | lamp1_d50_o70_new (lamp1_d50_o70) | J-22ab0716da22 | f13c53d7 | 30.0 | 33.4 | 29.9 | 10.77 | 9504 |
    | lamp3plain_d50_o70_new (lamp3plain_d50_o70) | J-633c138b4f90 | f13c53d7 | 35.4 | 33.4 | 30.0 | 9.62 | 9504 |
    | ship_d50_o70_new (ship_d50_o70) | J-a14451722c91 | f13c53d7 | 36.1 | 33.4 | 30.0 | 9.56 | 9504 |
    | ship_d50_o100_new (ship_d50_o100) | J-f40305133ef2 | f13c53d7 | 50.4 | 16.7 | 34.0 | 8.80 | 9504 |
    | ship_d0_o70_new (ship_d0_o70) | J-596453a88749 | f13c53d7 | 35.6 | 33.4 | 30.0 | 9.58 | 9504 |
    | lamp3_d50_o70_new (lamp3_d50_o70) | J-b661a338f904 | f13c53d7 | 30.0 | 33.4 | 29.9 | 10.72 | 9504 |
    | lamp3_d50_o100_new (lamp3_d50_o100) | J-39b684e19f6d | f13c53d7 | 36.1 | 33.4 | 30.0 | 9.81 | 9504 |
    | lamp3_d0_o70_new (lamp3_d0_o70) | J-b245dc26a09f | f13c53d7 | 29.9 | 33.4 | 28.4 | 10.65 | 9504 |
    | lamp1_d50_o70_new (lamp1_d50_o70) | J-dc80e90589c3 | f13c53d7 | 30.0 | 33.4 | 29.9 | 10.56 | 9504 |
    | lamp3plain_d50_o70_new (lamp3plain_d50_o70) | J-f4218c3f5f68 | f13c53d7 | 36.0 | 33.4 | 29.9 | 10.17 | 9504 |
    | ship_d50_o70_new (ship_d50_o70) | J-abb6d5912608 | f13c53d7 | 36.1 | 33.4 | 29.9 | 9.75 | 9504 |
    | ship_d50_o100_new (ship_d50_o100) | J-da3e1b6b0a7f | f13c53d7 | 47.7 | 16.7 | 33.5 | 9.10 | 9504 |
    | ship_d0_o70_new (ship_d0_o70) | J-b5e4558d1c3d | f13c53d7 | 35.6 | 33.4 | 29.9 | 10.03 | 9504 |
    | lamp3_d50_o70_new (lamp3_d50_o70) | J-01f4d20a6f02 | f13c53d7 | 29.9 | 33.4 | 29.7 | 10.69 | 9504 |
    | lamp3_d50_o100_new (lamp3_d50_o100) | J-c969b7060f0a | f13c53d7 | 35.9 | 33.4 | 30.0 | 10.16 | 9504 |
    | lamp3_d0_o70_new (lamp3_d0_o70) | J-0a486cb8c96b | f13c53d7 | 30.0 | 33.4 | 28.1 | 10.65 | 9504 |
    | lamp1_d50_o70_new (lamp1_d50_o70) | J-b5f9554cb382 | f13c53d7 | 30.0 | 33.4 | 29.9 | 10.76 | 9504 |
    | lamp3plain_d50_o70_new (lamp3plain_d50_o70) | J-de5ecc2b71de | f13c53d7 | 35.9 | 33.4 | 29.9 | 9.51 | 9504 |
    | lamp3_d0_o100_fin (lamp3_d0_o100) | J-1b19f29385ac | c763eefa | 40.0 | 16.7 | 30.0 | 9.61 | 9504 |
    | ship_d0_o100_fin (ship_d0_o100) | J-c77fbb462703 | c763eefa | 52.0 | 16.7 | 39.7 | 8.68 | 9504 |
    | lamp3_d50_o70_fin (lamp3_d50_o70) | J-bd2f81dfc652 | c763eefa | 30.0 | 33.4 | 29.7 | 10.59 | 9504 |
    | lamp3_d0_o100_fin (lamp3_d0_o100) | J-ccfbe7a23c74 | c763eefa | 41.3 | 16.7 | 30.0 | 9.63 | 9504 |
    | ship_d0_o100_fin (ship_d0_o100) | J-a8cf5b462be1 | c763eefa | 51.7 | 16.7 | 35.0 | 8.69 | 9504 |
    ```

    Baseline, with its form open:

    ```console
    $ # J-202d9eed1f7d, 2026-12-26: Baseline with its form open from the start
    recovery-required: device-command-timeout (reading the log, after the measurement)
    both screenshots, a minute apart: the loading screen, "Drawing first frame..."
    ```

    **Frame rates: PASS.** Every combination holds 30 fps in the close‑up on the final engine; Showcase at depth 0%, opacity 70% dips to 29 between 20 and 30 seconds. The `d50` rows and `o70` rows marked `_new` ran before one last change, which touches only depth 0%, opacity 100%; `lamp3_d50_o70_fin` is one launch after it, and agrees.

    **Baseline on cast1: PASS on 2026‑12‑30** (J‑af30d648d9d5, pack `b5293fe9`). The form opens over the loading level and stays up at 30.0 fps for the whole minute. The level is paused behind it: update time is 0.0000 ms in the 18 profile windows after the form opened. **Before that it failed and was fixed.** The first two tries never got that far (`--open-form` refused a level whose form starts with a list; the coordinator restarted). The third stayed on the loading screen for good. A form open before a level's first frame paused the level before its camera was set, so nothing was ever drawn. The same would happen to a viewer who holds the menu key while a level that pauses is loading. A form now pauses a level only once it has something to show. On the desktop, before and after, with `tests/test_form_over_a_loading_level.py`:

    ```
    engine before: AssertionError: the screen stayed blank behind the form
    engine after:  1 passed
    ```

    Step 9 is not affected: there Baseline had run for 3 to 4 seconds before its form opened. The pack used on cast1 is `clocks-baseline-form.apk`. The coordinator re-added cast1 by itself after the time-out (J‑a56e5293736b).

    cast1 went offline at about 15:39 on 2026‑12‑26. The computer that runs the coordinator lost its Wi‑Fi access point at 15:38:36, and afterwards neither Cast offered Wireless debugging any more. That the TVs switched it off when they lost the same access point is likely, not proven.

11. Phase 4: the relief block of `tests/lamps_gl.cc`: a picture that says "tilted" is lit like a surface that is, under a sun and a lamp, in both picture orientations, and the same with the depth pass.

    ```
    $ ctest -V -R lamps_gl        # in the linux-test container, under xvfb-run
    relief 0.0 0.0, as made, sun             brightest 0.434, largest difference 0.002
    relief 0.4 0.0, as made, sun             brightest 0.451, largest difference 0.000
    relief 0.0 -0.6, mirrored, lamp          brightest 0.222, largest difference 0.002
    relief -0.5 0.3, mirrored, lamp          brightest 0.222, largest difference 0.002
    (16 cases, none over 0.002)
    100% tests passed, 0 tests failed out of 3
    ```

    **PASS.**

12. Phase 4, desktop engine: the default clock before and after, by Day and at Night; the lit metals with Relief at 0; every Metal and Highlights row changes the picture.

    ```
    $ bash relief-shots.sh; python3 wflevels/triple_axis_tourbillon/settings_pc.py metal
    def changed 0 max 0
    night changed 0 max 0
    brush changed 357 max 1
    paint changed 370 max 1
    relief against brushed: 16109 pixels change, by up to 120
    PASS: all 35 change the picture
    ```

    **PASS.** The default is identical. Lit metals move by one step of 255 at most. Baseline, Færy Garden and Midnight Painters: 0 of 921600 pixels differ from the engine before, at two moments each.

13. Phase 4, desktop engine: eight frames 1/30 s apart at two moments; count pixels brighter than both the frame before and the frame after by more than 30 of 255.

    ```
    $ bash sparkle.sh; python3 sparkle.py
    a paint  153   a off  8   a on 28
    b paint  564   b off 21   b on 31
    ```

    **PASS.** Relief flashes far less than the painted set.

14. Phase 4, cast1: three launches with Relief at 100%, Brushed on everything, one lamp; at least 30 fps in all three.

    ```
    first version (pack 45471cb3)
    ship     J-842614b0edca mean 41.3 slowest20 30.8
    plain    J-f34727091aa5 mean 31.0 slowest20 29.95
    relief   J-e6c696160972 mean 29.3 slowest20 28.0
    relief   J-37036a6fcac7 mean 28.9 slowest20 28.1
    reshade  J-1bd705907437 mean 28.5 slowest20 26.2
    second version (pack 021b9bcd)
    relief   J-a5a81380f735 mean 30.0 slowest20 29.95
    relief   J-49d737c117de mean 30.0 slowest20 29.95
    relief   J-02c2af7ca9bf mean 30.0 slowest20 29.9
    reshade  J-b1ab1f09cf7f mean 28.2 slowest20 24.6
    reshade  J-2c9549b93776 mean 28.2 slowest20 24.65
    ```

    **PASS for relief** on the second version. **Relief with ring shadows misses the floor** (`reshade`, 1600 × 900); both are off by default.

15. Phase 5, desktop engine: the default clock before and after, by Day and at Night; every Metal and Highlights row changes the picture; three other levels; the pool is wider than the highlight and takes no light away.

    ```
    $ ctest -V -R lamps_gl; bash pool-shots.sh; python3 wflevels/triple_axis_tourbillon/settings_pc.py metal
    reflections, shape 1: 2529 pixels over half as bright as the pool's middle, 816 for the highlight, 0 darker
    reflections, shape 2: 2529 pixels over half as bright as the pool's middle, 562 for the highlight, 0 darker
    def changed 0
    night changed 0
    reflections against brushed: 5378 pixels change, by up to 54
    PASS: all 36 change the picture
    baseline, faery_garden, midnight_painters at 4 s and 10 s: 0 of 921600 pixels differ
    ```

    **PASS.**

16. Phase 5, desktop engine: lone flashes a frame, counted as in step 13.

    ```
    $ bash sparkle.sh; python3 sparkle.py
    a  painted 153   hybrid 94, with reflections 95    runtime with relief 28, with reflections 36
    b  painted 564   hybrid 120, with reflections 123  runtime with relief 31, with reflections 55
    ```

    **PASS.** All stay well under the painted set.

17. Phase 5, cast1: three launches each of the hybrid with reflections and of runtime light with relief and reflections; at least 30 fps.

    ```
    pack 1a012432
    runtime  J-7140ffaf21c9 mean 29.8 slowest20 29.55 | 29.2 29.9 30.0 30.0 29.9 30.0
    runtime  J-cc048ebedb53 mean 30.0 slowest20 29.9
    runtime  J-2844876d5442 mean 30.0 slowest20 29.9
    hybrid   J-c1309eda9750 mean 30.0 slowest20 29.95
    hybrid   J-e09450262143 mean 30.0 slowest20 29.95
    hybrid   J-7466926a02a1 mean 30.0 slowest20 29.95
    ship     J-8df9b87735c5 mean 41.1 slowest20 35.5
    ```

    **PASS.** One runtime launch lost a few frames in its first ten seconds (29.2) and held 30 after that. Step 14 measured relief on the painted pictures; these runs measure it on the bare metal as well.

### Steps for Phases 6 and 7

Steps 18 to 21 ran on the desktop engine on 2026‑12‑31, steps 22 and 23 on cast1.

18. **Other levels unchanged:** Baseline, Færy Garden and Midnight Painters, before and after: 0 pixels differ.
    ```
    $ python3 same_levels_now.py
    baseline at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 2221 colours
    baseline at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 2201 colours
    faery_garden at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 82885 colours
    faery_garden at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 82885 colours
    midnight_painters at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 492706 colours
    midnight_painters at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 492706 colours
    ```

    **PASS.**

19. **Opting in:** the test level's own group names each change only their group; each light changes the picture; a level with only a shader row and Reflections works; one with none stays ordinary.
    ```
    $ tests/runtime_lights/run.sh; pytest tests/test_metal_settings.py tests/test_relief_pictures.py
    ok   plain against near: shield side 65044, beads side 29927 pixels, by up to 129
    ok   shield-plain against near: shield side 65044, beads side 0 pixels, by up to 126
    ok   beads-plain against near: shield side 0, beads side 29927 pixels, by up to 129
    ok   shield-1 against shield-plain: shield side 0, beads side 0 pixels, by up to 0
    ok   shield-2 against shield-plain: shield side 65328, beads side 1 pixels, by up to 17
    ok   shield-3 against shield-plain: shield side 65330, beads side 1 pixels, by up to 70
    ok   shield-4 against shield-plain: shield side 13120, beads side 0 pixels, by up to 103
    ok   shield-5 against shield-plain: shield side 50055, beads side 0 pixels, by up to 98
    ok   beads-1 against beads-plain: shield side 0, beads side 29320 pixels, by up to 15
    ok   beads-2 against beads-plain: shield side 0, beads side 31025 pixels, by up to 33
    ok   beads-3 against beads-plain: shield side 0, beads side 33671 pixels, by up to 72
    ok   beads-4 against beads-plain: shield side 0, beads side 29632 pixels, by up to 130
    ok   beads-6 against beads-plain: shield side 0, beads side 29927 pixels, by up to 129
    ok   relief against near: shield side 38324, beads side 0 pixels, by up to 140
    ok   reflections against near: shield side 65330, beads side 30546 pixels, by up to 68
    ok   strength against near: shield side 63887, beads side 10006 pixels, by up to 103
    ok   size against near: shield side 65330, beads side 30961 pixels, by up to 114
    ok   stretch against near: shield side 45996, beads side 0 pixels, by up to 99
    ok   grain against near: shield side 63058, beads side 1 pixels, by up to 110
    ok   colour against near: shield side 50942, beads side 3606 pixels, by up to 51
    ok   sun against near: shield side 65330, beads side 32085 pixels, by up to 168
    ok   spot against near: shield side 49734, beads side 31088 pixels, by up to 214
    ok   strip against near: shield side 62594, beads side 10119 pixels, by up to 130
    ok   shadow against near: shield side 15087, beads side 129 pixels, by up to 122
    ok   everything against shadow: shield side 63964, beads side 30545 pixels, by up to 167
    PASS: all 25

    12 passed in 2.92s
    ```

    **PASS.** The test level has its own names, Shield and Beads. Levels with few rows or none are checked in the reader itself (`test_a_level_takes_only_the_rows_it_wants`), not in the engine. Phong on the flat shield must change nothing: one face has one normal, and a lamp already lights it per pixel.

20. **The clock's defaults are the mix:** the default picture matches the measured `hybrid` clock, by day and by night. Plain, As now and Reflections 0% match today's clock.
    ```
    $ bash build-docker/p67/shots.sh
    hyb against new day 0 pixels differ, max 0
    hyb against new night 0 pixels differ, max 0
    hyb against new auto 0 pixels differ, max 0
    ship against old day 0 pixels differ, max 0
    ship against old night 0 pixels differ, max 0
    ship against old auto 0 pixels differ, max 0
    ```

    **PASS.** “As now” is called **As painted** since this phase: the old name no longer fits.

21. **Every remaining Metal, Highlights and Lighting row** still changes the picture (`settings_pc.py`).
    ```
    $ python3 settings_pc.py metal; python3 settings_pc.py lighting
    PASS: all 33 change the picture
    lamp on the left: left corner 51.0, lamp on the left: right corner 39.4, lamp on the right: left corner 44.1, lamp on the right: right corner 46.9
    PASS: all 42 change the picture
    ```

    **PASS.**

22. **cast1, from the full Clocks pack:** three launches of the clock, mean and slowest 20 seconds, 30 fps or close to it.
    ```
    triple_axis_tourbillon J-c6d664cd22a4 ed587b7c mean 30.0 slowest20 29.95 at 14 | [30.0, 30.0, 30.0, 29.9, 30.0, 30.0]
    triple_axis_tourbillon J-03495bc5b1b9 ed587b7c mean 30.0 slowest20 29.95 at 14 | [30.0, 30.0, 30.0, 29.9, 30.0, 30.0]
    triple_axis_tourbillon J-cfa25751eb19 ed587b7c mean 30.0 slowest20 29.95 at 14 | [30.0, 30.0, 30.0, 29.9, 30.0, 30.0]
    J-c6d664cd22a4 26f12a50 1805 first 80734478519658 max gap ms 33.4 gaps>40ms 0 install
    J-03495bc5b1b9 ea4c9f13 1800 first 80857651735514 max gap ms 33.4 gaps>40ms 0 reuse
    J-cfa25751eb19 51be0d6d 1824 first 80977054512982 max gap ms 50.1 gaps>40ms 3 reuse
    ```

    **PASS.** The three recordings are different files; the last lines count their frames and longest gaps.

    The first try to install (J‑695d378976b1, J‑62881ab5d814, J‑9252ff31f0a7) was refused with `INSTALL_FAILED_INSUFFICIENT_STORAGE`, and the old pack stayed. A 48 MB test pack first (J‑25df955c2910) made the room. That job is marked failed, `target-left-foreground`: it installed, but I asked it for a level name the test pack does not have.

23. **After installing:** the installed hash matches the new pack, and all other saved settings are as before.
    ```
    422 422
    DIFF {'triple-axis-tourbillon.metal': (['"0"', '"0"'], None), 'triple-axis-tourbillon.reflections': (None, ['"100"', '"100"']), 'triple-axis-tourbillon.base-and-arms': (['"0"', '"0"'], ['"6"', '"6"']), 'triple-axis-tourbillon.dial': (['"0"', '"0"'], ['"6"', '"6"']), 'triple-axis-tourbillon.rings': (['"0"', '"0"'], ['"6"', '"6"']), 'triple-axis-tourbillon.lighting': (['"0"', '"0"'], ['"1"', '"1"']), 'triple-axis-tourbillon.wheels': (['"0"', '"0"'], ['"6"', '"6"'])}
    ```

    **PASS.** The installed hash is `ed587b7c` in all three jobs. The seven differences are this clock's new defaults; nothing else moved. Clocks is the selected screensaver, the clock is on Random, it changes after 1 minute and starts after 1 minute idle.

### Checklist

- [x] **Tests.** Phases 0 and 1: 56 passed, 1 skipped (step 1); 24 in the dependency tests, 15 in the profile reader’s. Phase 2: 67 passed, 1 skipped (step 1), 2 in the shader compile test, 7 in the texture packer’s, and 34 settings checked in the engine. Phase 3, first half: 75 passed, 1 skipped (step 1), the form and property test files (two failures, explained below), and 68 settings checked in the engine (steps 1 and 8). Phases 6 and 7: 113 passed, 1 skipped, 2 failed; three GL tests pass; the default matches the measured mix to the pixel (steps 18 to 21).
- [x] **Baseline failures.** `test_audit_level_settings.py::test_rosters_follow_the_manifests` expects 12 tanks and there are 14; it is not from this work. Phase 3: `test_plant_runtime.py::test_seeded_growth_and_controls` fails the same way before this phase. `task test-level-scripts` stops at Monastery Village before this phase too; without it, the other 83 levels give the same result before and after. `test_object_properties.py` has one test that needs an aquarium level this checkout leaves out. Phases 6 and 7: the two failures are in `test_clock_dependencies.py`, for Iceland and Mirror Cove files this partial checkout leaves out; the Off/On radio buttons in Balcony and Midnight Painters fail as before.
- [x] **Generated files.** Phase 1 changes none that ship: the default level is byte for byte the same. Phase 2 rebuilt the clock’s two level files, its settings schema and the phone settings; the default picture is the same (step 2). Phase 3 rebuilt the same files; a second build gives the same bytes. Phases 6 and 7: the level, its schema and the phone settings are rebuilt, and the level is 6.6 MB instead of 9.8.
- [x] **Real target.** Phases 0 and 1: nine launches on cast1. Phase 2: 33 launches and 4 recordings of the final shader, 10 launches of the first version. Phase 3: 59 launches on cast1. Phase 4: 10 launches on cast1. Phase 5: 7. Phases 6 and 7: three launches from the full pack (step 22).
- [x] **Evidence.** Raw output is under steps 1 to 6; the pictures are in the results. Phase 3: steps 1 to 3 and 8 to 10. Phases 6 and 7: steps 18 to 23.
- [x] **Shared state restored.** After Phases 0 and 1: the full pack is back on cast1, checked by hash, with its clock on Random. After Phase 2 the same: job J‑c3d993a49db2, installed hash 47c5293a…, clock on Random. Phase 3: the full pack is back, J‑4a2680abc92b, installed hash `466f4a05` checked. The clock is on Random and Clocks is the selected screensaver, checked 2026‑12‑30. Phase 4: the full pack `466f4a05` is back (J‑3645e9d477dd) and all 422 settings are as before. Phase 5: the same, J‑cc21ffa21a5c. Phase 6: the new pack `ed587b7c` stays on, and Will’s settings are as before (step 23).
- [x] **Docs.** Phase 1: level README, the painted textures and cast1 measuring guides. Phase 2: level README, the shader HOWTO’s Metal section. Phase 3: level README; the lighting, shaders and combine-levels HOWTOs; level building; scripting languages. Phases 6 and 7: level README, the shader HOWTO’s section on opting in, and the cast1 guide’s pitfall about storage.
- [x] **TODO.** The study is in Done; the question about Night stays open.
- [x] **Commits.** Phase 2: `dc163ae41`, `195195e4b`, `fd41ddca3` on `tourbillon-lighting`. Phase 3: `7f1ce2655`, `55f60ebbc`, and the one that records step 10. Phases 6 and 7: `8ae5da529`, and the one that records steps 22 and 23.
- [x] **Cleanup.** The scratch builds are deleted. The worktree stays until Will has decided about the gears, then goes.

**Not verified:** Phase 2 on Apple Metal and on the web; flicker on the TV itself, where the recorder is too slow (step 6); how much room is left under 30 fps; the highlights at Night on the TV; how it looks to you. From Phases 6 and 7: relief and reflections on the web and on Apple Metal; sparkle on the TV; reflections together with ring shadows or three lamps on cast1; and a level with only a few of the rows in the engine itself, which only the reader’s test covers. From the first half of Phase 3: the standing form on Apple Metal, which falls back to today's solid form, and on the web; the form on a phone or tablet, by touch, outside its unit test; steering and changing rows with the real remote on the TV, where I pressed no keys; the scenes at Night and the dial on the TV; and whether a change made in the TV form should also reach the settings in the phone app, which today it does not, for any level. From Phases 0 and 1: the relief in the engine (nothing draws it until Phase 4; its up and down direction is checked then); the flat clock at Night on the TV; the pictures under "What each step should look like" are still a sketch, with its own stand-in maps.
