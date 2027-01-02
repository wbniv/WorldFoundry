# Impasto study

In the web gallery, slide the divider over a stroke to compare ordinary texturing on the left with raised paint on the right. Move it to either end for a full view. The dark seams are part of the pigment. Relief adds the ridges and highlights. Use the buttons above the painting to isolate each effect.

Run `wflevels/impasto_study/run.sh` on desktop. The camera follows a 20-second loop through the sun and back over the water. Use ← to hold the wide camera, → to stop the paint, ↑ to stop the light sweep and Space to switch relief off or on. Press ↓ to reset.

Level Settings shares the Midnight Painters sheet. **Camera motion**, **Sweep light**, **Sun bearing** and **Surface relief** work live. The village, clock and sky controls do nothing here. To hold the light at the centre of its arc, run

```sh
wflevels/impasto_study/run.sh '--property=MidnightPaintersSettings.Sweep light=0'
```

Rebuild with `bash wflevels/impasto_study/build.sh`. The generator replays the [original Blender study](../../docs/plans/2026-12-31-world-foundry-2-card-artwork/render.py) with seed 23. It samples the highest of 600 overlapping elliptical strokes at each texel, shades the seams and packs the height gradients and gloss mask into a second texture. Two discs rotate in opposite directions over the sun. Twelve groups of water strokes lift in sequence. Each piece samples the same pigment and relief maps as the backing canvas. Blender shows the pigment at rest. World Foundry animates the pieces and lights them with the [IMPA shader](../../docs/howto/shaders.md#check-impasto-in-the-shipping-renderer).

The browser embeds the standalone twice. The second director receives mailbox 720 set to 1, copies the primary phase (721) and motion switches (722–724), then forces zero relief on 578. The primary honours the relief switch (725). The centre coordinates and half-height are available in 730–732 for alignment checks.

## Android

Build with `wflevels/impasto_study/device_apk.sh`. It packs the standalone, builds both ARM variants in the Android container, verifies the packaged level and freezes a release APK under `build/coordinator-artifacts/impasto-study/`. The launcher entry **Impasto Study** uses its own package `org.worldfoundry.wf_game.impasto`. Run `python3 wflevels/impasto_study/launcher.py` after replacing the release gallery capture to refresh its icons and TV banner.
