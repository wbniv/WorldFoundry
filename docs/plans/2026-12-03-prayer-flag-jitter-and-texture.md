# Cloudgate Gompa: prayer flags off the grid, then printed

**2026‑12‑03.** Will: "i actually want the opposite of fixed, snap grids (that's what you already implemented). instead, i want each [flag] shifted a bit left or right; that should make the scene look more realistic. i want you to generate a report showing the difference in the flags. show close and long shots so that we can see the differences well. then i want you to apply a texture (using 1 texture and multiple palettes, like we did for discus) and then a whole second set of screenshots for comparison."

TODO: the Cloudgate Gompa item's follow‑up "Prayer flags off the grid, then printed" in [TODO.md](../../TODO.md). Parent plan: [2026‑12‑02 Himalayan monastery](2026-12-02-himalayan-monastery-cuckoo-village.md); the flag mesh recipe comes from the [prayer‑flag spike](../investigations/2026-12-02-prayer-flag-spike.md).

**Status:** built 2026‑12‑03 and pushed to `2026-new-level`; report below. Waiting on Will: the colour‑set selector (engine + APK), and any device install. Built on top of the yak head and fur and planted‑hoof work (rebased before the final build); the report renders were made on the tree before that rebase (`2197f72b2`), so the yaks in them are the earlier ones.

## Where the flags are today

`generate.py` builds six prayer‑flag strings (218 flags) and three washing and bunting lines (24 pieces). Each string is one actor and one coarse mesh: every flag is 1 × 2 quads, hung at a fixed pitch along a sagging cord, `u0 = (f + .08 + ci·.84) / count`. Every flag has the same width and height, and the gaps are all the same, about 10 cm. Colour comes from five flat prelit materials, in strict rotation. The engine's fin deformer ripples each string from the mesh's single UV channel: `u` is the place along the string, `v` is 0 on the cord and 1 at the tip.

## Part 1: jitter

Each flag moves a little along its cord, left or right, from its grid place; it also varies a little in size and leans a little off vertical. All of it is seeded, so every build gives the same strings.

| Parameter | Value | Why |
|---|---|---|
| Shift along the cord | uniform, up to ±25 % of the pitch (±15 cm) | Will's "a bit left or right"; reads at the front camera's distance |
| Width, height | ±6 % each | hand‑cut cloth |
| Lean | ±3° off vertical, the tip moving along the cord | flags pulled by their neighbours |
| Minimum gap | 3 cm at the cord and at the tip | never overlapping neighbours |
| Seed | `20261203`, then the string's kind and index | reproducible; a different seed per string |

**The no‑overlap rule, by construction.** Each flag first draws its width, height, lean and a target shift. Then one least‑squares solve moves the flags as little as possible so that every neighbour pair keeps 3 cm clear at the cord and at the tip, and the end flags stay on the cord. The constraints are a minimum spacing between consecutive centres, so the solve is an isotonic regression (pool adjacent violators): exact, deterministic, and unbiased, since a crowded pair parts equally. The flags are 84 % of the pitch wide, so the free play between two flags is only about 7 cm: wherever two targets crowd, the pair bunches at the 3 cm minimum and a wider gap opens nearby. That is what real strings do. If the leans ever made the string too long for its cord, they would be halved, then dropped; on the six strings they never are. The same code places the washing and the bunting.

**Rejected:** placing flags left to right, each drawing its shift from what the previous flag left free. It needs no solver, but it pushes almost every flag right of its grid place (the mean shift came out at +16 % of the pitch) and squeezes the last flags against the end of the cord.

On the built strings the shifts reach ±24 % of the pitch (standard deviation 10 %), 23 % of the gaps sit at the 3 cm minimum and the widest is 35 cm, where the old gaps were all 6 to 10 cm (the horizontal gap is smaller on the steep strings).

```mermaid
flowchart LR
    S["String i<br/>ends, sag, count"] --> R["Random(seed:kind:i)"]
    R --> D["each flag draws<br/>width, height, lean, target shift ±25 %"]
    D --> C["least spacing between neighbours:<br/>3 cm at the cord and at the tip,<br/>widths and leans included"]
    C --> I["isotonic regression:<br/>the fewest metres of movement<br/>that meet every spacing"]
    I --> E["clamp to the cord"]
    E -->|too long| H["halve the leans, then drop them"]
    H --> C
    E --> M["mesh: 6 vertices a flag<br/>UV for the fin deformer"]
```

