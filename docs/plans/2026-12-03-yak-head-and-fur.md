# Yak head and fur

**2026‑12‑03.** Will: “the head is a ridiculous cone. fix it, add more polys. don't you have any portraits of yak heads? looks like you need to do more search to get a more accurate model. ALSO the hair texture sure could be improved, heh. i do realize hair/fur is one of the hardest things to do, tho. i think an alpha on parts of the texture map would help. i'm not sure what else you could do. ideas?”

Cloudgate Gompa's yaks ([parent plan](2026-12-02-himalayan-monastery-cuckoo-village.md), [`yaks.py`](../../wflevels/monastery_village/yaks.py), [`yaktex.py`](../../wflevels/monastery_village/yaktex.py)). TODO: the Cloudgate Gompa item and its new “yak head and fur” entry in [TODO.md](../../TODO.md).

**Status:** built and verified on the desktop and cast1 (2026‑12‑03), level commit `01d74f890`, rebuilt on top of the planted-hoof walk (`e920ea8a8`); WF Clocks bundle `02ae9d8ac`. **Deployed since (2026‑12‑17):** Will chose the 10 % bigger head after side-by-side stills (`HEAD_SCALE` 1.1 in `wflevels/monastery_village/yaks.py`), the coats became a live Yak coat setting ([yak coats](2026-12-03-gompa-yak-coats.md), `7feac2888`), and Cloudgate Gompa ships in the WF Clocks pack that TODO.md records as installed on cast1 2026‑12‑15. When this was written: not deployed, Will to decide after the before and after, and breed colours per yak awaiting his call (below).

**Decision, 2026‑12‑03: head scale 1.1.** Will approved a head 10 % bigger after side‑by‑side Blender stills (`/home/will/tmp/headscale-*.png`). `yaks.HEAD_SCALE` (default 1.1; `GOMPA_HEAD_SCALE` overrides it for previews only) scales the head about its neck pivot in `build_head`. Landed with the yak coats ([plan](2026-12-03-gompa-yak-coats.md)); the build's head clearance gate reads 1.52 m at its closest (it was 1.60 m at 1.0), still clear of the 1 m near plane, and the VM check passes.

## What a yak's head looks like

The old head was lofted along a straight horizontal axis from a 0.5 m wide skull to a muzzle nearly as wide, 0.8 m long: a cone pointing forward. Real yaks carry a short, broad head **low and nose-down** in front of the hump.

