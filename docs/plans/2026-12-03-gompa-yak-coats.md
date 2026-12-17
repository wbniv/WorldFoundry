# Gompa yak coats, the Discus way

**TODO:** "Gompa yak coats, the Discus way" (T4). Per-yak coats stay a separate, later item ("Gompa per-yak coats").

**Will, 2026‑12‑03:** "do it discus way and add per-yak option to TODO", and palette support is "what discus already does". So this reuses the Discus tank's indexed-palette path ([plan](2026-11-23-discus-palette-selector.md), commit `ce269fe7a`) rather than adding sheets, and changes the engine only where Cloudgate Gompa can't use it as it stands.

**Status:** built and verified on the desktop (2026‑12‑03), on top of the hour‑call walk‑out (`ce3cdb8c1`) and the printed prayer flags (`9b88e587f`). It ships with the 10 % bigger yak head Will approved the same day. Cast1: +0.33 ms CPU a frame, matched by lap phase (14.1 ms, ceiling 19.6 ms). **Deployed since (2026‑12‑17):** the coats (`7feac2888`) are in Cloudgate Gompa, which ships in the WF Clocks pack that TODO.md records as installed on cast1 2026‑12‑15; when this was written there was no APK beyond the cast1 probe.

## What it does

The yak sheet (`yaktex.py`, 1024 × 512) becomes **one indexed image**. A live, enumerated **Yak coat** setting in the level's own settings object picks the coat for the whole herd: **Black** (the default, the sheet as painted today), **Brown**, **Grey**, **Honey** and **White**. The coat changes at run time without reloading: the index image and the meshes stay fixed, and only the 256‑entry lookup table the renderer reads changes. The sheet keeps its full resolution.

## How the Discus path works, and what Gompa reuses

| Piece | Discus (`ce269fe7a`) | Gompa |
|---|---|---|
| Index image | `discus-index-rgb555.png`: index *i* as red `(i >> 3) << 3`, green `(i & 7) << 3`, blue 8, so textile‑rs's RGB555 cook keeps all 8 bits and no index becomes the zero (transparent) texel | `yak-index.png`, **same encoding** (`yak_coats.encoded_index_rgb`), an RGBA PNG so textile‑rs takes its RGB decoder path. The skirt's tip gaps are alpha 0, which cooks to the zero texel |
| Tables | `discus-palettes.bin`: DPLT v1 (`engine/indexed_palette.h`), up to 256 tables of 256 RGB888 entries | `monastery-palettes.bin` from `palettes.py`, **same format** |
| Attaching | `scripts/attach_indexed_palette.py` puts an `IPLT` locator in the standalone level's RAM sector; `Level::Level` loads it into `wfpalette::active()` | **same script and loader**, in `build.sh` after `build_level_binary.sh` |
| Material | exporter: `wf_indexed_palette` → `TEXTURE_INDEXED` (128) in `material.hp` | `Yak`, `Yak-fur` and `Yak-fur-cut` all set `wf_indexed_palette`; the cut one keeps `ALPHA_CUTOUT` |
| Renderer | GL/GLES `kFS`: `texelFetch` of the index (nearest), then `texelFetch` of a 256 × 1 table texture, uploaded only when the selection's revision changes; Metal the same | **same path**, plus two small changes (below): the cutout alpha, and baking indexed meshes |
| Choice | `DiscusSettings::update()` reads its `Palette` field and calls `wfpalette::active().select()` | `MonasterySettings::update()` reads the new `Yak coat` field and selects the table (the actor now updates; it rendered and updated nothing before) |
| Setting | `discussettings.oas`, `SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE` | one `TYPEENTRYINT32(Yak coat, …)` line in `monasterysettings.oas`; `.ht` from `regen-headers.sh`, `.oad` from `oas2oad`, `settings-capabilities.json` from `gen-settings-capabilities.py` (`build.sh`) |

### Engine change 1: cutout through an indexed texel

