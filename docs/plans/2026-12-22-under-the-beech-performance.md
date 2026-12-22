# Under the Beech · Cast1 performance plan

**Goal · sustained 30 FPS at native 1920 × 1080 on Cast1 with 100 houses.** Both the scene buffer and TV output must be 1920 × 1080. A lower-resolution scene upscaled to 1080p cannot pass. Keep the full house range, current lighting and normal effects.

**22 December 2026 · Phase 1 implemented. Native baseline measured. Phase 3 parked.** Whether to expose a resolution control to players remains open. The performance work does not depend on keeping that control. Retain Full as the authored default and use reduced resolution only to diagnose bottlenecks.

## 1 · Make reset and launch agree

On Cast1, **Auto** selects a 640 × 360 scene buffer and scales the result to 1920 × 1080. **Full** draws the scene at 1920 × 1080. Both send the same output resolution to the TV. Auto can soften small details, especially the clock numerals and distant windows.

The [Android settings menu](../../android/screensaver/src/clocks/assets/gnome-cuckoo-village-settings.json) reads defaults from the shared schema. Previously the [level generator](../../wflevels/gnome_cuckoo_village/generate.py) overrode three defaults only in the exported level. [Android](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LevelSettings.java) stores only changed values. Choosing the advertised default removes the saved override. The next launch then uses the different value baked into the level.

| Setting | Previous menu value | Previous launch value | New menu and launch default |
|---|---:|---:|---:|
| Scene resolution | Auto | Full | **Full** |
| Bloom intensity | 65% | 45% | **45%** |
| Bloom radius | 65% | 34% | **34%** |

**After the fix.** Selecting Auto now saves an explicit override. Selecting Full clears it, so reset and subsequent launches use native resolution. No saved preferences were cleared by the change. A previous Auto selection that Android never stored cannot be recovered.

### Phase 1 · implemented

- [x] Set Full, 45% and 34% at the [BeechSettings schema](../../wfsource/source/oas/beechsettings.oas). The shared lighting fields still fall back to Auto, 65% and 65% for other users of the include. Blender and the Android [settings generator](../../scripts/gen-settings-capabilities.py) both consume the generated Beech descriptor.
- [x] Compare the exported actor, compiled level and packaged settings. All 38 values agreed. The [regression test](../../tests/test_gnome_cuckoo_village.py) caught all three previous mismatches. Numeric choice 1 is Full. Direct and incremental builds produced byte-identical outputs.
- [x] Rebuild WF Clocks and run the rotation and APK checks. Exercise explicit choices, return to default, reset and relaunch with the Android settings classes and in-memory preferences. The Java rotation test also checks that one level’s choices do not leak into the next.
- [x] Compare the clock, district and hearth in daylight and at night with the original release level on desktop. The six pairs used the same 1920 × 998 desktop drawable. Mean absolute differences stayed below 0.054 per color channel on a 0–255 scale. The compiled standalone changed by three default-value bytes only.
- [x] Cast1 job J‑8ccdec9874eb verified the release hash and launched Under the Beech at 1920 × 1080 with three bloom levels. Journey averaged **9.95 FPS** after 15 seconds of warm-up. The six five-second windows measured 9.8, 10.0, 10.0, 9.8, 10.0 and 10.0 FPS with no sampling gaps. This was a different route position from the earlier profile. [Presentation evidence](../diagnostics/under-the-beech-cast1-2026-12-22/defaults.json)
- [ ] Confirm the reset interaction and the next random Dream transition on physical hardware.
- [ ] Decide separately whether reduced-resolution options belong in the user menu or only in profiling tools. Do not silently switch to a lower resolution under load.

**Exit condition.** The menu and renderer agree, reset restores the existing image, and the baseline remains native 1080p. This correction by itself should yield no FPS gain.

## 2 · Set the performance budget

**Native baseline after phase 1** · [Cast1 evidence and FPS over time](../diagnostics/under-the-beech-cast1-2026-12-22/native/README.md). Journey averaged 10.80 FPS with a low window of 9.8. At 0, 25, 50 and 100 houses the fixed wide view averaged 12.55, 11.64, 11.50 and 11.50 FPS. The second district at 100 houses averaged 11.40 FPS. Use these controls for native pass profiling. No mesh rejection changes were applied.

### Historical resolution experiment

The original Journey profile ran at **11.88 FPS**. Its six successive five-second windows measured 12.4, 12.0, 11.8, 11.6, 11.8 and 11.6 FPS. The controlled comparison below used a fixed wide camera and the original bloom values. Each cell includes two 11-second samples from a live house-count sweep.

| Houses | Full FPS | Auto FPS | Scene draws per frame | Full CPU work in equivalent scanlines |
|---:|---:|---:|---:|---:|
| 0 | 12.55 | 35.68 | 67 | 1,817 |
| 25 | 11.64 | 28.64 | 183 | 2,407 |
| 50 | 11.55 | 23.82 | 283 | 2,862 |
| 100 | 11.45 | 17.23 | 483 | 3,709 |

