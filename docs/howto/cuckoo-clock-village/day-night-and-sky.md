# Day, night and the sky

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for the day-night cycle and the skydome: the daylight and warmth recipe, the shared sky builder, lights and window lights that follow the clock, prelit materials at night, a painted dusk, and the Time of day setting. Its attached resources are in [`day-night-and-sky/`](day-night-and-sky/) ([README](day-night-and-sky/README.md)); a plan copies or imports them rather than linking to older plans.

**Use it when** building any village: day, dusk, night and dawn and a skydome are HOWTO standards.

## The standard

1. **Day, dusk, night and dawn on local time:** daylight rises over 05:30 to 06:30 and falls over 17:30 to 18:30. These are authored clock times, not the place's real sunrise and sunset; a plan says so.
2. **One envelope drives everything:** sky, lights, windows, lamps, any daylight-gated life. It is a pure function of the local second of the day ([`daylight`](day-night-and-sky/day_night.py)), so a start mid-dusk, a jump either way, midnight and a resume are right at once.
3. **A skydome that says where the village is,** built by the shared sky builder from one daylight panorama: no other buildings or villages, no mirroring or seams, no black gaps, never competing with the dial, surrounding every camera position inside the far clip without touching the village.
4. **Draw only the domes a moment needs:** the night dome alone at night, the day dome alone by day, all three only while dawn or dusk crossfades them ([`sky`](day-night-and-sky/day_night.py)). A level with a second set of domes (Yule Lads' Cove's **Sky detail**: the original 64 × 24 domes, or the default 16 × 8 ones on their own three cells) or a **Sky** On/Off setting draws only the chosen set: call `sky` once for each set, with `drawn`.
5. **Lights follow the clock** through the light actors' colour mailboxes; **windows, lamps, flames and the dial face are prelit** so they keep their colour at night.
6. **Windows come on with a fixed stagger,** never random and never per frame, and follow the Houses count and the Window lights setting.
7. **The dial and the performers stay readable at night.**
8. **The sky's texture pages and memory are counted** in the village's budget.

## The recipe

```mermaid
flowchart LR
    W["local clock:<br/>sod = hour×3600 + minute×60 + second"] --> D["daylight d =<br/>sm((sod−05:30)/1 h) × (1 − sm((sod−17:30)/1 h))"]
    D --> K["warmth w = 4 d (1 − d)"]
    D --> L["Sun, Ambient RGB<br/>mailboxes 3048-3050:<br/>night + d × (day − night) + w × glow"]
    K --> L
    D --> S["day dome opacity 3051 = d<br/>twilight dome 3051 = 0.45 w"]
    K --> S
    D --> V["dome cells: night if d < .999,<br/>day if d > .001, twilight if w > .005"]
    K --> V
    W --> Win["windows: fixed stagger after 17:30,<br/>off after 05:30"]
```

| Written every frame | Night | Full day | Warmth adds |
|---|---|---|---|
| Day dome opacity (mailbox 3051) | 0 | 1 | none |
| Twilight dome opacity (3051) | 0 | none | 0.45 (Gompa 0.85, with its painted dusk) |
| Sun colour (3048 to 3050) | 0.20, 0.24, 0.36 | 0.78, 0.76, 0.69 | 0.14, 0.04, 0 (Gompa, Lantern Bridge: 0.14, 0.05, 0) |
| Ambient colour (3048 to 3050) | 0.28, 0.31, 0.42 (Gompa, Lantern Bridge: 0.30, 0.32, 0.42) | 0.64, 0.63, 0.62 (0.62, 0.62, 0.60) | 0.04, 0.01, 0 (0.05, 0.02, 0) |

Three tables are in use: the Dutch village's (also Yule Lads' Cove), Cloudgate Gompa's (also Lantern Bridge), and the German village's `LIGHTS_GERMAN` (Sun 0.20, 0.22, 0.30 at night to 0.80, 0.78, 0.72 by day, warmth 0.12, 0.035, 0; Ambient 0.23, 0.25, 0.32 to 0.42, 0.42, 0.42, warmth 0.035, 0.008, 0); a test pins each to its levels. Tune per village by eye in the engine, in motion, not in stills.

![The worked example: daylight, warmth, the Sun's colour and the domes drawn over 24 hours, then the Dutch panorama's day, twilight and night layers](day-night-and-sky/example-day-night.png)

The [worked example](day-night-and-sky/example_day_night.py), from the module and the Dutch village's panorama (resized with Pillow, so the strips illustrate the tints rather than reproduce the cooked pages).

