# Cuckoo Village asset prototype

These are editable, textured models for the [asset plan](../../docs/plans/2026-11-21-cuckoo-village-models.md): one pine, a tower with separate hands and bird door, and one house reused three times in a sample level. The artwork uses a stylized low-poly treatment, simpler than the detailed village concept. It is not the complete village level.

- [Blender preview](preview.png) — Cycles render, not an engine capture.
- [World Foundry desktop capture](engine.png), [windows on](engine-windows-on.png), and [moved parts](engine-pivots.png) — cooked standalone sample using the launch arguments below.
- Blender review renders: [tree](review-tree.png), [house front](review-house-front.png), [house back](review-house-back.png), [tower front, with four review-only colored scale stand-ins](review-tower-front.png), [tower back](review-tower-back.png), and [houses with lit windows](review-houses-dusk.png).
- `village_assets.blend` — editable models, linked house instances, UVs and preview scene; `village_atlas.tga` must remain beside it.
- `atlas.py`, `generate.py` — reproducible procedural source. The atlas is original generated color art; no external textures are used. Blender's material mapping flips V for the preview; the saved UV coordinates follow the exporter convention.
- `cuckoo_village_assets.lev` and generated mesh `.iff` files — exporter output; `../cuckoo_village_assets-standalone.iff` — cooked desktop test level.

## Geometry

The source uses Blender units, Z up, building fronts facing −Y. Origins are at ground center for the pine, house and tower. The hour and minute hands have an origin at the dial center, face −Y, and are posed at approximately 10:08 in the review scene. `bird_door` has a left-edge hinge origin. The house's three review instances share Blender mesh data and refer to `standard_house.iff` in the level export. This demonstrates shared source and filename, not a measured runtime memory saving.

Approximate dimensions: pine 2.04 × 2.04 × 3.75; house 2.9 × 2.5 × 3.39; tower 2.9 × 3.05 × 5.7. The pine is 1,804 triangles, the house is 1,724 triangles, the house window-light mesh is 120, the static tower is 1,024, the tower window-light mesh is 24, and each separate moving part is 12. The atlas is 1024 × 1024 RGB (3 MiB uncompressed). It includes wood, plaster, roof tile, masonry, foliage, bark, window and accent cells.

## Build and review

`bash wflevels/cuckoo_village_assets/build.sh` uses the project's Blender container path, generates the atlas and Blender scene, exports the `.lev`, and runs the standard level compiler. `atlas.py` requires Pillow in the build environment. To use installed host Blender and prebuilt level tools, set `WF_LEVEL_BUILD_HOST=1`; this path was exercised with Blender 5.0.1 and system Pillow.

`python3 wflevels/cuckoo_village_assets/check_desktop.py` starts the cooked level on the local display, captures dark and lit window states, moves the minute hand and bird door through the debug bridge, and verifies rotation readback and a visible window change. It sets 1024² room/permanent slots and a 4096 × 2048 VRAM page; these are required for the 1024² texture page in this desktop test. The Android host must supply suitable page/slot options separately.

## Window lighting and device evidence

Dark panes are built into the house and tower. Separate `house_glow` and `tower_glow` meshes provide warm panes without changing the wall material. Their `wf_Visibility Mailbox` is global cell 200 in the sample; writing 0 or 1 switches them off or on. House-light instances share the same source mesh and track the corresponding house transform. This proves a discrete visibility-based dusk transition in the engine; the full level must own its actual schedule and any smooth fade. The engine test changed 1,225 scene pixels when the lights were enabled and read back the minute-hand and bird-door rotation writes. The desktop executable used here requires a C-axis write to commit an earlier B-axis rotation write; check this against the engine revision used for the final level.

The final release test APK was built from the registered Seahorse screensaver host with only `assets/cd.iff` replaced, signed with the same debug key, and frozen as SHA-256 `ad05c8c1b2c4091b17238115973f765de1360ecb975317b5958129e1d19b4b0c`. Cast1 evidence (J‑167ab1d61bef) shows the scene at 29.97 FPS, total PSS 60,006 KiB; cast2 evidence (J‑b3ab2d2527c1) shows it at 59.92 FPS, total PSS 57,552 KiB. Each is one 12-second presented-frame run, not a full-village or long-soak result. The profile evidence includes timing, memory, temperature and logs. The test sample uses shared house geometry in Blender and one mesh filename in the exported level; engine memory deduplication has not been isolated.

An empty-scene baseline attempt did not yield usable SurfaceFlinger timing: cast1 (J‑a807c24fc78c) reported `surfaceflinger-settling-timeout`; cast2 (J‑fdfb7b190a27) needed automatic readd after cleanup could not be verified. Its recovery completed. A follow-up minimal scene with one visible 12-triangle marker succeeded on cast1 (J‑47c183eacfc0): 56.38 FPS and 61,110 KiB PSS, compared with 60,006 KiB for the asset sample. The −1,104 KiB difference is dominated by ordinary single-sample process variability and is not a defensible asset-only allocation. Cast2 was personally reserved before this follow-up, so its comparison remains unmeasured. The released Seahorse host was reinstalled and its launcher verified after testing: cast1 J‑f76f709af547 and cast2 J‑168fc1c270e5. Cast1 returned to its exact pre-test APK hash. On cast2 the available release APK `bd599a28…` differed from the pre-test APK `71b5a1e5…`, so the older build was not restored byte for byte; the replacement is the normal release and its launcher verified.

## Remaining integration

The figures and bird, their choreography, automatic day/dusk schedule and full-village integration belong to the [level plan](../../docs/plans/2026-11-21-cuckoo-village.md). Art remains stylized relative to the concept; the detailed reference is not a claim of photoreal fidelity. Test the final assembled village and its camera on both devices. The prototype's local-time override, moving-window fade, runtime mesh memory sharing and a cast2 baseline comparison are not demonstrated here.

## Rebuild check

The pictures here date from 2026‑11‑21. Rebuilt from `eb2ced9ec` on 2026‑12‑31, the level text and compiled files matched the originals byte for byte. Generated files are ignored by Git; `build.sh` makes them again. The Chromecast captures and measurements quoted above were not kept; the figures are the record.
