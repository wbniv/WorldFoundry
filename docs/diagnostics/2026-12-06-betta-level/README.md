# Calm Betta: baseline and texture audit

2026-12-06. Coordinator job J‑fef2f1a2a8a1 launched the installed Aquarium app with the `aquarium_betta` level ID without installing an APK. The log identifies level 2 of 12 and the [capture](baseline/run-1/idle.png) shows the betta tank.

After a 30-second warmup, a 30-second window averaged **29.97 FPS**. All six consecutive five-second windows and the weakest sliding five-second window measured **30.0 FPS**; there were no reported sampling holes. The display refresh was approximately 59.94 Hz. This is one installed-build baseline, not a matched comparison. See [summary](baseline/run-1/summary.json), [timestamps](baseline/run-1/presents-ns.json), and [receipt](baseline/receipt.json).

Whole-app snapshots showed **18,532 KiB GL mtrack**, **67,858 KiB PSS**, and **115,464 KiB RSS** ([meminfo](baseline/run-1/meminfo.txt)); these are snapshots, not peak or physical VRAM capacity.

A source scan found no image filenames in 21 active meshes; the fish model explicitly uses geometry and flat colours without texture sampling or alpha. The generated PERM and room colour atlases were each 4 × 16. Mipmapping is not applicable to the current default scene on this evidence; runtime material verification remains open.

The level's settings object previously pointed at a schema fixture without `levelsettings.oad`. For the Betta branch, the generator now uses the actual OAS schema and authors `Show framerate = 1`. The scratch Blender export and level compile passed; only the settings actor's authored fields changed in the generated `.lev`. Fifteen Betta and aquarium-tank tests passed. The existing modified generated level bundles in the main checkout were preserved, and the screensaver bundle must be rebuilt and tested on device.

A scratch cook using the existing production Textile generated one **4 × 16 PERM** colour page and an empty **0 × 0 room** page. Runtime device allocation and context restoration have not been verified. The settings pause/resume check remains open. One-room allocation is not switchable live with the existing engine; no comparative speedup is claimed.
