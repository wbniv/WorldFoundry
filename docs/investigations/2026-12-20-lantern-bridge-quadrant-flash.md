# Lantern Bridge · Lower-right screen flash on Cast1

**Open investigation · 20 December 2026 · Chromecast HD**

Will saw what looked like a replacement of the entire lower-right quarter of the picture for one or a few frames while the camera faced the clock tower. No recording of the original event is available. Its exact time, duration and pixel boundaries remain unknown.

**The engine did swap buffers without drawing a fresh scene.** A Linux trace reproduced this during camera startup and teardown. The fix removes those swaps. No evidence ties them to the reported flash during continuous playback or explains its quadrant shape.

![Normal Cast1 view facing the clock tower, with the bridge at left and the willow at right](2026-12-20-lantern-bridge-quadrant-flash/tower-view.png)

*Reference view from Cast1 job J‑27520b124a4d, second segment, zero-based frame 3. This is a normal frame from a later run. The reported area would run from the centre of this picture to the bottom-right corner.*

## What the recordings establish

Both coordinator runs launched Lantern Bridge directly on `chromecast-test-01`. They exercised the moving camera. A direct launch bypasses automatic screensaver rotation, so the recordings do not test what happens as one level hands off to another.

| Cast1 job | Recorded frames | Recorded duration | Strongest candidates after review |
|---|---:|---:|---|
| J‑a66494e3b1e7 | 522 | 106.65 s | A nearby house passing the camera at frame 319 |
| J‑27520b124a4d, segment 1 | 763 | 147.04 s | The house again at frame 457 |
| J‑27520b124a4d, segment 2 | 397 | 75.86 s | A foreground bridge lantern at frame 118 |

The [frame scanner](../diagnostics/lantern-bridge-2026-12-20/scan.py) examined all 1,682 recorded frames. It looks for pixels that change briefly and return, then ranks the lower-right quadrant against the other three. Synthetic replacements lasting one through five recorded frames passed the detection check. Review of the strongest candidates found no confirmed quadrant replacement.

**The recording sampled about five frames per second.** A one-frame event could fall between samples. The frontal view also falls near a segment break, across which the scanner cannot compare frames. Finally, a recording cannot establish what reached the physical display after the capture point. See the [reproduction procedure and evidence notes](../diagnostics/lantern-bridge-2026-12-20/README.md).

## Confirmed presentation bug

The initial review used `2026-new-level` at `6129513fd`. The source revision of the APK present at the original incident is unconfirmed.

### What triggered the swaps

