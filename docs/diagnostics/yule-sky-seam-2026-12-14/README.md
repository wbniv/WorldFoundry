# Yule Lads’ Cove sky crossfade seams

The PC capture at 06:00 showed a dashed blue line against the dawn sky. The three sky layers had scales 1.0, 0.997 and 0.994. A wider-spacing experiment made the line substantially wider; bringing the day and warm layers to 0.9999 and 0.9998 removed the visible line in the sampled PC views. This is evidence that separation affects the artifact, not a proven complete explanation of the rasterization cause.

| PC render, 1280 × 720 | Result |
|---|---|
| [Original spacing](../yule-pc-review-2026-12-14/06-00-00-still.png) | Dashed line visible at the left of the sky. |
| [Wider spacing](06-00-00-stillgap-test.png) | Much wider blue strips and a visible change near the horizon. Rejected. |
| [Closer spacing, Reduced sky](06-00-00-stilltight-test.png) | The line is no longer visible at the held view. |
| [Closer spacing, Full sky](06-00-00-stilltight-full.png) | The held dawn view also appears clean. |
| [Journey views](tight-journey-contact.png) | Three positions each at dawn and dusk; no prominent lines in these sampled views. |

As a narrow, repeatable comparison of the left-hand line, the 130 × 30-pixel sky region at `(0, 180)` had 66 pixels with blue more than five levels above red in the original, 727 with wider spacing, and 2 with close spacing. This is a targeted pixel count, not a whole-image or hardware acceptance metric. The original capture used Arabic labels and the experiments used runes; the measured sky region is unaffected by the dial style.

The [dawn](dawn-tight.mp4) and [dusk](dusk-tight.mp4) clips are sampled PC time-lapses: 65 screenshots from an accelerated wall clock, encoded at 5 fps. They are not real-time performance recordings. The level rebuild passed its Journey clearance gate; the shared sky builder test checked that its original default scales remain unchanged and that both sky resolutions receive the opt-in scales. The focused clock dependency and settings tests passed 28 cases.

## Cast1 check

On 2026-12-14, owned recording job J‑f2e5f9951fc7 ran the full Clocks bundle on Cast1, selected Yule through the chooser, and used a fixed camera. The APK SHA-256 was `60a27a70aed89cb7279e48beae6db5e2e054f6a689b9b24e61d172b5d24efd91`. The coordinator verified cleanup. Settings were read back in the form before capture.

| Sky detail | Dawn | Dusk |
|---|---|---|
| Reduced | [Capture](input-frame-014.png) | [Capture](input-frame-030.png) |
| Full | [Capture](input-frame-020.png) | [Capture](input-frame-025.png) |

The prominent line was not visible in these stills. Four-second, 2 fps samples of the recorded Full/Dawn, Full/Dusk and Reduced/Dusk sky also showed no prominent flickering seams. This is a limited fixed-view sample, not proof across every angle or frame: the screen recording itself captured only about 5–6 frames per second. Original verified video, input timeline and receipts were downloaded to `/tmp/yule-sky-cast1-final/`; the coordinator retains the job evidence as well. PC Journey samples above cover additional camera positions.
