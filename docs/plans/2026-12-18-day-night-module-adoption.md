# Five villages on the shared day-night module

**Status:** built 2026‑12‑18. TODO item: "Move the Dutch village, Yule Lads' Cove, Lantern Bridge and Cloudgate Gompa onto the shared day-night module." Will, the same day, added the German (Alpine) village ("why is it not included in the refactor/normalization?"), Marigold Plaza's plan, and the HOWTO: "this should be standard for all villages".

The standard is [Day, night and the sky](../howto/cuckoo-clock-village/day-night-and-sky.md); its module is [`day_night.py`](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py) ([README](../howto/cuckoo-clock-village/day-night-and-sky/README.md)). Its tests already proved that it reproduces each village's sky, lights and windows. This plan makes the villages call it, so the recipe lives in one place, and proves that no level changed.

## What calls the module

| Village | File | Calls | Stays local, and why |
|---|---|---|---|
| German village (Cuckoo Village) | `daynight.py`, `forth.py`, `timeline.py` | `daynight.appearance` is `daylight` and `warmth` (wrapped to the day); `forth.py`'s `cv-daynight` takes the envelope's times, `OPACITY`, `RGB` and its light table, now the module's `LIGHTS_GERMAN`; `timeline.py` takes its dawn and dusk (`DAWN`, `DUSK`, `FADE`) for the windows | **The sky, `alpine_sky.py`**: see [below](#the-german-sky-stays-its-own). Its Forth form (`cv-light`, `cv-warm`, numbers by its `n`, all three domes always on in `cv-vis`), which `sky_forth` does not write; its window stagger, 13 steps of an hour, not Yule's 8 steps of 7.5 minutes |
| Dutch village | `director.py` | `sky_words` returns `sky_forth('quay-sky', 'cv', …, all_layers=SKY_ALL)` | the windows' Forth (not in the module) |
| Yule Lads' Cove | `timeline.py` | `daylight`, `warmth`, `sky` once for each Sky detail set (with `drawn`), `light_writes`, `window_lit` | the lane's lamps (17:20 to 05:45, not in the module); `director.py`'s Forth (the module's `sky_forth` reproduces only the Dutch form) |
| Lantern Bridge | `timeline.py` | `daylight`, `warmth`, `sky`, `light_writes`, `window_lit` | the lanterns (17:20 to 05:45); `director.py`'s Forth, as Yule's |
| Cloudgate Gompa | `timeline.py` (clockexpr, compiled to its director) | `daylight` with clockexpr's `sm` (both for the sky and the villagers' daylight gate), `sky` with clockexpr's `ite` and `THRESHOLDS_GOMPA`, `light_writes` | warmth: Gompa writes `dl * (1 - dl) * 4`, `warmth` writes `4 * d * (1 - d)`; the same number, but a different Forth expression, so calling `warmth` would change the level's script. The windows' four stagger groups and the block cells |

```mermaid
flowchart LR
    M["day_night.py<br/>(the HOWTO's module)"] --> DD["Dutch director.py<br/>sky_forth → Forth text"]
    M --> YT["Yule timeline.py<br/>plain floats"]
    M --> LT["Lantern Bridge timeline.py<br/>plain floats"]
    M --> GT["Gompa timeline.py<br/>clockexpr expressions"]
    GT --> GD["Gompa director.py<br/>compiles the programme to Forth"]
    YT -.->|"VM test compares"| YD["Yule director.py<br/>own Forth"]
    LT -.->|"VM test compares"| LD["Lantern Bridge director.py<br/>own Forth"]
    DD --> LEV[".lev → .iff<br/>byte-identical before and after"]
    GD --> LEV
    YD --> LEV
    LD --> LEV
```

No visible surface: the change must not alter any level, so there are no mockups.

Two optional arguments were added to the module, so a clockexpr level can call it (both default to the old behaviour): `daylight(…, smooth=sm)` and `sky(…, ite=None)`. A test builds a clockexpr programme from them and checks it against the plain recipe.

