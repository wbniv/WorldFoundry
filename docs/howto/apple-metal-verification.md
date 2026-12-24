# Verify Metal materials and Walden Pond

Set `WF_METAL_SUITE=1` in the Codemagic build environment for each Debug workflow below. Check remaining Mac minutes before dispatch. Each workflow builds its own application. Ordinary builds leave these extra runs off.

## macos-desktop-debug

[The capture runner](../../tests/check_macos_metal_suite.py) uses a fixed clock, a 20 Hz simulation step and backend frame 20. It requires Metal initialization and saves each PNG and process log under `metal-suite/`. The same build renders both sides of every comparison.

| Scene | What to inspect |
|---|---|
| Walden Pond | Summer dusk, four adults and twelve ducklings. Compare wash, flock visibility, rain and screen drift individually with the stationary reference. |
| Baseline | Flat, Phong and Cel teapots occupy the same row in separate captures. |
| Færy Garden | Night bloom off and on. Inspect the halo around lit windows. |
| Sea Stars | Compare absorption at zero and full strength. |
| Midnight Painters | Require draws of both IMPA and SKYI. Inspect the relief on the sky and painted surfaces. |

The runner rejects blank frames, missing captures and pairs with fewer than 50 changed pixels. Inspect the PNGs as well. A visible difference alone cannot establish visual parity. The workflow also compiles the [Metal material variants](../../tests/test_metal_style_variants.py) for macOS and the iPhone device SDK using Xcode's Metal tools.

On Linux, rehearse the camera, settings and pixel comparisons with the following command. It skips Metal assertions and provides no Apple verification.

```sh
python3 tests/check_macos_metal_suite.py engine/wf_game /tmp/metal-rehearsal --gl-fixture
```

## ios-simulator-debug

The [simulator gate](../../tests/check_ios_metal_suite.py) requires all five scenes on iPhone and Walden Pond on iPad. It checks the per-process Metal startup, frame checks, simulator verdict after background and resume, screenshot detail and both painted draws. Review `ios-level-*-launch.log` and `ios-level-*-screenshot.png`. Simulator evidence covers launch and rendering on that runtime. Physical iPhone and iPad performance requires device testing.

The Walden check uses authored reflections on Metal. Live planar reflections require a backend implementing `BeginPlanar`.
