# Clocks staged loading progress, 2026-12-14

The implementation replaces the asset-only float callback with generation-scoped stage and work counts. The Android indicator keeps one monotonic fill across level data, permanent assets, actor construction, scene finalization, render prewarm, and first-frame work; it reaches 100% only after a successful swap. The focused Java and C++ loading tests passed. `assembleClocksRelease` built both native ABIs and the APK bundle/art verifier passed.

The frozen APK for the second check is SHA-256 `4ecace37f18e16e70eee4d89b8e245d0254a7949c5766eaacb34d0d5a89730e4`. The previous intermediate APK was `60a27a70aed89cb7279e48beae6db5e2e054f6a689b9b24e61d172b5d24efd91`. Both were coordinated `check` launches of `iceland_cuckoo_village` on cast1 at 1080p59.94, with saved device state restored. The initial cast2 job J‑039c21ec185f was cancelled before grant when cast2 became personally reserved.

| Event after `loading: start` | Intermediate J‑821eba32a808 | First-frame build J‑e3d10ce6a590 |
|---|---:|---:|
| Assets complete | 276 ms | 234 ms |
| Actor construction complete | 309 ms | 269 ms |
| Scene finalization complete | 428 ms | 406 ms |
| First-frame stage begins | unavailable | 407 ms |
| Render begins after camera becomes valid | unavailable | 788 ms |
| Render actor pass complete | unavailable | 884 ms |
| First frame presented | 706 ms | 902 ms |

The later run had repeated update attempts before the camera became valid, so its first-frame stage spans 495 ms; 381 ms elapsed before rendering began. The two launches used different APKs and occurred amid other device work, so the 196 ms total difference is not an isolated instrumentation cost. The [first log](cast1-yule-check/logcat.txt) and [second log](cast1-yule-render-check/logcat.txt) preserve the timestamped engine events. The final second-check screenshot is after loading and does not show the overlay.

The final APK also passed a coordinated Yule check on the Lenovo tablet, J‑c436ac1b12be. Its [log](tablet-yule-check/logcat.txt) reports assets complete at 14 ms, actor construction at 20 ms, scene finalization at 59 ms, first-frame work at 59–266 ms, and presentation at 273 ms after load start. The check captured a frame after loading, so it confirms event delivery and presentation but does not prove the overlay's visible motion.

The attempted tablet video J‑eb1cd1a74229 started with Yule already visible and ended when another app became foreground. Its local recording contains no loading overlay, so the visual check remains open. The coordinator restored the tablet's prior foreground app and test settings.

An owned phone recording, J‑1bbf1abfeaa9, completed and restored device state. The relaunch intent was delivered to the already running activity, and sampled frames in its local recording show gameplay throughout. This also does not establish bar motion.

A second phone session, J‑4ccc44e585ea, completed with verified cleanup. It launched with the `LEVEL` extra. That launch mode bypasses the chooser, so touching the scene did not trigger another load. The follow-up normal chooser session J‑6eb9f92124bf was cancelled before grant when coordinator maintenance paused grants.

The stage weights use the first two Yule traces as an initial shape. They indicate **completed work**, not a calibrated time remaining estimate. The same stage IDs and bar model apply to all Clocks entries. A device recording of the loading overlay and broader roster timing calibration remain to be done before calling its visual behavior signed off.
