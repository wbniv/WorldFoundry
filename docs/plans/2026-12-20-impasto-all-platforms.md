# Impasto on every World Foundry renderer

**Goal** — Paint ridges should catch changing light on a Chromecast, in a browser and on Apple devices just as they do on desktop GL. A material artist should assign the effect once in Blender. The Midnight Painters is the first acceptance scene.

[Material shader design](2026-12-20-material-shaders.md) · [Shader HOWTO](../howto/shaders.md) · [Village and sky](2026-12-20-midnight-painters-sky.md) · [Android baseline](../diagnostics/midnight-painters-2026-12-20/deployment.md)

## Delivery order and status · 20 December 2026

**Android → WebGL 2 → Metal.** Both effects ran in the Android app and the WebAssembly game before the Metal port began. [Deployment and capture results](../diagnostics/midnight-painters-2026-12-20/deployment.md) include the release hash, device jobs and browser details.

| Stage | Verified | Still open |
|---|---|---|
| 1 · Android | Cast1 drew the village with both programs. Three ten-second windows measured 30.0, 30.5 and 30.6 FPS. Both Chromecasts verified the release hash. | Cast2 playback after personal use, Android lifecycle checks and fixed-camera performance sweeps |
| 2 · WebGL 2 | Chrome ran the full local build and relinked both effects after forced context loss without GL errors. The isolated pixel test also passed. | Hardware GPU comparisons beyond SwiftShader |
| 3 · Metal | The macOS and iOS backend now contains both MSL variants. Five source tests passed. | Apple compilation and playback. The native test skipped on Linux because the Apple toolchain is absent. |

## What changes on screen

| Surface | Program | What to look for |
|---|---|---|
| Haystack bodies, six selected cypresses, café plaster | `IMPA` | Moving highlights follow the scene lights and the viewer. Keep the existing strengths of 80%, 51% and 35%. |
| Painted panorama | `SKYI` | Ridges catch light as the hour changes. Rotating the camera leaves highlights anchored to the brushstrokes. Relief starts at 95%. |
| Fields, loose straw, branch tips, clock face, painters and ordinary buildings | `STND` | No new shading, even where two surfaces share pigment. |

Keep twelve cottages, four farms, the 25 m spire, the camera and the night-only star schedule. Remove the extra fixed side light from the [prelit sky generator](../../wflevels/midnight_painters/painted_sky.py). Keep the original prelit panorama for comparison. Keep both **slope maps**. They describe the shape of the paint and supply the renderer with the data it needs to calculate lighting each frame.

## Why the earlier Cast1 image differed

The [material loader](../../wfsource/source/gfx/rendobj3.cc) already resolves the FOURCC, parameters and companion atlas rectangle. The [draw wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) already records the binding. The [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) previously limited both impasto selection and painted-sky capability to Linux desktop. Android and WebGL share that file. The [Metal backend](../../wfsource/source/gfx/metal/backend_metal.mm) previously inherited the empty binding and sky methods. A working menu slider alone therefore cannot prove the GPU drew raised paint.

## Implementation order

1. **Restore the comparison and pin the reference.** Undo only the fixed lighting added to the prelit maps. Rebuild the level and settings. Retain the existing asset format, FOURCCs and desktop reload interface. Capture the café, cypresses, close haystack, noon sky and late sky with the same camera and time for each comparison.
2. **Share renderer inputs.** Put the time palette and clamping in one C++ implementation. Keep hour, relief and star weight separate. Preserve material changes across queued draws and flush before switching bindings. Use the existing linear RGB555 slope encoding and companion UV transform on every backend. Keep the renderer independent of level names.
3. **Enable shared GL impasto.** Use the same built-in shader bodies with the existing 330 core and 300 ES headers. Check fragment precision, derivatives, uniform linkage and texture units. Bind pigment to 0, reserve 1 for indexed palettes and bind relief to 2. Preserve compact and streamed geometry. Keep runtime source reload separate from support for shipped effects.
4. **Android first.** Build both ARM ABIs. Freeze the 21-clock release APK and verify the packaged levels, settings and rotation. Use coordinator-owned Cast1 and Cast2 sessions. Respect reservations and verify installed hashes separately from playback. Check both FOURCCs on the device, the live settings, context recovery and a return to an ordinary clock. Preserve saved choices.
5. **WebGL 2 next.** Draw both shipping programs in a browser. Check response to the light and to the sky controls, force context loss, recreate resources and compare pixels after restoration. Record the browser and renderer. Run the WebAssembly game where available and distinguish game results from shader-only tests.

**Metal follows Android and web.** Finish the Android and WebGL work first. Record the evidence and any outstanding device checks for both before starting work in the Apple backend. A successful desktop build alone does not satisfy either milestone.

6. **Implement Metal on macOS and iOS.** Add cached MSL variants for the two FOURCCs. Pass eye-space normals and positions only for lit impasto. Match the UV derivative basis, mirrored islands, small-triangle guard, distance fade, three lights and glint. Use the same panorama math and star channel as GL. Bind the companion texture and effect parameters only for eligible draws. Keep ordinary, indexed, cutout, styled, blended and UI pipelines intact.

Across all three stages, verify the actual program selected for each effect. A missing companion or unsupported draw must leave an ordinary material visible and issue a useful diagnostic. Only advertise a working sky path. Switching materials, rotating levels and resuming the app must never carry stale atlas bindings into the next draw.

## Evidence required for sign-off

| Target | Check |
|---|---|
| Linux desktop GL | Run the mixed-material fixture and fixed camera captures. Confirm zero strength restores ordinary lighting and a failed reload preserves the last working program. |
| Android GLES 3 | Build both ARM ABIs. Verify both shader paths on Cast1 and Cast2. Check sleep/resume, clock rotation and a second launch. |
| Browser WebGL 2 | Compile and draw both shipping ES programs in a real WebGL 2 context. Test context loss and restoration. Record browser and renderer. |
| macOS and iOS Metal | Compile both MSL variants with Apple tooling. Compare the same poses on a Metal device, including non-paint controls. Source tests alone leave this row open. |

**Visual checks.** Compare the same pigment at zero and nonzero relief. Move the light with the camera fixed, then move the camera with the light fixed. Inspect a mirrored UV seam, distant ridges and a neutral slope. Check that zero sky relief retains the time palette, midday has no stars, and night stars still fade independently. Run an ordinary clock after the village.

**Performance checks.** Report FPS in successive ten-second windows after warm-up, with the counter visible. Use live controls in one build, a fixed camera and fixed time. Sweep sky relief 0%, 95%, 0% with surface settings held constant. Measure surface relief separately with sky settings fixed. Record device, resolution, settings, memory and any dropped samples. The earlier Cast1 Journey run measured 38.7, 38.3 and 37.5 FPS with prelit sky and ordinary surfaces. Its moving camera makes it a playback reference only.

Record build, device and evidence for each row. Mark unavailable hardware explicitly. Keep desktop-only developer reload and unrelated renderer effects outside this port.
