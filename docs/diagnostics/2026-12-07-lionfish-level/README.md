# Lionfish: performance, materials and settings

2026-12-07. The row remains open: the corrected candidate has not been verified on Chromecast, and permanent-page allocation and context restoration have not been measured there.

## Installed-build performance

Coordinator job J‑3b035e9fd6bc launched the installed Aquarium app with `aquarium_lionfish`, without installing an APK. The log identifies level 4 of 12 and the [capture](baseline/run-1/idle.png) shows the lionfish tank. After a 30-second warmup, the 30-second window averaged **46.43 FPS**. Consecutive five-second windows measured **47.8, 46.2, 47.2, 45.6, 46.4 and 45.6 FPS**; the weakest sliding five-second window was **45.4 FPS**. The display refresh was approximately 59.94 Hz; no sampling holes were reported. This is one installed-build baseline, not an off/on comparison. See [summary](baseline/run-1/summary.json), [timestamps](baseline/run-1/presents-ns.json), and [receipt](baseline/receipt.json).

Whole-app snapshots were **21,148 KiB GL mtrack**, **79,892 KiB PSS**, and **123,216 KiB RSS** ([meminfo](baseline/run-1/meminfo.txt)); these are snapshots, not peak memory or physical VRAM capacity.

## Settings and pause

The level generator assigned the Level Settings actor a fixture path that does not contain `levelsettings.oad`. It now uses the actual OAS schema and authors `Show framerate = 1`. Its scratch [Blender export](export.log) and [level build](build.log) passed; the `.lev` diff changes only the settings actor fields. Existing modified generated level bundles in the main checkout were preserved.

On the installed cast1 app, settings interaction job J‑912c26096fe9 **failed**: the hold changed the camera instead of opening a settings form, and Back left the app. The device returned to ready. See [receipt](settings-check/receipt.json) and [captured frames](settings-check/input-captures.json). This installed app predates the correction and cannot verify the corrected build.

The scratch one-page screensaver candidate opened [the settings form](settings-open.png), showing `Show framerate: On`. During an approximately 5.55-second open-form window, the Player's level-time mailbox remained **6.102167 s**, and its XYZ position remained **(3.144749, −0.199997, 2.299988)**. After Backspace, level time advanced to **9.355829 s** and the Player moved. The [samples](pause-values.json), [test script](pause-values.py) and [after-close image](after-close.png) document this desktop check. It does not establish the real device UI, a long settings visit, touch input, lifecycle behavior or every animated actor's state.

## Materials and allocation

The lionfish body and fin textures are encoded with `wf_texture_palette`; fin material has 0.55 opacity and is double-sided. The 32 × 8 goldfish texture is a face-colour swatch image sampled at swatch centers. The plan excludes palette-driven and translucent materials from mip filtering until they are supported and verified; the swatch image is not an ordinary minified image. No eligible mipmap comparison is claimed for these materials. Runtime material classification and residency still need confirmation.

Using the existing production Textile, the scratch screensaver cook produced a **512 × 272 PERM page** and an empty **0 × 0 room page**. The desktop candidate standalone IFF SHA-256 is `f7f135697b67d0c3c5cd784d55a3d980e477ff7c565137afc8d9c0ae61f02c7c`. Device runtime allocation, context restoration and load-time peak remain unchecked. The existing engine cannot change one-room allocation live; the project requires live controls for performance comparisons, so no allocation speedup is claimed.

Forty-three Lionfish, Aquarium and global-framerate tests passed. The candidate needs a full screensaver APK build and owned cast1 verification, including its settings form, pause/resume, allocation and visual quality. Preserve the exact original APK when arranging that session.

## Candidate cast1 run

Coordinator job J‑71c407e72f7f ran the isolated one-page candidate APK (`e1fa78daa55e6b8a2aa5f2ca2f519cc9f9268d1da9388f43dcd7d2cf4c081cd4`) and restored the locally built full Aquarium release (`6470f9b71dc23b964843d341fa6f6404273a6ee9d07d3c2331b60527ef894022`), as authorized by Will; the coordinator [receipt](candidate/receipt.json) verified restoration and ready device health. The [capture](candidate/candidate/run-1/idle.png) shows the Lionfish scene with its FPS overlay. After 35 seconds of warmup, the 30-second window averaged **45.64 FPS**; consecutive five-second windows were **46.0, 45.2, 46.0, 45.0, 46.0 and 45.6 FPS**, with a weakest sliding five seconds of **44.6 FPS** and no reported sampling holes. The whole-app snapshot was **27,504 KiB GL mtrack**, **87,056 KiB PSS**, and **130,836 KiB RSS**. See [summary](candidate/candidate/run-1/summary.json), [timestamps](candidate/candidate/run-1/presents-ns.json) and [memory](candidate/candidate/run-1/meminfo.txt). This candidate uses a different engine build and bundle from the installed baseline and is not a matched on/off or allocation comparison; do not attribute the FPS or memory differences to a specific change.

On desktop the corrected FPS setting was also switched [off](settings-toggle.png) and [back on](settings-restored.png) while the form was open. Device interaction with the corrected settings form is still outstanding: the isolated variant-benchmark workflow restores the full app but does not accept a scripted settings interaction, while the check workflow supports interaction but does not accept a restoration APK. Do not report the corrected form as verified on cast1 yet.
