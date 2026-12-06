# Blue Shrimp level: baseline and texture audit

2026-12-06. The installed Aquarium app was launched on cast1 with the explicit `aquarium_blue_shrimp` level ID, without installing an APK. Coordinator job J‑655c18807356 completed with the device healthy. The runtime log shows level 1 of 12 and the [screenshot](baseline/run-1/idle.png) shows the shrimp tank.

After a 30-second warmup, the 30-second window averaged **36.14 FPS**. Consecutive five-second bins measured **36.2, 36.4, 36.0, 36.0, 35.6 and 36.6 FPS**; the weakest sliding five-second window was **35.4 FPS**. The display refresh was approximately 59.94 Hz; no presentation-sampling holes were reported. This is one installed-build baseline, not a matched optimization comparison. Evidence: [summary](baseline/run-1/summary.json), [presentation timestamps](baseline/run-1/presents-ns.json), [receipt](baseline/receipt.json).

The whole-app memory snapshot reported **32,656 KiB GL mtrack**, **83,766 KiB PSS**, and **125,188 KiB RSS**; these are snapshots, not peak or physical VRAM capacity. See [meminfo](baseline/run-1/meminfo.txt).

The active-mesh inventory references one 64 × 32 RGB texture, `blue_jelly.tga`. It contains eight uniform colour swatches; UVs sample their centers. Jelly-body materials specify 0.28 opacity (0.18 for legs and antennae) through material metadata; eyes and glints are opaque. The production plan excludes transparent materials from mipmapping until they are supported and verified, so do not enable mipmapping for this texture based solely on its size. Check alpha handling, swatch boundaries, backend support and actual residency before changing that decision.

The generator's Level Settings schema path pointed to a fixture without `levelsettings.oad`. It now points to the real OAS schema and authors `Show framerate = 1`. A scratch Blender export and level compile succeeded; the generated `.lev` changes only the settings actor's authored fields. The level tests pass (9 tests). The generated level bundles in the main checkout were already modified before this work and were not overwritten. The screensaver bundle must be rebuilt and the FPS setting checked on the device before acceptance.

A scratch cook with the existing production Textile generated a **64 × 32 PERM page and 0 × 0 room page**. No device runtime allocation or context-restoration check has been made. This allocation cannot be switched live using the existing engine; the plan requires a live comparison setting for performance claims, so no speedup is claimed. The settings-pause test is also outstanding.