**Dawn and dusk look the same.** Daylight and warmth are symmetrical, so 06:10 and 17:50 give the same light and the same sky. A village that wants a different dawn needs something more (a separate dawn painting, a direction-dependent cue); none has built one.

**The engine side, from the source.** `LIGHT_RED`, `LIGHT_GREEN`, `LIGHT_BLUE` (3048 to 3050) and `MATERIAL_OPACITY` (3051) are per-actor mailboxes ([mailbox.inc](../../../wfsource/source/mailbox/mailbox.inc)); the director writes them with `write-actor-mailbox`. `MATERIAL_OPACITY` sets the actor's first material's opacity, clamped to 0 … 1 and rounded to 1/255, and, since 2026‑12‑16, read when the object is drawn, so a change re-bakes nothing ([actor.cc](../../../wfsource/source/game/actor.cc), [rendobj3.cc](../../../wfsource/source/gfx/rendobj3.cc) `SetMaterialOpacity`). The builder authors the day and twilight layers at `wf_opacity` 0.999 so they start translucent; whether a material authored opaque can be faded this way has **not been checked**. [level-building.md](../../level-building.md) covers them only briefly ("translucent veils" and "Backgrounds"); this page and the source are the reference. Every level still needs both a Directional and an Ambient light ([level-building.md, "Lighting"](../../level-building.md#lighting--every-level-needs-directional-and-ambient)): with no Ambient light, faces that do not face a directional light render black.

### Who uses the module

**Standard for every village** (Will, 2026‑12‑18): the daylight and warmth envelope, the sky layers' opacity and cells, the light table and the lit windows come from [`day_night.py`](day-night-and-sky/day_night.py), and the skydome from `sky_dome.build`. A village passes its own numbers in (its `DAWN`, `DUSK`, `LIGHTS` and sky cells, kept in `layout.py`) and never copies the formulas. The module's tests pin each village's table. A part stays local only for a reason the village's plan names. Each move below was proved by rebuilding the level byte for byte before and after ([plan](../../plans/2026-12-18-day-night-module-adoption.md)).

| Village | Calls | Stays local, and why |
|---|---|---|
| German village (Cuckoo Village) | `daynight.py`'s envelope is `daylight` and `warmth`; `forth.py` takes the envelope's times, `OPACITY`, `RGB` and its table `LIGHTS_GERMAN` from the module; `timeline.py` its dawn and dusk | Original (default), `alpine_sky.py`: a Mesh dome with its own tints (night 0.20, 0.27, 0.40; twilight 0.90, 0.58, 0.36 + 0.05, 0.012, 0), no seam fade or nadir flattening, its own UV slope (0.65 − 0.75 φ) and size (50 × 25 about z = 10), Day on cell 284 and Night on 285, all three always drawn. Sky → Shared uses camera-centred mattes on 287–289 with the same panorama. Its Forth is in its own form (`cv-light`, `cv-warm`, numbers by `n`), and its windows' stagger is 13 steps of an hour |
| Dutch village | `director.py`: `sky_forth` (with `all_layers` for the `DUTCH_SKY_ALL` probe) | the windows' Forth |
| Yule Lads' Cove | `timeline.py`: `daylight`, `warmth`, `sky` for each Sky detail set (`drawn`), `light_writes`, `window_lit` | the lane's lamps (17:20 to 05:45); `director.py`'s Forth, which its VM test compares with the timeline |
| Lantern Bridge | `timeline.py`: `daylight`, `warmth`, `sky`, `light_writes`, `window_lit` | the lanterns (17:20 to 05:45); `director.py`'s Forth, as Yule's |
| Cloudgate Gompa | `timeline.py` (clockexpr, compiled to its director): `daylight` with clockexpr's `sm` (`smooth=`), `sky` with `ite=` and `THRESHOLDS_GOMPA`, `light_writes` | its warmth, `dl * (1 - dl) * 4`: `warmth` multiplies in another order, the same number in another Forth expression; the windows' four stagger groups and block cells |
| Marigold Plaza (planned) | the [plan](../../plans/2026-12-12-mexican-cuckoo-village.md#world-and-life): `daylight`, `warmth`, `sky`, `light_writes`, `window_lit`, `sky_forth` | the clock house's day-night aperture and lit dial; its candles and lamps; a violet night, if Will wants it, needs a night tint the builder does not have yet |

## The skydome

```mermaid
flowchart LR
    P["daylight panorama<br/>about 3:1, horizon at horizon_v"] --> R["resize 1024 × 256,<br/>seamless (48 columns),<br/>flat nadir"]
    Dk["optional painted dusk<br/>(same composition)"] --> R2["same steps"]
    R --> Day["Day layer<br/>1024 × 256, scale .997,<br/>wf_opacity .999"]
    R --> Ni["Night layer: × 0.14, 0.20, 0.36<br/>1024 × 256, scale 1, opaque"]
    R --> Wa["Twilight: × .95, .60, .38 + .06, .015, 0<br/>512 × 256, scale .994, wf_opacity .999"]
    R2 -.->|"replaces the tint"| Wa
    Day --> M["one dome mesh, 64 × 24,<br/>faces turned inwards, wf_prelit,<br/>a Mesh matte, Moves Between Rooms"]
    Ni --> M
    Wa --> M
```

**The builder** is `wflevels/clock_common/sky_dome.py`, `build(root, here, source, prefix, cells, radius, centre_z, height, horizon_v, dusk_source=None, alternate=None, layer_scales=None, transparent_base=False, flat_nadir=True)`. It adds `<prefix>Night`, `<prefix>Day` and `<prefix>Warm` actors on visibility cells `cells` (typically 284, 285, 286, with 287, 288, 289 for the German shared sky). Optional `layer_scales` supplies three scales for the night, day and warm layers; the defaults remain `(1.0, 0.997, 0.994)`. With `transparent_base=True`, the night material uses opacity 0.999 and the scales may be equal. Yule Lads' Cove ships this with all three scales 1.0 ([pitfalls](#pitfalls)); retain the defaults elsewhere until verified. Each layer is a **Mesh matte** ([Backgrounds](../../level-building.md#backgrounds--the-matte)): the engine draws it round the camera's eye, behind the world, farthest Distance first, from the GPU cache even while it fades. `Distance` is the radius times the layer's scale, so Night is drawn first, then Day, then Twilight, all after the solid world and only where it left the screen empty. The dome is built round 0, so its horizon sits at eye level and `centre_z` no longer moves it. Its users: the Dutch village, Yule Lads' Cove, Lantern Bridge and Cloudgate Gompa through `build`; the Advent level through its private helpers; the German village through `build` when Sky is Shared.

| Village | radius | centre_z | height | horizon_v | Panorama |
|---|---|---|---|---|---|
| Dutch | 30 | 4 | 20 | 0.83 | painted (Codex) |
| Yule Lads' Cove | 37 | 3.5 | 26 | 0.62 | procedural, NumPy with a fixed seed (`paint_sky.py`) |
| Lantern Bridge | 34 | 3.5 | 24 | 0.80 | painted |
| Cloudgate Gompa | 88 | 10 | 60 | 0.55 (a cloud sea in the lower half) | painted day and a separately painted dusk |

### Recipe

1. **Paint one daylight panorama**, about 3:1 (the HOWTO's 2172 × 724), with no buildings, people, animals, vehicles or text, and plain ground along the bottom (or a deliberate lower half, such as Gompa's cloud sea). Save it as `<name>-panorama-source.png` in the level directory. Codex paints it; a procedural painter is fine if it is seeded and in the repository.
2. **Note its horizon** as a fraction from the top (`horizon_v`). The dome maps the horizon ring to that row and clamps v to 0.02 … 0.95, so the zenith and nadir take the panorama's top and bottom rows ([`dome`](day-night-and-sky/day_night.py)).
3. **Size the dome** to stay inside the far clip and nearer than the fog's start distance. It follows the camera, so it no longer has to enclose the camera route (before 2026‑12‑16 it did, and [`encloses`](day-night-and-sky/day_night.py) checked it).
4. **Call the builder** with three free visibility cells.
5. **Make room for the textures:** the three layers are 1024 × 256, 1024 × 256 and 512 × 256. The Dutch village's `textile.flags` gives a 2048 × 1024 page and a 1024 × 1024 permanent page, and its desktop capture passes `--vram-width=4096 --vram-height=2048 --vram-slot-width=2048 --vram-slot-height=1024 --vram-perm-width=1024 --vram-perm-height=1024`; the HOWTO asks for a 48 MB `ROOM` in the standalone wrapper. Count the pages in the budget.
6. **Drive it from the director** ([the recipe](#the-recipe)); [`sky_forth`](day-night-and-sky/day_night.py) generates the Dutch village's Forth, which a test pins to that level's output. It reads the second of the day from `<p>-look-sod`, the word of the standard [Time of day](#settings) setting, so put `choice_word` and `seconds_word` from [time_of_day.py](../../../wflevels/clock_common/time_of_day.py) before it. The windows and lamps read the same word; the hands and the show never do.
7. **Check the real engine** at 06:00, 12:00, 18:00 and 23:00, and along the whole camera route at each.

### A painted dusk

Tinting cannot make alpenglow (pink peaks under a darkening sky), so Cloudgate Gompa passes `dusk_source`, a second painting of the same composition, for the twilight layer, at twilight opacity 0.85. Its plan records that the painted dusk has the same horizon and scale but **different peaks**, so the crossfade reads as a dissolve between two skies, not a relight: ask Codex to repaint the day panorama itself, given as the reference, and name exactly what to keep. The dusk painting is used at both dawn and dusk.

### Nadir flattening

The builder fades the bottom 40 rows of each layer (in Blender's bottom-up order) to the mean of the lowest 20, so the dome's nadir shows one ground colour instead of radial streaks. Since 2026‑12‑18 this is optional: `flat_nadir=False` keeps the panorama's own bottom rows in the day layer, its tints and a painted dusk, for a village whose lower half is scenery (Gompa's cloud sea). Every village still builds with the default, **Gompa included**: dropping the flattening changes Gompa's sky, so it waits for Will's say. `GOMPA_FLAT_NADIR=0 bash wflevels/monastery_village/build.sh` builds the variant to compare; [`check_sky_dome.py`](day-night-and-sky/check_sky_dome.py) checks both settings.

### Stars as shapes that twinkle

The [Triple-axis Tourbillon](../../../wflevels/triple_axis_tourbillon/README.md) has a sky made for looking at: the stars are small shapes on Mesh mattes, not paint on the dome, so they stay sharp. Bright stars are split into groups whose opacity the director changes every frame, which makes them twinkle, and one streak is turned and faded for a shooting star. The star plan and the director words are in [`sky.py`](../../../wflevels/triple_axis_tourbillon/sky.py); the [plan](../../plans/2026-12-24-tourbillon-starry-sky.md) has the measurements behind the twinkle and what changed in the build.

## Lights, windows and night materials

Use the same local time and **Time of day** override for point lights as for windows. For an evening porch, start with `night = (1 - daylight)^2`, where daylight runs from 0 to 1. Multiply by the house and window gates, then apply the result to the authored lamp power and emission scale. At half daylight this gives a quarter of the night intensity. Recompute from the authored values each frame so a clock jump or resume immediately restores the intended brightness.

For a permanently lit hearth, leave that envelope off its point and wick. Use `SCENE_EMISSION` only if every emitter should follow the same fade. Applying both the global and the local fade compounds them. For staggered porches, set the power of hidden or unselected fixtures to zero. Check at noon, halfway through dusk, after dark and on a jump back to noon. See the [lighting HOWTO](../lighting.md) and [mailbox examples](../../reference/scripted-light-controls.md).

Disable **Receive local light** separately on prelit faces that should stay unaffected by a passing lamp.

- **Prelit** (`wf_prelit`): the sky layers, windows, lamps, candle flames, a dial face that glows at night. Prelit materials ignore the base directional and ambient lights, so they keep their colour when the Sun and Ambient dim. Everything else is lit and follows the light table.
- **Lit windows** are separate actors on their own cells (or a UV swap on one mesh, as Marigold Plaza plans), shown when the house is shown, Window lights is on, and the clock is past the window's stagger. Yule Lads' Cove: window *i* comes on at 17:30 + (5*i* mod 8) × 7.5 min and goes off at 05:30 plus the same ([`window_lit`](day-night-and-sky/day_night.py)); the lane's lamps come on at 17:20 and go off at 05:45.
- **Flames** flicker as a pure function of the clock (the German village's Option A: two shapes swapped by visibility at 2.3 and 3.7 revolutions a second), and follow the dusk blend and Window lights.
- **Daylight-gated life** (Gompa's villagers set out only while daylight is above 0.3) reads the same envelope.
- **Never a veil over lit details:** a large translucent box darkens what is behind it, including windows; use the light mailboxes instead.

## Settings

| Setting | Type | Default | What it does | Status |
|---|---|---|---|---|
| **Window lights** | live checkbox | On | Hides lit windows, lamps and flame glow; the sky and lights still change | Standard |
| **Time of day** | live radio | Local | Local / Dawn / Day / Dusk / Night. Changes the look only, never the hands or the show: the sky, the lights, the windows and the lamps show 06:15, 12:00, 18:06 or 23:00 instead of the real time ([time_of_day.py](../../../wflevels/clock_common/time_of_day.py), `choice_word` and `seconds_word`) | [Standard for clocks](../../level-building.md#standard-level-settings) since 2026‑12‑15; the one departure from T1 |

The setting's Dawn and Dusk are not the midpoints of the two fades, which are the same picture ([above](#the-recipe)): 06:15 is pale with most windows dark, 18:06 is deeper with most windows lit. Yule Lads' Cove follows it since 2026‑12‑17 (it showed 06:00 and 18:00, one and the same picture). One level is older than the standard: the Advent level offers Dusk / Follow the clock / Day / Night.

## Verification

1. **Plain-Python tests** (the Linux container): the envelope at 05:29, 05:30, 06:00, 06:30, 17:29, 17:30, 18:00, 18:30 and midnight; the light table's ends; the dome cells by day, at dusk and at night; each window's stagger; enclosure of the camera route. [`test_day_night.py`](day-night-and-sky/test_day_night.py) is the pattern.
2. **The VM test:** the director against `timeline.py` at those times and after jumps both ways.
3. **Captures** (desktop engine under Xvfb, `WF_WALL_CLOCK`): 06:00, 12:00, 18:00, 23:00 in the front view and along the whole route; a start inside each crossfade; jumps forward and back; Window lights off; the dial at night.
4. **Cost on cast1:** the crossfade (three domes) against day (one), three launches each. The reference is Cloudgate Gompa (2026‑12‑16): Dusk 27.2 fps, Day 29.4.

## Pitfalls

- **Three stacked full-screen domes drawn all the time** cost Lantern Bridge 6 to 7 fps on cast1 (the Dutch director's comment); draw only the layers a moment needs. That was before Mesh mattes; since 2026‑12‑16 the engine skips the parts of the sky the world covers, and Lantern Bridge has not been measured again.
- **Faint triangle-edge lines** can show through translucent layers during crossfades. Close spacing removed lines in sampled PC views but produced severe interference on a Lenovo tablet. Yule ships equal-sized layers with a translucent night base (2026‑12‑17 release), checked on only some GPUs and views; see the [comparison and device evidence](../../diagnostics/yule-sky-seam-2026-12-14/README.md). Test each target GPU before adopting it elsewhere. Lantern Bridge retains the original spacing.
- **A dome too small** for the Journey: a camera outside the twilight layer sees through it. Check every route point.
- **Unlit windows that darken at night**: give them a prelit material.
- **A separately painted dusk that does not match** the day panorama's skyline dissolves rather than relights.
- **A lazy Blender image saves nothing**: the builder calls `image.scale` to load the pixels before saving (the Dutch generator notes the same for its atlas).
- **Phase from seconds since midnight** loses float precision for anything that cycles; the envelope itself is fine at second resolution.

## Open items

- Decide whether Gompa's cloud sea drops the nadir flattening (`GOMPA_FLAT_NADIR=0` builds it; a visual change, so Will's call).
- Verify Yule's transparent-base approach across the remaining target GPUs and
  camera views before adopting it in other villages. The close-spacing
  alternatives failed on the tablet.
- A distinct dawn, if a village wants one.
- Describe mailboxes 3048 to 3051 in full in [level-building.md](../../level-building.md).
- The Advent level depends on the builder's private helpers; a public API for a single-layer sky would remove that.

---

Provenance: the HOWTO's "World and light", "Day and night recipe" and "Building a skydome"; the German day-night plan (`docs/plans/2026-11-24-german-cuckoo-village-day-night.md`) and the German village's `daynight.py`; the shared builder `wflevels/clock_common/sky_dome.py` and its users (the Dutch village's `generate.py`, `director.py` and `capture.py`, Yule Lads' Cove's `generate.py`, `paint_sky.py`, `layout.py`, `timeline.py` and README, Lantern Bridge's and Cloudgate Gompa's `generate.py`, `layout.py` and `timeline.py`, the Advent level's generator and `forth.py`); the sky sections of the Cloudgate Gompa plan (`docs/plans/2026-12-02-himalayan-monastery-cuckoo-village.md`) and the Yule Lads' Cove plan (`docs/plans/2026-12-02-icelandic-cuckoo-village.md`); the engine's `mailbox.inc`.

## Moon phase and glow

For the reusable lunar calculation, phase meshes and phase-scaled halo, see [Moon phase and glow](moon-phase-and-glow.md).
