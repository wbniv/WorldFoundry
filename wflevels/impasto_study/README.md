# Impasto study

Run `wflevels/impasto_study/run.sh` with a desktop build. Watch the highlights move around the gold ring over a 20-second cycle. In Level Settings, turn off **Sweep light**, change **Sun bearing**, then slide **Surface relief** from 100 to 0. The colour and dark seams remain while the rounded highlights disappear.

The study shares the Midnight Painters settings object. Its village, clock and sky controls have no effect here. The three paint controls work live. To hold the light at the centre of its arc, run

```sh
wflevels/impasto_study/run.sh '--property=MidnightPaintersSettings.Sweep light=0'
```

Rebuild with `bash wflevels/impasto_study/build.sh`. The generator replays the [original Blender study](../../docs/plans/2026-12-31-world-foundry-2-card-artwork/render.py) with seed 23. It samples the highest of 600 overlapping elliptical strokes at each texel, shades the seams and packs the height gradients and gloss mask into a second texture. Blender previews the pigment. The [IMPA shader](../../docs/howto/shaders.md#check-impasto-in-the-shipping-renderer) lights the relief on a single quad in World Foundry. The fixed camera hides the lack of physical thickness at the edges.

## Android

Build with `wflevels/impasto_study/device_apk.sh`. It packs the standalone, builds both ARM variants in the Android container, verifies the packaged level and freezes a release APK under `build/coordinator-artifacts/impasto-study/`. The launcher entry **Impasto Study** uses its own package `org.worldfoundry.wf_game.impasto`. Run `python3 wflevels/impasto_study/launcher.py` after replacing the release gallery capture to refresh its icons and TV banner.