![Cast1 FPS over time with scored house-count windows](../diagnostics/under-the-beech-cast1-2026-12-22/fps.svg)

**Native gap.** At Full, 100 houses need a 2.62× increase from 11.45 FPS. Even zero houses reach only 12.55 FPS. Reducing house work alone cannot achieve the goal. The Auto column is a diagnostic control that reveals sensitivity to pixel count. It contributes no credit toward acceptance.

**CPU budget.** At a reference 60 Hz and 1,125 scanlines per refresh, 30 FPS allows 2,250 equivalent scanlines per frame. At Full with 100 houses the measured update and render sections alone consume 3,709. They must lose at least 1,459 equivalent scanlines, about 39%. These figures normalize thread CPU work and do not measure physical scanout or GPU execution.

### Profile the native rendering cost first

- [ ] Keep the main scene and output fixed at 1920 × 1080. At zero and 100 houses, isolate bloom filtering, lighting, compositing and opaque overdraw. Measure GPU pass times if supported. Otherwise record the FPS difference from one controlled switch at a time and label it as an estimate.
- [ ] Compare the existing scene with a diagnostic bypass of each expensive pass. Verify actual framebuffer dimensions for every run. A disabled effect can identify a cost but cannot qualify as the final result.
- [ ] Use the measurements to prioritize full-resolution changes such as eliminating redundant full-screen reads and writes, skipping empty lighting work and reducing overdraw. Restore the complete effect stack and check the image before claiming a gain.
- [ ] Separately isolate geometry and submission costs. From 25 to 100 houses, 300 draws and 31,500 static face tests were added together. The profile cannot attribute the whole slowdown to draw calls.

[Cast1 report and evidence](../diagnostics/under-the-beech-cast1-2026-12-22/README.md) · [Reproduction procedure](../diagnostics/under-the-beech-cast1-2026-12-22/method.md)

## 3 · Reject offscreen meshes before rendering · parked

**Parked on 22 December.** Hiding all houses gained 1.05 FPS in the wide view, from 11.50 to 12.55. Side-plane rejection would skip only a subset of those houses and none at the second-district control pose. The sweep also changes the cutaway and retains site updates. It gives a rough comparison for houses, with no measured gain or upper bound for engine-wide rejection.

Prioritize the native pass measurements in section 2. Revisit this proposal only if profiling identifies substantial avoidable work on offscreen geometry. LOD and the acceptance tests can proceed independently.

**Engine proposal requiring separate approval.** The current [render loop](../../wfsource/source/game/level.cc) checks active rooms and visibility mailboxes. [RenderCamera](../../wfsource/source/gfx/camera.cc) passes the object transform to the mesh renderer. Individual back-face tests and GPU clipping happen later.

1. Cache a conservative local render bound for each eligible rigid mesh. Transform it with the actual object matrix, including nonuniform scale. Use the active projection for each camera and pass.
2. Reject a mesh only when its entire bound lies outside one frustum plane. Perform this test before static mesh preparation, face processing and draw submission. Leave ticks, scripts, collision, lights and actor visibility mailboxes untouched.
3. Preserve render-time side effects such as emitter updates. Keep sky, overlays and unknown or unsafe animated bounds visible. Test objects crossing each plane, camera cuts, reflections, shadows, mirrored transforms and close-ups.
4. Add a live **Frustum culling** switch and counters for eligible, rejected and retained objects, faces and draws. Compare off/on/off at the same camera pose. Require equivalent imagery and identical simulation behavior.

The [offline bounds test](../diagnostics/under-the-beech-cast1-2026-12-22/frustum.py) placed 51 homes entirely outside the measured wide view. That suggests about 204 avoidable draws. The Full 50-house proxy reached only 11.55 FPS against 11.45 at 100. Treat this as a CPU opportunity until measured directly. **The second district route at seconds 124–135 rejected zero homes** in the one-second samples. Test that segment even if the wide view improves.

## 4 · Choose model detail automatically

**Engine and asset-pipeline proposal requiring separate approval.** Under the Beech has no automatic geometry LOD. Mipmaps address texture detail. The game should continue to address one actor with one transform, one collision shape and one set of settings.

| Stage | Responsibility |
|---|---|
| Asset build | Generate or author simplified rigid meshes offline. Preserve the original mesh as the fallback. Validate silhouettes, material boundaries, emissive windows and memory cost. |
| Renderer | Estimate projected size from the active view. Choose a detail tier per object and camera. Use different switch-in and switch-out thresholds to prevent flicker. |
| Near view | Keep the doors, snow caps, icicles, clock face and featured cutaway at full detail. |
| Middle distance | Simplify snow and entrance geometry. Remove subpixel icicles while retaining window glow. |
| Far view | Test a low-face silhouette with fewer compatible material runs. Keep recognizable roof shapes and window color. |
| Gameplay | Preserve actor identity, ticks, settings, picking, collision and animation state across transitions. No camera-distance logic in village scripts. |

