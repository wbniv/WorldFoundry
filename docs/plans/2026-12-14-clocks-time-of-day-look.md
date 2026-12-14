# Time of day lighting for Minute Machine and Tourbillon

**Status, 2026-12-14:** the shared setting, lighting scripts, rebuilt standalones, and release APK are implemented for these two levels. The concept images below remain design references; [actual PC captures](../diagnostics/clocks-time-preview-2026-12-14/) cover Dawn, Day, Dusk, and Night for each. The frozen APK `c2666c3035055ac3f0398eca95b7799148b1e10efa2e3325cb3f7fa29a6fe3b1` was installed and launch-verified on the Lenovo tablet in coordinator job J‑de4721e034cc and reinstalled in J‑81fa4e7b610f. Tourbillon Day rendered on the tablet at 59.0 FPS in one captured frame (J‑29f9279cbcba); a sustained device comparison and in-app live setting check remain open. The tablet provider saved Night while Day was running, but settings take effect on the next launch. Another session's recording and install changed the APK before the Night relaunch could be attributed to this build. Will rejected the workshop artwork for Tourbillon and chose pure lighting effects.

Both levels use **Time of day: Local / Dawn / Day / Dusk / Night**, default Local. Local follows the device's local hour for the scene. The setting does not change hands, digits, chimes, mechanical timing, or scheduled events. Dawn and dusk are warm transition looks; Day and Night are stable looks. Changing the setting in the running level changes only its appearance and restoring Local returns to the local-time look.

## Minute Machine: lighting only

![Three lighting looks for the existing Minute Machine scene: warm dawn, neutral day, cool night.](2026-12-14-clocks-time-of-day-concepts-minute-machine.png)

Actual game frames: [Day](../diagnostics/clocks-time-preview-2026-12-14/minute_machine-day.png) · [Night](../diagnostics/clocks-time-preview-2026-12-14/minute_machine-night.png).

Keep the current dark studio, camera, domino colors, and moving mechanisms. Dawn/dusk add a warm side light; Day gives the pieces a neutral, legible fill; Night cools the ambient light while retaining a small warm accent on the bell and number cards. The numbers stay readable at normal viewing size. This requires no new background asset.

## Triple-axis Tourbillon: lighting only

![Matched lighting concepts for the existing Tourbillon: warm dawn, clear day, cool night with its existing pedestal lamps.](2026-12-14-clocks-time-of-day-concepts-tourbillon-lighting.png)

Actual game frames: [Day](../diagnostics/clocks-time-preview-2026-12-14/triple_axis_tourbillon-day.png) · [Night](../diagnostics/clocks-time-preview-2026-12-14/triple_axis_tourbillon-night.png) · [tablet Day](../diagnostics/chromecast-capture-J-29f9279cbcba/screenshot.png).

Keep the current empty black background, geometry, dial, and camera. The Tourbillon floats in space; its supports and base are parts of the clock, with no table, floor, room, or backdrop. Dawn/dusk use warm light; Day uses a clear neutral key light; Night uses cooler, lower scene light while the existing two small warm lamps on the supports are visible. Those lamps are prelit geometry, not light sources; they follow the selected visual time without changing mechanism timing. The main materials now receive scene lighting. The Balance is exported as three actors sharing one rotation because its complete mesh triangulates above the existing 32,000-face render-object limit; the engine limit is unchanged.

## Review and acceptance

1. Build both level scripts and assets with the shared setting, then capture Local, Dawn, Day, Dusk, and Night from the same still camera on one device or PC.
2. Verify that the same clock time is shown while the scene setting changes live, then restore Local.
3. For Tourbillon, check camera travel for ring and dial readability and compare FPS between the lighting looks in the same build with the camera held still. Preserve the normal scene default.
4. Update the [common-settings audit](../investigations/2026-12-14-clocks-common-settings.md) and [release checklist](../investigations/2026-12-13-clocks-checklist-sweep.md) with actual renders and evidence. The concepts above are design targets, not sign-off evidence.