**Sources.** Nine Wikimedia Commons photographs, kept with their credits and licences in [`refs/`](2026-12-03-yak-head-and-fur/refs/README.md) (CC BY‑SA, or public domain for the 1907 plate; for measuring only, not shipped), and a skull study: Animals 2026, 16, 1320 ([doi:10.3390/ani16091320](https://doi.org/10.3390/ani16091320)), 20 adult domestic yak skulls (10 male, 10 female), from which only the published means are used. Horn lengths: [Wikipedia, Yak](https://en.wikipedia.org/wiki/Yak) and [Toronto Zoo](https://www.torontozoo.com/animals/Domestic%20yak).

| | |
|---|---|
| [![A domestic yak bull head-on: a broad curly forehead, horns out sideways then up, small ears under them, a blunt muzzle](2026-12-03-yak-head-and-fur/refs/front-view-hausyak.jpg)](2026-12-03-yak-head-and-fur/refs/front-view-hausyak.jpg) | [![A black yak bull in profile: the head angled down, a curly poll, the horn rising from the side of the poll, the ear under it](2026-12-03-yak-head-and-fur/refs/bull-head-bretten.jpg)](2026-12-03-yak-head-and-fur/refs/bull-head-bretten.jpg) |
| Head-on, Rod Waddington, CC BY‑SA 2.0 | Profile, 4028mdk09, CC BY‑SA 3.0 |
| [![A black yak with a brass bell, the head held low, the horns long and grey with dark tips, the ear horizontal with a pale fringe](2026-12-03-yak-head-and-fur/refs/yak-portrait-chhukung.jpg)](2026-12-03-yak-head-and-fur/refs/yak-portrait-chhukung.jpg) | [![A grey-white yak head-on: short upright horns, ears out sideways with pale tufts, a forelock, a pale muzzle](2026-12-03-yak-head-and-fur/refs/yak-letdar-annapurna.jpg)](2026-12-03-yak-head-and-fur/refs/yak-letdar-annapurna.jpg) |
| Three-quarter with a bell, Gerd Eichmann, CC BY‑SA 4.0 | A cow head-on, travelwayoflife, CC BY‑SA 2.0 |

**Measured.** Pixel measurements on the photographs (900 px copies) and the skull study's means (male / female, mm):

| Feature | Measurement | Ratio used |
|---|---|---|
| Skull length, acrocranion to prosthion (TL) | 458 / 420 mm | head poll to nose 0.50 m at scale 1 |
| Breadth across the orbits (GBS) | 208 / 197 mm; GBS/TL 0.46 / 0.47 | brow 0.30 m wide = 0.6 L (skull 0.46 plus hair and the eyes) |
| Poll to nasion (MFL) against TL | 175 / 173 mm; 0.38 / 0.41 | eyes 0.40 of the way from poll to nose |
| Facial breadth (FB) against GBS | 136 / 126 mm; 0.65 / 0.64 | mid-face 0.23 m |
| Muzzle: premaxillae (BPOP); the muzzle pad head-on | 81 / 77 mm; pad 120 px against a 230 px brow (0.52) | muzzle 0.18 m = 0.6 of the brow |
| Orbit, inner length × height | 58 × 60 / 60 × 54 mm | eye ball 42 mm across, in a socket under a brow ridge |
| Head carriage, profile photographs | 40° (bull, alert) to 55° (grazing) below horizontal | 42° nose-down at rest; the call lifts it 50° to 8° above |
| Head depth at the eye against poll-to-nose length, profile | 0.57 (bull) to 0.65 | 0.35 m = 0.7 L; muzzle 0.2 m deep |
| Horn: length along the curve (bull / cow) | 48–99 / 27–64 cm | 0.60 m at scale 1 (0.78 m on the stable yak) |
| Horn: span tip to tip against the brow, head-on bull | 620 / 230 px = 2.7 | 0.82 m = 2.7 brows |
| Horn: base diameter against the brow | 55 / 230 px = 0.24 | 0.11 m |
| Horn path, head-on and profile | out sideways and a little up for about one brow width, then up, the tips turning in and back | 10-point centre line from the poll's upper corner |
| Ears | small, held out sideways and slightly down, just under and behind the horn base; pale lining hairs | 0.165 m long, 0.10 m wide |
| Hair | forelock of long or curly hair over the forehead to the eyes; long hair on the cheeks, jaw and throat; a neck ruff into the shoulder hair | cards (below) |

## The head, remodelled

`yaks.py` lofts the head along a curved midline spine instead of a straight axis. Twelve key stations, neck to nose, give each section's half-width, height above and below the spine, and a **squareness** (a superellipse exponent: 3 at the forehead, so it is flat and broad; 2 under the jaw, so it is round). Rings sit perpendicular to the spine, so the head hangs at 42° and the nose ends in a blunt rounded cap rather than a point. A relief function displaces the surface: brow ridges over sunken eye sockets, a forehead boss under the forelock, cheek muscles, flared nostril wings round the nostril pits, the mouth line and the chin.

On it: **eyes** (domed, dark brown with a highlight, a rim of eyelid skin at the close level of detail), **horns** (a 10-point Himalayan centre line from the poll's upper corners, base 0.11 m, growth ridges near the base), **ears** (cupped leaves, the pale inside forward), and **hair cards**: the forelock lying on the forehead and lifting off it toward the eyes, the cheek fringe, a crossed-card beard from throat to chin, and the ruff round the back of the head over the shoulders. The bell collar follows the neck.

The texture wraps round the head (u: 0 under the jaw, 0.5 along the top) and along it (v, by arc length, the same at every level of detail), so `yaks.face_marks()` tells `yaktex.py` exactly where to paint the eye rims, nostrils, nose pad, mouth line and chin.

```mermaid
flowchart LR
    K["HEAD_KEYS<br/>12 stations: y, z, width,<br/>above, below, squareness"] --> S["_key_station(k)<br/>Catmull-Rom"]
    S --> P["head_surface(k, th)<br/>superellipse section<br/>across the spine"]
    R["head_relief(k, th)<br/>brow, sockets, cheeks,<br/>nostrils, mouth, chin"] --> P
    P --> L["_skull: rings at the LOD's keys"]
    P --> E["_eyes, horns, ears"]
    P --> H["head_hair: forelock, cheeks,<br/>beard, ruff (cut cards)"]
    P --> M["face_marks(): (u, v) of<br/>eyes, nostrils, mouth"]
    M --> T["yaktex.face(): painted<br/>where the model puts them"]
```

**Pivot and animation.** The head is still its own model pivoting at the neck (`Yak0Head`, `HerdYak{i}Head`; the walkers' heads are part of their bodies at the same offset), so the director's nod and the hour call's lift are unchanged. The nose now starts 42° down, so the call's 50° lift raises it to just above level, where the old head pointed at the sky.

### Level of detail and the triangle budget

| Model | Who | Before (triangles) | After | Head detail |
|---|---|---|---|---|
| `Yak0Head` | the stable yak, the hour call's close shot | 1 220 | **4 678** | 3: 37 rings × 36 sides, horns 12 × 18, eyelids, 54 hair cards |
| Walker bodies (head included) | 3 caravan yaks, the pack yak | 3 852 | 4 104 | 2: 18 × 18, horns 8 × 10, 26 hair cards |
| `HerdYak{i}Head` | 5 far herd yaks | 436 | 448 | 1: 10 × 10, opaque fur |

Town triangles 41 634 → 46 168 (+4 534: the stable yak's head +3 458, the four walkers +1 012, the herd +64). The stable yak's head is the only big jump, and it is the one the close shot fills the frame with; the herd, seen only from the Journey's far legs, barely changes.

## The fur

**How the engine cuts holes (checked in the code).** textile-rs converts the sheet to RGB555; a texel whose three channels are all below 8 becomes the zero texel ([`bitmap.rs` `transparent_remap`](../../wftools/textile-rs/src/bitmap.rs)), which the engine uploads with alpha 0 ([`pixelmap.cc`](../../wfsource/source/gfx/pixelmap.cc)). A material with `wf_alpha_cutout` (exporter flag 16, `ALPHA_CUTOUT`) discards fragments whose texel alpha is below 0.5 ([`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc)); any other material ignores alpha and draws the black. It is a **cutout, not a blend**: no sorting, depth writes as usual, no per-texel opacity (OPAC is per material). Two costs: cutout faces leave the opaque fast path for the general program, and the texture has no mipmaps, so a cut far away shimmers. Black zero texels do not set the translucency marker (`has_transparent` looks for bit 15), so the material does not turn half-translucent. The same rule is used by the balcony window's screen mesh and the tiger barbs' fins.

```mermaid
flowchart LR
    Y["yaktex.py paints<br/>gap texels (0,0,0)"] --> G["generate.py<br/>yak.tga, 24-bit"]
    G --> TX["textile-rs<br/>RGB555: all channels &lt; 8<br/>→ 0x0000"]
    TX --> PM["pixelmap.cc<br/>0x0000 → alpha 0"]
    PM --> SH{"material has<br/>wf_alpha_cutout?"}
    SH -->|"yes: Yak-fur-cut"| D["discard: a hole"]
    SH -->|"no: Yak, Yak-fur"| B["drawn black"]
```

**What was chosen, with the reason.**

| Idea | Verdict | Why |
|---|---|---|
| Alpha-cut ragged tips on every lock (skirt, drape hem, mane, tail, fetlocks, head hair) | **Done**, on the close yaks (detail ≥ 2) | The silhouette is where the straight-cut strips read as wood shingles; pointed, uneven tips are the biggest change for the least cost. The far herd keeps opaque fur and samples only the solid upper 60 % of the locks |
| Forelock, cheek, beard and ruff as cut cards | **Done** | The face's hair is what makes a yak's head a yak's |
| Strands painted one by one instead of per-column noise | **Done** | The old columns read as wood grain. Now each strand is a thin wavy curve with its own length, tone, sun-bleach and taper, laid over the darker ones beneath, drawn at 2× and averaged |
| Per-region tone and baked shading | **Done** in the sheet | Belly and lower legs darker, a sheen band, bleached tips, the jaw darker underneath, a pale muzzle and eye rims. Vertex colours are not available: the exporter writes white vertex colours and no `TEXTURE_MODULATE` ([level-building.md](../level-building.md#materials-and-cast1-performance)) |
| Shell layers (inflated torso copies with cut strands) | Not done | The torso is almost all under the locks; three full-torso cut layers add overdraw and discard on the largest yak surface for a part that barely shows. Worth trying only on the stable yak's back if the close shot needs it |
| Breed colours per yak (black, brown, grey, piebald) on one sheet | Not done: **needs Will's call** | The sheet is full. Three ways, each with a cost: halve the coat regions' resolution to fit two coats; a second 512 × 512 sheet for the far herd only (the room page has exactly that much free); or an engine change so each actor carries its own palette endpoints (`SetLionPalette` exists, but only as a runtime call) |

## Checks and evidence

Engine frames are what count (Blender and the engine differ, alpha especially: Blender's image node reads linear values, so its cutout threshold is 8/255 converted to linear; with the plain 8/255 it cut dark fur that the engine keeps). Frames come from [`capture.py`](../../wflevels/monastery_village/capture.py) in the Linux container under xvfb with the container-built engine; the before frames use the level at `2197f72b2`.

**The hour call, 12:00:07, while the yak calls.** Before: the cone points at the sky. After: the head comes up level.

[![Engine, 12:00:07: before and after](2026-12-03-yak-head-and-fur/engine-hour-call.png)](2026-12-03-yak-head-and-fur/engine-hour-call.png)

**The close shot, 12:00:09** (2× crop), **the photographs against the model**, and the Cycles portraits:

[![Engine, 12:00:09, the head in the close shot, before and after](2026-12-03-yak-head-and-fur/engine-close-zoom.png)](2026-12-03-yak-head-and-fur/engine-close-zoom.png)

[![Photographs head-on and in profile against the new head](2026-12-03-yak-head-and-fur/reference-vs-model.png)](2026-12-03-yak-head-and-fur/reference-vs-model.png)

[![Cycles portraits of the stable yak's head, before (top) and after (bottom): side, three-quarter, front](2026-12-03-yak-head-and-fur/blender-head-portraits.png)](2026-12-03-yak-head-and-fur/blender-head-portraits.png)

**Far off: the caravan on the bridge, 10:18:30.** The ragged hems read as hair rather than a cut line; the heads hang. (The push-in at 11:59:52 was captured too, before and after, but is left out to keep the bundle under 8 MB.)

[![Engine, 10:18:30, the caravan, before and after](2026-12-03-yak-head-and-fur/engine-caravan-far.png)](2026-12-03-yak-head-and-fur/engine-caravan-far.png)

[![Cycles: the three yaks and the close-shot view, before and after](2026-12-03-yak-head-and-fur/blender-yaks.png)](2026-12-03-yak-head-and-fur/blender-yaks.png)

### Cost on cast1

One-level probe APKs, as before: `probe-monastery-legs.apk` (the level at `2197f72b2`, the last measured build) and `probe-monastery-head.apk` (the same APK with only `assets/cd.iff` swapped by `scripts/swap-apk-assets.py` for a one-level bundle of this level; `--frame-profile` in its `wf_args.txt`). Each ran as a 100 s `check` job on chromecast-test-01. The level runs on the device's own clock, so two runs see the same views only at the same phase of the 5‑minute Journey lap. The first pair was not matched, so a second pair was started at the other variant's phase, and windows are compared **in pairs at the same lap phase (within 2 s)**:

```mermaid
sequenceDiagram
    participant H as host
    participant C as coordinator
    participant D as cast1
    H->>C: check legs (before), 03:57:31Z
    C->>D: install, run 100 s
    D-->>H: wf.log windows 10:58:17-11:00:03 (lap 3:17-5:03)
    H->>C: check head (after), 04:00:13Z
    D-->>H: windows 11:00:49-11:02:35 (lap 0:49-2:35)
    Note over H: not the same views: start each again at the other's lap phase
    H->>C: check head, 04:12:31Z
    D-->>H: windows 11:12:52-11:14:37 (lap 2:52-4:37)
    H->>C: check legs, 04:15:13Z
    D-->>H: windows 11:15:56-11:17:41 (lap 0:56-2:41)
    Note over H: pair 5 s windows within 2 s of lap phase: 38 pairs
```

| | CPU ms a frame, median of the windows' p50 (p95) | triangles drawn | app memory (PSS) | frames a 5 s window |
|---|---|---|---|---|
| Last pass, recorded 2026‑12‑02 (independent legs) | 13.8 (16.1) | 15 900 | 96.6 MB | |
| **Before**, same session, 38 matched windows | **13.41 (14.99)** | **15 871** | 104.8, 104.9 MB | 150–229 |
| **After**, 38 matched windows | **14.67 (16.12)** | **18 339** | 103.7, 111.4 MB | 150–222 |
| Difference (median of the pairs) | **+1.30 ms (+1.14)** | **+2 490** | within the runs' spread | |

The yaks now cost about 1.3 ms more CPU a frame, with about 2 500 more triangles drawn on the Journey. That is still well inside the German village's 19.6 ms and 156 MB. Each run's worst window had a p95 of 18.0 to 23.6 ms, before and after alike. GPU time is not measured; the frame counts per window held. Jobs: `J‑1640931a75c4`, `J‑07af60c4d3bc` (before), `J‑266d6a4fbe0c`, `J‑dbb2c4ec6d78` (after). The probe APK's sha256 is `1d50b662…`, and its `cd.iff` (sha256 `5dd9e706…`) is this level alone.

### Verification

1. Build: `bash wflevels/monastery_village/build.sh` (Blender container; the scenery and Journey clearance, and now the yak head's clearance from the near plane through the hour call).

    ```
    Yak head clearance: 1.60 m from the camera at its closest (hour 12, 12.0 s); near plane 1.0 m
    Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 157 actors, 46168 town triangles
    ✓ built /src/wflevels/monastery_village.iff (5715968 bytes)
    ✓ built /src/wflevels/monastery_village-standalone.iff (5720064 bytes)
    ```

    **PASS.** The old head's closest approach was 1.33 m, so the shorter head is no risk to the near plane.

2. Director in the real zForth VM: `python3 tests/verify_monastery_village_forth.py`

    ```
    3777 frames; worst position 0.865 mm, rotation 2.90e-05 rev; 0 mismatches
    ```

    **PASS.**

3. Reference model: `timeline.selftest()`

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s)
    ```

    **PASS** (the head's nod and lift are unchanged; only the mesh changed).

4. The regression guard: `scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_yaks.py`

    ```
    ........                                                                 [100%]
    8 passed in 13.52s
    ```

    **PASS.** Run against the old head, its proportion test would fail three ways: 0.8 m long (limit 0.56), muzzle 0.76 of the brow (limit 0.7), and 24° down (35° to 50°).

5. Engine frames before and after, at the hour call (12:00:06, 12:00:07, 12:00:09), the push-in (11:59:52) and the caravan far off (10:18:30): above. The engine loads the cut material as `material: texture="yak.tga" bTranslucent=0 bitdepth=15 flags_in=0x1a` (textured, double-sided, alpha cutout; not translucent). **PASS.**

6. Cycles stills (`yak_preview.sh before` / `after`, Blender container): above. **PASS.**

7. Cost on cast1, one-level probe, matched lap phase: +1.30 ms CPU (p50), +2 490 triangles; 14.67 ms against the 19.6 ms ceiling. **PASS.**

8. Bundle: `scripts/in-linux-container.sh bash -c 'python3 scripts/pack-clocks-bundle.py'` (in the sparse worktree, after rebasing on `e920ea8a8`)

    ```
      MENU: 431 bytes at sector 19702 ("WF Clocks", 18 entries)
      UIFT: 2770440 bytes at sector 19703 (/src/wfsource/source/game/ui-font.wfga)
    clocks bundle: /src/wflevels/clocks-cd.iff (minute_machine, tide_harbour, train_loops, bamboo_tipper_pond, triple_axis_tourbillon, cuckoo_village, moon_lantern, metronome_forest, lighthouse, anamorphic_shards, hour_tree, corolla_gauge, dutch_cuckoo_village, mirror_haze, globe_sun_ring, lava_lamp, monastery_village, lantern_bridge)
    ```

    **PASS.** 43 032 576 → 43 122 688 bytes, a gain of 90 112, the same as the monastery's standalone level, so nothing else in the bundle changed; sha256 `cef15c2b…`. After the rebase, steps 1 to 4 were run again on the merged tree: `Yak head clearance: 1.60 m`, `Journey clearance: 1.66 m`, 46 168 town triangles; `3777 frames; worst position 0.865 mm, rotation 2.90e-05 rev; 0 mismatches`; `timeline selftest: OK (… planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan))`; `8 passed`. The prayer-flag work had not landed yet; whichever of the two lands second repacks the bundle.

### Not verified

- **GPU cost of the cutout.** The cut fur leaves the opaque fast path for the general program with `discard`. The profile measures CPU only, and the frame counts held. Not separated: how much of the +1.3 ms is triangles and how much is the cutout. A probe with `Yak-fur-cut` built without the cutout (holes drawn black), at the same lap phase, would split them.
- **Memory.** PSS was 104.8 and 104.9 MB before, 103.7 and 111.4 MB after: the spread between runs is as large as any change.
- **Far shimmer.** The sheet has no mipmaps, so cut tips far away can shimmer as the camera moves. Single frames do not show it; a moving capture of the caravan would.
- The yak gait study now uses the new yak (rebuilt, `896dbf23e`; VM check `98 frames; worst position 0.147 mm, rotation 6.29e-05 rev; 0 mismatches`). Its plan's films still show the old head.

## Ideas considered, not done

- **Breed colours per yak** (black, brown, grey-white, piebald): needs Will's call (table above). The prayer-flag work now puts its 512 × 256 print in half of the room page's free 512 × 512, so a second yak sheet would get at most 512 × 256.
- **Shell layers** on the stable yak's back for the close shot only.
- **A knee** in the yak legs (still rigid columns pivoting at the hip), and the 24 cm hoof slide the gait study found.
- **The head's size.** It now follows the photographs, smaller than the old cone. If it reads too small at the close shot, a 10 % exaggeration is a one-line change.

## Mockups

[![Before and after: the stable yak's head at the hour call (engine) and as Blender portraits](2026-12-03-yak-head-and-fur/before-after.png)](2026-12-03-yak-head-and-fur/before-after.html)
