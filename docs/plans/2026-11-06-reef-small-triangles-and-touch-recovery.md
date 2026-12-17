# Reef small triangles and touch recovery: investigation and proposal

**Status (2026‑12‑17): the fix is implemented and on `2026-new-level`** (`f2cc71621` "Correct normals for small reef triangles", 2026‑11‑07; the restored catalogue models in `f704cec7e`); this plan does not record the [acceptance](#acceptance-and-evidence) Pixel captures or the A/B performance gate as passed. **Investigation and candidate authorized, 2026‑11‑06.** Will approved reproducing the failure and modifying the engine as needed for an identical-geometry candidate comparison. The first 18 catalogue pages changed geometry to survive export; those changes were workarounds and their existence does not establish that their geometry was the right result.

## Decision requested

Implement and compare a **face-specific engine correction** for small, valid triangles, as described below. Will explicitly approved the engine changes for the candidate comparison. The exact fixed-point implementation and degenerate-face policy still need to be established and tested before accepting the correction.

## What went wrong

The reef is authored at ×10 world scale. That does not make the normal of a small triangle intrinsically invalid. The current reef generator triangulates meshes and discards faces whose Blender area is below `0.00008` in engine-unit squared. Earlier revisions thickened or reshaped details so they would survive that filter. The filter also removes faces silently from the finished scene apart from build-log counts.

The loader in [`rendobj3.cc`](../../wfsource/source/gfx/rendobj3.cc) calculates a normal per face. [`CalculateNormal`](../../wfsource/source/gfx/face.hpi) takes an unscaled cross product and calls [`Vector3::Normalize`](../../wfsource/source/math/vector3.hpi), which asserts that its input length exceeds `Scalar(0,4)` (4/65536). A cross product's length is **twice the triangle area**, so this threshold rejects sufficiently small valid faces based on size, even when their direction is well defined. In fixed-point arithmetic the cross product may also lose precision before normalization. Actual coordinate quantization and exactly degenerate triangles need separate treatment: not every sub-threshold triangle is automatically recoverable.

```mermaid
flowchart LR
    A["Detailed source mesh<br/>valid small triangle"] --> B["Exporter triangulates"]
    B --> C["Current workaround<br/>delete area < 0.00008"]
    C --> D["Lost detail or geometry enlarged<br/>to survive cutoff"]
    B -. "without cutoff" .-> E["Loader: cross product<br/>magnitude depends on area"]
    E --> F["Normalize asserts below threshold<br/>even for a valid small face"]
```

The cutoff and the model changes should have prompted investigation of the normal calculation before they became the basis for acceptance. The existing catalogue is useful evidence of what changed, but its first pages should not be interpreted as approval of those workarounds.

## Proposed correction

1. **Reproduce before changing the engine.** Export a known small non-degenerate triangle and a truly degenerate triangle using the same coordinate and normal formats as the reef. Run the actual loader in the supported floating-point and fixed-point configurations. Record input positions, quantized positions, expected cross product, current result and the assertion. Compare with ordinary-sized geometry and the DFRM normal path. Do not infer that every failure in prior logs has this cause.
2. **Correct face normals locally.** With explicit permission, calculate face normals using sufficiently wide intermediate precision and scale before normalization so magnitude does not determine validity. Preserve the existing vertex winding and packed normal format. Handle actual degeneracy with a deterministic, documented safe result. Do not loosen or globally alter `Vector3::Normalize`; its other callers may depend on its contract. Establish the fixed-point overflow and rounding bounds rather than assuming float behavior transfers to every backend.
3. **Remove the workaround only after the loader is proven.** Remove the reef generator's blanket area filter. Re-export the current models, count faces surviving conversion and identify truly degenerate or quantization-collapsed faces separately. A diagnostic must identify the object and face and must not silently discard valid detail. Check signed vertex-index and memory limits without lowering the user's approved polygon budget.
4. **Restore the models deliberately.** Audit the first 18 catalogue entries against their original source and classify each change as cutoff-driven, intentional appearance refinement, or mixed. Restore cutoff-driven detail when technically recoverable; retain independent improvements only when they are actually desirable. Compare before/after renderings after each refinement, update the PDF, and inspect actual textured, lit output in both styles. Do not claim the simple swatches prove in-game quality.
5. **Benchmark before accepting the correction.** Measure the existing loader and the proposed loader with the **same exported meshes**. Isolate any normal calculation on the frame path as well as load time; correctness alone does not establish that the fix is affordable. Record memory too, at lower priority than runtime performance. Profiling the cost of additional geometry enabled by the fix is outside this benchmark.

```mermaid
flowchart TD
    A["Reproduce in real export + loader<br/>small valid / zero-area / quantized"] --> B{"Explicit engine<br/>permission?"}
    B -->|"No"| C["Discuss design and retain evidence"]
    B -->|"Yes"| D["Face-specific wide normal calculation<br/>preserve winding and packed format"]
    D --> E["Fixed + floating-point regression tests<br/>ordinary and deformed meshes"]
    E --> F["Remove blanket reef cutoff<br/>audit actual exported geometry"]
    F --> G["Review first 18 model changes<br/>restore cutoff-driven detail"]
    G --> H["Update catalogue after each refinement<br/>inspect both styles in game"]
```

## Performance and memory benchmark

The real loader reproduction, fixed-point regression, and paired host and Pixel measurements are recorded in [the measurement report](../diagnostics/reef-triangle-normal-2026-11-06/README.md). The candidate fixes the small valid face, preserves the ordinary control and returns zero for the degenerate control. Paired same-mesh host load timings show no median regression in either sampled style; the tail results are noisy. Three Pixel wide-idle samples and one movement workload per variant and style show near-60 FPS and small p95 differences; sampled memory varies between runs. Three instrumented level-construction samples per variant and style are also recorded, with outliers and no cold/warm or p95 conclusion. The full gate remains open: device peak memory was not measured; fixed-point host normal timings were added later below, and species reactions were not individually verified. An unnecessary follow-up install timed out and left a coordinator cleanup fence; reboot-and-readd J‑7f0fdd1debd8 verified the original Pixel APK and cleared it. The [18-page catalogue audit](../diagnostics/reef-triangle-normal-2026-11-06/catalogue-survival-audit.md) and initial scratch unfiltered export identified restoration candidates.

The generator now retains small valid faces and writes a per-object, per-face degeneracy report. The first catalogue restoration returns leather-coral polyps from radius 0.013 to the recorded original 0.010 while preserving the later deflation rig; page 49 compares the source meshes and page 50 shows Pixel close-ups in both styles. Both pinned level builds and the 34 reef tests pass. On the rebuilt rock meshes the original loader produces 26 non-unit normals in realistic and five in anime; the corrected loader produced unit normals for every tested face. The 240 newly small leather faces happened to be above the old loader's threshold, demonstrating that the former exporter filter was overly conservative for them. Both styles stayed open in Pixel wide and diagnostic close-up captures; the full menu APK was reinstalled and verified. The Lenovo was unavailable. The later restoration of the remaining entries is recorded below.

Freeze the baseline engine, candidate engine and level inputs with hashes and record build type, compiler, platform, device, renderer and runtime settings. Use the same engine configuration, scene, camera, resolution and workload in each paired comparison. Do not compare a release build to a debug build or a scene with filtered faces to an unfiltered scene and attribute the whole difference to the algorithm.

| Comparison | Engine | Geometry | What it isolates |
|---|---|---|---|
| A → B | current → corrected | identical current filtered mesh | Cost of the correction itself |
| Control | current → corrected | identical ordinary-size representative meshes | Regressions outside the reef's small faces |

For A/B, measure per-level load time and, where practical, the normal-calculation portion separately; include both a small-face-heavy synthetic mesh that both versions can load and identical realistic and anime reef levels. Record cold and warm loads, warm-up policy, sample count, individual results, median and p95. Use multiple interleaved or alternated runs to reduce ordering and thermal bias. Also measure steady-state frame time and FPS during a fixed wide idle and representative animation/reaction workload, with median, p95, worst frame and missed-frame rate. Verify whether the modified calculation is load-only or is also called during animation; benchmark any affected deformation/update path explicitly. Do not infer frame cost from load timing. Keep geometry and all other inputs identical within every comparison; separately validate smaller triangles for correctness without presenting their added-geometry cost as an engine-fix result.

For memory, compare peak and steady process memory with identical assets using the same metric on the same device, plus temporary allocation sizes where tooling exposes them. Report both absolute values and deltas; distinguish permanent per-face growth caused by the implementation from transient load-time scratch. Include realistic and anime assets and note measurement noise or unavailable metrics. Do not profile the memory cost of additional geometry. Avoid adding persistent per-face storage merely for the benchmark.

The flowerpot crown tentacles have also been restored from radius 0.013 to their documented original 0.010, preserving the later animation bindings. Catalogue page 51 compares the source meshes; both pinned level builds and all 34 reef tests pass, with 640 small nondegenerate flowerpot triangles retained in each style. An earlier Pixel recording job J‑dc05eb50ffb3 was cancelled while queued because the phone remained locked; subsequent close-up reviews completed as described below. An intermediate APK was installed and launcher-verified on the Pixel by J‑0781fdc75792; the latest restored APK was later installed by J‑3d1c8984d83a. The Lenovo was unavailable. The [recovered original edit diffs](../diagnostics/reef-triangle-normal-2026-11-06/original-export-survival-edits.md) give exact starting points for the remaining audit.

The remaining 16 catalogue entries have now been restored from the recovered source diffs; individual comparisons and the clam silhouette revision are in the catalogue. Both pinned builds and 34 reef tests pass. The [fixed-point host normal benchmark](../diagnostics/reef-triangle-normal-2026-11-06/README.md#fixed-point-normal-microbenchmark-and-peak-rss-20261107) compares the real old and new normal paths on 12,372 identical exported triangles. Its process high-water measurement has a parent-process floor and does not resolve a small memory delta. Device peak memory remains open. Pixel wide and diagnostic close-up recordings in both styles completed. The flowerpot has visible faceting and texture stretching; the revised closed clam has a smoother edge but still looks flat gray, and the anime view has broken outlines on nearby branching coral. The full restored APK was installed and launcher-verified on the Pixel; see the catalogue audit for evidence and job IDs.

Run the reproducible host benchmark for both fixed- and floating-point implementations where supported. Run the paired game workload on the Pixel through the coordinator, with the original APK and settings restored. Use the Lenovo only if available. Chromecast gates remain deferred until Will changes the current device restriction. Archive commands, environment, input hashes and raw samples alongside the summary, and state whether each run actually completed.

**Proposed performance gate for discussion:** with identical meshes, the corrected loader should not increase median load time by more than 5% or cause a reproducible regression in frame-time p95 beyond measurement noise; investigate and present a tradeoff before accepting any miss. This is a proposed criterion, not an existing measurement or a mandate to remove detail. Report memory deltas and investigate material growth; memory is secondary and no arbitrary hard memory cap is imposed here. The existing 120-second device performance gate remains separate and unverified.

## Acceptance and evidence

- A small **non-degenerate** exported triangle that failed before loads without an assertion and produces a finite, correctly oriented unit normal within the chosen packed-format tolerance. Cover different scales and orientations.
- Truly degenerate and quantization-collapsed examples follow the documented fallback without NaNs, crashes or invented surface detail. The tests distinguish these from merely small valid faces.
- Existing normal, rendering and deformation tests pass on relevant fixed- and floating-point configurations; ordinary-size winding, shading and packed normals remain compatible. Include cases crossing DFRM curve boundaries and both outline and non-outline meshes where applicable.
- Both reef levels build with the cutoff removed, report face counts and any true degeneracy, respect index limits and retain the approved budget. Audit feather star, crab, shrimp and the other affected models from actual exported files.
- Update the before/after catalogue for every restoration or visual revision. Capture the textured, lit in-game scene in realistic and anime styles on the Pixel, and perform the remaining reaction checks through an owned coordinator session. The Lenovo can be used if available. Chromecasts remain unplugged and outside the current authorized device set until Will changes that instruction.
- The identical-geometry A/B performance comparison and memory measurements above are recorded with raw evidence. Resolve or explicitly discuss a measured performance regression before calling the fix accepted; report memory changes separately. The cost of geometry enabled by the fix is not part of this profiling. No detail is reduced merely to pass an unmeasured budget.
