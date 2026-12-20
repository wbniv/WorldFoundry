# Five villages on the shared day-night module

**Status:** Shared day-night logic built 2026‑12‑18. German sky selector integrated 2026‑12‑20. TODO item: "Move the Dutch village, Yule Lads' Cove, Lantern Bridge and Cloudgate Gompa onto the shared day-night module." Will, the same day, added the German (Alpine) village ("why is it not included in the refactor/normalization?"), Marigold Plaza's plan, and the HOWTO: "this should be standard for all villages".

The standard is [Day, night and the sky](../howto/cuckoo-clock-village/day-night-and-sky.md); its module is [`day_night.py`](../howto/cuckoo-clock-village/day-night-and-sky/day_night.py) ([README](../howto/cuckoo-clock-village/day-night-and-sky/README.md)). Its tests already proved that it reproduces each village's sky, lights and windows. This plan makes the villages call it, so the recipe lives in one place, and proves that no level changed.

## What calls the module

| Village | File | Calls | Stays local, and why |
|---|---|---|---|
| German village (Cuckoo Village) | `daynight.py`, `forth.py`, `timeline.py` | `daynight.appearance` is `daylight` and `warmth` (wrapped to the day); `forth.py`'s `cv-daynight` takes the envelope's times, `OPACITY`, `RGB` and its light table, now the module's `LIGHTS_GERMAN`; `timeline.py` takes its dawn and dusk (`DAWN`, `DUSK`, `FADE`) for the windows | [Live sky choice](#the-german-sky-on-the-shared-builder-as-a-live-setting), custom Forth and 13 window groups |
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

The December 18 refactor kept every level visually unchanged. The later German sky selector adds a visible setting.

Two optional arguments were added to the module, so a clockexpr level can call it (both default to the old behaviour): `daylight(…, smooth=sm)` and `sky(…, ite=None)`. A test builds a clockexpr programme from them and checks it against the plain recipe.

Every level keeps its own `DAWN`, `DUSK` and `LIGHTS` in `layout.py` (Dutch: `director.py`) and passes them in; the module's tests pin them to the module's tables.

## The German sky on the shared builder, as a live setting

In **Level Settings → Sky**, choose **Original** (default, 0) or **Shared** (1). Both use the Alpine panorama. The shared builder applies its own tints, seam fade and nadir flattening. The selector follows Trees in `CuckooVillageSettings`. All 297 previous actor indices are unchanged.

| Sky | Actors | Visibility cells | Drawing |
|---|---|---|---|
| Original | `AlpineSky` | Day 284, Night 285, Warm 286 | Three world meshes centred at z = 10 |
| Shared | `AlpineDome` | Night 287, Day 288, Warm 289 | Camera-centred Mesh mattes behind the scene |

The director updates the Day and Warm opacity of both sets every frame. It hides the unselected set. Shared draws Night when daylight < 0.999, Day when daylight > 0.001 and Warm when warmth > 0.005.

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

### Desktop verification on 2026-12-20

At 18:00 on June 15 the live form switched Original → Shared → Original in one running player. Visibility cells 284–289 went from `111000` to `000111` and back to `111000`. [Player settings capture](2026-12-18-day-night-module-adoption/german-sky/live-settings.png) · [Design mockup](2026-12-18-day-night-module-adoption/german-sky/settings-sky.html)

The standalone grew from 14,151,680 to 15,392,768 bytes (+1,241,088). Both builds exceed the 9 MiB budget in `tests/test_cuckoo_village_size.py`. The selector keeps both sets of assets available for live comparison.

Matched frames use the same Linux player, June 15 with time frozen, Still camera, 1280 × 720, frame 20 at 20 Hz and no FPS overlay. Original looks consistent with the previous level, with small pixel differences. The table counts pixels where any RGB channel changed and gives the mean absolute channel difference over the whole frame on a 0–255 scale.

| Local time | Previous vs Original pixels | Mean difference | Original vs Shared pixels | Mean difference |
|---|---:|---:|---:|---:|
| 06:00 | 1,126 | 0.0005 | 274,164 | 5.1610 |
| 12:00 | 1,393 | 0.0007 | 271,431 | 7.9318 |
| 18:00 | 1,136 | 0.0005 | 274,164 | 5.1610 |
| 23:00 | 611 | 0.0003 | 273,533 | 2.8027 |

Original is on the left and Shared on the right. Rows follow the table from dawn to night.

![Alpine panorama at four times of day](2026-12-18-day-night-module-adoption/german-sky/comparison.jpg)

## Nadir flattening

`sky_dome.build` takes `flat_nadir=True`. With `False` the bottom rows of each layer (day, its tints, and a painted dusk) keep the panorama's own pixels. The default is unchanged for every village, **Cloudgate Gompa included**: turning it off for the cloud sea changes how Gompa's sky looks, so it waits for Will's say. To try it, build Gompa with `GOMPA_FLAT_NADIR=0` (the generator reads it; `scripts/level-build.sh` forwards `GOMPA_*`). `check_sky_dome.py` checks both settings.

## December 18 refactor before the sky selector

Each level (five, with the Dutch village again after the German change, because its director uses the German `forth.py`'s words) was rebuilt in the Blender container (`bash wflevels/<level>/build.sh`) before and after the change, and the `.lev`, the `.iff` and the `-standalone.iff` compared byte for byte. Separately, every timeline's `frame()` was compared by `repr` (exact floats and dict order) at 504 moments with several settings, and each director's full Forth text, with a stand-in actor index: identical (`snap-before.txt` and `snap-after.txt`, both SHA-256 `d1ea70c26481b8d4…`). For the German village, which has no `frame()`, the same for `window_states` every 97 s, `all_poses` every 997 s, the director's Forth, and `daynight.appearance` every 37 s from −01:00 to 25:00: all identical except the envelope at 40 of 2530 samples, in the dusk half, by at most 2.2 × 10⁻¹⁶ (one unit in the last place: `warmth` is `4 d (1 − d)` of `d = 1 − q`, where the old code wrote `4 q (1 − q)`). `appearance` feeds only tests, never the level, which is byte-identical.

Two builds of every level before the change were identical (the builds are deterministic). The rebuilt `.iff` files differ from the committed ones, and so does the German `.lev`, before any change: the open TODO item "The committed Clocks levels no longer match what their sources build". The refactor excluded generated levels. The December 20 integration includes the rebuilt German level.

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
