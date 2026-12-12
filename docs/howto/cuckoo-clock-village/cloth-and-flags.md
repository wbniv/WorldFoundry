# Cloth on strings: prayer flags, papel picado, bunting

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for anything that hangs from a cord and flutters: prayer flags, papel picado, bunting, pennants, washing. Its attached resources are in [`cloth/`](cloth/) ([README](cloth/README.md)); a plan copies or imports them rather than linking to older plans.

**Use it when** a village plan has more than a handful of hanging cloths, or any cloth that moves. A single banner on a pole is an ordinary pivoted actor and does not need it.

## The standard

1. **One coarse mesh per string, moved by the engine's fin deformer. Never one actor per flag.** A string is one actor, one mesh, one material and one `fin-deform` call a frame.
2. **Coarse means 1 × 2 quads a cloth** (6 vertices, 4 triangles) **and one triangle a pennant** (3 vertices). The deformer's cost follows the vertex count.
3. **The mesh's one UV belongs to the deformer:** `v` is 0 on the cord and 1 at the tip; `u` is the place along the string, or (printed) the design the piece shows.
4. **Spacing is organic, not sloppy:** every gap between neighbours, at the cord and at the tip, lies between 4 % and 30 % of the narrower piece's width; sizes vary ±6 % and lean ±3°; seeded, so every build gives the same strings.
5. **The flutter is a function of the clock:** phase from seconds since the hour, amplitude raised during the show ([the wave](#4-the-wave-in-the-director)).
6. **A live On/Off setting** hides the strings and stops their deformer calls, so their cost can be measured on its own.
7. **Every string and its flutter clear** what they hang near: roofs, portals, performers, the dial and the Journey camera.

### What it costs on cast1

| What was measured | How | Result |
|---|---|---|
| 240 flags (10 strings of rectangles, 2 of pennants), five ways | Spike: five standalones in one bundle on cast1, 35 s each, `--frame-profile`; medians of 300-frame windows, CPU ms a frame, the first window dropped | Static strings 1.28 ms (p50). **Deformed strings, 1 × 2 quads: 1.61 ms, +0.33 ms over static.** Deformed, 3 × 2 quads: 3.09 ms (+1.81). One actor per 5 flags: 3.15 ms (+1.87). **One actor per flag: 11.13 ms (+9.85)**, mostly in rendering. |
| Printed, torn flags against flat ones, in the finished Gompa level (229 prayer flags, washing, bunting) | One-level probe APK on cast1, two 100 s `check` jobs with `--frame-profile`, 5 s windows paired by lap phase with recorded baselines | Printed and torn against the first, flat jittered flags: **+0.07 ms** (32 paired windows). Against the level before both the flags and the yak coats changed: +0.30 ms (33 windows). |
| Flags off against flags on, whole Gompa level | Fixed-view isolation run on cast1 with the Prayer flags setting | **No clean figure:** the full-scene baseline of that run was lost from the log buffer. |

**Not measured, so assumed or open:** GPU time and the real frame rate (the spike measured CPU only, with nothing else in the scene and the flags small on screen and facing the camera); the fragment cost of large holes (Gompa's tears are at most 12 % of a piece; a papel picado sheet is about 29 % hole, and on a tiled mobile GPU a `discard` can cost early depth rejection); a string close to the camera; a turned actor (below). A village with different sizes or counts scales the spike's +0.33 ms by vertex count as an **estimate**, and measures its own strings A/B/A with the On/Off setting.

## How it works

```mermaid
flowchart LR
    B["cloth_strings.build_string<br/>cord, sag, pieces, UVs"] --> G["generator (bpy)<br/>one mesh + one UV layer a string"]
    X["strip texture<br/>N designs, holes black"] --> G
    G --> E["exporter + textile<br/>wf_double_sided, wf_prelit,<br/>wf_alpha_cutout"]
    T["timeline.py<br/>add_wave: phase, amplitude"] --> D["director Forth<br/>phase amp .03 1 actor fin-deform"]
    E --> R["engine: FinDeformer<br/>binds rest pose once,<br/>poses vertices each call"]
    D --> R
    R --> F["frame"]
```

**The engine side, from the source.** `fin-deform ( phase amplitude sweep spread actor -- )` ([scripting_zforth.cc](../../../engine/stubs/scripting_zforth.cc)) calls the actor's `FinDeformer` ([mesh_deformer.cc](../../../wfsource/source/renderassets/mesh_deformer.cc), weights in [fin_deform.h](../../../wfsource/source/renderassets/fin_deform.h)):

- At bind, every vertex keeps its rest position; the vertices with `v = 0` are each piece's roots, matched to the other rows by equal `u`.
- Each call takes `phase` mod 1 as one cycle, clamps `amplitude` to 0 … 0.25, `sweep` to ±0.15 and `spread` to 0.55 … 1.1, and moves every vertex from its rest pose (never from the last pose). The weight is `v²`: the cord does not move and the tip moves most.
- **The ripple is along the mesh's own Y**; X sweeps back by `weight × sweep` and spreads about the root; Z curls by a quarter of the amplitude. The wave is delayed by `2.4·v + 3π·u` radians, so it runs down each piece and along the string.
- Every village so far passes `sweep` 0.03 and `spread` 1 ([clockexpr.py](../../../wflevels/clock_common/clockexpr.py) `Program.fin`).

The fin deformer is a Forth word on the mesh-deformer path, not a DFRM chunk: nothing is authored in the level file but the mesh and its UV. [level-building.md](../../level-building.md) does not describe it yet; this page and the source are the reference.

## The recipe

### 1. The strings

Write each string's anchors and sag in the plan's `layout_data.py`, then build it with [`cloth_strings.build_string`](cloth/cloth_strings.py):

```python
import cloth_strings as S
s = S.build_string('String0', a, b, sag, shape='cloth', width=.52, height=.56,
                   seed='20261212:cloth:0', designs=8, design_offset=0)
```

- `a`, `b` are the anchors in metres (WF axes), `sag` the drop at the middle (a parabola).
- `shape` is `'cloth'` (square or oblong) or `'pennant'` (triangle, tip at the middle).
- `seed` is `'<village seed>:<kind>:<string index>'`; never reuse one across strings.
- The piece count defaults to `round(length / (width × (1 + (gap_min + gap_max) / 2)))`, about `width × 1.17` a piece at the 30 % cap.
- `S.gap_problems(s)` must return `[]`; `S.counts(strings)` gives actors, pieces, vertices and triangles for the budget table.

### 2. The mesh in Blender

One mesh per string, made from `s.vertices` and `s.faces`, and **one UV layer** from `s.uvs` (per vertex; copy it to every loop). Gompa authors the vertices in world space and places the actor at the origin. The material is `wf_double_sided` and `wf_prelit`, plus `wf_alpha_cutout` when the strip has holes. Each string's actor takes the visibility mailbox of its On/Off setting; a line strung between two houses takes the cell of the later house, so it follows the Houses count.

**Mind the axis.** The ripple is along the mesh's Y. A world-space mesh with the actor at the origin therefore flutters along world Y whatever direction its cord runs: right for a string across the view, wrong for one running front to back (it would ripple along its own length). For such a string, author it along local X and turn the actor to the string's heading. That has **not been tried in this project**: check it in an engine capture before relying on it.

### 3. The strip texture

See [Texture and UV rules](#texture-and-uv-rules). Holes are black texels; the strip is one row of designs, each the full height.

### 4. The wave in the director

Add the wave to the village's `timeline.py` with [`cloth_strings.add_wave`](cloth/cloth_strings.py), inside the setting's switch, so Off also stops the deformer calls:

```python
with P.when(prop(None, 'Prayer flags', 1) > .5):
    S.add_wave(P, [f'String{i}' for i in range(n)], wind=t, envelope=gust)
```

The emitted Forth is `phase amplitude .03 1 actor fin-deform`, one call a string a frame. Gompa's numbers, which a new village starts from:

| | Prayer strings | Washing | Pennants |
|---|---|---|---|
| Phase | `wind × 0.9 + 0.19 × i` | `wind × 1.1 + 0.3 × i` | `wind × 1.1 + 0.3 × i` |
| Amplitude between shows | 0.16 | 0.22 | 0.14 |
| Added during the show | `+ 0.10 × envelope` | `+ 0.10 × envelope` | `+ 0.10 × envelope` |

**The wind time.** The standard is a pure function of the clock (HOWTO T2): `wind` is `t`, the seconds since the hour, so a start mid-show, a resume or a clock jump shows the right pose at once, and the 3600 s period keeps the float phase precise. Gompa departs from this for its **Flag flapping speed** slider (0 to 200 %, default 100): its director accumulates `wind` each frame from the engine's `DELTA_TIME` (mailbox 1907), clamped to 0 … 0.2 s, times the slider, modulo 3600 ([director.py](../../../wflevels/monastery_village/director.py), `mg-wind-step`), so changing the speed does not jump the cloth. A village that wants a speed slider takes that mechanism and says in its plan that it departs from T2.

**The wave and the show.** The cloth gusts while the hour's show runs: Gompa's envelope rises over 2 s, holds to 20 s and falls over 3 s ([`hour_envelope`](cloth/cloth_strings.py)). The envelope is a pure function of seconds into the show. A village may tie it to its own performance instead (Marigold Plaza proposes amplitude rising with the lead performer's nearness to each string, the wave travelling the way she walks); that is a proposal, not yet built.

### 5. The settings

| Setting | Type | What it does | Status |
|---|---|---|---|
| **<Cloth> On/Off** (Gompa: *Prayer flags*) | live checkbox, default On | Hides the strings (visibility cell) and skips their `fin-deform` calls | Standard: every cloth effect has one |
| **Flapping speed** | live slider 0 to 200 %, default 100 | Scales the accumulated wind time; 0 stops the cloth | Optional; departs from T2 |
| **Colours** (Gompa: *Flag colours*) | live radio buttons | Selects the indexed palette table; renderer only, the director never reads it | Optional; needs the indexed strip and the settings holder's `update()` |

The fields go on the village's settings holder (pre-approved; [recipe](../../level-building.md#adding-a-settings-object-to-a-level)). A live spacing slider is **not** standard: Gompa built one and removed it to cut per-frame work, and bakes its spacing instead. Its own cost was not measured separately.

## Spacing: what goes wrong and the rule

Pieces on a fixed pitch read as a ruler. Random shifts without an upper bound let gaps open: an uncapped least-squares spacing with only a minimum gap let some gaps reach 73 % of a flag width. Clipping wide gaps afterwards leaves the string too long or short for its cord, and placing pieces left to right from what the previous one left free makes every piece drift one way.

**The rule** ([`place_pieces`](cloth/cloth_strings.py)):

1. Each piece draws its width and height (±6 %) and its lean (±3°, the tip moving along the cord). Neighbours' leans stay within 35 % of the gap range of each other, so a leaning pair keeps its tips inside the bounds.
2. Each gap's bounds are 4 % and the cap (30 %) of the narrower neighbour's width, narrowed where the pair lean towards or away from each other, so the gap at the tip obeys them too.
3. Each gap draws its place inside its bounds; one shared shift, found by bisection, makes the gaps fill the cord exactly, with half a mean gap of bare cord at each end. Every gap is inside its bounds by construction.

The cap is a look: 12 % nearly evens the gaps out, 20 % was approved first, and Gompa bakes **30 %** (Will's fixed fallback). Gompa still counts its flags with the 20 % mean gap (`× 1.12`), so its strings run a little tighter than the 30 % cap allows; the shared builder counts with the cap it is given unless `count` is passed.

## Texture and UV rules

![The worked example: front elevation at rest and posed, the top view of the flutter, the strip, and each cloth's u range on its design](cloth/example-string.png)

The [worked example](cloth/example_string.py): eight cloths on a 4.8 m cord, each on its own column of an eight-design strip (stand-in colours, not art).

1. **One strip, one row of designs, each the full height.** The top of the image is the cord, the bottom the tip. `v` cannot choose a row, because the deformer owns it. A grid of designs (say 4 × 2) must be re-cut into one row before use.
2. **The design is chosen by `u`.** The renderer drops the whole part of each triangle's smallest `u` before it maps into the atlas (`Material::InitPrimitive`), so piece *f* with `u = (f + offset + t) / N`, `t` from 0.06 to 0.94, shows design `(f + offset) mod N` and never crosses into the next ([`printed_u`](cloth/cloth_strings.py)). With mirroring, every other round of designs is flipped, so a design repeats only every 2*N* pieces.
3. **Fewer designs, more twist.** The wave advances 3π/*N* radians a piece, and a piece's two edges are 3π × 0.88/*N* apart, so it twists as the wave crosses it: 0.55 rad with Gompa's 15 designs, which was reviewed and accepted; about 1.04 rad with 8 designs, which has **not** been reviewed in the engine. The ripple's wavelength is 2*N*/3 pieces (10 flags for Gompa). A flat string (`u` the place along the cord) has a wavelength of two-thirds of the string.
4. **Column size.** Gompa: 512 × 128, 15 designs of 34 texels across. Marigold Plaza plans 1024 × 128 for 8 designs (128 × 128 each) and 512 × 128 for a three-panel pennant strip. Keep at least 8 texels a design ([`strip_problems`](cloth/cloth_texture.py)).
5. **Holes are black.** A pure black texel (0, 0, 0) becomes the zero texel in the cook and is discarded under `wf_alpha_cutout`; every other texel must stay off pure black. Texture alpha alone does not cut holes ([level-building.md](../../level-building.md#materials-and-cast1-performance)). The Metal backend has no texture-alpha cutout, so on iOS and macOS the holes draw solid.
6. **Torn edges** go on the bottom edge only, 2 % to 12 % of the height, each design its own ([`tatters`](cloth/cloth_texture.py)); the cord band at the top stays whole.
7. **Several colourways from one strip** (prayer flags): store palette indices (TEXTURE_INDEXED: index *i* as red `(i >> 3) << 3`, green `(i & 7) << 3`, blue 8; [`encode`](cloth/cloth_texture.py)), give each colour family a bank of levels from ink to cloth, design *j* printed in bank *j* mod *B*, and one DPLT table per colour set ([`ramp_bank`, `table`, `dplt`](cloth/cloth_texture.py)). One table is active per level and is shared by every indexed material, so split the 256 indices with any other indexed user (Gompa: yak coats 0 to 127, flags 128 to 255). Indexed sampling is nearest. Rules in [level-building.md, "Indexed palettes"](../../level-building.md#indexed-palettes-texture_indexed).
8. **Every hanging thing gets textured cloth**, readable from both sides: flat-coloured pennants were rejected in review. Washing is laundry, not a prayer flag, and has a cloth look of its own.

**The texture review's checks**, for every strand at close and normal distances: no missing textures or blank faces, no UV stretching, no palette errors, both sides drawn, holes only where the strip has them, and each kind of strand (prayer flags, pennants, washing) with the cloth meant for it.

## Shapes

Mix them, as real places do: square or oblong cloths on strings (prayer flags, papel picado), triangular pennants as bunting and on poles, oblong washing. A seasonal set may swap a string's shape (Marigold Plaza's Independence pennants), as long as the swap is a pure function of the date.

## Placement

- **Out of the held view.** No string crosses between the front eye and the dial or the performers' bays; the layout checks' "nothing in front of the dial" covers the dial, and the plan's drawings show the strings.
- **Over the performers, not into them.** Gompa keeps the courtyard string's lowest flag 2.2 m above the court and both its anchors more than 2.4 m behind the dance's centre (in Y), checked by a test; Marigold Plaza proposes 0.3 m over the performers' heads.
- **Clear of roofs, portals and the camera, flutter included.** Hang each piece its height plus 0.25 m of flutter below the sagging cord and check the cord and that lowest point against every solid ([`clearance_problems`](cloth/cloth_strings.py), with a `solid_at` from the village's layout), and keep about 0.6 m from the Journey camera's segments (Marigold Plaza's figure). A Gompa bridge string once ran through two portal roofs; the check is what prevents it.
- **Anchors on something.** Each end ties to a pole, roof or pinnacle that exists in the level, and a line between two houses follows the Houses count.
- **Strings follow the setting's switch,** never the Houses slider unless they hang from houses.

## Verification

1. **Geometry tests** (plain Python, the Linux container): every gap within bounds at the cord and the tip, reproducible strings, cloth 1 × 2 quads and pennants one triangle, each printed piece on its own design, every string clear of solids with flutter. [`test_cloth.py`](cloth/test_cloth.py) is the pattern; it also checks that the engine source still says what this page says.
2. **The VM test.** Run the director in the real zForth VM against `timeline.py`, as Gompa's [verify_monastery_village_forth.py](../../../tests/verify_monastery_village_forth.py) does. The shared VM host ([verify_minute_machine_forth.py](../../../tests/verify_minute_machine_forth.py), which every clock's verifier extends) binds `fin-deform` to the engine's syscall and records its four arguments as `F actor phase amplitude sweep spread` lines, which `Host.frame` keys `(actor, "fin")` (since 2026‑12‑12; before that Gompa's harness dropped them). Compare them with the reference's `fin_phase` and `fin_amp`, as Gompa's verifier does: the amplitude directly, the phase mod 1, and on an accumulated wind time against the director's own accumulator cell, not the clock seconds. [test_clockexpr_tables.py](../../../tests/test_clockexpr_tables.py) checks a `P.fin` statement the same way.
3. **The cost, A/B/A on cast1:** On, Off, On with the same camera and other settings, frame time, triangles and draws, a sustained run. Report the windows, not one number.
4. **Capture checklist** (desktop engine under Xvfb, then cast1): the Still view and a Journey keyframe at a frozen clock; a close shot of each kind of strand; the hour gust; each Colours set; the setting Off; one string from both sides; dusk.

## Pitfalls

- **One actor per piece** costs about 10 ms a frame for 240 pieces on cast1. Pivoted segments cost as much as a fine deformed mesh and swing stiffly.
- **A finer mesh** (3 × 2 quads) cost about five times the coarse one's motion.
- **`v` is not free:** using it to choose a texture row breaks the deformer's weight.
- **A string running front to back** flutters along its own length unless it is authored along local X and turned. Measured on the desktop engine (Marigold Plaza's Phase 0 spike): authored along local X and turned a quarter turn, the sheets flutter across the cord (tips move 0.160 m across at amplitude 0.16, 0.030 m along it); the engine does apply the actor's yaw to a deformed mesh. The cast1 cost of a turned string is not yet measured.
- **Pure black in the art** becomes a hole on a cutout material; keep the art off (0, 0, 0).
- **The mip-safe page path** in textile (`make_black_opaque` in [mipmap.rs](../../../wftools/textile-rs/src/mipmap.rs)) turns zero texels into opaque black. **A cutout strip does not keep its holes on a mip-safe page** (measured in a scratch cook: 44,819 zero texels became opaque black, the strip's holes and its gutter), and the modern backend never samples mips for alpha-cutout materials, so keep cutout maps off `MIPMAP_TEXTURES`. Resize every black-keyed cutout map with **nearest** sampling, not a filtered resize: a filtered resize to 1024 × 128 kept only 19.9 % of the 29 % hole texels keyed and left about 9 % dark texels that draw as black fringes.
- **Phase from seconds since midnight** loses precision in a 32-bit float; use seconds since the hour (or wrap an accumulator at 3600, as Gompa does).

## Open items

- GPU cost of deformed strings, and the fragment cost of large holes (papel picado at about 29 %).
- A turned actor on cast1: the cost of a string authored along local X and rotated (the desktop result is above).
- The twist of a printed piece with fewer designs (8 or fewer).
- Gompa's washing still uses flat colours; the review asked for a cloth look of its own.
- A section on the fin deformer in [level-building.md](../../level-building.md).

---

Provenance: the prayer-flag spike (`docs/investigations/2026-12-02-prayer-flag-spike.md`), the flag jitter and texture plan (`docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md`), the Gompa texture review (`docs/plans/2026-12-05-gompa-texture-review-and-flags.md`), the Cloudgate Gompa plan, and the papel picado section of the Marigold Plaza plan; the code is Cloudgate Gompa's `flags.py`, `flagtex.py`, `timeline.py` and `director.py`. Since 2026‑12‑12 Gompa's `flags.py` and `flagtex.py` call the module (its standalone level rebuilt byte-identical), and Marigold Plaza's spikes import it.
