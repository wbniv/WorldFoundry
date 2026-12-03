# Cloudgate Gompa: prayer flags off the grid, then printed

**2026‑12‑03.** Will: "i actually want the opposite of fixed, snap grids (that's what you already implemented). instead, i want each [flag] shifted a bit left or right; that should make the scene look more realistic. i want you to generate a report showing the difference in the flags. show close and long shots so that we can see the differences well. then i want you to apply a texture (using 1 texture and multiple palettes, like we did for discus) and then a whole second set of screenshots for comparison."

TODO: the Cloudgate Gompa item's follow‑up "Prayer flags off the grid, then printed" in [TODO.md](../../TODO.md). Parent plan: [2026‑12‑02 Himalayan monastery](2026-12-02-himalayan-monastery-cuckoo-village.md); the flag mesh recipe comes from the [prayer‑flag spike](../investigations/2026-12-02-prayer-flag-spike.md).

**Status:** round 2 built 2026‑12‑03 and pushed to `2026-new-level`: gaps capped at 20 % of the flag width, torn bottom edges cut with alpha, and a live Flag colours setting (Will: "SUPER NICE", "organic, but not sloppy", "try max of 20%", "yes, flag colors"). Rebased on the yak coats (`b0df8f2be`), which share the palette table and supply the indexed alpha. Devices: the coordinator deploys; no APK built here.

## Where the flags are today

`generate.py` builds six prayer‑flag strings (218 flags) and three washing and bunting lines (24 pieces). Each string is one actor and one coarse mesh: every flag is 1 × 2 quads, hung at a fixed pitch along a sagging cord, `u0 = (f + .08 + ci·.84) / count`. Every flag has the same width and height, and the gaps are all the same, about 10 cm. Colour comes from five flat prelit materials, in strict rotation. The engine's fin deformer ripples each string from the mesh's single UV channel: `u` is the place along the string, `v` is 0 on the cord and 1 at the tip.

## Part 1: jitter

Each flag varies a little in width, height and lean, and the gaps between neighbours vary, so the strings stop looking snapped to a grid. All of it is seeded, so every build gives the same strings.

**Round 2 (Will, after the first report: "SUPER NICE", then "organic, but not sloppy", "try max of 20%").** The first jitter let a few gaps open to about a third of a flag width (up to 73 % on the steep strings), as in his close‑up of the courtyard string. The gaps are now capped: **no gap between neighbouring flags, at the cord or at the tip, is wider than 20 % of the narrower flag's width**, and none narrower than 4 %. The sizes and the lean stay. A 12 % cap was rendered too, for comparison; **20 % ships**.

| Parameter | Round 1 (first report) | **Round 2 (ships)** | Why |
|---|---|---|---|
| Gap between neighbours | any, ≥ 3 cm (shift up to ±25 % of the pitch) | **4 % to 20 % of the narrower flag's width**, cord and tip | organic, not sloppy |
| Flags on a cord | the grid's count (pitch 0.6 m) | round(length / (0.52 m × 1.12)): the flag width plus the mean gap | the cap sets the mean gap |
| Width, height | ±6 % | ±6 % | hand‑cut cloth |
| Lean | ±3° | ±3°, neighbours' tip shifts kept within 35 % of the gap range of each other | so leaning pairs keep their tips inside the cap |
| Seed | `20261203`, then the string's kind and index | same | reproducible |

**How it is placed.** Each flag draws its width, height and lean; each gap draws a place between its lower and upper bounds (4 % and 20 % of the narrower flag, narrowed further where the two flags lean towards or away from each other, so the tip gap obeys them too). Then one shift, applied to every gap's draw at once and found by bisection, makes the gaps fill the cord exactly, with half a mean gap of bare cord at each end. Every gap is inside its bounds by construction; the tests check each one at the cord and at the tip.

**Rejected** (round 2): keeping round 1's shifts and clipping the wide gaps afterwards. That leaves the string too long or too short for its cord and pushes the error to its ends. Rejected in round 1: placing flags left to right from what the previous flag left free (every flag drifted right). Round 1 itself used a least‑squares spacing (isotonic regression) with a minimum gap and no maximum; that is what let gaps open wide.

[![Gap distributions: the grid at one value, round 1 spread to 73 %, the 12 % and 20 % caps](2026-12-03-prayer-flag-jitter-and-texture/gap-histogram.png)](2026-12-03-prayer-flag-jitter-and-texture/gap-histogram.png)

