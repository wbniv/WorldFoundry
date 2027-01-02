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

## Cast1 · Isolated generator benchmark

**No new rendering FPS measurement.** The [prepared pond’s moving camera](../2027-01-02-maple-density/README.md) averaged 30.80 FPS at full density with a paired five-second low of 29.9 FPS. The native test has no camera, renderer or frame presentation. It cannot establish a change in FPS, a swap hitch or the worst stretch of gameplay.

Cast1 completed coordinator job J‑1286c5dfe541 on 2 January 2027 with the armeabi-v7a native suite. [Collected results](cast1.txt) passed framing and exit checks. All seven parent and millimetre-quantized socket signatures matched the desktop run. This does not establish bitwise identity of the entire mesh.

The [probe](../../../tests/maple_runtime_probe.cc) reports normalized CPU scanlines at 59.94 Hz and 1,125 scanlines per refresh. These are elapsed-time equivalents, independent of measured physical scanout. The first seed 42 build used 416.89 scanlines. Its retained vector capacities totalled 1,018,240 bytes excluding temporary allocations, staging, renderer storage and allocator overhead.

| CPU operation | Samples | Median scanlines | p95 scanlines | Max scanlines |
|---|---:|---:|---:|---:|
| Build seed 42 at 100% | 60 | 190.10 | 209.95 | 254.70 |
| Build seed 42 at 75% | 60 | 882.62 | 938.37 | 1,018.52 |
| Build seed 42 at 50% | 60 | 741.18 | 769.55 | 783.86 |
| Change seed and bend together | 60 | 153.98 | 163.93 | 177.88 |
| Blend 6,737 positions with varying wind | 600 | 16.65 | 20.96 | 43.93 |

The three density builds rotated order each trial. Full density emits every shoot directly. Reduced density reserves outer corners across view directions and repeatedly fills the largest gap. At 75% that search runs longer than at 50%. Keep the selection order in the level provider and reuse its prefixes while the same crown is active. Invalidate on structural edits. Do not repeat selection for age, tint or wind. Measure cache memory and verify identical selected shoots before adopting this optimization.

Rebuild with `python3 scripts/device_native_tests.py build --maple`. The measured APK had SHA-256 `7b4fd28d438724c0abadc48a1139a245c535686abeedfe8b4c1d77d3e5fe2013`. Use the coordinator for the check and evidence retrieval. Compare live publication against the same baked geometry on the moving pond route, including edits at the slow stretches, before choosing defaults.