Start with static homes. Keep unsupported or deforming meshes at full detail until independently validated. Expose **Model LOD** independently from frustum culling, with forced tiers for inspection. Measure near and far views, then moving approaches and retreats. Check for popping, lost lights, memory growth and loading stalls.

## 5 · Separate draw cost from face cost

| Experiment | Hold constant | Change | Evidence to collect |
|---|---|---|---|
| A · baseline | 100 homes, fixed pose, lighting | Both optimizations off | FPS over time, CPU sections, draws, submitted faces |
| B · submission | Same triangles and visible materials | Batch compatible material runs | Draw reduction and render CPU change |
| C · geometry | Same draw groups and materials | Reduce triangles only | Face tests, upload bytes and render CPU change |
| D · combined | Same scene and settings | Enable both | Incremental gain, memory and image differences |

Keep each experiment on a separate live setting in the same running build. Preserve the full house slider, independent winter decorations and window controls. Avoid grouping the entire village into a single mesh that would prevent selective rejection.

## 6 · Acceptance on Cast1

- [ ] Freeze the APK and use the shared coordinator. Show FPS. Record the hash, effective settings, camera pose, thermal status, capture times, sample gaps and presentation timestamps.
- [ ] Repeat 0, 25, 50 and 100 houses at Full. Log the actual scene and output dimensions. Put any reduced-resolution diagnostics in a separate table. Match the original 15-second warm-up and two complete 11-second windows per count. Alternate test order on repeat runs.
- [ ] At 100 houses, compare each active optimization against the native baseline with offscreen rejection disabled. Include the wide view, the zero-rejection route segment, a close clock shot, the cutaway and a night procession with heavy snow. Run a complete moving Journey as well.
- [ ] Lead with the slowest five-second window and the mean FPS for each scene. Report CPU work in normalized scanlines using the same reference. Proposed pass rule: every scored five-second window must present at least 150 frames at native 1080p, including the worst-case pass with all normal effects enabled.
- [ ] Preserve normal defaults until the visuals, transitions and performance pass review. Restore the verified release after any temporary diagnostic installation.

**Next step.** Isolate native rendering costs at zero and 100 houses. Seek separate approval for engine changes. The renderer work should benefit other villages without requiring per-level visibility scripts.

## 7 · Measure winter after optimization and budget spring flowers

**Pending until the optimized build passes phase 6.** Measure what removing winter actually frees on Cast1. Switching Season to Woodland also introduces summer scenery and leaves, so that comparison alone cannot isolate winter.

1. In one running build, hold Season at Winter, Forest life on and seasonal scheduling fixed. Use native 1920 × 1080, identical lighting, animation phase, camera and house count per pair. Verify the scene buffer and output. Keep FPS visible. Record build hash, settings, thermal state and measurement windows.
2. Add independent live level settings for winter ground and foreground snow, twigs, roof caps, and drift/bank visibility. Keep production defaults intact. Snow accumulation has no Off choice. Use the existing Snowfall (including door flakes), Icicles, Animal tracks and Visible breath controls. Check that each switch suppresses the corresponding work as well as the pixels. Identify any residual script cost.
3. Compare a neutral scene (both seasonal sets suppressed), complete winter, then neutral again. Repeat at least three times, alternating order. Measure each component by toggling only that component within full winter. Measure the whole set directly because effects share work. Repeat with Light snowfall and Moderate accumulation (normal), then Heavy and Deep.
4. Start with 100 houses at the wide and second-district poses, the close clock, cutaway and night procession. Repeat the totals at 0, 25 and 50 and replay Journey. After 15 seconds of warmup per state, collect 60 seconds in five-second windows. Check captures for identical framing and visible effects, including breath.
5. Report FPS over time, slowest window, mean, repeat variation, CPU sections, available GPU measurements, draws, faces and memory changes. Express time in normalized scanlines at 60 Hz and 1,125 scanlines per refresh, independent of physical scanout. Report unavailable counters explicitly. Never sum FPS differences or overlapping CPU and GPU work.

### Spring decision

Measure spring with its actual foliage and no flowers. At 30 FPS the frame allowance is 2,250 normalized scanlines. For each bottleneck and view, cap flower work at the smaller of measured whole-winter savings and remaining spring allowance after reserving the observed variability margin. Clamp negative budgets to zero. Use the tightest result. Where presentation pacing obscures headroom, determine capacity by direct density trials.

- [ ] Publish paired winter totals and individual component costs with the settings and captures.
- [ ] Sweep actual spring flower density on a live setting with a fixed seed, including close overlapping petals and animation. Check memory and overdraw. Choose the highest density that stays inside budget and passes every phase 6 window on Cast1.