| Prayer‑flag strings | Gaps | Narrowest | Widest | Mean |
|---|--:|--:|--:|--:|
| Grid (before) | 212 | 19 % | 19 % | 19 % |
| Round 1 jitter, no cap | 212 | 6 % | 73 % | 19 % |
| Cap 12 % (comparison) | 232 | 4 % | 12 % | 8 % |
| **Cap 20 % (ships)** | 223 | 4 % | 20 % | 12 % |

Gaps at the cord, as a share of the narrower flag's width; from [`gap_histogram.py`](2026-12-03-prayer-flag-jitter-and-texture/gap_histogram.py).

```mermaid
flowchart LR
    S["String i<br/>ends, sag, length"] --> N["flags = round(length / (0.52 m × 1.12))"]
    N --> R["Random(seed:kind:i)"]
    R --> D["each flag draws<br/>width ±6 %, height ±6 %, lean ±3°"]
    D --> L["neighbours' tip shifts<br/>kept close"]
    L --> B["each gap's bounds:<br/>4 % to 20 % of the narrower flag,<br/>at the cord and at the tip"]
    B --> G["each gap draws its place in its bounds;<br/>one shared shift (bisection)<br/>makes the gaps fill the cord"]
    G --> M["mesh: 6 vertices a flag<br/>UV for the fin deformer"]
```

```mermaid
flowchart LR
    subgraph Before["Grid: one pitch, one gap"]
        direction LR
        a0[flag] ---|19 %| a1[flag] ---|19 %| a2[flag] ---|19 %| a3[flag] ---|19 %| a4[flag]
    end
    subgraph Round1["Round 1: shifted, no cap"]
        direction LR
        c0[flag] ---|6 %| c1[flag] ---|55 %| c2[flag] ---|6 %| c3[flag] ---|30 %| c4[flag]
    end
    subgraph After["Round 2: gaps 4 % to 20 % of the flag width"]
        direction LR
        b0[flag] ---|7 %| b1["flag, leans 2°"] ---|18 %| b2[flag, 5 % wider] ---|4 %| b3[flag] ---|14 %| b4["flag, leans −1°"]
    end
    Before --> Round1 --> After
```

## Part 2: one texture, several palettes

Will: one texture and several palettes, the way Discus does it, on the engine's existing indexed path. So the flags use `TEXTURE_INDEXED` ([Discus palette selector](2026-11-23-discus-palette-selector.md), commit `ce269fe7a`): one image of encoded palette indices, resolved through the level's palette table. No engine change.

### The engine path, checked