The Discus shader replaced the whole texel with the table's colour, alpha included, and the table is opaque. That's harmless for the fish, which have no cutout, but `Yak-fur-cut` would lose its holes: `texel.a < 0.5` would never be true, and the ragged lock tips would become black fringes. Now the shader keeps the index texel's own alpha:

```glsl
texel = vec4(texelFetch(u_index_palette, ivec2(hi * 8 + lo, 0), 0).rgb, index_texel.a);
```

A zero texel (a hole) has alpha 0 and is discarded under `ALPHA_CUTOUT`. Every other index has blue 8, so its alpha is 1. For opaque indexed materials (the Discus) nothing changes, because without the cutout the texel's alpha is never read. **Metal has no texture‑alpha cutout at all** (`backend_metal.mm` discards only for `use_tex == 4`); the yak fur already draws without holes on Apple, so this change doesn't widen that existing gap and doesn't close it either.

The rejected alternative: draw the holes black and let them read as dark gaps. The alpha cut is the reason the cut material exists (yak head and fur plan), so the hole has to survive.

## Bank layout: one table, two indexed users

The level has **one** active table (`wfpalette::active()`), shared by every `TEXTURE_INDEXED` material in it. The prayer flags (agent `ac51541d607273466`, [plan](2026-12-03-prayer-flag-jitter-and-texture.md)) are indexed too, so the 256 indices are split into **banks**, and each user indexes only its own:

| Bank | Indices | Owner | Contents |
|---|---|---|---|
| **Y** | 0–47 | yak coat | the fur's 48 colours |
| | 48–95 | reserved | reserved for per‑yak coats (a second sheet stored at +48); until then each table repeats the 48 fur colours here |
| | 96–127 | yak fixed | horn, hoof, blanket, brass, rope, eyes, eyelids: the same in every coat |
| **F** | 128–255 | prayer flags | `flags.flag_bank(set)`: 5 colour banks × 24 levels at 128–247, one bank per colour set (Traditional, Sun‑faded, Pastel, Weathered, Deep dye); 248–255 unused |

**Indices 48–95 are kept for per‑yak coats** (the TODO item "Gompa per‑yak coats"; not built). A second copy of the yak sheet that stores every fur index +48, for example a 512 × 256 sheet for the far herd, would let one table show those yaks in a second coat with no engine change: each table's 48–95 entries then hold that second coat, and the table count becomes first coat × second coat × flag sets (5 × 5 × 5 = 125, within DPLT's 256). Its cost is the second sheet's VRAM: 256 KB at 512 × 256 × 16 bits, which fits the 512 × 384 still free in Room0's corner beside the flags, or 1 MB for a full 1024 × 512 copy, which doesn't.

**Table number = coat × flag sets + flag set.** Each combination gets its own table. Bank Y's entries depend only on the coat and bank F's only on the flag set, so either setting can change without disturbing the other user's colours. With 5 coats and the flags' 5 sets that's 25 tables of 768 bytes (19 KB); DPLT allows 256 tables. `MonasterySettings::update()` takes the number of flag sets as the table count ÷ 5 coats, and stops loudly if the count isn't a multiple of 5. So whichever of the two changes lands first, the C++ needs no edit. Until a flag setting exists, flag set 0 is shown.

```mermaid
flowchart LR
    subgraph T["one DPLT table (256 RGB entries), table = coat × flagSets + flagSet"]
        direction LR
        Y0["0-47<br/>yak coat"] --- Y1["48-95<br/>reserved: per-yak coats"] --- Y2["96-127<br/>yak fixed"] --- F["128-255<br/>prayer flags"]
    end
    C["Yak coat setting<br/>(Black … Honey)"] -->|picks bank Y colours| Y0
    C --> Y1
    FS["flag set<br/>(0 until a setting exists)"] -->|picks bank F colours| F
    YI["yak-index.png<br/>indices 0-127 only"] -.reads.-> Y0
    FI["flags index image<br/>indices 128-255 only"] -.reads.-> F
```

