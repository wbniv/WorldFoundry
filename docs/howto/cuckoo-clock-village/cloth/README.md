# Cloth on strings: attached resources

The files a village plan or build copies or imports for cloth on strings (prayer flags, papel picado, bunting, washing). The standard they implement is [cloth-and-flags.md](../cloth-and-flags.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [cloth_strings.py](cloth_strings.py) | The string builder: cord and sag, bounded organic spacing (4 % to the cap, at the cord and the tip, one shared shift by bisection), sizes and lean, seeded; 1 × 2 quad cloths and one-triangle pennants; UVs for the fin deformer, flat or printed (design by `u`, mirrored rounds). Also `gap_problems`, `counts` for the budget table, `fin_pose` (the engine's deformer in Python, for renders and checks), `clearance_problems` (cord plus height plus flutter against a `solid_at`), and the wave: `wave`, `hour_envelope`, `add_wave` (writes `P.fin` calls into a clockexpr director) and `fin_deform_forth`. Plain Python. |
| [cloth_texture.py](cloth_texture.py) | The strip: design columns, index encoding and decoding (TEXTURE_INDEXED), torn bottom edges (`tatters`), `strip_problems` (cord band whole, holes per design, columns wide enough), colour banks (`ramp_bank`), 256-colour tables and the DPLT payload, and `uv_layout_png` (which design each piece takes). Needs numpy; Pillow for the PNG helpers. |
| [example_string.py](example_string.py) | The worked example: eight printed cloths on a 4.8 m cord at the 30 % cap. Writes `example-string.png` and `example-string.json`. |
| [example-string.png](example-string.png) | Front elevation at rest and posed, the top view of the flutter at four phases, the stand-in strip, and each cloth's u range on its design. |
| [example-string.json](example-string.json) | The example's numbers: 8 pieces, 48 vertices, 32 triangles, the designs, the gap range, the wave step a piece. |
| [test_cloth.py](test_cloth.py) | The tests: spacing bounds at three caps, seeding, mesh shape, UVs, mirroring, the deformer copy, clearance, the wave, the texture helpers; that the shared builder, tatters and banks rebuild Cloudgate Gompa's shipped strings exactly (since Gompa's `flags.py` and `flagtex.py` call this module, 2026‑12‑12, that proof was the byte-identical rebuild of its standalone level, and these tests guard Gompa's wrappers); and the engine facts the sub-HOWTO states, read from the source. |

**Using them.** From a village's generator or `layout_data.py`:

```python
import sys; sys.path.insert(0, '<repo>/docs/howto/cuckoo-clock-village/cloth')
import cloth_strings as S
```

Copy the file into the level only if the level must build without this tree; otherwise import it, so a fix reaches every village.

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q docs/howto/cuckoo-clock-village/cloth/test_cloth.py
scripts/in-linux-container.sh bash -c 'cd /src/docs/howto/cuckoo-clock-village/cloth && python3 example_string.py'
```

**Not extracted** (gaps):

- Gompa's printed art (`flagtex._design`: the wind horse, script rows, the three jewels) belongs to that level and culture; a village's strip comes from Codex.
- The Blender side (mesh, UV layer and material from a string) is a dozen lines in Gompa's `generate.py`; it needs `bpy` and the level's material helpers, so it stays in each generator. The sub-HOWTO's recipe step 2 lists what it must set.
- Gompa's accumulated wind phase for its speed slider (`mg-wind-step` in its `director.py`) is Forth spliced into that level's director with its own cell numbers; the sub-HOWTO describes it, and a village that wants the slider adapts it.

The measured costs live in one place, the sub-HOWTO's [table](../cloth-and-flags.md#what-it-costs-on-cast1), not in code.