| Piece | Where | What it means for the flags |
|---|---|---|
| Indexed material flag | `Material::TEXTURE_INDEXED` (128), `wf_indexed_palette` in the exporter | allowed with prelit and double‑sided, as the flags are |
| Index encoding | five high bits in red, three low in green, blue 8 (Corolla Gauge's `encode`) | exact through Blender's 8‑bit TGA and textile's RGB555 |
| Lookup | `backend_modern.cc`: `texelFetch` of the nearest texel, then `u_index_palette` | no filtering between indices, so the image can share Room0 with the other textures |
| Tables | DPLT v1, up to 256 tables of 256 colours, attached to the standalone level as `IPLT` by `scripts/attach_indexed_palette.py` | one table is active per level (`wfpalette::active()`), table 0 by default |
| Choosing a table | a settings actor calls `wfpalette::active().select()` (`discussettings.cc`, `corollagaugesettings.cc`) | MonasterySettings does, from Yak coat and Flag colours: table = coat × 5 + flag set (below) |

**Five colours at once from one table.** One string shows blue, white, red, green and yellow together, and only one table is active, so the colours are **banked inside the one image**: the 256 indices hold five banks of 24 levels, bank *b* for colour family *b*, level 0 the darkest ink and level 23 the brightest cloth. The table is shared with the yak coat sheet ([yak coats plan](2026-12-03-gompa-yak-coats.md), agreed with that session): **indices 0 to 127 are the yak coats', 128 to 255 the flags'** (the flags use 128 to 247), and once both are in, table = coat × flag sets + flag set. The yak coats have landed: the level's 25 tables are 5 coats × these 5 flag sets, built by their `palettes.py` from `flags.flag_bank()`. Corolla Gauge banks its two petal images the same way (offsets 0 and 128 in one table). A **palette is then a whole colour set**: every bank's ramp from ink to cloth in that set's dyes.

| Flag set | Colour set |
|---|---|
| 0 | **Traditional** (the default): the level's flag colours |
| 1 | Sun‑faded: 35 % towards undyed cotton |
| 2 | Pastel: 55 % towards a pale cream |
| 3 | Weathered: 45 % towards undyed cotton, and darker |
| 4 | Deep dye: more saturated, a little darker |

### The Flag colours setting (round 2)

Will approved it ("yes, flag colors"). **Flag colours** is a live field on MonasterySettings, after Yak coat: *Traditional* (default, what the level showed), *Sun‑faded*, *Pastel*, *Weathered*, *Deep dye*, help text "Dye colours of the prayer flags". It is renderer‑only: `MonasterySettings::update()` selects table `coat × flag sets + flag set` (flag sets = tables / 5 coats), so changing it switches the table without reloading the level; the director does not read it. The yak coats work laid the table out (yak indices 0–127, flags 128–255; `palettes.py` builds 25 tables from `flags.flag_bank()`), so the field is the only engine change: `monasterysettings.oas` (the field), the regenerated `.oad`, `.ht` (`Flagcolours`) and `.cc` (the select, stopping loudly if the set is out of range).

**The washing and the bunting keep their own colours.** They are not prayer flags: the washing is laundry, the bunting festive pennants, and both keep their flat materials (Traditional colours), not the printed index texture, so the setting does not touch them. Making them follow would put the pennants on the indexed print (and the laundry in prayer‑flag dyes), which is not what either is.

[![The Level Settings form with the Flag colours row, beside the engine's frame in the applied set](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.png)](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.html)

The form replica ([`settings-flag-colours.html`](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.html), built by [`build_settings.py`](2026-12-03-prayer-flag-jitter-and-texture/build_settings.py) after the yak coats plan's): states Default, Pending change, Applied, Phone (narrow) and Error (a table that does not hold 5 coats × flag sets stops the engine), with the engine's own frame of each set.

### How a flag reaches its bank

The engine keeps one UV per vertex, and the fin deformer already uses it (`FinWaveWeight` in `wfsource/source/renderassets/fin_deform.h`): **`v` is the tip weight** (0 on the cord, 1 at the tip) and `u` delays the wave, `delay = 2.4·v + 3π·u`. So `v` must span the whole image height and cannot choose a bank: the bank has to come from `u`. Two engine facts make that work:

1. **The renderer tiles per triangle.** `Material::InitPrimitive` subtracts the whole part of each triangle's smallest `u` before it maps into the atlas.
2. **The image holds fifteen designs side by side**, design *j* printed in bank *j* mod 5, with three prints per colour: the wind horse in its frame, rows of mantra script, and the three flaming jewels, each over rows of script.

Flag *f* of string *i* takes `u = (f + i + t) / 15` for `t` from 0.06 to 0.94. Its design is `(f + i) mod 15`, whose bank `(f + i) mod 5` is exactly its colour in the strict blue‑white‑red‑green‑yellow order. Its `u` never crosses a whole number, so it samples only its own design. The fin deformer sees a wave that advances 0.2π a flag along the string.

```mermaid
flowchart TB
    F["flag f of string i<br/>colour (f + i) mod 5"] --> U["u = (f + i + t) / 15, t 0.06..0.94<br/>v = 0 cord, 0.5, 1 tip"]
    U --> R["renderer: u − floor(u)<br/>design (f + i) mod 15"]
    R --> B["design j is printed in bank j mod 5<br/>= the flag's colour"]
    B --> I["texel = index 128 + b·24 + level"]
    I --> P["active palette table<br/>(0 Traditional; 1..4 other sets)"]
    P --> C["flag colour"]
    U --> D["fin deformer: weight from v<br/>delay 3π·u: 0.2π a flag"]
```

```mermaid
sequenceDiagram
    participant G as generate.py + flags.py + flagtex.py
    participant X as exporter and textile
    participant B as build.sh
    participant E as engine
    G->>X: string meshes, one material: flags.tga, indexed, prelit, double-sided
    X->>X: pack flags.tga (512 × 128) into Room0 beside yak.tga and gompa.tga
    B->>B: flags.py palettes: DPLT, five colour sets
    B->>B: attach_indexed_palette.py: IPLT locator in the standalone level
    E->>E: level load: wfpalette::active().load(tables), table 0
    loop every frame
        E->>E: director: fin-deform phase amplitude per string (positions only)
        E->>E: draw: texelFetch index, lookup in the active table
    end
```

**What the strip costs.** Each design is 34 texels across (the image is 512 wide, Room0's free corner). The two edges of a flag are now 0.55 radians apart in the wave (the old layout had 0.16 to 0.26), so a flag twists a little more as the wave crosses it, and the ripple's wavelength is 10 flags (about 6 m) instead of about two‑thirds of a string. The washing and the bunting keep their flat colours: they are not prayer flags.

**Rejected:**
- *Grey texture × per‑flag vertex tint* (`TEXTURE_MODULATE`, my first build of this step). It works with no engine change and allowed a 341‑texel window per flag with no twist (a ⅔‑wide window, since the wave repeats every ⅔ in `u`), but it is not the indexed path Will asked for, and its "palettes" were per‑flag tints rather than colour sets one can switch.
- *Banks chosen by `v`*: impossible, `v` is the fin deformer's tip weight.
- *Five pre‑tinted copies of the image*: five textures, not one.

### Tatters (round 2)

Will: tatters on the **bottom** edge of each flag, cut with the alpha channel, in the same single indexed texture so the palettes still work; a different pattern per flag; modest depth; the top and the sides clean.

- **In the image.** `flagtex.tatters()` tears each of the fifteen designs' bottom edge on its own: a ragged base line, two to four V tears and the odd thread left hanging into a tear, from 2 % to 12 % of the flag's height (3 to 15 of 128 rows). A torn texel is written black (0, 0, 0). Every other texel keeps blue = 8, so no real index is ever black.
- **The cut.** Textile cooks a black texel to the zero texel, alpha 0. The flag material adds `wf_alpha_cutout` to `wf_indexed_palette`, so the GL shader discards it, as it does for the yaks' `Yak-fur-cut` locks. The indexed lookup must keep the index texel's alpha: `texel = vec4(table.rgb, index_texel.a)`, the engine change the yak coats work landed in `backend_modern.cc` (before it, the table's alpha of 1 replaced the texel's and the tears drew as table entry 0).
- **A pattern per flag.** Only `u` can choose (the fin deformer owns `v`), and one image holds fifteen designs, so a flag's print and tear come from its design. **Every other round of the fifteen is mirrored** (the flag's left and right `u` swapped), so a print and its tear repeat only every 30 flags along a string, and neighbours always differ. Exactly unique tears per flag would need more designs in the same 512 texels (narrower prints), or engine work.
- **The fin deformer** moves vertices only; the cut is per fragment, so the ripple is unaffected (the VM check and the engine frames below).
- **Apple:** the Metal backend has no texture‑alpha cutout (it discards only for `use_tex == 4`), so on iOS and macOS the tears are not cut, as the yak fur's are not.

[![flags.tga decoded through table 0, 2×: fifteen prints, their torn bottom edges in white](2026-12-03-prayer-flag-jitter-and-texture/flag-texture.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-texture.png)

### Budgets

- **VRAM:** no new page. Room0 is 1024 × 1024 and held the yak sheet (1024 × 512) and the atlas (512 × 512); `flags.tga` (512 × 128) takes a quarter of the free corner. The flag banks fill half of each of the level's 25 tables (19 KB with the yak coats').
- **cast1 CPU:** unchanged vertices and triangles per flag (6 and 4), no new actors, and each string drops from five materials to one; the 20 % cap adds 11 flags in all (229 prayer flags, was 218). The extra GPU work is one texture fetch and one table fetch per flag fragment, and the cutout: a `discard` in the flags' fragments, which on a tiled mobile GPU can cost early depth rejection for those fragments. The tears are at most 12 % of a flag, and the flags are a small part of the screen. Measured by the yak coats work on cast1: round 1's flags plus the coats cost +0.21 ms a frame (14.02 ms p50, matched lap phase, J‑88d92241949a against J‑1858d75a130f). Round 2's cut and its 11 extra flags are **not measured**: no device installs here (the coordinator deploys). Will asked for no device installs before he has seen the report, so cast1 is not re‑measured; that stays open below.

## Report 1: jitter

**How the shots were made.** Two sources, same camera and same frame in every row:

- **Cycles stills** (CPU, 32 to 40 samples, denoised, 1280 × 720, cut to 640 × 360 here) of the scene `generate.py` builds, every string posed by a Python copy of the engine's fin deformer at the clock 10:20:30, the same pose for every variant. [`render_flags.py`]({B}render_flags.py) runs in the Blender container with `GOMPA_FLAGS` (and `GOMPA_FLAG_CAP`) set; it flips `v` for Blender, since the level's images are authored for the engine's top‑down `v`, and cuts the tears through the material's alpha. Cycles can stand anywhere, so **the close shots come from Cycles**. All the stills, both rounds, were rendered on one tree (`2197f72b2`, before the yak coats), so the yaks in them are the earlier ones and only the flags change between columns.
- **Engine frames** (`capture.py`, the real `wf_game` in the Linux container under Xvfb with Mesa llvmpipe, clock frozen). Round 1's frames ran the engine of the time on round 1's builds; round 2's frames run the engine of this push (the Flag colours field and the yak coats' indexed alpha) on the final level, coats and all. **These are what the level really looks like.**

Columns: **Grid** is the level before this work; **Round 1** is the first report's jitter (no cap); **Round 2** is the jitter with gaps capped at 20 % of the flag width, the one that ships; **Print 1** and **Print 2** add the indexed print, round 2 with the torn bottom edges. Click any image for the full size; [`compose_report.py`]({B}compose_report.py) cuts them.

### Cycles

| Shot | Grid (before) | Round 1: no cap | Round 2: cap 20 % (ships) |
|---|---|---|---|
| Long: the front view | [![Long: the front view, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/front-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-grid.png) | [![Long: the front view, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter1.png) | [![Long: the front view, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png) |
| Long, 2× crop on the strings | [![Long, 2× crop on the strings, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png) | [![Long, 2× crop on the strings, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter1.png) | [![Long, 2× crop on the strings, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) |
| Long: the Journey stop over the bridge | [![Long: the Journey stop over the bridge, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-grid.png) | [![Long: the Journey stop over the bridge, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter1.png) | [![Long: the Journey stop over the bridge, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png) |
| Long, crop on strings 3 and 5 | [![Long, crop on strings 3 and 5, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png) | [![Long, crop on strings 3 and 5, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter1.png) | [![Long, crop on strings 3 and 5, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png) |
| Mid: string 0 down from the tower | [![Mid: string 0 down from the tower, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-grid.png) | [![Mid: string 0 down from the tower, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter1.png) | [![Mid: string 0 down from the tower, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png) |
| Mid, crop | [![Mid, crop, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-grid.png) | [![Mid, crop, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter1.png) | [![Mid, crop, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png) |
| Close: the courtyard string, about 6 m | [![Close: the courtyard string, about 6 m, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png) | [![Close: the courtyard string, about 6 m, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter1.png) | [![Close: the courtyard string, about 6 m, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) |
| Very close: a few flags, about 2 m | [![Very close: a few flags, about 2 m, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png) | [![Very close: a few flags, about 2 m, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter1.png) | [![Very close: a few flags, about 2 m, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) |

### The 12 % cap, for comparison

Will asked for 20 %; the coordinator first suggested 10 to 12 %. The 12 % cap packs the flags tighter (232 prayer flags against 223) and nearly evens out the gaps; **20 % ships**.

| Shot | Cap 20 % (ships) | Cap 12 % (comparison) |
|---|---|---|
| Close: the courtyard string | [![Close: the courtyard string, Cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) | [![Close: the courtyard string, Cap 12 % (comparison)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter12.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter12.png) |
| Very close | [![Very close, Cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) | [![Very close, Cap 12 % (comparison)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter12.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter12.png) |
| Long, crop | [![Long, crop, Cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) | [![Long, crop, Cap 12 % (comparison)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter12.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter12.png) |

### Engine

| Shot | Grid (before) | Round 1: no cap | Round 2: cap 20 % (ships) |
|---|---|---|---|
| Engine, long: the Still view at 10:20:30, crop | [![Engine, long: the Still view at 10:20:30, crop, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png) | [![Engine, long: the Still view at 10:20:30, crop, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter1.png) | [![Engine, long: the Still view at 10:20:30, crop, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png) |
| Engine, mid: the Journey at 10:13:42, string 5, crop | [![Engine, mid: the Journey at 10:13:42, string 5, crop, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png) | [![Engine, mid: the Journey at 10:13:42, string 5, crop, Round 1: no cap](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter1.png) | [![Engine, mid: the Journey at 10:13:42, string 5, crop, Round 2: cap 20 % (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png) |

**What the rows show.**
- **Close shots carry the difference.** Round 1 broke the grid's even rhythm but let a few gaps open to a third of a flag or more (the pair Will pointed at, yellow to blue, in the courtyard close‑up). Round 2 keeps the uneven rhythm, the size variation and the lean, and no gap is wider than a fifth of a flag: organic, not sloppy.
- **Mid and long shots:** the strings read as cloth hung by hand rather than a ruler; at the front camera's distance a string is a dotted line a few pixels high, and the cap mainly shows as fewer holes in it.
- **Engine:** the same strings in the engine, rippling with the fin deformer; the round 2 frames include the yak coats' level.

## Report 2: texture, tatters and colour sets

The same shots with the indexed print: Print 1 is the first report (no tatters, round 1 spacing), Print 2 ships (round 2 spacing, torn bottom edges, table 0 Traditional).

### Cycles

| Shot | Round 2, flat colours | Print 1 | Print 2: torn (ships) |
|---|---|---|---|
| Long: the front view | [![Long: the front view, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png) | [![Long: the front view, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed1.png) | [![Long: the front view, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed.png) |
| Long, 2× crop on the strings | [![Long, 2× crop on the strings, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) | [![Long, 2× crop on the strings, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed1.png) | [![Long, 2× crop on the strings, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png) |
| Long: the Journey stop over the bridge | [![Long: the Journey stop over the bridge, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png) | [![Long: the Journey stop over the bridge, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed1.png) | [![Long: the Journey stop over the bridge, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed.png) |
| Long, crop on strings 3 and 5 | [![Long, crop on strings 3 and 5, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png) | [![Long, crop on strings 3 and 5, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed1.png) | [![Long, crop on strings 3 and 5, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png) |
| Mid: string 0 down from the tower | [![Mid: string 0 down from the tower, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png) | [![Mid: string 0 down from the tower, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed1.png) | [![Mid: string 0 down from the tower, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed.png) |
| Mid, crop | [![Mid, crop, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png) | [![Mid, crop, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed1.png) | [![Mid, crop, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed.png) |
| Close: the courtyard string, about 6 m | [![Close: the courtyard string, about 6 m, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) | [![Close: the courtyard string, about 6 m, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed1.png) | [![Close: the courtyard string, about 6 m, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png) |
| Very close: a few flags, about 2 m | [![Very close: a few flags, about 2 m, Round 2, flat colours](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) | [![Very close: a few flags, about 2 m, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed1.png) | [![Very close: a few flags, about 2 m, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png) |

### Engine

| Shot | Print 1 | Print 2: torn (ships) |
|---|---|---|
| Engine, long: the Still view at 10:20:30, crop | [![Engine, long: the Still view at 10:20:30, crop, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed1.png) | [![Engine, long: the Still view at 10:20:30, crop, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png) |
| Engine, mid: the Journey at 10:13:42, string 5, crop | [![Engine, mid: the Journey at 10:13:42, string 5, crop, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed1.png) | [![Engine, mid: the Journey at 10:13:42, string 5, crop, Print 2: torn (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png) |

Full engine frames of the shipped level: [![Engine, the Still view, round 2](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-printed.png) [![Engine, the Journey at 10:13:42, round 2](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-printed.png)

**What the rows show.**
- **Close shots:** each flag carries a print (the framed wind horse, rows of script, or the three jewels, in dark ink of its own colour) and, in Print 2, a torn bottom edge: a ragged line, a V tear or two, a thread hanging into a gap; never the top or the sides. Neighbours never share a tear: a print and its tear repeat only every 30 flags.
- **Long shots:** the print darkens the flags a little and breaks up their flat colour; the tears are too small to see at that distance, as real ones would be.
- **Engine:** the tears cut in the engine through the indexed alpha (the yak coats' fix); before it they would have drawn as table entry 0. In the Journey crop several printed flags are edge‑on to the high camera: the print's layout moves the ripple's phase along the string (0.2π a flag), so the frozen clock catches them mid‑swing.

### The Flag colours setting, in the engine

Every set at the same two shots, the engine of this push, the level's own setting (`capture.py --set "Flag colours=K"`); the engine logs `INDEXED_PALETTE selection=K` for K = 1 to 4 (table = coat 0 × 5 + K).

[![Contact sheet: the five Flag colours, Still view (top) and Journey (bottom)](2026-12-03-prayer-flag-jitter-and-texture/report/flag-colours-contact-sheet.png)](2026-12-03-prayer-flag-jitter-and-texture/report/flag-colours-contact-sheet.png)

| Flag colours | Engine, Still view, crop |
|---|---|
| 0 · Traditional (default) | [![Engine, Flag colours Traditional (default)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set0.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set0.png) |
| 1 · Sun‑faded | [![Engine, Flag colours Sun‑faded](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set1.png) |
| 2 · Pastel | [![Engine, Flag colours Pastel](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set2.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set2.png) |
| 3 · Weathered | [![Engine, Flag colours Weathered](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set3.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set3.png) |
| 4 · Deep dye | [![Engine, Flag colours Deep dye](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set4.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-set4.png) |

### Grid, round 1, round 2 and both prints side by side

| Shot | Grid | Round 1 | Round 2 | Print 1 | Print 2 (ships) |
|---|---|---|---|---|---|
| Close | [![Close, Grid](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png) | [![Close, Round 1](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter1.png) | [![Close, Round 2](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) | [![Close, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed1.png) | [![Close, Print 2 (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png) |
| Very close | [![Very close, Grid](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png) | [![Very close, Round 1](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter1.png) | [![Very close, Round 2](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) | [![Very close, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed1.png) | [![Very close, Print 2 (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png) |
| Long, crop | [![Long, crop, Grid](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png) | [![Long, crop, Round 1](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter1.png) | [![Long, crop, Round 2](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) | [![Long, crop, Print 1](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed1.png) | [![Long, crop, Print 2 (ships)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png) |

### Cost on cast1 (round 2)

One‑level probe on chromecast‑test‑01, the method of the yak coats' plan: `screensaver-clocks-release-gompa10-53b962d63.apk` with only `assets/cd.iff` (this level alone at `be919941d`, cdpack with `shell.fth`) and `assets/wf_args.txt` (`--frame-profile` added) swapped by `scripts/swap-apk-assets.py`; probe `~/tmp/wf-apk-frozen/probe-monastery-r2flags.apk`, sha256 `0a9efc62…`. Two 100 s `check` jobs, started at the baselines' lap phase (≡ 05:34:00Z mod 300 s); the first waited behind another job, so it began 16 s late in the lap, and the second covers lap 4:19 to 1:04, views the baselines do not have. Flag colours left at the default (Traditional); another set was not measured, since the coordinator cannot change an in‑level setting.

| Run (job) | CPU ms a frame: median of the windows' p50 (p95) | triangles drawn | app PSS | frames a 5 s window |
|---|---|---|---|---|
| Before both changes (`J‑1858d75a130f`, recorded) | 13.88 (15.38) | 18 188 | 107.2 MB | 150–223 |
| Round 1 + coats + head (`J‑88d92241949a`, recorded) | 14.02 (15.62) | 18 200 | 104.7 MB | 125–210 |
| **Round 2**, lap 0:16–2:02 (`J‑62c42574d4d9`) | **14.09 (15.61)** | 18 238 | 94.8 MB | 150–208 |
| **Round 2**, lap 4:19–1:04 (`J‑94b8e906391a`) | 14.90 (16.31), worst window 21.7 | 21 348 | 108.0 MB | 155–206 |
| Round 2 against Before, 33 windows paired within 2 s of lap phase | **+0.30 ms (+0.48)**; paired 13.86 → 14.19 (15.34 → 15.68) | +82 | | |
| Round 2 against Round 1, 32 paired windows | **+0.07 ms (−0.06)** | +90 | | |

Round 2 costs nothing measurable over round 1 and about 0.3 ms over the level before the coats and flags. It stays under the German village's 19.6 ms CPU and 156 MB; the frame counts a window are in the baselines' range. The higher numbers of `J‑94b8e906391a` come from the end of the lap, which neither baseline covers (earlier runs' worst windows were 18.0 to 23.6 ms too). cast1 was restored afterwards to the gompa10 APK (`J‑896e0f37741d`, installed sha256 `25759c26…`), Clock still `monastery_village`.

## Mockups

Two live mockups.

- [`flag-layout.html`](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html), generated by [`build_mockup.py`](2026-12-03-prayer-flag-jitter-and-texture/build_mockup.py) with the real encoded `flags.tga` and palette tables inlined (the page decodes the indices as the engine's shader does, holes and all): one string in each state, each gap labelled as a share of the narrower flag (green within the cap, red over it), the fifteen designs with the hovered flag's design outlined, and the colour sets; `?cap=.12` shows the comparison cap.
- [`settings-flag-colours.html`](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.html): the Flag colours row in the Level Settings form (replica), beside the engine's frame in the applied set; states Default, Pending change, Applied, Phone (narrow) and Error.

| Grid (before) | Jitter, cap 20 % (ships) | Jitter, cap 12 % (comparison) |
|---|---|---|
| [![Grid state](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Jitter, cap 20 %](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Jitter, cap 12 %](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-jitter-12.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) |

| Print, table 0 (Traditional) | Print, table 1 (Sun‑faded) | Level Settings: Flag colours |
|---|---|---|
| [![Printed, torn, table 0](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Printed, table 1](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-sun-faded.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Settings form](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.png)](2026-12-03-prayer-flag-jitter-and-texture/settings-flag-colours.html) |

## Verification

Round 2, run 2026‑12‑03 on the tree rebased on the yak coats (`b0df8f2be`) plus this work. (Round 1's results, on `ce3cdb8c1`: 17 passed and 1 skipped, VM 0 mismatches, the same selftest and clearance.)

1. `python3 -m pytest -q tests/test_monastery_village.py tests/test_monastery_yak_coats.py` in the Linux container: the flag tests (seeded and reproducible; every gap between 4 % and 20 % of the narrower flag at the cord and at the tip; on the cord; the grid variant identical to the old layout; each printed flag on its own design and colour bank; the colour sets; the engine facts, now with the indexed alpha; the texture's exact encoding with holes only along the bottom, 2 % to 12 % deep; the cooked atlas), the settings fields with Flag colours, the OAD regenerated from the OAS, and the yak coats' tests.

    ```
    ...........................                                              [100%]
    27 passed in 349.49s (0:05:49)
    ```
    PASS (no skips: `prep` is built in this tree now, so the OAD test runs). Regression guards: round 1's flags break the gap test's 20 % bound (their widest gap is 73 % of a flag, `gap_histogram.py`), and the old grid fails its "not a grid" check (every gap the same, shown in round 1).

2. `python3 tests/verify_monastery_village_forth.py` in the Linux container: 0 mismatches.

    ```
    4335 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    ```
    PASS (the director does not read Flag colours; it is renderer‑only).

3. `python3 wflevels/monastery_village/timeline.py` (the reference model's self‑test).

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```
    PASS

4. `bash wflevels/monastery_village/build.sh` in the Blender container: the Journey clearance passes and the level builds.

    ```
    Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 157 actors, 46168 town triangles
    ✓ built /src/wflevels/monastery_village.iff (5722112 bytes)
    ✓ built /src/wflevels/monastery_village-standalone.iff (5726208 bytes)
    ```
    PASS. A second build gives the same standalone byte for byte (`cmp`: no output). `settings-capabilities.json` now carries "Flag colours" (id 133, Traditional … Deep dye). `GOMPA_FLAGS=grid` still rebuilds the pre‑2026‑12‑03 flags exactly (the grid test).

5. Engine frames of the textured level in the Linux container (`capture.py`): the flags show the print, the colours and the jitter, and nothing else in the scene changed.

    The Release engine of this push (`scripts/build-wf-game-container.sh`), the final level: Report 2's frames and the Flag colours table. Each set's run logs its table (`INDEXED_PALETTE selection=1` … `=4`, twice each), none stops. PASS

6. Render this plan with `md-to-html.sh`: no `mermaid.ink render failed` warnings.

    ```
    /home/will/tmp/2026-12-03-prayer-flag-jitter-and-texture.html (24973 KB)
    ```
    No warnings; 4 rendered Mermaid SVGs for the plan's 4 diagrams. PASS

## Open

- **Devices.** The Flag colours field and the tatters' cut need the engine in this push (and the yak coats' indexed alpha): a new Clocks APK, which the coordinator deploys. Not installed here.
- ~~**cast1 cost.**~~ Measured 2026‑12‑03 on a one‑level probe: +0.30 ms against the level before the coats, +0.07 ms against round 1 (see "Cost on cast1 (round 2)").
