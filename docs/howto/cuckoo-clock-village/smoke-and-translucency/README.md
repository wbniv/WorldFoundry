# Smoke, steam, cloud and translucency: attached resources

The files a village plan or build copies or imports for chimney smoke, steam, cloud seas, snow, translucent sheets and the depth checks that keep faces from flickering. The standard they implement is [smoke-and-translucency.md](../smoke-and-translucency.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [zfight.py](zfight.py) | `coplanar_overlaps` (differently coloured faces of one model in one plane, overlapping: Yule Lads' Cove's check, unchanged) and `stacked_problems` with `upward_faces` (flat layers across models less than 3 cm apart: decals over water, paving over a block, a sill over a plinth). Plain Python on [clock_mesh.py](../../../../wflevels/clock_common/clock_mesh.py) meshes. |
| [translucency.py](translucency.py) | `crossed_cards` and `smoke_pose` (the textured smoke cards of Cloudgate Gompa and Yule Lads' Cove, their rise, fade and growth, and with `wind` the cove's turning drift and lean); `smoky` (Gompa's smoke hours); `puff_column` (three spheres, the cove's first smoke); `cloud_disc` and `cloud_sea` (translucent mist layers over an opaque floor); `snow_group` and `snow_drop` (crossed-triangle flakes moved a group at a time); `effective_opacity` (how stacked layers add up); `sm`, `frac`, `sin_rev`. Plain Python. |
| [example_translucency.py](example_translucency.py) | The worked example. Writes `example-translucency.png` and `example-translucency.json`. |
| [example-translucency.png](example-translucency.png) | A chimney whose stack top lies in the cap's plane (found) beside the fix; one smoke puff's opacity and rise over its 9 s cycle; stacked opacity for 1 to 4 layers; a cloud sea in section. |
| [example-translucency.json](example-translucency.json) | The example's numbers. |
| [test_translucency.py](test_translucency.py) | The tests: the checks' and builders' rules; that they reproduce Yule Lads' Cove's chimney check, smoke cards and wind-blown smoke pose, Cloudgate Gompa's smoke cards, smoke pose, cloud sea, snow and snow motion, and the decal heights of the Dutch village and Lantern Bridge **exactly**; and the engine facts the sub-HOWTO states (the opacity mailbox reaches slot 0 and is quantised; translucent triangles are sorted back to front, never depth-written, never baked, at most 8192 a frame; the exporter's flags and its `OPAC` chunk). |

**Using them.** From a village's generator, `scene.py` or tests:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/smoke-and-translucency')
import zfight as Z, translucency as TR
```

Copy a file into the level only if the level must build without this tree; otherwise import it, so a fix reaches every village.

**Who imports them** (2026‑12‑12): Cloudgate Gompa's `town.py` builds its smoke cards, cloud sea and snow with `crossed_cards`, `cloud_sea`, `cloud_disc` and `snow_group`, and its `timeline.py` poses them with `smoke_pose` and `snow_drop`, passing clockexpr's `frac`, `sm` and `sinr` so the director it emits is unchanged (rebuild byte-identical); `scripts/clock_dependencies.py` tracks `translucency.py` for it. Yule Lads' Cove's `tests/test_iceland_cuckoo_village_faces.py` imports `zfight.coplanar_overlaps`; its generator and timeline still build and pose their own smoke, which the tests compare with the module.

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/smoke-and-translucency/test_translucency.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/smoke-and-translucency && python3 example_translucency.py'
```

**Not extracted** (gaps):

- **The Blender materials.** `wf_opacity`, `wf_prelit`, `wf_double_sided` and `wf_alpha_cutout` are set in each generator with its own helpers (Yule Lads' Cove `generate.py`, Gompa `generate.py`, which also picks the smoke texture through `texture_selection.py`). They need `bpy`; the sub-HOWTO's [materials table](../smoke-and-translucency.md#materials-the-four-properties) lists what to set.
- **Gompa's smoke texture** (`textures/src/chimney-smoke.png`, 128 pixels) belongs to that level; a village's wisp comes from Codex.
- **The director lines** for smoke, snow and cloud drift are in each village's own Forth dialect; the module gives the formulas and the tests compare them with the shipped timelines.
- **Gompa's summit plume, spray and drifting cloud puffs**: small one-off actors whose numbers the sub-HOWTO tables give; not worth a builder.
- **The veils** (dimming the whole view with translucent boxes) are documented in [level-building.md](../../../level-building.md#changing-the-look-at-run-time-without-light-control-translucent-veils), with their own spike; not repeated here.
- **The condo's optical sheets** (one two-sided sheet per pane, collision faces on a zero-opacity material) are in a level outside the villages; the sub-HOWTO states the rule they prove.

The measured costs live in one place, the sub-HOWTO's [table](../smoke-and-translucency.md#what-it-costs), not in code.
