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

**Regression found on Lenovo tablet:** Version 1.5.10's very close spacing is
not safe across GPUs. In the Reduced/Dawn Journey, tablet job J‑69693bc05dea
captured dense diagonal interference across the sky; see
[the device frame](../input-frame-J-69693bc05dea-020.png). Treat the Cast1
results below as device-specific, not acceptance of the spacing. A wider-spacing
candidate also failed: its `(1.0, 0.999, 0.998)` spacing showed interference in
[this fixed-view frame](../input-frame-J-f970af97d810-019.png), so it must not
be deployed as a fix. The first tablet recording captured approximately
60 frames per second. A late touch command failed as the session timed out;
automatic recovery J‑b346f218a6d2 subsequently completed.

Restoring the original `(1.0, 0.997, 0.994)` spacing removed the dense
interference in a [tablet Dawn/Still frame](../input-frame-J-89b99355bbe4-005.png)
from J‑89b99355bbe4; the faint original seam remains. This is a fallback, not a
crossfade fix. The 64-bit tablet test completed with verified cleanup; full
journey and other GPU checks remain open. A two-ABI replacement based on the
previously installed full APK was prepared: all APK contents except `cd.iff`
match, only the Yule entry differs within that bundle, its rotation check passed,
and its signing certificate matches. Batch B‑6a33188349b4 installed it on all
four devices; launcher verification was complete on two when the install watch
ended, with Cast2's continuation held for personal use.

## Transparent-base candidate

The existing GL renderer disables depth writes for translucent draws. A new
candidate uses opacity 0.999 for the night base and places all three dome layers
at scale 1.0; the other two are already translucent during the crossfade. This
avoids close, competing depth surfaces without changing the engine. The shared
builder retains its old defaults unless this is explicitly selected.

PC stills at dawn, day and night composed correctly and the builder check and 28
focused tests passed. Tablet J‑e699a5682c84 produced a clean
[Reduced/Dawn still](../input-frame-J-e699a5682c84-005.png) and sampled
[Full/Dusk journey view](../input-frame-J-e699a5682c84-013.png); the Full/Dusk
form was [read back](../input-frame-J-e699a5682c84-011.png). A five-second
fixed-sky crop of its approximately 60 fps recording had median adjacent-frame
mean RGB change 0.0 and maximum 0.293 on the 0–255 scale after downsampling;
this is a limited stability check, not proof across all pixels or angles.
Contact sheets sampled the moving footage without revealing the earlier dense
interference. The recording and receipts are in
`/tmp/yule-transparent-tablet-20261214/`; the device job completed with
verified cleanup.

Cast1 J‑a42ca4e9a969 showed a clean Reduced/Dawn still but lost connectivity
during cleanup. Automatic and subsequent coordinator reconnect attempts failed;
the coordinator still reports recovery required and cleanup unverified. The
network changed during this work, so the saved endpoint may no longer apply;
that does not establish the state of wireless debugging. Full/Dusk was selected
in the form but could not be applied before session expiry, so it is not a
successful Cast1 Full/Dusk check. Further target-GPU and flicker verification
remains open.

On 2026-12-14, owned recording job J‑f2e5f9951fc7 ran the full Clocks bundle on Cast1, selected Yule through the chooser, and used a fixed camera. The APK SHA-256 was `60a27a70aed89cb7279e48beae6db5e2e054f6a689b9b24e61d172b5d24efd91`. The coordinator verified cleanup. Settings were read back in the form before capture.

| Sky detail | Dawn | Dusk |
|---|---|---|
| Reduced | [Capture](input-frame-014.png) | [Capture](input-frame-030.png) |
| Full | [Capture](input-frame-020.png) | [Capture](input-frame-025.png) |

The prominent line was not visible in these stills. Four-second, 2 fps samples of the recorded Full/Dawn, Full/Dusk and Reduced/Dusk sky also showed no prominent flickering seams. This is a limited fixed-view sample, not proof across every angle or frame: the screen recording itself captured only about 5–6 frames per second. Original verified video, input timeline and receipts were downloaded to `/tmp/yule-sky-cast1-final/`; the coordinator retains the job evidence as well. PC Journey samples above cover additional camera positions.