Every level keeps its own `DAWN`, `DUSK` and `LIGHTS` in `layout.py` (Dutch: `director.py`) and passes them in; the module's tests pin them to the module's tables.

## The German sky stays its own

`alpine_sky.py` predates the shared builder, and moving it would change how the German village looks, so it stays (Will's call if it should move). It differs from `sky_dome.build` in:

- tints: night 0.20, 0.27, 0.40 (the builder 0.14, 0.20, 0.36); twilight × 0.90, 0.58, 0.36 + 0.05, 0.012, 0 (the builder × 0.95, 0.60, 0.38 + 0.06, 0.015, 0);
- no seam fade and no nadir flattening;
- the dome: radius 50, half-height 25, centred at z = 10 and its UV `0.65 − 0.75 φ/(π/2)`, where the builder's is `horizon_v − (horizon_v − 0.02) φ/(π/2)` about z = 0;
- the layers are `platform` Mesh actors, not Mesh mattes drawn behind the world, and Day is on cell 284 and Night on 285 (the builder: Night 284, Day 285);
- all three domes are always drawn.

Moving it would take a German sky on the builder (a Matte, the shared tints or a tint argument, a matching dome), new captures and Will's approval of the new look.

## The German sky on the shared builder, as a live setting

**Status:** in progress 2026‑12‑18. TODO item: "The German village's Alpine sky onto the shared sky builder". Will, 2026‑12‑18: "finish german village". The look is his call and he has not chosen, so both skies ship and a live **Sky** setting picks one ([unsure look → a level setting](../howto/cuckoo-clock-village.md#settings-and-sound)), with the **original Alpine sky as the default**, so the shipped look does not change until he chooses.

**Design.** The generator builds both: `alpine_sky.build` exactly as before (Day 284, Night 285, Warm 286, `platform` meshes), and `sky_dome.build` from the same panorama with the prefix `AlpineDome` on three free cells (Night 287, Day 288, Warm 289), with a dome matching the Alpine one where the builder allows (radius 50, half-height 25, `horizon_v` 0.65; `centre_z` 10, which a Mesh matte ignores because it is drawn round the camera's eye). The builder's own tints, seam fade and nadir flattening apply; nothing in the builder changes, so no other village moves. The new actors are added after every existing one, so no existing actor's index moves. A new field **Sky** (`Original|Shared`, radio, live, default 0) is appended to `CuckooVillageSettings` after Trees (a pre-approved settings-holder change, by the Numerals chain). The director:

- `cv-vis` writes the Alpine cells 284 to 286 as 1 while Sky is Original and 0 while it is Shared (they were always 1);
- `cv-daynight` writes the envelope's opacities to both skies' Day and Warm layers, and the shared sky's cells as the module's `sky` does (night while daylight < 0.999, day while > 0.001, twilight while warmth > 0.005), times Sky = Shared.

```mermaid
stateDiagram-v2
    [*] --> Original: default (Sky = 0)
    Original --> Shared: Level Settings, Sky
    Shared --> Original: Level Settings, Sky
    state Original {
        [*] --> A: AlpineSky Day, Night, Warm (284 to 286) drawn always, platform meshes in the world
    }
    state Shared {
        [*] --> M: AlpineDome Night, Day, Warm (287 to 289), Mesh mattes behind the world, only the layers the moment needs
    }
```

[![Level Settings form replica, Sky focused](2026-12-18-day-night-module-adoption/german-sky/settings-sky.png)](2026-12-18-day-night-module-adoption/german-sky/settings-sky.html)

**Rejected:** a build switch (a `CUCKOO_SKY` variable choosing one sky at build time, as `GOMPA_FLAT_NADIR` does). It would keep the default level byte-identical, but Will could only compare the two on a PC capture, not on the TV, and the HOWTO asks for a live setting when a look is undecided. Its cost, the second sky's textures and actors, is measured below. **Also rejected:** giving the builder a tint argument so the Alpine tints could be kept on the shared builder: that is a third look nobody asked for, and the comparison Will needs is the old sky against the standard one.

**Proof that the default did not change.** A setting adds a field and six actors, so the level's bytes change; the default's look must not. Frames at dawn, noon, dusk and night from the level before the change and from the new level with Sky at its default are compared pixel for pixel, and the Forth that the default runs is compared with the old.

## Nadir flattening

`sky_dome.build` takes `flat_nadir=True`. With `False` the bottom rows of each layer (day, its tints, and a painted dusk) keep the panorama's own pixels. The default is unchanged for every village, **Cloudgate Gompa included**: turning it off for the cloud sea changes how Gompa's sky looks, so it waits for Will's say. To try it, build Gompa with `GOMPA_FLAT_NADIR=0` (the generator reads it; `scripts/level-build.sh` forwards `GOMPA_*`). `check_sky_dome.py` checks both settings.

## Proof that nothing changed

Each level (five, with the Dutch village again after the German change, because its director uses the German `forth.py`'s words) was rebuilt in the Blender container (`bash wflevels/<level>/build.sh`) before and after the change, and the `.lev`, the `.iff` and the `-standalone.iff` compared byte for byte. Separately, every timeline's `frame()` was compared by `repr` (exact floats and dict order) at 504 moments with several settings, and each director's full Forth text, with a stand-in actor index: identical (`snap-before.txt` and `snap-after.txt`, both SHA-256 `d1ea70c26481b8d4…`). For the German village, which has no `frame()`, the same for `window_states` every 97 s, `all_poses` every 997 s, the director's Forth, and `daynight.appearance` every 37 s from −01:00 to 25:00: all identical except the envelope at 40 of 2530 samples, in the dusk half, by at most 2.2 × 10⁻¹⁶ (one unit in the last place: `warmth` is `4 d (1 − d)` of `d = 1 − q`, where the old code wrote `4 q (1 − q)`). `appearance` feeds only tests, never the level, which is byte-identical.

Two builds of every level before the change were identical (the builds are deterministic). The rebuilt `.iff` files differ from the committed ones, and so does the German `.lev`, before any change: the open TODO item "The committed Clocks levels no longer match what their sources build". This work does not commit level outputs.

`bash wflevels/<level>/build.sh` on the unchanged tree (`before2`) and on the finished tree (`final`):

| Output | Before (SHA-256, first 16) | After | |
|---|---|---|---|
| `wflevels/dutch_cuckoo_village/dutch_cuckoo_village.lev` | `5500065d8e971dcf` | `5500065d8e971dcf` | identical |
| `wflevels/dutch_cuckoo_village.iff` | `7889758537f6c11c` | `7889758537f6c11c` | identical |
| `wflevels/dutch_cuckoo_village-standalone.iff` | `635a5a0c2983b171` | `635a5a0c2983b171` | identical |
| `wflevels/iceland_cuckoo_village/iceland_cuckoo_village.lev` | `c074f3d9f1c052da` | `c074f3d9f1c052da` | identical |
| `wflevels/iceland_cuckoo_village.iff` | `bc278f21c3a382fa` | `bc278f21c3a382fa` | identical |
| `wflevels/iceland_cuckoo_village-standalone.iff` | `a1974a12321265df` | `a1974a12321265df` | identical |
| `wflevels/lantern_bridge/lantern_bridge.lev` | `41a9daf873a7b6ce` | `41a9daf873a7b6ce` | identical |
| `wflevels/lantern_bridge.iff` | `ddb4be870b74980a` | `ddb4be870b74980a` | identical |
| `wflevels/lantern_bridge-standalone.iff` | `7bf2b00f7089dea8` | `7bf2b00f7089dea8` | identical |
| `wflevels/monastery_village/monastery_village.lev` | `6066f045d4a70beb` | `6066f045d4a70beb` | identical |
| `wflevels/monastery_village.iff` | `265576d0b4f0502e` | `265576d0b4f0502e` | identical |
| `wflevels/monastery_village-standalone.iff` | `cc2898221add1de5` | `cc2898221add1de5` | identical |
| `wflevels/cuckoo_village/cuckoo_village.lev` | `12fa0985b1b2fb71` | `12fa0985b1b2fb71` | identical |
| `wflevels/cuckoo_village.iff` | `53d9ba00da61b18d` | `53d9ba00da61b18d` | identical |
| `wflevels/cuckoo_village-standalone.iff` | `6eec8bad214d8ef8` | `6eec8bad214d8ef8` | identical |


## Verification

1. `scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/day-night-and-sky/test_day_night.py`

    With `tests/test_cuckoo_village_daynight.py` (the German envelope and its real-VM test):

    ```
    ..................                                                       [100%]
    18 passed in 7.18s
    ```
    PASS (15 of them the module's; the German VM test failed once only because the zForth sources were not yet in the sparse tree).

2. `WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh blender --background --factory-startup --python docs/howto/cuckoo-clock-village/day-night-and-sky/check_sky_dome.py`

    ```
    sky_dome copies agree
    ```
    PASS (now also checks `flat_nadir=False` for the day layer, its tints and a painted dusk).

3. Each level's own self-test: `python3 wflevels/<level>/timeline.py` in the Linux container (Yule, Lantern Bridge, Gompa).

    ```
    == iceland_cuckoo_village
    timeline selftest: OK (closest neighbours 1.79 m apart, tightest gate 0.18 m, Journey up to 1.28 m/s, lap 223 s, widest u=0.97; figures top out at v=-0.10 below the dial -0.03 and hatch -0.02; dial 15.5 % of picture height)
    == lantern_bridge
    timeline selftest: OK (loop 30.91 m at up to 1.72 m/s; closest performers 0.31 m apart; tightest door 0.03 m; dial 10.6 % of picture height)
    == monastery_village
    timeline selftest: OK (closest dancers 2.40 m; dial 10.5 % of picture height; camera moves at most 3.13 m/s; ...)
    ```
    PASS. The levels' suites (`tests/test_cuckoo_village_forth.py`, `_daynight`, `test_dutch_cuckoo_village.py`, `test_iceland_cuckoo_village.py`, `test_lantern_bridge.py`, `test_monastery_village.py`): 24 passed, 38 skipped, 1 failed for a file missing from the sparse tree (`wflevels/minute_machine`); with it, `test_cuckoo_village_forth.py` 5 passed. The 38 skips are Lantern Bridge's and Gompa's real-VM tests, which need `oas2oad` (`task build-test-tools`), not built in this worktree; their directors' Forth and timelines are identical to before, so their outcome cannot have changed.

4. Rebuild each level before and after and compare the outputs' SHA-256: all 15 identical (the table above). `GOMPA_FLAT_NADIR=0` gives the same `.lev` and a different `.iff` (`4f68e127af325d4d…`): the knob changes only the sky's textures.

### Checklist

- [x] Tests: steps 1 to 3.
- [x] Baseline failures: none in the module's tests before the change; the one level failure was the sparse tree's.
- [x] Generated files: the rebuilt `.iff` and `.lev` files are not committed (they differ from the committed ones before any change).
- [x] Real target: every level rebuilt byte-identical; no engine or device run needed, as nothing the engine loads changed.
- [x] Evidence: hashes above; snapshots in `~/tmp/day-night-module/`.
- [x] Shared state restored: the shared checkout untouched; the worktree's level outputs restored to the committed versions.
- [x] Docs: the HOWTO, the sub-HOWTO and its README, the five levels' READMEs, Marigold Plaza's plan.
- [x] TODO: moved to Done; two follow-ups added (Gompa's nadir captures, the German sky).
- [x] Commits: on `2026-new-level`.
- [ ] Cleanup: the worktree stays for follow-ups (asked).

**Not verified:** Lantern Bridge's and Gompa's real-VM tests (skipped, above); any engine capture (not needed: the level bytes are unchanged).
