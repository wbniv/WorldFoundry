# Water: attached resources

The files a village plan or build copies or imports for water: canals, lakes, pools, rain on the water, waterfalls and fountains. The standard they implement is [water.md](../water.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [water.py](water.py) | `water_disc` (the whole water as one convex face), `scatter_glints` (thin boards 3 cm over the water), `rain_rings` (rings growing over five frames, one mesh a frame), `water_sway` and `bob` (the shipped motion formulas), `streak_layer`, `scroll_offset` and `wrap_is_hidden` (a falling sheet that flows without pulsing and wraps unseen), and the height constants `FLICKER_GAP`, `GLINT_LIFT`, `DECAL_LIFT`. Plain Python on [clock_mesh.py](../../../../wflevels/clock_common/clock_mesh.py). |
| [example_water.py](example_water.py) | The worked example: a 12 × 3 m canal with 24 glints and 30 rain impacts, and a three-layer simplified waterfall. Writes `example-water.png` and `example-water.json`. |
| [example-water.png](example-water.png) | The canal from above with the glints and rain frame 0, all eight rain frames by colour, and the waterfall at two moments beside its brink. |
| [example-water.json](example-water.json) | The example's counts: faces a frame, quads a layer, the lift and spacing. |
| [test_water.py](test_water.py) | The tests: the builders' rules; that they rebuild Lantern Bridge's water disc, the Dutch village's 64 glints and eight rain-ring frames, and Cloudgate Gompa's six streak layers and their fall **exactly**; that the shipped directors still sway the glints as the sub-HOWTO says; and the engine facts it states (the opacity mailbox and its slot, no UV-scroll mailbox, the fish and fin deformer words). |

**Using them.** From a village's generator or `town.py`:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/water')
import water as W
W.water_disc(t.mesh('Water'), 33.0, WATER_Z)
```

Copy the file into the level only if the level must build without this tree; otherwise import it, so a fix reaches every village. Lantern Bridge (`water_disc`), the Dutch village (`scatter_glints`, `rain_rings`) and Cloudgate Gompa (`streak_layer` in `town.py`, `scroll_offset` in `timeline.py`, which passes clockexpr's `frac` so the director it emits is unchanged) import it; each level's standalone rebuilt byte-identical after the move (2026‑12‑12).

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/water/test_water.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/water && python3 example_water.py'
```

**Not extracted** (gaps):

- **The Blender side.** Each generator turns the meshes into objects with its own material helpers (Dutch `materials.py`, Gompa `generate.py`: the streaks `wf_opacity` 0.55 and prelit, the sheets 0.4, the brink opaque and prelit). It needs `bpy`, so it stays in each generator; [water.md](../water.md#materials) lists what to set.
- **The director lines.** The sway, bob and fall are one Forth line each in every village's own dialect (`cv-…`, `lb-…`, clockexpr's `w(…)`); the module gives the formulas and the tests check the shipped lines, but it does not emit Forth.
- **The Lighthouse sea** (a tessellated disc posed by `fish-deform`, phase accumulated from the frame time): its generator and director are one script with that level's cell numbers. [water.md](../water.md#a-surface-that-moves) describes it.
- **Tide Harbour's water bars** (36 rigid bars heaving in two waves): not a standard, so not extracted.
- **Boats.** Every village's hull is its own shape; only the bob formula is shared.
- **Lantern Bridge's glint pattern** (46 quads on a modular pattern rather than random): `scatter_glints` gives the Dutch village's random scatter, which Lantern Bridge's water plan names as the recipe to follow.

The measured costs live in one place, the sub-HOWTO's [table](../water.md#what-it-costs), not in code.
