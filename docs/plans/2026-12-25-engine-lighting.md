# Engine lighting: lamps for every material, shadows and long highlights

**Status:** steps 1 to 3 built and checked on the desktop 2026‑12‑26 ([results](#results-of-steps-1-to-3-on-the-desktop)), all off by default. Merged the same day. **On cast1 (measured 2026‑12‑30) near lamps and beams hold 30 fps, and so do one lamp's ring shadows at 900 rows; the strip lamp and three lamps' shadows do not and stay off** ([numbers](#making-one-lamps-shadows-and-the-strip-cheaper)). Steps 4 to 9 are for later. · **Asked:** "i am more than open to extending engine's lighting capabilities […] compare lighting capabilities and try to achieve at least parity"

## Context

The [lighting survey](../investigations/2026-12-25-lighting-capabilities-survey.md) compared us with six engines on the hardware that matters here, a Chromecast HD. **We are behind all six, even on their paths for weak devices.** All of them offer spot lights, highlights, normal maps, real shadow maps and a picture of the surroundings to reflect. Our ordinary materials have none of these.

Two things in our own code get in the way first:

- **Our lights sit in two paths that cannot be combined.** Point lights, glow and exposure live in an optional scene pass. Impasto, metal and mirrors drop out when it is on.
- **A point light cannot light a dark surface.** Its light multiplies colour that is already lit ([`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc)), so with the room light at zero the lamp goes out too. It also ignores smooth normals.

**The target:** what those engines offer on weak devices, at 30 fps or better on cast1. Desktop features such as ray tracing and live bounced light are not a target.

## What you would see

[![The rings under a sun, a close lamp, a spot, a strip, and with shadows](2026-12-25-engine-lighting/lamps.png)](2026-12-25-tourbillon-runtime-lighting/light.html?idea=new)

A sketch, not the engine: click it and drag **Distance**, **Spread**, **Lamp shape** and **Ring shadows** on the **New lamps** tab.

## Order of work

| | Work | Size | First used in | Wait for |
|---|---|---|---|---|
| **1** | **Lamps in every material:** a position, reach, cone and size | A week or two | Triple-axis Tourbillon | Its [Phase 2](2026-12-25-tourbillon-runtime-lighting.md#phases), which brings the metal shader |
| **2** | **Calculated shadows** from rings, discs, spheres and capsules | Days to a week | The clock's rings | 1 |
| **3** | **Strip lamp** for long highlights | Days | The clock | 1 |
| **4** | **Highlights and relief** on ordinary materials | A week or two | Minute Machine's marble, Moon Lantern's rail | Phase 2's verdict |
| **5** | **Light patterns,** such as leaf shade | Days to a week | Walden Pond, Under the Beech | 1 |
| **6** | **A shadow map** for one lamp | More | Shackleton Shift | 1 |
| **7** | **Surroundings to reflect,** one blurred picture a level | A week or two | Corolla Gauge, Minute Machine | 4 |
| **8** | **One light list for both paths** | More | The first level that wants metal and glow together | 1 |
| **9** | **Linear light and a choice of tone curve,** per level | More | New levels only | 8 |

Sizes are judgements. **This plan covers 1 to 3.** They are what the clock's [lighting phase](2026-12-25-tourbillon-runtime-lighting.md#phase-3-control-of-the-lighting) can use, and each needs no second drawing of the scene. 4 to 9 get their own plans when a level is ready for them.

## Approach for 1 to 3

```mermaid
flowchart LR
    A["Light actor, new type Lamp<br/>place, colour, reach,<br/>cone, length"] --> S["One of the three<br/>light slots"]
    D["Directional light,<br/>as today"] --> S
    B["Blockers<br/>ring, disc, sphere, capsule"] --> V["Is the lamp<br/>blocked here?"]
    S --> Q{"Any Lamp<br/>in this level?"}
    Q -->|no| O["Today's programs,<br/>unchanged"]
    Q -->|yes| P["Per-pixel programs"]
    P --> V
    V --> M["Ordinary, impasto<br/>and metal materials"]
```

- **A lamp takes one of the three slots** the engine already has. A slot without a lamp stays a sun. The new type goes at the end of the list in [`light.oas`](../../wfsource/source/oas/light.oas), so no built level changes.
- **It is worked out per pixel.** The clock's rings share one centre, so a direction worked out per object would be the same for all three.
- **Its light is added to the bare surface colour,** so a lamp works in a dark room.
- **Levels without a lamp keep the programs they have,** and so their exact pixels and speed.
- **Shadows are arithmetic, not a map.** For each blocker, the shader asks whether the line from the pixel to the lamp passes through it. That gives sharp or soft edges at any size. Pins and gears cast nothing.
- **A strip aims each highlight at the nearest place along a line.** Matte light and shadows stay those of a point.
- **GL first,** then Metal in the same shape before a level that ships there uses it. Until then Metal treats a lamp as a sun and says so once in the log.

### New rows on the clock

| Row | Values | Default |
|---|---|---|
| Distance | Close to far; the far end is a sun | Far |
| Spread | Narrow to all round | All round |
| Lamp shape | Point, Strip | Point |
| Ring shadows | Off, On | Off |

### Details that could go wrong

- **There is no room to spare.** The clock's close-up already runs at 30 to 31 fps on cast1. Each step sits behind a live switch and is measured alone. One that costs too much stays off by default or leaves.
- **Close lamps burn out.** Light stops at white and brass turns yellow first. Until step 9, the lamp's strength has to be held down.
- **A slotted ring still casts a solid shadow.** The blocker is a plain washer.

## Results of steps 1 to 3, on the desktop

![The clock under a sun, a close lamp, a spot, a strip, and with ring shadows off and on](2026-12-25-engine-lighting/engine.png)

The engine this time, not the sketch. Metal is Runtime light with Brushed everywhere; the scene is One lamp by Day.

The four new rows, after Movement on the Lighting sheet, here with every one changed:

<img src="2026-12-25-engine-lighting/form.png" width="700" alt="The Lighting sheet: Distance 10, Spread 40, Lamp shape Strip, Ring shadows On, over the lit clock">

| Step | What works | Checked by |
|---|---|---|
| **1 · Lamps** | A lamp with a place, reach, limit and beam lights ordinary, impasto and metal surfaces, also with the room light at zero | Within 0.002 of the light worked out separately for each pixel; a lamp very far away is the sun to 1 part in 255 in every material |
| **2 · Shadows** | Ring, disc, sphere and capsule blockers, up to four, turning with the parts they stand for, with soft edges | Within 0.02 on average of rays walked through the solids; four moments of the clock against a separate slow render |
| **3 · Strip** | The highlight stretches into a streak; matte light stays that of a point | Never darker than the same lamp as a point, by more than 1 part in 255 |

**At the defaults nothing changed:** the same pixels and the same shader programs as the engine before this work, on the clock and on three other levels (step 2 below).

### How it is built

- **A Lamp at the far end of Distance is a plain sun** and goes through the programs that were always there. New programs are linked only when a lamp has a place, a strip or shadows, and each holds only the beam, strip and shadow code it needs.
- **What runs straight across a triangle is worked out at its corners:** the place seen from the eye, the normal, the grain, and the place in each blocker's own frame. Each pixel then works out the falloff, the edges and the shading.
- **A blocker is a Light actor of type Blocker** with the ring as its Light parent. I rejected an actor class of its own: it touches about ten generated registries, and the light list and Light parent already do the job.
- **I rejected rebuilding every built-in program when a lamp appears,** because that touches levels without one, and **a hard stop on brightness,** because it leaves a visible edge. The light instead levels off at 1.5 times white.
- **The strip aims better than planned on brushed metal.** The nearest place along the line suits round highlights only; on brushed brass it missed a quarter of the light. The shader instead finds the part of the strip inside the highlight's own stretched shape, and misses 6% close up. Impasto uses the nearest place.
- **A ring hides the lamp behind its outer edge, less what its hole lets through.** I rejected multiplying the two edges, which is what made edge-on rings too dark.

### What testing found

- **At Distance 90 the engine crashed.** The lamp had left the room, the engine removes an actor that leaves every room, and the next write to it crashed. The far end now stops 23 units out, inside the room, and a test keeps it there.
- **The Distance row opened at 524288000.** Every actor already has a field called Distance, and the level compiler fills fields by name. The row is now `Lamp distance` with Distance as its label, and a test checks all 45 settings sheets for such a clash.
- **A ring seen edge-on by the lamp shaded too much.** The slow render showed it. The share of the lamp a ring hides is now worked out properly at a slant.
- **The largest programs could have stopped the engine on a TV.** OpenGL ES promises 15 varying vectors, the values passed from a triangle's corners to its pixels. Metal under three lamps with a strip and three rings needed 18, and with every option 25. The desktop allows 32, so nothing failed there; the coordinator's review found it. Now no program needs more than 13:

    | Largest program of each kind, with lamps | Before | After | After, with a style and a wash |
    |---|---|---|---|
    | Metal | 19 | 13 | 13 (was 25) |
    | Ordinary | 11 | 11 | 11 (was 17) |
    | Raised paint | 11 | 10 | 8 (was 14; a style turns raised paint off) |
    | Static pages | 11 | 11 | 11 (was 17) |

    The place seen from the eye is now passed on once. A strip passes on the surface's grain instead of itself, so three strips cost no more than one. Under a style or a wash, which the clock does not use, each pixel works out its own place in the blockers' frames. `tests/test_shader_varyings.py` counts 6248 programs and fails on the old source. The engine logs the device's own limit at startup. **The picture:** a strip's highlight on metal changes slightly, most on the base (with one strip on brushed metal, 290 of 921600 pixels move by more than 8 of 255; with three strips and Ring shadows, 6821 do; none by more than 38). Every other lamp picture is the same to the pixel.
- **Ring shadows is a checkbox,** like every other on/off setting. It was a list at first, and the test for that rule stopped at the Balcony's sheet, which breaks it too, so it did not name this one. The test now names every sheet that does: the Balcony's and Midnight Painters' remain, and are not from this work.

### What to know

- **Brass near a close lamp still turns yellow** before it turns white. Holding the light down helps but does not cure it; step 9 would.
- **A strip shows only in a highlight,** so with every part on Plain the row does almost nothing.
- **Expect a short stop when a row is first switched on,** while new programs are linked: six for each new combination on this clock. Not timed on cast1.

### Checked again before merging

2026‑12‑26, by the session that merged it, on an engine built from the committed source after the varying fix. I read the engine code, the clock's lamp script and the new count test. I did not read every document and check script.

| Check | Result |
|---|---|
| The clock at its defaults against the merged engine, six states | 0 of 921,600 pixels differ, same programs |
| Baseline, Færy Garden and Midnight Painters, two moments each | 0 pixels differ outside the frame‑rate counter |
| `lamps_gl` on the real renderer | ok |
| `test_shader_varyings.py` | 6,248 programs, at most 13 of 15 vectors used |
| The clock's tests, the settings field names and the light types, with the count test | 64 passed |
| Every Lighting row | All 42 change the picture |
| A form open over a loading level | 1 passed |

**Not run again:** the shadow reference, the Debug build and the shader compile test. What a lamp costs on cast1 was measured later, [below](#what-each-costs-on-cast1).

### What each costs on cast1

2026‑12‑28 to 2026‑12‑30, one camera lap of 60 seconds a launch, installed pack checked by hash. Brushed metal is on every part, except where the table says plain. The lap does not start with the recording, so the close-up falls at a different time in each launch. The table therefore gives each launch's slowest 20 seconds in a row instead of 20–40 s.

| Setup | Name | Launches | Mean fps | Slowest 20 s, fps | Holds 30 |
|---|---|---:|---|---|---|
| Shipped settings | `ship` | 3 | 42.1, 42.1, 39.7 | 30.2, 30.1, 34.2 | yes |
| One lamp, far away | `sun1` | 2 | 30.2, 30.1 | 29.9, 29.9 | yes |
| One lamp, near | `near` | 2 | 30.0, 30.0 | 29.9, 29.9 | yes |
| One lamp, near, plain metal | `nearplain` | 2 | 33.9, 33.4 | 29.9, 29.9 | yes |
| One lamp, near, narrow beam | `spot` | 2 | 30.0, 30.0 | 29.9, 29.9 | yes |
| One strip lamp | `strip` | 2 | 26.4, 26.5 | 20.2, 24.0 | **no** |
| One lamp, ring shadows | `shade1` | 2 | 24.8, 25.0 | 18.4, 19.9 | **no** |
| One lamp, everything on | `all1` | 3 | 18.5, 18.4, 18.1 | 13.7, 13.9, 14.4 | **no** |
| Three lamps, far away | `sun3` | 3 | 30.0, 30.0, 30.0 | 29.9, 29.9, 29.9 | yes |
| Three lamps, ring shadows | `shade3` | 3 | 12.0, 12.0, 12.0 | 8.3, 8.2, 8.2 | **no** |
| Three lamps, everything on | `all3` | 3 | 8.9, 9.1, 9.0 | 5.7, 5.8, 5.9 | **no** |

- **Step 1, a lamp in a place, costs nothing you can see.** Near lamps and beams hold 30, like the far lamp.
- **Step 2, ring shadows, costs too much,** even from one lamp. The planned first cut, only the first lamp casting them, would still leave three lamps below 30, because one lamp alone drops to 18 to 20.
- **Step 3, the strip, costs too much on Brushed metal everywhere.** Its slow part is not the close-up but the last 20 seconds of the recording. A strip on fewer brushed parts was not measured.
- **Two launches, not three, for the six setups of the first pack.** Earlier launches of `near` and `sun1` ended on 2026‑12‑27, and the coordinator deletes a job's files after a day. The launches that count agree closely.
- **cast1 allows 31 varying vectors,** so the 13 of the largest program leave plenty of room.

Packs in `~/tmp/wf-clocks-codex/`: `clocks-tourbillon-phase3b-alone.apk` (`a2af807a`) for `sun1`, `near`, `nearplain`, `spot`, `strip` and `shade1`, and `clocks-tourbillon-phase3b-together.apk` (`ce1799ee`) for the rest. What each one switches on is in [`cast-variants.sh`](2026-12-25-engine-lighting/checks/cast-variants.sh). Jobs: `ship` J‑17ac4a771676, J‑482f330d9a13, J‑8d6abf4caf10; `sun1` J‑89222bfb6816, J‑549a1455f5be; `near` J‑faa6b6174f5a, J‑43d7da4ec299; `nearplain` J‑6a02d336cd09, J‑e46404a9345d; `spot` J‑7955fe219f01, J‑5b31905bf568; `strip` J‑f3bd94352eae, J‑119b5122123a; `shade1` J‑90235dfdcda5, J‑f70fbe874ff4; `all1` J‑0db544793cbb, J‑1505ca08123b, J‑57495a6380a3; `sun3` J‑f938df754d1e, J‑bf104adfd652, J‑b1d7a8596c50; `shade3` J‑d6cfb3dcd7ea, J‑6d211d2b7e30, J‑030a15484a77; `all3` J‑5f6e214f9790, J‑e383635c0e29, J‑744ddf951754.

### Making one lamp's shadows and the strip cheaper

Will, 2026‑12‑30: "focus on one lamp, leave three-lamp shadows off". So the target is `shade1` and `strip` at 30 fps on cast1. Three lamps with ring shadows ran at 8 fps and get no further work.

Worst five seconds of a minute, in milliseconds a frame, on cast1 with `--profile-uncapped` (finished frames replace each other, so the count shows the real cost; one launch each unless noted):

| Engine | Plain lamp | Ring shadows | Strip |
|---|---|---|---|
| Before | 23.6 | 42.5 | 38.1 |
| Squared distances, one strip way a corner | 24.2 | 37.7 | 35.4 |
| Half precision for brightness | 24.2 | 37.2 | 35.4 |
| Depth first | 23.3 | 32.7 | 29.3 |
| Depth first, then only equal depth | not run | 32.4 | 28.4 |

- **The waste was hidden parts.** The desktop counted 267,899 lit pixels for 114,746 seen, 2.3 each. With lamps on, the solid actors are now drawn once for depth alone and then lit only where they are in front (`BeginDepthFirst`). Levels without lamps, with mirrors or with bitmap labels draw as before.
- **At the TV's own pace that is not enough at 1080 rows.** Three launches each: shadows 23.5 to 24 fps in the slowest 20 s and 17 to 19 seconds of 60 under 28 fps; the strip 27 to 28.7 fps and 5 to 7 seconds. Why frames of 32 ms miss a 33 ms slot is not known.
- **At 900 rows ring shadows hold 30.** Three launches: 29.95 fps in the slowest 20 s, no second under 29. The control at 1080 in the same pack had 17 seconds under 28; 810 rows ran once and held too. Will chose to try 900 ("let's try 1600x900 first").
- **So the clock asks for 900 rows while Ring shadows is on** (`tl-rows` in `lighting.py`), on every Android device. A script asks by writing the `DISPLAY_HEIGHT` mailbox; the hidden Maximum surface height setting is not one a script may change. Off, the clock draws at the display's size.
- **A tried shortcut that failed:** leaving out the hole test in the second pass saved about 2 ms and drew 17 black specks where parts cross at one depth.
- **The finished clock, 2026‑12‑30:** ring shadows 29.95 fps in the slowest 20 s in all three launches, no second under 29, and the log says `surface capped: 1920x1080 -> 1600x900`. The shipped settings never ask, ran once at full size, and averaged 39.8 fps, no second under 29. **The strip still misses:** one launch, 26.15 fps in the slowest 20 s, 8 seconds of 60 under 28, lowest 20. It stays off by default at full size.
- **Building it exposed an old loader fault:** a level whose data ends within 8 bytes of a sector lost its last bytes ([what it was](../level-design-troubleshooting.md#lvl-sector)).
- **Checked again on the final engine:** the three OpenGL renderer tests; every shader combination compiles (2 passed in 166 s); the clock at its defaults, 0 pixels changed; three levels without lamps (`same_levels.py`), 0 of 921,600 pixels differ at 4 and 10 s. The shadow reference puts 0.01, 0.15, 2.26 and 0.01% of pixels on the wrong side by more than a pixel (0.00, 0.15, 2.27 and 0.01% before), and `lit.py` finds the highlights in the same places. The 64-bit Android library builds.
- **Not verified on cast1:** the size going back to 1080 when a viewer switches Ring shadows off while the clock runs. The script asks for it (`test_tourbillon_lamps.py`) and the host has code for it.

Packs: `lamps-final-alone.apk` (`82429bfb`), jobs shadows J‑42c2ca4c29e2, J‑00de9747ffc8, J‑e514ba142a8b, shipped J‑8a5969416365, strip J‑17907525c658. Earlier: `lamps-v6c-alone.apk` (`8e1ca131`) and `lamps-rows-alone.apk` (`2421681f`). Jobs at 900 rows: J‑c6ad9621c0e5, J‑672f18aace12, J‑659a68c3a6e9; 1080: J‑12b5d574bc64; 810: J‑0c80a5b843a1. Strip: J‑cac9c5b2e5c9, J‑f0ad7ce366d3, J‑b7fc55d2b348. Shadows at 1080: J‑8364000e1602, J‑d51fb56260bd, J‑3d2f3d9a7683.

## Decisions for you

| I plan to | Because | If not |
|---|---|---|
| **Aim for the low-end paths of other engines**, not their desktop ones | That is what a Chromecast can run | Tell me which desktop feature you want most |
| **Build 1 to 3 as the second half of the clock's Phase 3** | The clock can use all three at once, and it is a study | Do them for another level first |
| **Leave Færy Garden's and Under the Beech's point lights as they are** | Correcting them changes how two finished levels look | Correct them and re-tune both levels |

## Out of scope

Steps 4 to 9; more than three lamps; ray tracing, live bounced light, screen-space effects and volumetric fog.

## Verification

1. Tests: the new light type and its fields reach the shader; a level without a lamp selects the same programs as before; each blocker shape blocks and clears the right points.

    [`tests/lamps_gl.cc`](../../tests/lamps_gl.cc) on the real renderer, 2026‑12‑26:

    ```
    a sun, no lamp                     largest difference 0.000, mean 0.0005
    a lamp                             largest difference 0.002, mean 0.0010
    its reach                          largest difference 0.002, mean 0.0005
    its beam                           largest difference 0.002, mean 0.0004
    ring, tilt 0.00, lamp              largest difference 0.133, mean 0.0161; 252 points fully blocked, 434 fully clear, 0 wrong
    ring, tilt 0.60, lamp              largest difference 0.191, mean 0.0157; 226 points fully blocked, 509 fully clear, 0 wrong
    ring, tilt 1.45, lamp              largest difference 0.443, mean 0.0157; 173 points fully blocked, 514 fully clear, 0 wrong
    ring, tilt 0.00, sun               largest difference 0.127, mean 0.0045; 80 points fully blocked, 829 fully clear, 0 wrong
    ring, tilt 0.60, sun               largest difference 0.115, mean 0.0044; 76 points fully blocked, 829 fully clear, 0 wrong
    ring, tilt 1.45, sun               largest difference 0.262, mean 0.0046; 35 points fully blocked, 906 fully clear, 0 wrong
    disc, tilt 0.00, lamp              largest difference 0.133, mean 0.0091; 558 points fully blocked, 273 fully clear, 0 wrong
    disc, tilt 0.60, lamp              largest difference 0.191, mean 0.0076; 587 points fully blocked, 317 fully clear, 0 wrong
    disc, tilt 1.45, lamp              largest difference 0.443, mean 0.0091; 425 points fully blocked, 445 fully clear, 0 wrong
    disc, tilt 0.00, sun               largest difference 0.127, mean 0.0030; 173 points fully blocked, 780 fully clear, 0 wrong
    disc, tilt 0.60, sun               largest difference 0.115, mean 0.0030; 169 points fully blocked, 780 fully clear, 0 wrong
    disc, tilt 1.45, sun               largest difference 0.262, mean 0.0027; 71 points fully blocked, 895 fully clear, 0 wrong
    sphere, tilt 0.00, lamp            largest difference 0.119, mean 0.0148; 81 points fully blocked, 791 fully clear, 0 wrong
    sphere, tilt 0.60, lamp            largest difference 0.119, mean 0.0148; 81 points fully blocked, 791 fully clear, 0 wrong
    sphere, tilt 1.45, lamp            largest difference 0.119, mean 0.0148; 81 points fully blocked, 791 fully clear, 0 wrong
    sphere, tilt 0.00, sun             largest difference 0.100, mean 0.0016; 21 points fully blocked, 975 fully clear, 0 wrong
    sphere, tilt 0.60, sun             largest difference 0.100, mean 0.0016; 21 points fully blocked, 975 fully clear, 0 wrong
    sphere, tilt 1.45, sun             largest difference 0.100, mean 0.0016; 21 points fully blocked, 975 fully clear, 0 wrong
    capsule, tilt 0.00, lamp           largest difference 0.153, mean 0.0147; 221 points fully blocked, 575 fully clear, 0 wrong
    capsule, tilt 0.60, lamp           largest difference 0.160, mean 0.0142; 257 points fully blocked, 555 fully clear, 0 wrong
    capsule, tilt 1.45, lamp           largest difference 0.124, mean 0.0149; 298 points fully blocked, 502 fully clear, 0 wrong
    capsule, tilt 0.00, sun            largest difference 0.124, mean 0.0020; 44 points fully blocked, 940 fully clear, 0 wrong
    capsule, tilt 0.60, sun            largest difference 0.131, mean 0.0026; 42 points fully blocked, 939 fully clear, 0 wrong
    capsule, tilt 1.45, sun            largest difference 0.106, mean 0.0033; 79 points fully blocked, 888 fully clear, 0 wrong
    four blockers at once              mean difference 0.0107
    four blockers under a style        largest difference from none 0.0000
    four blockers under a wash         largest difference from none 0.0000
    four blockers under both           largest difference from none 0.0000
    far lamp, matte                    brightest 120, largest difference from the sun 0 of 255
    far lamp, matte                    as a strip: 0 of 4096 pixels brighter, 0 darker, by at most 0; one of no length differs from the point by 0
    far lamp, impasto                  brightest 247, largest difference from the sun 1 of 255
    far lamp, impasto                  as a strip: 3134 of 4096 pixels brighter, 0 darker, by at most 1; one of no length differs from the point by 0
    far lamp, metal, round             brightest 255, largest difference from the sun 1 of 255
    far lamp, metal, round             as a strip: 1697 of 4096 pixels brighter, 0 darker, by at most 1; one of no length differs from the point by 89
    far lamp, metal, stretched         brightest 255, largest difference from the sun 1 of 255
    far lamp, metal, stretched         as a strip: 2146 of 4096 pixels brighter, 0 darker, by at most 1; one of no length differs from the point by 85
    ok
    ```

    `ctest -R "lamps_gl|opaque_material_programs|prelit_vertex_gl"`:

    ```
    1/3 Test #44: opaque_material_programs .........   Passed    4.14 sec
    2/3 Test #46: prelit_vertex_gl .................   Passed    1.13 sec
    3/3 Test #47: lamps_gl .........................   Passed   30.76 sec
    100% tests passed, 0 tests failed out of 3
    ```

    What the clock's script tells its lamps is in `tests/test_tourbillon_lamps.py`, field names in `tests/test_settings_field_names.py`, and every shader variant compiles on desktop GL and GLES 3 in `tests/test_style_shader_compile.py` and is counted against 15 varying vectors in `tests/test_shader_varyings.py` (the run shared the machine with the picture checks):

    ```
    87 passed, 1 skipped in 267.20s (0:04:27)
    ```

    Every new row changes the picture (`settings_pc.py lighting`; the last line counts the older rows too):

    ```
    near against lamp: 111164 pixels change, by up to 120
    halfway against near: 109706 pixels change, by up to 69
    spread10 against near: 75877 pixels change, by up to 187
    spread60 against spread10: 48239 pixels change, by up to 182
    ring-shadows against lamp: 8241 pixels change, by up to 127
    ring-shadows-near against near: 24125 pixels change, by up to 122
    strip against shiny: 93177 pixels change, by up to 75
    strip-near against shiny-near: 68143 pixels change, by up to 125
    PASS: all 42 change the picture
    ```

    From the form itself, one row after another (`checks/rows.py`), with the number of lamp programs linked so far:

    ```
    Distance reached; lamp programs linked: 0
    Distance changed: 6
    Spread changed: 12
    Lamp shape changed: 18
    Ring shadows changed: 24
    distance to near: 390 pixels of the clock beside the form changed
    near to spread: 10369 pixels of the clock beside the form changed
    spread to strip: 21580 pixels of the clock beside the form changed
    strip to shadows: 10593 pixels of the clock beside the form changed
    ```

    **PASS.** The first line of the first block draws no lamp, and the run fails if that, a black lamp or a lamp that has gone links a lamp program.
2. Desktop engine: Baseline, Færy Garden, Midnight Painters and the clock at its defaults match the build before this work pixel for pixel.

    `checks/same_clock.py`. `b3a` is the merged engine and level, `e3` this work. "Same programs" counts the metal programs, linked in the same number by both:

    ```
    b3a-day vs e3-day: 0 of 921600 pixels differ, max 0
       same programs: 0
    b3a-night vs e3-night: 0 of 921600 pixels differ, max 0
       same programs: 0
    b3a-dawn vs e3-dawn: 0 of 921600 pixels differ, max 0
       same programs: 0
    b3a-close vs e3-close: 0 of 921600 pixels differ, max 0
       same programs: 0
    b3a-metal vs e3-metal: 0 of 921600 pixels differ, max 0
       same programs: 6
    b3a-metalclose vs e3-metalclose: 0 of 921600 pixels differ, max 0
       same programs: 6
    ```

    `checks/same_levels.py`, outside the frame-rate counter, which differs from run to run:

    ```
    baseline at 4 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 2221 colours
    baseline at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 2221 colours
    baseline at 10 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 2201 colours
    baseline at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 2201 colours
    faery_garden at 4 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 82885 colours
    faery_garden at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 82885 colours
    faery_garden at 10 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 82885 colours
    faery_garden at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 82885 colours
    midnight_painters at 4 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 492706 colours
    midnight_painters at 4 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 492706 colours
    midnight_painters at 10 s: old engine vs itself: 0 of 921600 pixels differ, max 0; 492706 colours
    midnight_painters at 10 s: old engine vs new engine: 0 of 921600 pixels differ, max 0; 492706 colours
    ```

    **PASS.** The other levels ran as the same files in both engines. They were not rebuilt.
3. Desktop engine: with the room light at zero, a lamp still lights the clock, and the three rings show their highlights at different angles.

    `checks/lit.py`:

    ```
    none         room light 0: mean brightness of the clock    0.2,  0.3% of it above 40
    plain        room light 0: mean brightness of the clock   32.9, 33.7% of it above 40
    metal        room light 0: mean brightness of the clock   40.1, 38.7% of it above 40
    metal        OuterCage  faces [ 0.   -0.95  0.31]: 1077 brightest pixels, value 255.0, at  138.5 degrees round the middle
    metal        MiddleCage faces [-0.99 -0.15  0.05]:   44 brightest pixels, value 191.7, at   79.5 degrees round the middle
    metal        InnerCage  faces [-0.9  -0.26 -0.34]:   28 brightest pixels, value 234.8, at   92.9 degrees round the middle
    metal        the three lie 59, 46, 13 degrees apart
    metal-sun    OuterCage  faces [ 0.   -0.95  0.31]:  162 brightest pixels, value 224.7, at  141.0 degrees round the middle
    metal-sun    MiddleCage faces [-0.99 -0.15  0.05]:   43 brightest pixels, value 147.1, at -116.2 degrees round the middle
    metal-sun    InnerCage  faces [-0.9  -0.26 -0.34]:   29 brightest pixels, value 242.7, at   88.4 degrees round the middle
    metal-sun    the three lie 103, 53, 155 degrees apart
    metal-strip  OuterCage  faces [ 0.   -0.95  0.31]: 2306 brightest pixels, value 255.0, at  123.0 degrees round the middle
    metal-strip  MiddleCage faces [-0.99 -0.15  0.05]:   47 brightest pixels, value 225.6, at   80.0 degrees round the middle
    metal-strip  InnerCage  faces [-0.9  -0.26 -0.34]:   35 brightest pixels, value 239.1, at   94.0 degrees round the middle
    metal-strip  the three lie 43, 29, 14 degrees apart
    ```

    **PASS.**
4. Desktop engine: ring shadows checked against a slow reference render of the same moment, at four moments.

    `checks/reference.py` draws the clock from its own meshes and walks 64 lines from each pixel to points across the lamp, through the three solid washers. 0 is fully dark, 1 fully lit:

    ```
    sun      79294 pixels,  5.6% in shadow | mean difference 0.0037, over a quarter 0.30% | wrong side of half 0.22%, by more than a pixel 0.00% (those differ by 0.15 in the middle, 0.83 at nine in ten)
    close    49690 pixels, 19.2% in shadow | mean difference 0.0101, over a quarter 0.58% | wrong side of half 0.66%, by more than a pixel 0.15% (those differ by 0.07 in the middle, 0.12 at nine in ten)
    side     44439 pixels,  9.8% in shadow | mean difference 0.0212, over a quarter 0.77% | wrong side of half 2.86%, by more than a pixel 2.27% (those differ by 0.15 in the middle, 0.20 at nine in ten)
    behind   59387 pixels, 24.1% in shadow | mean difference 0.0082, over a quarter 0.12% | wrong side of half 0.51%, by more than a pixel 0.01% (those differ by 0.27 in the middle, 1.00 at nine in ten)
    ```

    **PASS.** In `side` the lamp is almost level with a ring, whose half-shadow is wide there: the engine is off by about 0.15 in it. The reference uses plain washers too, so it does not test the slots, which cast no light through by design.
5. cast1: three launches for each step switched on alone and all together, with the 20–40 s close-up reported separately. At least 30 fps, or the step stays off.

    2026‑12‑30, the table [above](#what-each-costs-on-cast1). **PASS for a lamp in a place** (`near`, `nearplain`, `spot`: 29.9 in the slowest 20 seconds, two launches each). **FAIL for ring shadows** (`shade1` 18 to 20, `shade3` 8) **and the strip** (`strip` 20 to 24), and so for everything together (`all1` 14, `all3` 6). By the rule of this step those two stay off, as they are by default.
6. Metal: a level with a lamp still draws, and the log says once that the lamp is treated as a sun.

    `tests/test_material_shaders.py::test_unsupported_backend_reports_a_lamp_once_and_keeps_its_sun` builds a renderer that inherits the same default as Metal and sends it a lamp in three frames. The log holds one line:

    ```
    Lamp unavailable for this backend, treating it as a sun
    ```

    **PASS for the log line, NOT RUN on Metal.** The Metal renderer has no lamp code of its own, so it keeps the direction and colour it already gets for a sun. No Apple device or build was used.

### Checklist

- [x] **Tests.** Steps 1 to 4, and a Debug build with the address sanitizer with every row on, at Distance 99 with Raise −90, and at the defaults: no report.
- [x] **Baseline failures.** Two in `test_clock_dependencies.py` (Iceland, Mirror Cove) need files this sparse checkout leaves out, and so do 40 cases of `test_global_level_settings.py`. Its rule for on/off settings fails on the Balcony's and Midnight Painters' sheets, which this work does not touch.
- [x] **Generated files.** The light and tourbillon schemas, the clock's two level files, its actor map and capabilities, and the phone settings. Other levels keep their files.
- [x] **Real target.** 27 launches on cast1 (step 5); two each, not three, for six of the setups.
- [x] **Evidence.** Under steps 1 to 4 and 6; the pictures are in the results.
- [x] **Shared state restored.** The full Clocks pack is back on cast1 (J‑4a2680abc92b), installed hash `466f4a05` checked.
- [x] **Docs.** The lighting HOWTO's Lamps in a place, the shader HOWTO, the scripted light controls, the level README and the clock's plan. After the merge: the actor reference, the level building and troubleshooting guides, the command-line switches, the level checklist, the cast1 measuring guide, the survey and the engine comparison.
- [x] **TODO.** Moved to Done 2026‑12‑30.
- [x] **Commits.** On `tourbillon-lighting`: `d1d5575da` lamps, `383927fbc` shadows, `8e8add953` strip, `55469f9f1` a form over a loading level, `b8b426d00` the checkbox, `e89dd540c` the varying limit. Checked again and merged into `2026-new-level` the same day.
- [x] **Cleanup.** The `lamps-cheaper` worktree and its test packs go when this is merged.

**Not verified:** the stop on cast1 when programs are first linked; the strip on fewer brushed parts there; Apple Metal; the web; impasto under a lamp in a real level (checked on the renderer alone); how it looks to you. No feature of steps 4 to 9 has been measured.