```mermaid
flowchart LR
    subgraph Before["Before: one pitch, one gap"]
        direction LR
        a0[flag] ---|10 cm| a1[flag] ---|10 cm| a2[flag] ---|10 cm| a3[flag] ---|10 cm| a4[flag]
    end
    subgraph After["After: each flag shifted, sized and leaning on its own"]
        direction LR
        b0[flag] ---|4 cm| b1["flag, leans 2°"] ---|21 cm| b2[flag, 5 % wider] ---|3 cm| b3[flag] ---|14 cm| b4["flag, leans −3°"]
    end
    Before --> After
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
| Choosing a table | a settings actor calls `wfpalette::active().select()` (`discussettings.cc`, `corollagaugesettings.cc`) | MonasterySettings has no such field yet; see Open |

**Five colours at once from one table.** One string shows blue, white, red, green and yellow together, and only one table is active, so the colours are **banked inside the one image**: the 256 indices hold five banks of 24 levels, bank *b* for colour family *b*, level 0 the darkest ink and level 23 the brightest cloth. The table is shared with the yak coat sheet ([yak coats plan](2026-12-03-gompa-yak-coats.md), agreed with that session): **indices 0 to 127 are the yak coats', 128 to 255 the flags'** (the flags use 128 to 247), and once both are in, table = coat × flag sets + flag set. Until the yak coats land, the yak half of each table is black and unused. Corolla Gauge banks its two petal images the same way (offsets 0 and 128 in one table). A **palette is then a whole colour set**: every bank's ramp from ink to cloth in that set's dyes.

| Table | Colour set |
|---|---|
| 0 | **Traditional** (what the level shows): the level's flag colours |
| 1 | Sun‑faded: 35 % towards undyed cotton |
| 2 | Pastel: 55 % towards a pale cream |
| 3 | Weathered: 45 % towards undyed cotton, and darker |
| 4 | Deep dye: more saturated, a little darker |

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

### Budgets

- **VRAM:** no new page. Room0 is 1024 × 1024 and held the yak sheet (1024 × 512) and the atlas (512 × 512); `flags.tga` (512 × 128) takes a quarter of the free corner. The palette tables add 3.8 KB to the level.
- **cast1 CPU:** unchanged vertex and triangle counts (6 vertices and 4 triangles a flag), no new actors, and each string drops from five materials to one. The extra GPU work is one texture fetch and one table fetch per flag fragment. Will asked for no device installs before he has seen the report, so cast1 is not re‑measured; that stays open below.

## Report 1: jitter

**How the shots were made.** Two sources, same camera and same frame in every pair:

- **Cycles stills** (CPU, 40 samples, denoised, 1280 × 720, cut to 720 × 405 here) of the scene `generate.py` builds, with every string posed by a Python copy of the engine's fin deformer at the clock 10:20:30 (the same pose for every variant). [`render_flags.py`](2026-12-03-prayer-flag-jitter-and-texture/render_flags.py) runs in the Blender container with `GOMPA_FLAGS` set to the variant; it flips `v` for Blender, since the level's images are authored for the engine's top‑down `v`. Cycles can stand anywhere, so **all the close shots come from Cycles**. Lighting is a sun and a sky colour; the engine's flags are prelit, so Cycles shades them more than the engine does.
- **Engine frames** (`capture.py`, the real `wf_game` in the Linux container under Xvfb with Mesa llvmpipe, clock frozen) of the three built standalone levels. The engine's camera only goes where the director takes it, so these are the Still view (long) and the Journey's closest pass to a string (mid). **These are what the level really looks like**, and they confirm the texture and the jitter survive the export and the engine's own deformer.

Click any image for the full size. [`compose_report.py`](2026-12-03-prayer-flag-jitter-and-texture/compose_report.py) cuts them from the renders.

### Cycles

| Shot | Before: grid | After: jitter |
|---|---|---|
| Long: the front view, the whole monastery | [![Long: the front view, the whole monastery, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/front-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-grid.png) | [![Long: the front view, the whole monastery, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png) |
| Long, 2× crop on the strings | [![Long, 2× crop on the strings, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png) | [![Long, 2× crop on the strings, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) |
| Long: the Journey stop over the bridge | [![Long: the Journey stop over the bridge, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-grid.png) | [![Long: the Journey stop over the bridge, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png) |
| Long, crop on strings 3 and 5 | [![Long, crop on strings 3 and 5, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png) | [![Long, crop on strings 3 and 5, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png) |
| Mid: string 0 down from the tower | [![Mid: string 0 down from the tower, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/tower-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-grid.png) | [![Mid: string 0 down from the tower, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png) |
| Mid, crop | [![Mid, crop, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-grid.png) | [![Mid, crop, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png) |
| Close: the courtyard string, about 6 m | [![Close: the courtyard string, about 6 m, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png) | [![Close: the courtyard string, about 6 m, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) |
| Very close: a few flags, about 2 m | [![Very close: a few flags, about 2 m, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png) | [![Very close: a few flags, about 2 m, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) |

### Engine

| Shot | Before: grid | After: jitter |
|---|---|---|
| Engine, long: the Still view at 10:20:30 | [![Engine, long: the Still view at 10:20:30, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-grid.png) | [![Engine, long: the Still view at 10:20:30, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-jitter.png) |
| Engine, long, crop | [![Engine, long, crop, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png) | [![Engine, long, crop, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png) |
| Engine, mid: the Journey at 10:13:42, string 5 | [![Engine, mid: the Journey at 10:13:42, string 5, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-grid.png) | [![Engine, mid: the Journey at 10:13:42, string 5, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-jitter.png) |
| Engine, mid, crop | [![Engine, mid, crop, Before: grid](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png) | [![Engine, mid, crop, After: jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png) |

**What the pairs show.**
- **Close shots carry the difference.** In the courtyard and detail shots the grid's even rhythm (every gap about 10 cm, every flag the same size) gives way to pairs bunched at 3 cm, gaps opening to 20 to 30 cm, flags a little taller or shorter than their neighbours and a slight lean. That is the look Will asked for.
- **Mid shot:** on string 0 against the sky the irregular spacing reads clearly; the leans are too small to see at that distance.
- **Long shots:** at the front camera's distance a string is a dotted line a few pixels high, and the jitter shows only as uneven dots in the 2× crops. Nothing else in the frames changes.
- **Engine frames** agree with Cycles: the same strings, the same uneven spacing, the fin deformer working (the frozen clock poses both variants identically, since jitter does not change the flags' UVs beyond their new places).

## Report 2: texture

The same shots, the jittered strings before and after the print: one index texture, table 0 (Traditional).

### Cycles

| Shot | Jitter | Jitter + print |
|---|---|---|
| Long: the front view, the whole monastery | [![Long: the front view, the whole monastery, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-jitter.png) | [![Long: the front view, the whole monastery, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-printed.png) |
| Long, 2× crop on the strings | [![Long, 2× crop on the strings, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) | [![Long, 2× crop on the strings, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png) |
| Long: the Journey stop over the bridge | [![Long: the Journey stop over the bridge, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-jitter.png) | [![Long: the Journey stop over the bridge, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-printed.png) |
| Long, crop on strings 3 and 5 | [![Long, crop on strings 3 and 5, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png) | [![Long, crop on strings 3 and 5, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png) |
| Mid: string 0 down from the tower | [![Mid: string 0 down from the tower, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-jitter.png) | [![Mid: string 0 down from the tower, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-printed.png) |
| Mid, crop | [![Mid, crop, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-jitter.png) | [![Mid, crop, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/tower-zoom-printed.png) |
| Close: the courtyard string, about 6 m | [![Close: the courtyard string, about 6 m, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) | [![Close: the courtyard string, about 6 m, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png) |
| Very close: a few flags, about 2 m | [![Very close: a few flags, about 2 m, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) | [![Very close: a few flags, about 2 m, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png) |

### Engine

| Shot | Jitter | Jitter + print |
|---|---|---|
| Engine, long: the Still view at 10:20:30 | [![Engine, long: the Still view at 10:20:30, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-jitter.png) | [![Engine, long: the Still view at 10:20:30, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-printed.png) |
| Engine, long, crop | [![Engine, long, crop, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png) | [![Engine, long, crop, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png) |
| Engine, mid: the Journey at 10:13:42, string 5 | [![Engine, mid: the Journey at 10:13:42, string 5, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-jitter.png) | [![Engine, mid: the Journey at 10:13:42, string 5, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-printed.png) |
| Engine, mid, crop | [![Engine, mid, crop, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png) | [![Engine, mid, crop, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png) |

**What the pairs show.**
- **Close shots:** each flag now carries a print: the framed wind horse, rows of script, or the three jewels, in dark ink of its own colour, with a sleeve at the cord and a frayed hem. Neighbouring flags of one colour never repeat a print within three flags of that colour.
- **Long shots:** at a distance the print darkens the flags slightly and breaks up their flat colour; the strings read as cloth rather than plastic.
- **Engine:** the indexed path draws the print and the colours exactly as Cycles decodes them, and the per‑set test builds show the table recolouring every flag at once. In the Journey crop several printed flags are edge‑on to the high camera: the print's layout moves the ripple's phase along the string (0.2π a flag, see "What the strip costs"), so the frozen clock catches different flags mid‑swing than in the jittered build.
- **Colour sets:** Traditional is the level's palette; Sun‑faded and Weathered age the dyes; Pastel lightens them; Deep dye is richer. Only table 0 shows until a settings field selects others (Open).

### The colour sets (palette tables)

The level ships five tables; the engine shows table 0. To show the other sets in the engine without a settings field, each was put first in its own test build (`build-docker/sets.sh` in the work tree: the same level, the tables reordered); the Cycles close‑ups decode the same image through each table.

| Table | Engine, Still view, crop | Cycles, the courtyard string |
|---|---|---|
| 0 · Traditional | [![Engine, colour set Traditional](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set0-zoom.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set0-zoom.png) | [![Cycles, colour set Traditional](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set0.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set0.png) |
| 1 · Sun‑faded | [![Engine, colour set Sun‑faded](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set1-zoom.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set1-zoom.png) | [![Cycles, colour set Sun‑faded](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set1.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set1.png) |
| 2 · Pastel | [![Engine, colour set Pastel](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set2-zoom.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set2-zoom.png) | [![Cycles, colour set Pastel](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set2.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set2.png) |
| 3 · Weathered | [![Engine, colour set Weathered](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set3-zoom.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set3-zoom.png) | [![Cycles, colour set Weathered](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set3.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set3.png) |
| 4 · Deep dye | [![Engine, colour set Deep dye](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set4-zoom.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-set4-zoom.png) | [![Cycles, colour set Deep dye](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set4.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-set4.png) |

### All three side by side

| Shot | Grid (before) | Jitter | Jitter + print |
|---|---|---|---|
| Long, 2× crop on the strings | [![Long, 2× crop on the strings, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-grid.png) | [![Long, 2× crop on the strings, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-jitter.png) | [![Long, 2× crop on the strings, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/front-zoom-printed.png) |
| Long, crop on strings 3 and 5 | [![Long, crop on strings 3 and 5, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-grid.png) | [![Long, crop on strings 3 and 5, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-jitter.png) | [![Long, crop on strings 3 and 5, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/bridge-zoom-printed.png) |
| Close: the courtyard string, about 6 m | [![Close: the courtyard string, about 6 m, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-grid.png) | [![Close: the courtyard string, about 6 m, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-jitter.png) | [![Close: the courtyard string, about 6 m, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/courtyard-printed.png) |
| Very close: a few flags, about 2 m | [![Very close: a few flags, about 2 m, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-grid.png) | [![Very close: a few flags, about 2 m, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-jitter.png) | [![Very close: a few flags, about 2 m, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/detail-printed.png) |
| Engine, long, crop | [![Engine, long, crop, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-grid.png) | [![Engine, long, crop, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-jitter.png) | [![Engine, long, crop, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-20-30-still-zoom-printed.png) |
| Engine, mid, crop | [![Engine, mid, crop, Grid (before)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-grid.png) | [![Engine, mid, crop, Jitter](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-jitter.png) | [![Engine, mid, crop, Jitter + print](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png)](2026-12-03-prayer-flag-jitter-and-texture/report/engine-10-13-42-zoom-printed.png) |

## Mockups

One live mockup, [`flag-layout.html`](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html), generated by [`build_mockup.py`](2026-12-03-prayer-flag-jitter-and-texture/build_mockup.py) with the real encoded `flags.tga` and the real palette tables inlined; the page decodes the indices itself, as the engine's shader does. It shows one string in each state, the gap to the next flag in centimetres (red where a pair has bunched at the 3 cm minimum), the fifteen designs with the hovered flag's design outlined, and the colour sets: click one to recolour every flag. The seed buttons draw other strings.

| Grid (before) | Jitter | Jitter + print (Traditional) |
|---|---|---|
| [![Grid state: equal flags, equal gaps](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-grid.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Jitter state: shifted, sized and leaning flags with uneven gaps](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-jitter.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Printed state, table 0](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) |

| Jitter + print, table 1 (Sun‑faded) | Jitter + print, table 2 (Pastel) |
|---|---|
| [![Printed state, table 1](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-sun-faded.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) | [![Printed state, table 2](2026-12-03-prayer-flag-jitter-and-texture/flag-layout-pastel.png)](2026-12-03-prayer-flag-jitter-and-texture/flag-layout.html) |

## Verification

Run 2026‑12‑03 on the rebased tree (`ce3cdb8c1` plus this work), unless a step says otherwise.

1. `python3 -m pytest -q tests/test_monastery_village.py` in the Linux container: the flag layout tests (seeded and reproducible, within ±25 % of the pitch, never overlapping at cord or tip, on the cord, the grid variant identical to the old layout, the fin‑deformer UV rule) and the existing tests.

    ```
    SKIPPED [1] tests/test_monastery_village.py:145: build oas2oad and prep first
    17 passed, 1 skipped in 128.69s (0:02:08)
    ```
    PASS (the skip is the existing OAS‑to‑OAD test, which needs the `prep` tool this work tree has not built). The new tests include the cooked‑atlas check: all 128 rows of `flags.tga`'s indices found intact in Room0. Regression guard: the jitter test, pointed at the old grid layout, fails (`AssertionError(('String0', 0.0649, 0.0649))`: every gap the same).

2. `python3 tests/verify_monastery_village_forth.py` in the Linux container: 0 mismatches.

    ```
    4335 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    ```
    PASS

3. `python3 wflevels/monastery_village/timeline.py` (the reference model's self‑test).

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```
    PASS