The [delay camera handler](../../wfsource/source/game/movecam.cc#L910) reports an invalid view during initialization. The [normal camera update](../../wfsource/source/game/movecam.cc#L612) marks the view valid. The game loop used to call `PageFlip()` even when it skipped drawing for a missing or invalid view. Level unload then issued two more flips to flush old order tables. The GL display destructor could issue another one or two.

Lantern Bridge drives [one camera shot and one look-at target](../../wflevels/lantern_bridge/director.py#L274) throughout its journey. Facing the clock tower is a change of pose within that shot. We found no camera handoff there.

### Fix and regression check

[StepFrame](../../wfsource/source/game/game.cc#L744) now marks the step rendered only after `RenderEnd()`. The [presentation decision](../../wfsource/source/game/game.cc#L874) uses [SkipFrame](../../wfsource/source/gfx/gl/display.cc#L1213) to poll events and advance time without swapping when there is no valid view. Skipped steps do not count as completed frames for FPS. [GL RenderEnd](../../wfsource/source/gfx/gl/display.cc#L977) drains queued draws while the level is alive, including when the editor owns presentation. [UnloadLevel](../../wfsource/source/game/game.cc#L459) and [display destruction](../../wfsource/source/gfx/gl/display.cc#L830) no longer present.

On Linux under Xvfb, we traced colour-plus-depth clears, X event polls and GLX swaps on a 640 × 360 surface without pillarboxing. Each run used `--frame-step-smoke=5 --cycles=2`. Lantern Bridge and Qbert Practice gave the same counts **per level**.

| Presentation owner | Scene clears | Engine swaps before | Engine swaps after | Engine event polls after |
|---|---:|---:|---:|---:|
| Engine | 6 | 16 | 6 | 10 |
| External host (`--frame-step-no-swap`) | 6 | 6 | 0 | 0 |

In each cycle, two steps preceded the first scene draw, then three steps rendered. The old engine also swapped twice per unload and twice at display destruction. The [regression test](../../tests/test_game_shutdown.py) checks the order of events using a [GLX trace](../../tests/frame_presentation_trace.c) with Qbert Practice. These counts describe submission on Linux. They cannot establish what appeared on the TV.

Removing the swaps exposed a desktop shutdown race. A first-step quit could clear the REST server pointer while the listener thread was starting. [Listener startup](../../engine/stubs/rest_api.cc#L311) now waits for a successful start or bind failure. Five consecutive first-step quits exited cleanly. The Android screensaver builds disable this server.

All four Linux shutdown and presentation tests passed in Release and in the debug build with ASan and UBSan. A separate menu → level → menu run produced 19 clears, each followed by one swap. The Android screensaver native library linked for both `armeabi-v7a` and `arm64-v8a`. [Cast1 verification](../diagnostics/lantern-bridge-2026-12-20/README.md#presentation-fix-on-cast1) covered startup and playback with the full APK and three automatic transitions with a two-level package using the same native libraries.

## Other checks

| Suspect | Source and evidence |
|---|---|
| Partial clear or clipped viewport | [RenderBegin](../../wfsource/source/gfx/gl/display.cc#L883) sets the viewport and clears colour and depth. Its scissor is for a centred pillarboxed view. Both later runs logged `surface=1920x1080 viewport=0,0,1920x1080 pillarbox=0`. |
| Depth writes left disabled | [Modern GL EndFrame](../../wfsource/source/gfx/glpipeline/backend_modern.cc#L832) restores the depth write mask for the next clear. |
| FPS counter | The [overlay builder](../../wfsource/source/game/fps_overlay.cc#L35) sizes one backing rectangle to the digits and padding. Its position matches the corner, but its intended extent is much smaller. |
| Touch or phone overlay | The [Dream host](../../android/screensaver/src/main/cpp/dream_host.cc#L485) supplies zero phone overlay rectangles. The [touch HUD](../../android/screensaver/src/main/cpp/dream_host.cc#L679) is disabled for the TV screensaver. |
| Surface resize or failed presentation | [AndroidSwapBuffers](../../wfsource/source/gfx/gl/android_window.cc#L695) refreshes surface size and calls `eglSwapBuffers`. The later logs showed no resize, failed swap or context rebuild during the passes. The [GL assertion checks](../../wfsource/source/gfx/gl/wfprim.h#L81) compile away when assertions are off. Missing log entries cannot exclude all rendering errors. |

The review found no ordinary draw or viewport change targeting a 960 × 540 rectangle in that corner. If the boundary was fixed in screen space as the camera moved, investigate the render target, GPU driver, Android composition and display path. Current evidence does not isolate any of them.

The **clock-tower trim flicker** has a separate geometry fix and [regression test](../../tests/test_lantern_bridge.py#L30). It is excluded from the evidence for this flash.

## Proposed diagnostic build

The following Cast1 instrumentation remains a proposal and needs separate approval.

1. **Track every presentation.** Assign a serial at scene begin, mark it complete at scene end, and consume it at swap. Tag menu, loading, normal play, unload and shutdown separately. Flag a normal-play swap with no new completed scene. Clear the tracking state on context or surface replacement.
2. **Keep a bounded history.** Store monotonic time, wall-clock time, level generation, camera validity and pose, scene serial, swap reason, viewport, scissor enable and bounds, depth write mask, surface dimensions, and swap result. Make extra GL state queries and error checks diagnostic-only. Retain the existing EGL error handling and log the result it already reads.
3. **Correlate the physical display.** Match external high-frame-rate footage to the device recording and trace using a visible frame serial. Include a normal rotation into and out of Lantern Bridge. Repeat the same tower pass with the existing **Show framerate** setting on and off, holding all other settings constant.
4. **Decide from the evidence.** If a flash aligns with an undrawn swap, identify which presentation path bypassed the guard. If it occurs on a fully rendered frame, compare the last image before swap with the device recording and external footage. Treat a missing frame in any capture as inconclusive.

A useful reproduction needs the affected frame and its neighbours, plus enough timing information to identify the matching swap. Until then the flash remains unresolved.