## The index sheet and the coats

```mermaid
flowchart TD
    A["yaktex.array()<br/>the painted black sheet, 1024 × 512"] --> H["holes: every channel under 8<br/>(the skirt's tip gaps)"]
    A --> R["regions: fur (body, skirt, face, ear back)<br/>vs fixed (horn, hoof, blanket, misc)"]
    R --> Q1["k-means, 48 fur colours"]
    R --> Q2["k-means, 32 fixed colours"]
    Q1 --> I["index per texel<br/>fur 0-47, fixed 96-127"]
    Q2 --> I
    H --> E
    I --> E["yak-index.png: (i>>3)<<3, (i&7)<<3, 8, alpha 255<br/>holes (0,0,0,0)"]
    J["yak_coats.json<br/>root / mid / tip per coat"] --> B["bank(coat): 128 entries"]
    Q1 --> B
    Q2 --> B
    B --> D["palettes.py: coats × flag sets<br/>→ monastery-palettes.bin (DPLT v1)"]
    E --> X["textile-rs → RGB555 atlas, index intact"]
    D --> AT["attach_indexed_palette.py<br/>→ monastery_village-standalone.iff"]
    X --> AT
```

**Black is the sheet as painted.** Its table is the 48 + 32 quantised colours themselves. Against the painted sheet the black coat differs by a mean of 1.2 levels, 11 at the 99th percentile and 66 at worst (of 255) per channel (mean, 99th percentile, worst). The worst texels are in the fixed region's highlights (the eye's glint, the brass), which share 32 colours.

**The other coats** don't use the Discus's hue/saturation/value rotation. Rotating the hue of a near‑black colour leaves it near black, so that can't make a black yak brown or honey. Instead, each fur colour's luminance is placed on the black coat's root → mid → tip ramp (`yaktex.ROOT`, `MID`, `TIP`) and given the coat's own colour at that point. A coat's `keep` fraction of the colour's own departure from the black ramp (sun‑bleached tips, grey sheen) carries over.

**Piebald is out; White is in.** The first set had a Piebald coat: the black coat with white patches on the belly and socks, a blaze, white skirt locks and flank blotches, all on the 48–95 indices, which are now reserved (below). Will, 2026‑12‑03: "Piebald looks rather ugly. may be accurate, but ugly", and "the others look quite good". So Piebald is gone, its indices are spare, and Black, Brown, Grey and Honey are byte for byte the tables they were (checked against the earlier `monastery-palettes.bin`). The fifth coat is **White**, an all‑over cream‑white coat on the same ramp, with no markings. It is a real Tibetan colouring: the Tianzhu white yak of Gansu is a white breed. A white‑socked black was the other option, but this sheet's UVs share the lower legs with the belly, and the tail with the skirt, so clean small markings can't be isolated without new UVs.