4. `bash wflevels/monastery_village/build.sh` in the Blender container: the Journey clearance passes and the level builds.

    ```
    Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 157 actors, 46168 town triangles
    ✓ built /src/wflevels/monastery_village.iff (5713920 bytes)
    ✓ built /src/wflevels/monastery_village-standalone.iff (5718016 bytes)
    wflevels/monastery_village/flag-palettes.bin: 3848 bytes, sets Traditional, Sun-faded, Pastel, Weathered, Deep dye
    ```
    PASS. Also `GOMPA_FLAGS=grid bash wflevels/monastery_village/build.sh` gives a standalone byte‑identical to the committed one before this work (`cmp`: no output), on the original base and again after the rebase.

5. Engine frames of the textured level in the Linux container (`capture.py`): the flags show the print, the colours and the jitter, and nothing else in the scene changed.

    The engine frames in Report 2 and the colour‑set table; the final rebased level, run again at 10:20:30 (Still) and 10:13:42, starts, draws the printed flags and logs no `INDEXED_PALETTE` error. PASS

6. Render this plan with `md-to-html.sh`: no `mermaid.ink render failed` warnings.

    ```
    /home/will/tmp/2026-12-03-prayer-flag-jitter-and-texture.html (23189 KB)
    ```
    No warnings in the output; the page holds 4 rendered Mermaid SVGs for the plan's 4 diagrams and no parse errors. PASS

## Open

- **Choosing a colour set in the level.** The tables ship, table 0 shows. A "Flag colours" field on MonasterySettings needs the OAS field, the regenerated OAD and a `select()` call in a MonasterySettings actor, as Discus has: an engine change and a new APK, so it waits for Will.
- **cast1 cost.** Not measured: no device installs until Will has seen this report.
