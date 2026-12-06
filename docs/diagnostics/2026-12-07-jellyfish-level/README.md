# Jellyfish: baseline and texture audit

2026-12-07. Coordinator job J‑bed2da4ed510 launched the installed Aquarium app with the `aquarium_jellyfish` level ID without installing an APK. The log identifies level 3 of 12 and the [capture](baseline/run-1/idle.png) shows the jellyfish tank.

After a 30-second warmup, the 30-second window averaged **58.68 FPS**. Consecutive five-second windows measured **59.2, 59.0, 59.2, 57.4, 58.8 and 58.6 FPS**; the weakest sliding five-second window was **57.2 FPS**. The display refresh was approximately 59.94 Hz, and no sampling holes were reported. This is a single installed-build baseline, not a matched optimization comparison. See [summary](baseline/run-1/summary.json), [timestamps](baseline/run-1/presents-ns.json), and [receipt](baseline/receipt.json).

Whole-app snapshots showed **18,604 KiB GL mtrack**, **71,180 KiB PSS**, and **113,936 KiB RSS** ([meminfo](baseline/run-1/meminfo.txt)). These are snapshots, not peak memory or physical VRAM capacity.

A source scan found no image filenames in 15 active meshes; the generated source uses flat-colour materials and gives selected jellyfish parts material opacity. The generated PERM and room colour atlases were each 4 × 16. Mipmapping is not applicable to the current default scene on this evidence; runtime material verification remains open.

The Jellyfish settings actor now authors `Show framerate = 1`. A scratch Blender export and level compile passed, with only that settings field changing in the generated `.lev`. Fourteen Jellyfish and aquarium-tank tests passed. Existing modified generated level bundles and untracked LOD meshes in the main checkout were preserved. The screensaver bundle still needs a rebuild and an on-device FPS setting check.

A scratch cook using the existing production Textile generated one **4 × 16 PERM** colour page and an empty **0 × 0 room** page. Device runtime allocation and context restoration have not been verified. The settings pause/resume check remains open. One-room allocation is not switchable live with the existing engine, so no comparative speedup is claimed.