[![The sheet in each coat, as the engine's table resolves it](2026-12-03-gompa-yak-coats/coat-sheets.png)](2026-12-03-gompa-yak-coats/coat-sheets.png)

## From the setting to the renderer

```mermaid
sequenceDiagram
    participant U as Level Settings form<br/>(TV remote / phone)
    participant P as wfprops (live property)
    participant S as MonasterySettings::update()
    participant W as wfpalette::active()
    participant R as GL backend (kFS)
    Note over W: Level::Level loaded the IPLT tables, table 0 selected
    U->>P: Yak coat = Honey (4), Apply
    P->>S: OAD field Yakcoat = 4
    S->>W: select(4 × flagSets + 0)
    W-->>S: revision + 1
    S-->>S: stderr "INDEXED_PALETTE selection=…"
    R->>W: colours(), revision changed?
    R->>R: glTexImage2D 256 × 1 table (once)
    R->>R: yak draws: index texelFetch → table texelFetch,<br/>alpha from the index texel → cutout
```

## Settings form

The coat is chosen only through the level's own **Level Settings** form, on the TV with the remote or on the phone. The mockup is a replica of that form beside the device frame, with the engine's own close‑shot frames: ◀ ▶ changes the pending choice, Apply applies it. It shows the states: default, a pending change, applied, the phone's narrow form, and the error that a level without its table would raise.

[![Level Settings form with the Yak coat row](2026-12-03-gompa-yak-coats/settings-yak-coat.png)](2026-12-03-gompa-yak-coats/settings-yak-coat.png)

## Rejected designs

- **A sheet per coat** (five RGB sheets, or two coats at half resolution): Will asked for the Discus way, and five sheets is 4 MB more VRAM, against one image and 19 KB of tables here.
- **A table per actor or per material** (the flags' first idea, and what per‑yak coats will need): a real engine feature, left to the "Gompa per‑yak coats" item.
- **Discus's HSV rotation of the black coat's palette**: it can't brighten near‑black into brown or honey (above).

## Costs

- **VRAM:** unchanged. The index image takes the yak sheet's place, 1024 × 512 at 16 bits, and the 256 × 1 RGBA table texture is 1 KB. Room0 still packs the sheet at the top (1024 × 512) and `gompa.tga` below left, and leaves the bottom‑right 512 × 512 free for the prayer flags. The cooked Room0 texels decode back to the index image exactly.
- **Level file:** + one 2 KB‑aligned IPLT chunk (19 KB of tables at 25 tables). `monastery_village-standalone.iff` is 5 740 544 bytes with the 25‑table IPLT chunk (19 KB) and the new settings field.
- **Rendering:** the indexed path costs two `texelFetch` calls instead of one filtered `texture()`. Static meshes with an indexed material are streamed rather than baked (`RenderObject3D::RenderStatic`, from the Discus commit). **That cost too much here**: streaming every yak was +8.75 ms a frame on cast1 (below), so indexed meshes now bake like any other (`static_mesh.cc`: the run sets `SetIndexedPalette` from its material flags, which the bake already records, and resets it after). On the desktop the level is back to 81 static objects a frame, against 80.6 before the coats; streamed upload bytes are 932 KB against 958 KB.
- **Look:** an indexed texel is sampled **nearest**, not bilinear: filtering encoded indices would blend unrelated colours. Up close a texel can show as a small square where the old sheet was smoothed. In the close shot at 1280 × 720 the before and after frames are hard to tell apart (below).

### Cost on cast1

One‑level probe APKs on chromecast‑test‑01, as before: each is `probe-monastery-head.apk` with `assets/cd.iff` swapped for a one‑level bundle (`scripts/swap-apk-assets.py`; `--frame-profile` in its `wf_args.txt`). Where the engine changed, `lib/armeabi-v7a/libwf_dream.so` is swapped too, for one built from this tree the way the screensaver's Gradle release builds it: CMake Release with the dream hook, NDK 26.2, `armeabi-v7a`, stripped. It is 3 541 536 bytes against the old library's 3 539 912, with the same 10 JNI entry points and the same NEEDED libraries. Each probe ran as a 100 s `check` job. Every job was **started at the same phase of the 5‑minute Journey lap** (its start time ≡ that of the first job, mod 300 s), so the 21 five‑second windows of each run see the same views and are compared in pairs.

```mermaid
sequenceDiagram
    participant H as host
    participant C as coordinator
    participant D as cast1
    H->>C: coats level + Discus engine (yaks streamed), 05:34Z
    D-->>H: J-c92935a65a82: 21 windows
    H->>C: head probe (before the coats), +900 s
    D-->>H: J-428bda82e2e5
    Note over H: streaming costs +8.75 ms: make indexed meshes bake
    H->>C: coats level + fixed engine, +1800 s
    D-->>H: J-3d5a5362741c
    H->>C: level before the coats + the same fixed engine, +2100 s
    D-->>H: J-1858d75a130f
    Note over H: pair the windows in order (same lap phase)
```

| Probe (job) | CPU ms a frame: median of the windows' p50 (p95) | triangles drawn | static objects | streamed upload a frame | app PSS |
|---|---|---|---|---|---|
| **Before**: the level at `ce3cdb8c1`, engine from this tree (`J‑1858d75a130f`) | **13.88 (15.38)** | 18 188 | 79 | 371 KB | 107.2 MB |
| **After**: the coats level, the same engine (`J‑3d5a5362741c`) | **14.12 (15.90)** | 18 431 | 82 | 371 KB | 97.1 MB |
| Difference, median of the 21 pairs | **+0.33 ms (+0.67)** | +111 | | | within the runs' spread |
| **As pushed**: coats + printed prayer flags (`9b88e587f` rebased), White coat set, same engine (`J‑88d92241949a`) | **14.02 (15.62)**, +0.21 (+0.29) against Before in pairs | 18 200 | 79 | 371 KB | 104.7 MB |
| The coats level on the Discus engine, yaks streamed (`J‑c92935a65a82`) | 22.67 (27.10) | 18 329 | 63 | 2.4 MB | 93.8 MB |
| The head probe, its own older engine (`J‑428bda82e2e5`) | 13.93 (15.37) | 18 183 | 79 | 371 KB | 104.3 MB |

The coats cost **about 0.3 ms of CPU a frame** on cast1: 14.1 ms against the 14.7 ms the head plan recorded and the German village's 19.6 ms ceiling. Memory is within the runs' spread, and far under 156 MB. The yaks drawn without the static bake cost +8.75 ms (paired median against the head probe): that is the measurement behind the static‑bake change. The worst window's p95 was 21.2 ms after and 17.7 ms before; the head plan saw 18.0 to 23.6 ms worst windows both before and after. GPU time isn't measured (the profile is CPU only), and the indexed fetch is two `texelFetch` calls per yak fragment. The final level as pushed, with the flags' indexed texture and White in place of Piebald, measured +0.21 ms (worst window p95 18.6 ms). The coats‑only probes carried the first coat set (with Piebald). Swapping Piebald's table for White's changes no cost: the same index image size, table count and table size. Probe sha256: `a672fd45…` (coats, fixed engine) and `556e3a09…` (before, fixed engine), in `/home/will/tmp/wf-apk-frozen/`.

## Engine frames

Every frame below is the engine's own (`capture.py --coats` in the Linux container under Xvfb, with the container‑built Release engine), one launch per coat with `--property=MonasterySettings.Yak coat=N`. Each log shows the coat's table being selected (`INDEXED_PALETTE selection=5`, `10`, `15`, `20`: coat × 5 flag sets), and every yak material loads as `texture="yak-index.png" … flags_in=0x82 / 0x8a / 0x9a`: `TEXTURE_INDEXED` (0x80) on all three, and on the third `ALPHA_CUTOUT` (0x10) as well.

**Each coat: the sheet itself, the stable yak close up, the caravan far off.** The sheets are the indexed image resolved through each coat's table, at full size (1024 × 512); click a thumbnail for the full picture.

| Coat | Texture map (indexed sheet + this coat's table) | Close: the stable yak, 12:00:09 | Far: the caravan on the bridge, 10:18:30 (2×) |
|---|---|---|---|
| **Black** (default) | [![Black sheet](2026-12-03-gompa-yak-coats/sheet-black.png)](2026-12-03-gompa-yak-coats/sheet-black.png) | [![Black: the stable yak, engine, 12:00:09](2026-12-03-gompa-yak-coats/engine-close-black.png)](2026-12-03-gompa-yak-coats/engine-close-black.png) | [![Black: the caravan, engine, 10:18:30, 2x](2026-12-03-gompa-yak-coats/engine-far-black.png)](2026-12-03-gompa-yak-coats/engine-far-black.png) |
| **Brown** | [![Brown sheet](2026-12-03-gompa-yak-coats/sheet-brown.png)](2026-12-03-gompa-yak-coats/sheet-brown.png) | [![Brown: the stable yak, engine, 12:00:09](2026-12-03-gompa-yak-coats/engine-close-brown.png)](2026-12-03-gompa-yak-coats/engine-close-brown.png) | [![Brown: the caravan, engine, 10:18:30, 2x](2026-12-03-gompa-yak-coats/engine-far-brown.png)](2026-12-03-gompa-yak-coats/engine-far-brown.png) |
| **Grey** | [![Grey sheet](2026-12-03-gompa-yak-coats/sheet-grey.png)](2026-12-03-gompa-yak-coats/sheet-grey.png) | [![Grey: the stable yak, engine, 12:00:09](2026-12-03-gompa-yak-coats/engine-close-grey.png)](2026-12-03-gompa-yak-coats/engine-close-grey.png) | [![Grey: the caravan, engine, 10:18:30, 2x](2026-12-03-gompa-yak-coats/engine-far-grey.png)](2026-12-03-gompa-yak-coats/engine-far-grey.png) |
| **Honey** | [![Honey sheet](2026-12-03-gompa-yak-coats/sheet-honey.png)](2026-12-03-gompa-yak-coats/sheet-honey.png) | [![Honey: the stable yak, engine, 12:00:09](2026-12-03-gompa-yak-coats/engine-close-honey.png)](2026-12-03-gompa-yak-coats/engine-close-honey.png) | [![Honey: the caravan, engine, 10:18:30, 2x](2026-12-03-gompa-yak-coats/engine-far-honey.png)](2026-12-03-gompa-yak-coats/engine-far-honey.png) |
| **White** | [![White sheet](2026-12-03-gompa-yak-coats/sheet-white.png)](2026-12-03-gompa-yak-coats/sheet-white.png) | [![White: the stable yak, engine, 12:00:09](2026-12-03-gompa-yak-coats/engine-close-white.png)](2026-12-03-gompa-yak-coats/engine-close-white.png) | [![White: the caravan, engine, 10:18:30, 2x](2026-12-03-gompa-yak-coats/engine-far-white.png)](2026-12-03-gompa-yak-coats/engine-far-white.png) |

**All coats at a glance** (one row per coat: sheet, close, far):

[![Contact sheet: one row per coat, the sheet, the close shot and the far shot](2026-12-03-gompa-yak-coats/yaks-per-coat.png)](2026-12-03-gompa-yak-coats/yaks-per-coat.png)

**The texture maps side by side, with the raw index image the engine actually stores** (top left: each pixel's red and green carry its index, so it looks dark and banded):

[![The index image and the five coat sheets](2026-12-03-gompa-yak-coats/coat-sheets.png)](2026-12-03-gompa-yak-coats/coat-sheets.png) [![The raw index image, full size](2026-12-03-gompa-yak-coats/index-image.png)](2026-12-03-gompa-yak-coats/index-image.png)

**The default still looks like today.** Before (the level at `9b88e587f`, `yak.tga`) and after (Black), the same close shot. The one visible difference is the head, 10 % bigger by Will's call. Texels are sampled nearest now, not bilinear, but at this size that doesn't show:

[![Before and after, Black coat, close shot](2026-12-03-gompa-yak-coats/black-before-after.png)](2026-12-03-gompa-yak-coats/black-before-after.png)

**The ragged tips keep their holes.** A 2× crop of the skirt's tips. Left: the indexed path as the Discus left it, where the table's opaque alpha turns every hole into a dark fringe. Right: with the index texel's alpha. This is the bug the regression test guards:

[![Skirt tips without and with the cutout fix](2026-12-03-gompa-yak-coats/cutout-tips.png)](2026-12-03-gompa-yak-coats/cutout-tips.png)

**Cycles stills, secondary** (`GOMPA_YAK_COAT=<coat> yak_preview.sh`, the `line` view: stable yak, pack yak, herd yak). Blender's colours and alpha differ from the engine's; the engine frames above are what counts:

[![Cycles: the three yak types in each coat](2026-12-03-gompa-yak-coats/blender-yaks-per-coat.png)](2026-12-03-gompa-yak-coats/blender-yaks-per-coat.png)

**Runtime switching.** Each coat change above is a fresh launch with a different launch property. The debug bridge's `scene:set_prop` reaches only common, movement and mesh fields (`engine/mutation/wfmut.cpp` `propMap`), not a settings object's own fields. On the desktop the only run‑time path is the settings form driven by remote input. The switch itself is the same code either way: `MonasterySettings::update()` selects the table and the renderer re‑uploads it on the next revision, which is how Discus was verified on cast1 and the Pixel through its form. A desktop form‑driven capture is not done (see Open).

## Also in this change: the 10 % bigger head

Will approved a 10 % bigger yak head on 2026‑12‑03, after side‑by‑side Blender stills (`/home/will/tmp/headscale-*.png`). `yaks.HEAD_SCALE` (default 1.1; `GOMPA_HEAD_SCALE` overrides it, for previews only) scales the head about its neck pivot in `build_head`. It is rebuilt and repacked with the coats; the clearance gate and the VM check below ran on it. Recorded in the [yak head and fur plan](2026-12-03-yak-head-and-fur.md).

## Verification

All of it ran in the sparse worktree, rebased on `9b88e587f` (the hour‑call walk‑out `ce3cdb8c1`, then the printed prayer flags), in the containers.

1. Build: `bash wflevels/monastery_village/build.sh` (Blender container; generate, cook, attach the table, the clearance gates)

    ```
    Yak head clearance: 1.52 m from the camera at its closest (hour 12, 12.0 s); near plane 1.0 m
    Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 157 actors, 46168 town triangles
    ✓ built /src/wflevels/monastery_village.iff (5715968 bytes)
    ✓ built /src/wflevels/monastery_village-standalone.iff (5720064 bytes)
    ```

    (`attach_indexed_palette.py` then brings the standalone to 5 740 544 bytes: one IPLT locator, at 2100 in the RAM sector, and DPLT v1 with 25 tables: 5 coats × 5 flag colour sets.) **PASS**. The head clearance is 1.52 m with the 1.1 head (1.60 m at 1.0).

2. Director in the real zForth VM: `python3 tests/verify_monastery_village_forth.py` (no director change: the coat is renderer‑only)

    ```
    4335 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    ```

    **PASS.**

3. Reference model: `timeline.selftest()`

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```

    **PASS.**

4. Tests: `scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_village.py tests/test_monastery_yaks.py tests/test_monastery_yak_coats.py tests/test_discus_palettes.py tests/test_clocks_bundle.py tests/test_dream_host_vram.py` (final tree: White in place of Piebald, rebased on the flags; the flags' own tests are in the 58)

    ```
    FAILED tests/test_clocks_bundle.py::test_roster_has_the_intended_browsing_order
    1 failed, 58 passed in 249.11s (0:04:09)
    ```

    **PASS** for this change; the one failure predates it (Open). `test_monastery_yak_coats.py` is new; its `test_indexed_shader_keeps_the_index_texels_alpha_for_cutout` is the regression guard. Against the Discus shader it fails, because the lookup line ends `, 0);` and not `index_texel.a);`. The Discus tests still pass.

5. Static‑mesh self‑check, now that indexed meshes bake: `tests/static_mesh_check.py --check bake` on this level, and `bake`, `cull` and `soa` on its usual two levels

    ```
    PASS monastery_village-standalone.iff: object-draws=9506 triangles=2871902 triangle-mismatches=0 cull-faces=2288704 cull-exact-mismatches=0 … soa-mismatches=0 … kernel-mismatches=0 …
    PASS qbert_practice-standalone.iff: object-draws=4046 triangles=433398 triangle-mismatches=0 …
    PASS snowgoons-standalone.iff: object-draws=833 triangles=185997 triangle-mismatches=0 …
    ```

    **PASS.**

6. The engine log: every yak material is indexed, the cut one cut as well, and each coat is selected

    ```
    material: texture="yak-index.png"  bTranslucent=0  bitdepth=15  flags_in=0x82
    material: texture="yak-index.png"  bTranslucent=0  bitdepth=15  flags_in=0x8a
    material: texture="yak-index.png"  bTranslucent=0  bitdepth=15  flags_in=0x9a
          2 INDEXED_PALETTE selection=5
          2 INDEXED_PALETTE selection=10
          2 INDEXED_PALETTE selection=15
          2 INDEXED_PALETTE selection=20
    ```

    **PASS.** Tables 5, 10, 15 and 20 are Brown, Grey, Honey and White with flag set 0 (table = coat × 5 + flag set). Before, the same lines read `texture="yak.tga" … flags_in=0x2` / `0xa` / `0x1a`.

7. Engine frames per coat, close and far, the default against before, and the cut tips: above. **PASS.**

8. Cost on cast1, one‑level probes at the same lap phase (above): +0.33 ms CPU a frame (p50, median of 21 pairs), +111 triangles; 14.12 ms against the 19.6 ms ceiling. **PASS.**

9. Bundle: `scripts/in-linux-container.sh bash -c 'python3 scripts/pack-clocks-bundle.py'`, after the rebase on `9b88e587f`

    ```
      L16: 5740544 bytes at sector 15384 (monastery_village-standalone.iff)
      L17: 3119104 bytes at sector 18182 (lantern_bridge-standalone.iff)
      MENU: 431 bytes at sector 19705 ("WF Clocks", 18 entries)
    clocks bundle: /src/wflevels/clocks-cd.iff (minute_machine, tide_harbour, …, lava_lamp, monastery_village, lantern_bridge)
    ```

    `wflevels/clocks-cd.iff`: 43 139 072 bytes. `tests/test_clocks_bundle.py` and `tests/test_dream_host_vram.py`: 15 of 16 pass. **PASS**, except `test_roster_has_the_intended_browsing_order`, which fails on `origin/2026-new-level` without this change too (Open).


## Not done, and open

- **Switching the coat at run time on the desktop.** The frames are one launch per coat (launch property). The bridge's `scene:set_prop` can't reach a settings object's own fields, and a form capture driven by remote input wasn't built. The run‑time path is the same `update()` → `select()` → revision upload that Discus verified through its form on cast1 and the Pixel. Not exercised for the Gompa on a device: the TV form, the phone form, the screensaver.
- **A "Flag colours" setting** (Will's call; the flag agent escalated it). The flags landed first (`9b88e587f`), and this change's `palettes.py` builds the level's table from both: 5 coats × 5 flag colour sets = 25 tables, table = coat × 5 + flag set. `MonasterySettings::update()` reads the number of flag sets from the table count, so a flag setting only has to add its field and pass `coat × flagSets + flagSet` to `select()`. Until then flag set 0 (Traditional) shows: the coat frames log `INDEXED_PALETTE selection=5`, `10`, `15` and `20`.
- **Apple.** Metal still has no texture‑alpha cutout (pre‑existing: yak fur draws without holes there). The static‑bake change is shared code; Metal's `SetIndexedPalette` flushes the same way, but it wasn't built or run on Codemagic.
- **Persistence.** The coat is a live, OAD‑backed field with the key `Yak coat`. Whether it survives a relaunch is up to the general level‑settings persistence (keyed by field key). Not checked here.
- **arm64.** The cast1 probe carries a fresh armeabi‑v7a `libwf_dream.so` only. Its arm64 library is the head probe's, which is fine for the 32‑bit cast1. No release APK was built.
- **Unrelated, pre‑existing:** `tests/test_clocks_bundle.py::test_roster_has_the_intended_browsing_order` fails on `origin/2026-new-level` with or without this change: its expected roster lacks `monastery_village` and `lantern_bridge`.

