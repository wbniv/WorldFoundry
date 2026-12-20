# Can actor materials replace shared geometry?

**Decision, December 20, 2026.** Use [exact mesh reuse at export](../plans/2026-12-20-offline-mesh-reuse.md) as the standard. Leave Mesh Name blank or deliberately reuse one filename. Keep the byte comparison strict. When only a material value varies, first check whether an existing actor control covers it. Cloudgate Gompa now includes a [live comparison](#live-comparison-in-gompa) of a shared body with independent masks. The [dancer plan](../plans/2026-12-12-gompa-dancer-shared-geometry.md) requires no new model format.

**December 21 follow-up.** The [level mesh sweep](2026-12-21-level-mesh-sweep.md) removed all exact copies and the six RGB-only groups. The counts below describe the earlier build.

## What the clocks actually repeat

The [audit](2026-12-20-material-overrides/audit.py) read 1,654 packed models from the 22 standalone clocks at `44cfae98d`. Within each level and asset slot it grouped identical ordered position and face bytes, including material indices. It then compared all remaining fields. Reordered vertices or different UV seam splits can hide other matches. [Results by model and slot](2026-12-20-material-overrides/variants.csv).

| What changes within a group | Groups | What to try |
|---|---:|---|
| Nothing | 9 | Check explicit names and external references before allowing automatic reuse. All nine are in Shackleton. |
| Material RGB | 6 | Try the existing actor color controls on the four groups that vary only slot 0. Train Loops also changes slot 4 and Shackleton labs change slot 5. |
| RGB and opacity | 2 | Check the Pier Boogie and Shackleton sky layers separately. Verify matte support and draw order before combining. |
| Texture binding | 20 | An actor texture choice could help. Sixteen groups are Moon Lantern pairs. Keep their texture assets registered in the right room. |
| Texture binding and opacity | 5 | Preserve transparency and ordering as well as texture selection. |
| UV coordinates | 7 | Check each mapping. A color override cannot select a different tile. |
| Flags and opacity, or texture, shader and opacity | 2 | Keep distinct until render state equivalence is proved. |

The 42 groups with distinct payloads repeat 1,274,756 bytes of positions and faces after counting each distinct model once. This is a count of raw bytes across all levels. It excludes wrapper costs, alignment, other vertex fields and runtime allocations. It is neither a measured bundle saving nor a reason to change the renderer.

Reproduce from the repository root with the baseline standalone files present. The comparison build adds seven models and one extra UV group for the separate masks, with 9,520 repeated bytes. That comparison predates the full mesh sweep. Use the sweep verifier on the current packs.

```sh
python3 docs/investigations/2026-12-20-material-overrides/audit.py > /tmp/wf-variants.csv
diff -u docs/investigations/2026-12-20-material-overrides/variants.csv /tmp/wf-variants.csv
```

## Existing actor controls

[Actor mailbox handling](../../wfsource/source/game/actor.cc) maps 3037–3039 to material RGB on slots 0–2 and 3051 to opacity on slot 0. [RenderObject3D](../../wfsource/source/gfx/rendobj3.cc) skips unchanged values and rebuilds primitives when these properties change. Use one initial write per actor and repeat only on changes. Check numeric range and the actual actor type before depending on these controls. A texture name, UV offset or arbitrary slot cannot be selected through those four controls.

A normal load creates private material and vertex arrays. The render-object copy constructor can alias materials and faces. The [lion deformer](../../wfsource/source/renderassets/mesh_deformer.cc) stores rest positions, writes vertices and recomputes face normals even with zero weights. It then applies the palette. The [static mesh path](../../wfsource/source/gfx/glpipeline/static_mesh.cc) checks baked material state, including palette values. Sharing a packed filename alone guarantees neither one resident vertex buffer nor fewer draws.

## Exact reconstruction of the six masks

The six `RM0` models each contain 614 vertices and 356 triangles. The only changes are UVs on 116 vertices in 64 complete triangles. All other 498 vertices and 292 triangles form one body. No triangle crosses the boundary. All six models have the same material list, vertex colors, faces, positions and neutral rig.

[The mask authoring code](../../wflevels/monastery_village/town.py) selects one of six [64 × 64 tiles on a 512 × 512 atlas](../../wflevels/monastery_village/materials.py). The tile artwork differs, including a stripe pattern on yakpale. A flat RGB substitution would discard detail. Robes already use a separate brocade texture and [six director palettes](../../wflevels/monastery_village/director.py).

| Dancer | Mask | U offset in tiles | V offset in tiles, packed orientation |
|---|---|---:|---:|
| 0 | orange | 0 | 0 |
| 1 | yakpale | −1 | 1 |
| 2 | horn | 0 | 1 |
| 3 | green | 3 | 1 |
| 4 | yellow | 5 | 1 |
| 5 | blue | 2 | 1 |

The audit applied those offsets to the orange mask alone. One tile is 8192 in 16.16 UV units. All six reconstructed model files matched byte for byte. The mask shares material 0 with the face and trim, so moving all of slot 0 would also move unrelated texture samples.

The second test split the packed triangles into ordinary models, retained the neutral rig on the body and discarded it on the masks. It compared the multiset of oriented triangles including every vertex byte and the bound material for each reassembled dancer. All six matched, and all six body payloads were identical.

| Arrangement | Model bytes | Cost or limitation |
|---|---:|---|
| Six original dancers | 182,640 | Baseline |
| One body plus six masks | 46,376 | 24,824 + 6 × 3,592. Six additional actors when all dance. |
| One complete dancer plus tile selection | 30,440 before selection metadata | Offline reconstruction only. Requires a way to address mask UVs independently. |

The split saves 136,264 model bytes before actor, script, asset map and alignment costs. The two tests establish data equivalence. They do not test lighting, seams, normal recomputation, animation or device performance.

## Branch decision

Gompa needs none of the four commits ending at `c368eac6d`. The old loader rejects the dancers’ rig. Its shared position and face representation would address only 51,080 repeated bytes here before format overhead. A new geometry cache would also need lifetime and mutation rules. Keep this work separate from the dancer implementation.

The old branch also contains compiler validation, runtime loading, collision support and fixtures for Finding Your Way. The linked project checkout was unavailable on December 20. Before deleting the remote branch, check that project's producer, test fixtures and build pins for `GREF`, `GEOM` and `UVCL`. Retiring the branch for Gompa does not establish that those consumers have migrated.

## Live comparison in Gompa

**December 21, 2026.** Level Settings → Dancer models switches between Original (0) and Shared (the default, 1). Only Gompa keeps both for testing. Earlier captures and measurements label Shared as Split. The 223 existing actor indices stayed fixed. The six bodies and six masks occupy indices 224–235. Visibility uses cells 230 and 231 for Original and 235 and 236 for Split. The first of each pair controls the group, the second dancer 0. The normal quarter-hour scheduler stays active in the shipped level.

The [packed check](2026-12-20-material-overrides/check_split.py) verified six references to `dancerbody0.iff`, one body asset and six unrigged mask assets. It reconstructed every complete performer's oriented triangles and material records from the actual packed pieces. Run it from the repository root after building Gompa.

| Standalone build | Bytes | Contents |
|---|---:|---|
| Before the setting | 63,266,816 | Original release at `44cfae98d` |
| Original only, isolated | 63,268,864 | Six complete dancers |
| Split only, isolated | 63,133,696 | Six body actors sharing one model, plus six masks |
| Comparison | 63,320,064 | Both sets available live |

The isolated builds used the same schema, textures, rotation timer, palettes and About card. The inactive models, actors, palette calls and pose writes were removed for sizing. The isolated selector has no effect in either package. Split saved **135,168 bytes** against the matching Original control. Keeping both sets costs **53,248 bytes** relative to the previous release. These are file sizes. Both sets are resident in the comparison and the loader still allocates writable data per actor.

### Desktop and automated checks

All 174 monastery and clock tests and 33 additional Gompa and bundle tests passed. The VM switched modes without resetting the scheduler mid-show, mid-solo and with dancers hidden. The reference checks covered entry, return and matching positions and heading.

The Linux player switched Original → Split → Original through the [live form](2026-12-20-material-overrides/desktop-settings.png). The four visibility cells read `1100 → 0011 → 1100` for the hour and `0100 → 0001 → 0100` for the solo. The isolated 1280 × 720 Journey captures at 12:00:10 matched byte for byte, SHA-256 `df058e4e1b126908264b071b886e9f47e23ce454f44f57bb82a5c90537b629d7`. This covers one pose and angle. In the 960 × 540 live Still captures, one pixel differed in the courtyard crop (585,213)–(704,272) during the group show and none during the solo. Flags continued moving elsewhere.

![The split cast in the Journey view at ten seconds past noon](2026-12-20-material-overrides/journey.png)

### Comparison protocol

[fixed_show.py](2026-12-20-material-overrides/fixed_show.py) freezes the scene and show inputs in a disposable copy. Use the default for 12:00:10 or `--minute 45 --second 4` for the solo. It leaves FPS, input, simulation updates and wind active. The Android test package uses the 22-clock release with only the frozen level substituted in the bundle and `--frame-profile` enabled. The test preceded the About version bump from 1.1.0 to 1.2.0. A byte comparison verified that the version was the sole further change to the normal standalone.

Use [windows.py](2026-12-20-material-overrides/windows.py) with the downloaded coordinator evidence directory. Inspect the form and scene captures before assigning labels to the readings. The script waits 20 seconds after each recorded Back release and takes the first six complete five-second windows before the next form or final capture. It measures engine FPS, with inputs anchored to device uptime.


### Cast1 results · December 21

**29.45 → 29.40 → 29.46 engine FPS** in one running APK. The six extra mask draws produced no clear FPS change in this view. The median difference of about 0.05 FPS is smaller than the spread of individual windows. Gompa now defaults to Shared and retains Original for testing. A Split-only package would save about 0.21% of this level, with extra actors to animate and draw.

| Dancer models | Seconds from input anchor | Engine FPS in consecutive windows | Frames | Mean draws per frame |
|---|---|---|---:|---:|
| [Original](2026-12-20-material-overrides/cast1/input-frame-002.png) | 51.506–81.608 | 29.47, 29.23, 29.42, 29.38, 29.77, 29.52 | 887 | 251 |
| [Split](2026-12-20-material-overrides/cast1/input-frame-004.png) | 126.800–156.958 | 29.57, 29.70, 29.35, 29.45, 29.26, 29.34 | 888 | 257 |
| [Original restored](2026-12-20-material-overrides/cast1/input-frame-006.png) | 197.115–227.219 | 29.67, 29.52, 29.67, 29.34, 29.39, 29.39 | 888 | 251 |

Coordinator job J‑9dea7c5e55bb on chromecast-test-01 used [Still, Window lights On, Winter months snowfall and Black yak coat](2026-12-20-material-overrides/cast1/input-frame-001.png), the frozen hour show, visible FPS and a 1920 × 1080 surface on a 59.94 Hz display. The [input script](2026-12-20-material-overrides/cast1/input.json) changed only Dancer models after camera setup. The three Back releases occurred at 28.156, 102.147 and 176.154 seconds. The [18 complete windows](2026-12-20-material-overrides/cast1/windows.csv) averaged 31,637 triangles per frame except the first Split window at 31,635.617. The player reported zero unbound render actors.

The combined APK snapshot reported 183,865 KiB total PSS, 104,048 KiB GL mtrack and thermal status 0. This single reading cannot separate the two modes’ memory costs. The measurements cover a fixed pose in the group show. They do not establish throughput in a moving close-up.

[Cast1 forms and scenes in sequence](2026-12-20-material-overrides/cast1/scenes.jpg)

| Frozen input | SHA-256 |
|---|---|
| Base release | `f1a7269a9fba0235e9e406d590b9f3fdaa2052355b3baeaf6673b8d6a7523ea0` |
| Fixed-show standalone | `44b19a56fc9b31fc2b3acdbc8806f4520a2bd4deb434242ceefd3f7a5bbb18d1` |
| Profile APK | `817c5937ffc819edccd48b60fdad72707e5d76de3a73e861571acf1aeb220ecb` |

Coordinator job J‑368bad5d6e59 restored and verified the exact pre-test Clocks APK, SHA-256 `33af57ddd7deea44d2e2e229376809ee427aaae86c81fac81a0260bccf5d8329`. The local release with the normal scheduler and About 1.2.0 passed bundle, settings and loading-art checks. It remains local.
