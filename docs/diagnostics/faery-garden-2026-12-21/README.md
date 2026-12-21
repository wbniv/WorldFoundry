# Færy Garden · Lighting review

## Night · 22:08

![Lantern light, cottage thresholds, fireflies and a reflection on the pond](Lit.png)

The **Still** camera holds the clock at the left of the stream. The clock marks and hands are prelit. Only the window panes, hour petals, lantern, porch and fireflies emit light. The cottage lights switch with their houses. The moving lamp and the cottage fixtures can illuminate nearby surfaces independently of bloom.

## The lantern round · 17:58

![Under the bridge from Journey at second 26](Journey26.png)

**26 seconds** · Journey follows the village route while the keeper passes below the stone arch. The renderer checks the light path against a box inside the arch. This approximation does not follow every stone.

![The keeper flies low above the water at second 33](Still33.png)

**33 seconds** · The rippled water material reflects the travelling lamp. The streak depends on the camera, the position of the light and the surface mask.

![The porch is lit at second 47](Still47.png)

**47 seconds** · The wick switches on at second 46. The director recomputes the state from wall time even if the level starts midway through the errand. The porch is at the oak, so removing optional houses leaves the route intact.

## What UV2 changes

**10:08 · Still**. The first texture layer reuses moss, bark and stone. The second layer gives each receiving triangle its own area in the [baked lightmap](../../../wflevels/faery_garden/textures/irradiance.png). Look at the banks, the bench and the underside of the arch. The water has its own reflection material.

![Daylight without baked illumination](DayNoBake.png)

![Same camera and time with the UV2 lightmap enabled](DayBake.png)

The browser review includes a draggable divider and both texture sheets. [Blender setup and rebake instructions](../../howto/shaders.md#author-lighting-in-blender) explain how to author another receiver.

## Reproduce the desktop review

Run these from the checkout root. The capture tool fixes the wall clock, checks the camera against the reference spline and hides the FPS overlay for the artwork. Use live playback with the counter on for performance measurements.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh --dev
bash scripts/clocks-levels.sh update faery_garden
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/faery_garden/capture.py /build/garden-review DayBake DayNoBake Lit Stream NoBake Half Third Unlit Sources Blur Spill Journey26 Still33 Still47
```

At 1280 × 720, the camera checks for **DayBake**, **DayNoBake**, **Lit**, **Stream**, **NoBake**, **Half** and **Third** reported 0.0 mm deviation. Compare at the same wall time and camera, counting pixels with a difference greater than three out of 255 in any colour channel.

| Pair | Time | Changed pixels | Maximum channel change |
|---|---|---:|---:|
| DayBake and DayNoBake | 10:08 | 117,261 | 102 |
| Lit and NoBake | 22:08 | 45,016 | 37 |
| Lit and Stream | 22:08 | 0 | 1 |

The Blender seam test exports two triangles sharing four base coordinates and six light coordinates with the second layer active. It checks missing and out-of-range coordinates. The atlas test verifies all 1,622 chart cells have distinct tiles with at least two texels of padding and rejects stale geometry. Imported UV2 islands on other models still need an artist’s overlap check.

The GLX test checks the production downsample and combine passes with visible and covered sources, resize, and restoration of the native viewport after selecting half resolution. Separate shader tests cover desktop GL, GLES and WebGL 2.

## Platform checks

Chrome 158 with SwiftShader ran the full WebAssembly garden at 708 × 398 with three filter levels. Forced context loss and restoration produced a second scene allocation and a fresh frame. Hardware WebGL testing remains open. The Metal implementation includes the second UV set, dual colour attachments and separate filter and composite passes. Source checks passed. Compilation with both Apple SDKs and playback on Apple hardware remain open.

### Cast1 optimization

[Lighting controls, individual effect costs and image comparisons](cast1-lighting.md) show the fixed-camera checks with the optimized renderer. Both switches together reached 26.25 and 26.50 FPS over two four-second windows.

### Cast1 playback

| Scene | First 10 s | Next 10 s | Last 10 s | Overall | Coordinator |
|---|---:|---:|---:|---:|---|
| Native · 1920 × 1080 | 4.3 FPS | 4.5 FPS | 4.3 FPS | 4.4 FPS | J‑8b785edbd07a |
| Auto · 640 × 360 | 19.2 FPS | 18.9 FPS | 19.1 FPS | 19.1 FPS | J‑d14110d19062 |

Both release packages contained 24 clocks. The coordinator verified the installed hashes and recorded SurfaceView presentations after 20 seconds of warm-up for one 30-second window per build. Both screenshots show the FPS counter. [Per-second counts and verified APK hashes](cast1.json) use the measurement anchor for each run. Overall FPS uses the measured presentation intervals.

Both runs used local night, Journey, seven cottages, six residents, water, foliage and fireflies. The default settings enable the baked light, lantern light, bridge shadow and reflection. Emission and exposure are 100%, bloom intensity and radius 65%, threshold 15%, softness 50%, quality 3. Only marked surfaces feed additive bloom. The two runs cover different points on the route and different builds. A repeatable cost comparison still needs a fixed camera and clock, three runs per setting on the same build, and individual feature toggles.

Android **Auto** selects a divisor of three at 1920 × 1080. The compact pass uses 8-bit colour and emission targets and keeps the composite, menus and FPS at display resolution. The clock face is part of the scene. Foliage, thin geometry and the water reflection lose detail, and intense highlights can clip. Switch **Lighting → Scene resolution** between Auto, Full, Half and Third while running. Other platforms default to full resolution.

Cast2 had a personal reservation during testing. Rotation, resume and persisted settings remain unverified in this build.

## Limits of this pass

The garden bake includes diffuse sky illumination and bounce on fixed geometry. The live directional light remains in the level. The bake modulates that shading. It does not yet provide independent direct and indirect layers, moving-object irradiance probes or a day and night atlas pair. The water material assumes a horizontal surface. It reflects the lamp, not the entire scene. The moving light uses one authored blocker. It cannot cast arbitrary mesh shadows.

The [implementation plan](../../plans/2026-12-21-faery-garden-lighting.md) retains the room and coloured-sphere studies and the platform acceptance criteria. The captures on this page demonstrate the garden implementation only.

## Recreate the lighting comparisons

From this directory, run the following commands. The first regenerates the two offline room references. The second embeds the current renderings and engine shader into a portable browser page.

```sh
blender -b --factory-startup -t 4 --python-exit-code 1 -P room_study.py
python3 review.py ~/tmp/faery-lighting-review.html
```

The three spheres are a controlled input to the shipping bloom shader. Use the mask slider to move a dark bar across them. Compare the gap between lights at two radii, then move intensity to zero. These controls affect only the test canvas.

### Reference measurements

![Direct illumination only](direct.png)

![Same room including four diffuse bounces](bounce.png)

These reference images use Blender Cycles, 128 samples, the same neutral sphere and clay reveal, and a fixed camera and exposure. Each reading averages an 8 × 8 patch in a floating-point EXR before the display transform. [Raw linear RGB readings](patches.json) include the pixel coordinates.

| Location | Direct only | Direct plus bounce |
|---|---|---|
| Clay reveal | 0, 0, 0 | 0.2421, 0.0707, 0.0164 |
| Floor | 0.1884, 0.2102, 0.2392 | 0.2243, 0.2424, 0.2717 |
| Sphere in shadow | 0, 0, 0 | 0.0697, 0.0641, 0.0565 |
| Recess | 0, 0, 0 | 0.0326, 0.0304, 0.0265 |
