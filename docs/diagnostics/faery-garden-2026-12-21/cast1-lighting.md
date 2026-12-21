# Færy Garden on Cast1

## Moving playback

**27.6, 27.8 and 27.3 FPS** over three successive ten-second windows, **27.6 FPS overall**. Cast1 job J‑6a86822463bf verified the full 24-clock release and ran Journey in local daylight with the FPS display visible after 20 seconds of warm-up. Auto selected 640 × 360, three bloom levels and both optimizations. [Per-second counts and verified APK hash](cast1.json) show the sample. The earlier 19.1 FPS Journey capture ran at night with a different camera pose. Use the controlled comparison below to judge the optimizations.

## Fixed-camera results

**26.25 and 26.50 FPS** with both optimizations enabled, compared with **17.00 FPS** in both windows with the two switches off. The controls were switched live in one Cast1 session, J‑54d7381e34c9. The two windows are from successive cycles in one run. [Window counts, device timestamps and verified APK hash](optimized.json) cover the complete phases. The final bloom-off window extends beyond the sample.

| Scene at 22:08:33 | First window | Second window |
|---|---:|---:|
| Both optimizations | 26.25 FPS | 26.50 FPS |
| Culling only | 21.50 FPS | 21.75 FPS |
| Compact composite only | 20.00 FPS | 20.00 FPS |
| Neither switch | 17.00 FPS | 17.00 FPS |
| Both at half resolution | 19.75 FPS | 20.00 FPS |
| Bloom off | 26.00 FPS | — |
| One bloom level | 26.00 FPS | 25.75 FPS |
| Cottage spill off | 26.75 FPS | 27.25 FPS |
| Lamp off | 26.25 FPS | 26.25 FPS |
| All local lights off | 27.75 FPS | 27.75 FPS |
| Baked light off | 26.00 FPS | 26.50 FPS |
| Reflection off | 26.25 FPS | 26.25 FPS |

The switch comparison holds the new shader and once-per-view uniform uploads constant. Turning off both controls still runs the new shader. This comparison measures the switches within one build. It does not measure the speedup over the previous release.

On Cast1, keep both optimizations on with three bloom levels at one-third resolution. Even removing all local lights fell short of 30 FPS. Disabling bloom or reducing the number of levels gave no measurable advantage for this view. Keep the effects. For further tuning, measure scene geometry and CPU draw submission against the remaining GPU work before reducing image quality.

### Interrupted earlier run

J‑48e0e075c7fb returned to the Android TV launcher during measurement. The coordinator marked it failed. The cause of the foreground change is unknown. [Partial windows](partial.json) use the surviving SurfaceFlinger timestamps and the earlier process’s monotonic markers retained in the subsequent app log. The complete all-effects window measured 19.00 FPS. With shadows off the windows measured 19.75 and 20.00 FPS, and with emission off they measured 19.25 and 19.00 FPS. These readings are for diagnosis only. They are excluded from the switch comparison.

## Controls

In **Lighting**, choose **Third** for a 640 × 360 scene on a 1920 × 1080 display. **Half** gives 960 × 540. Leave the FPS display on. The display, menus and counter keep their native resolution. The dial and hands are part of the 3D scene.

- **Compact composite** runs the glow and exposure calculation at scene resolution, then linearly scales the result. It reuses the emission texture after the final read. The renderer keeps the original path for full-resolution scenes, multisampled destinations and diagnostic views. The two paths differ slightly along bright edges because filtering happens on opposite sides of the tone curve.
- **Cull distant lights** skips the cottage loop outside the bounding box of lit fixtures. Inside it, each light stops contributing at its existing attenuation cutoff. The moving lamp has a seven-metre range. Water still checks the reflection independently.
- **Cottage spill** controls illumination on nearby surfaces independently of glowing panes. Switch **Window lights** off to extinguish the windows as well.

Only the GL family uses the first two switches. Other levels retain their ordinary render paths.

## Test method

Both diagnostic APKs use one garden and the same release configuration. A temporary wall clock of 22:08:33 freezes the Journey camera and all scripted motion. Settings use seven houses, six residents, water, fireflies, three bloom levels, 65% intensity and radius, 100% exposure and the authored emission mask. Each five-second phase starts from the same settings before changing the selected feature. The camera does not move as modes change.

The coordinator warms up for 12 seconds and records 120 seconds of SurfaceView presentations. A marker logged from the render thread records the device monotonic timestamp and phase number. Count presentations from 0.75 to 4.75 seconds after each marker. This excludes transitions and leaves a four-second window. Discard partial windows at the recording boundaries. Short windows resolve differences of 0.25 FPS. Small changes may reflect sampling variation.

To reproduce the optimized sweep, apply the [diagnostic patch](fixed-garden.patch) in a disposable copy of the source, build a clocks APK, and freeze it. The patch pins the wall clock for the entire test process. Keep it out of ordinary builds. Set the coordinator launch recipe to the Færy Garden level with the following JSON.

```json
{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"faery_garden"}}}
```

Use the phase sequence in [measure.py](measure.py) to read the coordinator evidence. The regular bundle contains neither the clock override nor the phase sequence.

```sh
python3 measure.py --baseline /path/to/baseline-evidence --partial-log /path/to/optimized-evidence/wf.log
python3 measure.py /path/to/optimized-evidence
```

The **No lamp** phase also removes the lamp reflection. **No local lights** removes both lamp and cottage spill. **No emission** zeros the emissive material gain after the light positions and intensities are calculated. **Bypass** returns to the ordinary renderer at 1920 × 1080, so that phase changes both shading and resolution.

For visual comparisons on desktop, the capture tool uses the same fixed instant, verifies the camera and hides the FPS counter. Run this command from the repository root after building the desktop development engine and level.

```sh
scripts/in-linux-container.sh xvfb-run -a python3 wflevels/faery_garden/capture.py /build/lighting-perf CastReference CastCull CastComposite CastBoth CastHalf
```

## Desktop image checks

The five desktop captures matched the reference camera to the reported 0.0 mm. With only culling changed, the two PNG files were identical at both composite settings. Changing only the composite order at one-third resolution changed the mean absolute RGB channel value by 1.105 of 255. The maximum individual change was 68 near high-contrast detail. Compositing first interpolates display colours during scaling, so narrow bright marks can look slightly dimmer.

**Third · Composite after scaling**

![Reference with the final composite at full output size](CastReference.png)

**Third · Composite before scaling and light culling**

![Optimized rendering with the same camera and time](CastBoth.png)

**Half · Composite before scaling and light culling**

![Higher resolution reference with both optimizations enabled](CastHalf.png)
