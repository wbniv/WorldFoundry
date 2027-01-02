# Garden maple · Offline geometry checks

**The level can keep its own recipe.** The [shared validation test](../../../tests/generated_mesh_contract.cc) reads positions and indexed triangles from both the maple and the aquatic plant generators without copying their internal layouts. [The proposed engine interface](../../plans/2027-01-02-runtime-japanese-maple.md) also needs to handle an empty spatial cell, which occurs in freshwater seed 65535.

## Blender 5.0.1

The [fixture producer](poses.cc) calls the same [C++ generator](../../../wflevels/japanese_maple/runtime_tree.h) used by the native benchmark. The [import check](preview.py) builds the existing Garden bark, early leaves, tips and spray objects with the level’s Blender material setup. It checks triangle counts, mesh validity, UV layer presence, the six growth poses and wind coordinates with a tolerance of 0.000001 m. All four specimens passed with default form settings and full shoot density.

| Seed | Garden vertices |
|---:|---:|
| 42 | 6,737 |
| 43 | 5,170 |
| 298 | 5,430 |
| 65535 | 5,435 |

Seeds 42 and 298 share the same low eight bits. They produce distinct trees. These checks cover source coordinates and keys. They leave camera framing, rendered appearance, lighting, interpolation between keys and GPU uploads for the live comparison. The temporary fixture is local to this check. Neither the exporter nor the runtime consumes it.

Run from the checkout with the level’s spray texture available.

```sh
d=docs/diagnostics/2027-01-02-runtime-maple
test -f wflevels/japanese_maple/spray.tga || python3 wflevels/japanese_maple/spray.py
c++ -std=c++17 tests/generated_mesh_contract.cc -o /tmp/maple-contract
/tmp/maple-contract
c++ -std=c++17 "$d/poses.cc" -o /tmp/maple-poses
/tmp/maple-poses > /tmp/maple-poses.txt
blender --background --factory-startup --python-exit-code 1 \
  --python "$d/preview.py" -- /tmp/maple-poses.txt
```
