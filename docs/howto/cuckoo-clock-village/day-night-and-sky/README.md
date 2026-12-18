# Day, night and the sky: attached resources

The files a village plan or build copies or imports for its day-night cycle and skydome. The standard they implement is [day-night-and-sky.md](../day-night-and-sky.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md). The skydome itself is built in Blender by the shared sky builder, `wflevels/clock_common/sky_dome.py`, which stays where it is: a level generator imports it from there.

| File | What it gives a plan |
|---|---|
| [day_night.py](day_night.py) | The recipe as plain Python: `daylight` and `warmth` from the local second of the day; `light_writes` (Sun and Ambient colours into mailboxes 3048 to 3050) with the light tables in use (`LIGHTS_DUTCH`, also Yule Lads' Cove; `LIGHTS_GOMPA`, also Lantern Bridge; `LIGHTS_GERMAN`); `sky` (the day and twilight domes' opacity, mailbox 3051, and which of the three domes to draw; `drawn` for a level with two sets of domes or a Sky On/Off setting); `window_lit` (Yule Lads' Cove's fixed window stagger); `sky_forth` (the Dutch village's director words, generated, following the Time of day setting). The setting itself is [time_of_day.py](../../../../wflevels/clock_common/time_of_day.py), shared by every clock. Copies of the sky builder's steps without Blender: `seamless`, `flat_nadir`, `night_tint`, `warm_tint`, `dome` (vertices, UVs, faces), `LAYERS` (sizes, scales, opacities), and `encloses` (every camera point inside the innermost dome). numpy only for the pixel steps. |
| [example_day_night.py](example_day_night.py) | The worked example: daylight, warmth, the Sun's colour and the domes drawn over 24 hours, and the Dutch panorama's day, twilight and night tints. Writes `example-day-night.png`. |
| [example-day-night.png](example-day-night.png) | The example's picture. |
| [test_day_night.py](test_day_night.py) | The tests: the recipe at the HOWTO's check times, dawn and dusk giving the same pair, the light table's ends, the layers drawn, a jump, the Time of day setting's five moments, the dome's shape and enclosure, the pixel steps; and that the module reproduces Yule Lads' Cove's sky opacities, light colours, dome cells (both Sky detail sets, and Sky Off) and window cells at 168 times of day, the German village's envelope every 37 s of a day, the Dutch village's sky Forth text exactly, and Cloudgate Gompa's and Lantern Bridge's light tables; the Dutch text pinned literally, so a module change that would change the level fails here; that `daylight` and `sky` built with clockexpr (Gompa's form) evaluate to the plain recipe; and that the engine still defines mailboxes 3048 to 3051. |
| [check_sky_dome.py](check_sky_dome.py) | Run in the Blender container: proves the copies (`seamless`, `flat_nadir`, the tints, the layer table, `dome` for four shipped domes) equal `sky_dome.py`'s own, that the builder turns every face inwards, and that `flat_nadir=False` keeps the bottom rows the default flattens. |

**Who uses them** (standard for every village since 2026‑12‑18, [plan](../../../plans/2026-12-18-day-night-module-adoption.md)): the German village's `daynight.py`, `forth.py` and `timeline.py` (`daylight`, `warmth`, the envelope's times, `LIGHTS_GERMAN`); the Dutch village's `director.py` (`sky_forth`); the `timeline.py` of Yule Lads' Cove and Lantern Bridge (`daylight`, `warmth`, `sky`, `light_writes`, `window_lit`) and of Cloudgate Gompa (`daylight`, `sky`, `light_writes`, as clockexpr). Each was proved unchanged by rebuilding it byte for byte.

**Using them.** From a village's `timeline.py`, director generator or mockup script:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/day-night-and-sky')
import day_night as DNS
```

From the Blender generator, the sky builder:

```python
sys.path.insert(0, str(ROOT / 'wflevels/clock_common'))
import sky_dome
sky_dome.build(ROOT, HERE, '<name>-panorama-source.png', '<Prefix>Sky', (284, 285, 286),
               radius=..., centre_z=..., height=..., horizon_v=..., dusk_source=None)
```

**Running the checks** (in the containers, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/day-night-and-sky/test_day_night.py
WF_CONTAINER_IMAGE=blender scripts/in-linux-container.sh \
    blender --background --factory-startup --python docs/howto/cuckoo-clock-village/day-night-and-sky/check_sky_dome.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/day-night-and-sky && python3 example_day_night.py'
```

**Not extracted** (gaps):

- **The sky builder stays in `wflevels/clock_common/`.** Moving it would touch five level generators; this directory copies its non-Blender steps and proves the copies, and a future change to `sky_dome.py` must keep `check_sky_dome.py` passing.
- **Nadir flattening is optional** in the builder since 2026‑12‑18 (`flat_nadir=False`; `flat_nadir` here copies the step itself). Every village keeps the default, Cloudgate Gompa included, until Will decides on its cloud sea (`GOMPA_FLAT_NADIR=0` builds the variant).
- **Cloudgate Gompa's director** is written in `clockexpr` (`P.var`, `ite`), not Forth text, with its own thresholds (`THRESHOLDS_GOMPA`) and twilight opacity 0.85. Its timeline calls `daylight` with clockexpr's `sm` (`smooth=`), `sky` with clockexpr's `ite` (`ite=`) and `light_writes`, which return expressions; `sky_forth` reproduces only the Dutch form, and Gompa's warmth stays its own (`dl * (1 - dl) * 4`: `warmth` multiplies in another order, which would change its Forth).
- **The German village's Alpine sky** (`alpine_sky.py`) predates the shared builder and stays its own: its tints, dome, cells and Mesh (not Matte) layers differ, so the builder would change how it looks (the [sub-HOWTO](../day-night-and-sky.md#who-uses-the-module) lists the differences). Its envelope, light table (`LIGHTS_GERMAN`) and window times come from this module since 2026‑12‑18.
- **The Advent level** calls the builder's private helpers (`_dome`, `_seamless`, `_flat_nadir`, `_save`) for its single winter sky and its Time of day layers; nothing here changes that.
- **Window staggers** differ per village; only Yule Lads' Cove's is copied, as an example.
