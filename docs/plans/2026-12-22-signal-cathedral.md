# Signal Cathedral

The native level and Homeboard receiver are implemented. [Build and test the native scene](../../wflevels/signal_cathedral/README.md) or [reuse the audio receiver](../howto/audio-reactive-screensavers.md). The desktop bridge verified the eight band responses and the missing beat. [Cast2 verified local playback](https://github.com/wbniv/homeboard-tv/blob/main/docs/testing/2026-12-22-signal-cathedral.md) with Homeboard 0.1.444 and the native companion. The floor lit during music and went dark again during silence. The specific missed beat remains a desktop measurement.

![Native World Foundry scene with all eight bands driven](../howto/audio-reactive-screensavers/all.png)

The native scene uses eight live bands for lighting and six past bass attacks for prediction on a fixed 96-slot-per-minute grid. It rests without a feed. The illustrations and interactive controls below describe the browser design study.
Design proposal with a working browser study. The native level, Android package and Homeboard integration are still to build.

A bass note arrives at the door. Six blue lanterns hang in an arch. A thread from the lowest one brightens and a glass sphere halfway down the nave turns warm. Behind it, the crown of the great window goes dark.

The camera slips under the lanterns. From here you can see the thread that took light *away*.

<img src="2026-12-22-signal-cathedral/nave.jpg" width="820" alt="The opening view along a blue vaulted nave. Floating glass neurons and warm and cool filaments surround a distant rose window.">

*Opening frame · The seventeen lanterns are the seventeen units in a working neural network. The rose window behind them is architecture.*

[Fly through Signal Cathedral](2026-12-22-signal-cathedral/index.html)

**Watch it predict.** Choose **Predict beats**, then **Show missed hit** and **Step**. The drummer leaves a gap. Watch the rose window fold inward.

**First visit.** Choose **Hear étude** for the original six-second loop, or **Open a song…** for a file on this computer. **Hold camera** stops the flight while the music continues. **Nave**, **Crossing** and **Rose** park at three viewpoints. Scrub the camera independently of playback. **Resume flight** returns to the moving view. The study starts silently and respects a request for reduced motion by starting paused.

**Try the same instant three ways.** Choose **Freeze downbeat**, then switch **Interpretation** from Atlas to Procession to Frost. Watch the floor. Return to Atlas, choose **Wiring** and mute **H01**. Crown falls from 0.907 to 0.541. Restore **All active**. For the same experiment with your own song, press **Pause** during playback. Freeze downbeat always returns to the built-in score.

**What you’re looking at.** The browser projects a three-dimensional layout onto a canvas. It draws the hall, glass, orbits, threads and light pools procedurally. The three lighting networks and the beat predictor run locally. There are no external assets, microphone requests or uploads. The renderings below come from this study. Their glows and glass are art targets for Blender and World Foundry.

## See the beat before it happens

**Choose Predict beats → Show missed hit → Step.** The first two clicks park the camera just before a drum falls silent. The last click reveals what happened. Watch the window through both frames. The blue outline stays put.

<img src="2026-12-22-signal-cathedral/anticipation.jpg" width="820" alt="Before slot six in bar five, a wide dashed blue ring surrounds the rose. The forecast is 0.997. The actual hit is still unknown.">

*Before · A large dashed outline means a strong expectation of a hit. The blue line holds its radius until the forecast is scored.*

<img src="2026-12-22-signal-cathedral/omission.jpg" width="820" alt="The expected drum did not arrive. There is no gold disk. Coral rings fold inward and the signed error is minus 0.997.">

*After · The most conspicuous movement in the room happens in silence. The empty space between the dashed line and the retreating rings is the missed note.*

### Read the room

| What the network expects | What arrives | What you see |
|---|---|---|
| A hit | A hit | Gold fills the centre and the gold rim nearly meets the dashed blue ring. Little ripple. |
| A hit | Silence | The outline hangs empty. Coral rings collapse toward the window. |
| A rest | A hit | Gold leaps beyond a small outline. Mint rings spread outward. |
| A rest | Silence | The room holds still around a small outline. |

In **Predict beats** the network has **one learned output**. It estimates whether the next slot contains an attack. The three architectural channels get separate jobs. Crown carries the forecast, Choir carries the observation, and Floor carries the size of the error. Only Crown has incoming learned wires in the final span. The other two read the observation and the comparison directly. The sidebar and the strip of eight recent outcomes are study instruments. The distant rings carry the same story from across the room. Choose **Lighting mode** to restore the original three-gain networks.

### Hear it learn

Choose **Relearn**, then **Hear drums**. The camera holds at the entrance. Each bar has eight slots at 96 slots per minute. The repeating phrase is `1 0 0 1 0 1 1 0`. The sixth hit goes missing once, in bar five. **Break next beat** reverses the next unscored slot, so you can also add a hit during a rest. **Pause** and **Step** separate the forecast from the reveal. **Show missed hit** starts a fresh lesson and runs all 37 prior observations in order without sounding them.

| Forecast for slot six | Bar 1 | Bar 2 | Bar 3 | Bar 4 | Bar 5 |
|---|---:|---:|---:|---:|---:|
| Score before hearing it | 0.500 | 0.698 | 0.984 | 0.995 | 0.997 |
| Actual drum | Hit | Hit | Hit | Hit | Rest |

These are measurements from the built-in lesson with no manual breaks. The predictor sees six earlier hit/rest bits, oldest first. It has eight tanh units and one sigmoid output, **65 parameters** in total. The six history lanterns replace the spectral inputs in this view. A fixed seed initializes the hidden weights and the readout starts at zero. The first six observations fill memory. At each subsequent reveal the network makes five online passes over up to sixteen recent examples with cross-entropy and a learning rate of 0.115. Weights stay in memory for this session only.

The room draws a frozen copy of the forecast, including its wires. Only after the observation arrives does the learner update its weights. Signed error is `observed − forecast`. Its sign sets ripple direction and its absolute value sets intensity. An error of −0.997 means the predicted hit was almost certain by this model’s score and the drummer left a gap. Repeating a rehearsed phrase measures recall. Try a different rhythm to test transfer.

### Bring a song

**Open a song…** starts local playback in lighting mode. Then choose **Predict beats**. Adjust **Slots per minute** to the pulse you want to follow and press **Relearn** when aligned. In live mode the browser tracks increases in the strongest low-band reading, counting a rise above 0.115 as an attack within a time slot. It uses the playback clock, with the first window shortened on entry. The displayed result is the detector’s reading. A sustained bass note, syncopation, tempo drift or a quiet kick can fool it. This is a fixed grid with a bass detector. Set the tempo by ear. If the browser falls behind, it simplifies the hall and keeps the live lanterns and rings. It skips gaps longer than a slot while retaining learned weights.

**Native acceptance.** Feed the same binary trace to a future director. Confirm a late edit to the current hit leaves the pending score unchanged, the fifth-bar gap produces an inward ripple, an inserted hit produces the outward counterpart and Relearn erases the previous performance. Exclude missing transport frames from training. In reduced motion, hold the outlines and vary brightness gently. The browser experiment runs today. The remaining sections describe the original lighting mode and the proposed native build.


## The promise of the level

Someone can leave the room playing for an album without learning a control. Someone else can stop at one beat and account for every light. Lighting mode uses 83 parameters. Prediction mode gives the room a different job with 65.

Keep the brain small and make the building large. **Six inputs, eight hidden units and three outputs give exactly 72 weighted connections.** Spend the extra visual detail on pierced metalwork, ribs, glass, dust and reflections. Only those 72 strands may carry a neural signal. Keep a clear strip of floor under the network so the viewer can tell how far the camera has moved.

The first milestone is a **standalone World Foundry level** with one room, a looping flight, a still viewpoint and deterministic input replay. A separate Android Dream makes the quiet hall available outside Homeboard. Live music comes through a deliberately launched Homeboard session. A system Dream has no access to that session.

## 1 · Build the hall around its wiring

<img src="2026-12-22-signal-cathedral/floor-plan.svg" width="820" alt="Top view with the entrance at Y 10, nave at 28 and apse at 46. The flight returns before reaching the output layer.">

Use X across the hall, Y down the aisle and Z up. The floor covers X = −12…12 and Y = −12…60. Twelve bays at six-unit intervals give a strong speed cue. Fix the spring of the arches at Z = 12, the ridge near 23.6 and the rose centre at (0, 60, 11.5). The window has radius 8.5. The entry camera sits inside the western end with two units behind it.

<img src="2026-12-22-signal-cathedral/elevation.svg" width="820" alt="Front views of the six input lanterns, eight hidden units arranged as a ring and three asymmetrical outputs.">

The director, diagram and lighting tests must use the same ordering. These are the proposed centres in level units. Each pair is **(X, Z)** at the Y shown.

| Plane | Order and centres |
|---|---|
| Entrance · Y = 10 | Kick (−8, 5), Bass (−6, 10), Body (−2.8, 14), Reed (2.8, 14), Glass (6, 10), Air (8, 5) |
| Nave · Y = 28 | H01 (−9, 8), H02 (−7, 13), H03 (−4, 16), H04 (0, 18), H05 (4, 16), H06 (7, 13), H07 (9, 8), H08 (0, 4) |
| Apse · Y = 46 | Crown (0, 16), Choir (−5.5, 9), Floor (5.5, 4.5) |

The six names are a mnemonic for bands. The eight hidden units have numbers because what they learn can change between interpretations. The outputs have named places in the building.

| Voice | Primary effect | Check it in isolation |
|---|---|---|
| **Crown** | Light catches the high ribs and the uppermost pendant. | From the doorway, cover the bottom half of the screen. Can you still follow the kick in Atlas? |
| **Choir** | Inner tracery in the rose and the left-hand pendant answer together. | Make the outer stone rim constant. The glazing should breathe inside it. |
| **Floor** | The low right pendant throws a warm reflection along the aisle. | Cover the window. Compare Procession and Frost on the downbeat. The floor should give them away. |

### Glass that reads in silhouette

<img src="2026-12-22-signal-cathedral/pendant.svg" width="820" alt="Cutaway of a suspended neuron with a twelve-facet shell, a luminous heart and three orbit rings.">

Give the three families core radii of 0.53, 0.74 and 1.12 units. A second engraved ring distinguishes the outputs. Make the opaque outline and faceted shell carry the shape even with halos disabled. Reuse the mesh and vary the orientation of the fine bands. Amber pins on the rim provide a fixed scale as the core swells.

A hidden unit’s **magnitude** controls its core. A green-blue core has a positive value and a coral core has a negative one. A wire takes its sign from the **product** of the source and the weight. Two negatives make a positive contribution. In the inspector, print signed values and use solid versus broken strokes as a second cue in the native design. The browser uses numbers and hue.

Start a strand at its source and finish at its destination. For a distance fraction `q` along Y, interpolate X and Y linearly. Set height to `mix(z_start, z_end, q) − 2.4 sin(πq)`. Sample the centreline once during export. Drive a few point highlights along that same curve. With threads hidden, the architecture still has to look complete.

## 2 · Fly inside a thought

<img src="2026-12-22-signal-cathedral/camera.svg" width="820" alt="Side view of the camera lifting from six units to ten, passing the hidden layer and returning lower through the same hall.">

Keep the camera looking down the hall even on the return. The viewer sees the network assemble itself again as the camera withdraws. No turn at the window, beat-triggered cuts or camera shake. Keep the optical horizon low enough to see the vault.

| Time | Camera (X, Y, Z) | What should become clear |
|---|---|---|
| 0 s | (0, −10, 6) | The whole graph fits inside the first arch. This is the default still view. |
| 12 s | (−1.3, −3, 6.5) | The front blue spheres separate from the hidden ring. |
| 24 s | (0, 7, 7.5) | The entrance passes overhead and to either side. |
| 36 s | (2, 15, 8) | The low eighth unit closes the ring beneath the viewer. |
| 48 s | (1, 24, 10) | The camera enters the clear centre of the eight. |
| 60 s | (−1, 30, 8.6) | Three output pendants frame the rose. Leave the lowest ring inside the frame. |
| 72 s | (−2, 23, 8.5) | Return through the opposite side of the opening. |
| 84 s | (1, 5, 5.5) | The input arch comes back into view. |
| 96 s | (0, −10, 6) | Match the opening position, tangent and lens. Keep the music running. |

<img src="2026-12-22-signal-cathedral/crossing.jpg" width="820" alt="At 31 seconds the entrance is behind the viewer. The hidden ring spreads out to reveal the three smaller gold outputs.">

*Crossing · 31 s. Follow H08, the sphere low over the central aisle. The sweep of its outgoing connections supplies a sense of depth.*

<img src="2026-12-22-signal-cathedral/rose.jpg" width="820" alt="At the far end, the three gold outputs hang above, to the left and below the rose window.">

*Rose · 60 s. The low right pendant determined the closest approach. The camera stays on the nave side of all three output objects.*

Use a closed, uniform Catmull–Rom spline through the eight unique keys, with a twelve-second span per segment. In the study the focal length is 850 pixels on a 1600 × 900 image with principal point (800, 548). Reproduce that framing with a shifted camera if available. Otherwise compare a slight upward aim at the three reference shots. Preserve verticals where possible. The screen diagrams are design coordinates, subject to export and lens checks.

**Clearance test.** Sample the whole spline at 60 positions per second. Check the lens against every shell, orbit and rib, including the seam. Fade nearby filaments before the near plane cuts through them. Inspect the two layer crossings at quarter speed. On a narrow screen, use a wider, more distant still composition if the three voices cannot fit. Verify the first and last frames on 16∶9, 16∶10, 4∶3 and portrait layouts.

## 3 · Make the network audible to the eye

<img src="2026-12-22-signal-cathedral/bands.svg" width="820" alt="Eight Homeboard bands spanning 32 to 16,000 Hz. The two lower-middle and two highest readings merge in pairs.">

Use the low-to-high boundaries in [Homeboard’s CrabBands](../../../homeboard-tv/launcher/app/src/main/java/com/gathin/tvhome/CrabBands.java). For normalized readings `b0 … b7`, the input vector is `[b0, b1, (b2+b3)/2, b4, b5, (b6+b7)/2]`. Averaging keeps a pair driven fully on within the same range as a single band. A lone full-strength test in a paired band must give 0.5 at its lantern.

**Three sources have different jobs.** The built-in étude synthesizes a short original phrase. Its envelopes drive the animation directly, including in the silent preview. A local file uses the browser’s spectrum analyzer with a 2,048-point transform and the same frequency boundaries. Its levels are approximate. Homeboard takes the stronger channel per band and has its own dB scaling. For cross-platform comparisons, replay identical **eight-number frames** downstream of the analyzers. Never compare weights using two different measurements of a song.

<img src="2026-12-22-signal-cathedral/wiring.jpg" width="820" alt="The full six by eight by three network frozen at the opening downbeat, including signed hidden values and the three gains.">

*Atlas · All units active. The first span has 48 products. The second has 24. Eight hidden and three output biases complete the model.*

For a row of weights `w`, activation is a dot product plus one bias followed by a bounded function. Keep the two matrices row-major and append each row’s bias at the end. This is the entire calculation in mathematical pseudocode.

```text
hidden j   = tanh    (a_j + Σ_i A_ji x_i)       j = 1…8
gain k     = sigmoid (b_k + Σ_j B_kj hidden j)  k = 1…3
sigmoid u  = 1 / (1 + exp(−u))
wire i → j = x_i A_ji
wire j → k = hidden j B_kj
```

Each output is an independent lighting gain. All three can be bright at once. At 32 bits per number, one model uses 332 bytes for its coefficients. The mesh, script, history and renderer are separate costs.

<img src="2026-12-22-signal-cathedral/mute.svg" width="820" alt="H01 contributes 2.116 to the Crown sum. Muting it leaves a sum of 0.164 and changes the gain from 0.907 to 0.541.">

**What muting means.** Evaluate the same input twice. In the second pass set one hidden activation to zero after the nonlinearity. The incoming signals, every other unit and all biases stay unchanged. Display the signed difference from the intact pass. The mute belongs to inspection and is cleared on exit. With a negative contribution, the gain can increase. Try muting H01 and watching **Floor** rise from 0.234 to 0.270 on this very frame.

### Give the same building three ears

<img src="2026-12-22-signal-cathedral/comparison.svg" width="820" alt="Independent gains for three networks at the same downbeat. Procession brightens Floor to 0.877 while Frost leaves it at 0.090.">

**Atlas** reproduces the authored weights in [A brain small enough to draw](../../../homeboard-tv/docs/investigations/2026-12-22-a-brain-small-enough-to-draw.md). **Procession** and **Frost** are two real fits made in the study. Procession rewards a bass-and-kick combination. Frost gives upper bands the high vault and suppresses the floor when bass is heavy. The figure above is calculated from the demo, with all eight hidden units present.

For the curious, `target` and `fit` in the companion page contain the complete recipe. Each model sees the same 192 synthetic six-value examples drawn with a fixed seed and squared to favour low readings. Run 32 passes of online gradient descent with sigmoid cross-entropy and learning rate 0.045. Targets come from authored equations. This demonstrates two learnable mappings. It says nothing yet about which one a listener prefers. A local song only drives inference.

**Art-direction test.** Give a lighting artist three continuous faders. Collect two takes of a rhythm passage, a sustained chord and a sparse voice with rests. Keep whole songs aside before fitting. Compare the fitted networks with three direct band gains and with the original Atlas on those held-out songs, using the same camera, level range and smoothing. Ask listeners to match a silent visual excerpt to one of two musical phrases. Record correct matches and which version they would leave on. Keep the direct mapping available as a reference if it wins.

## 4 · Get music into World Foundry

<img src="2026-12-22-signal-cathedral/handoff.svg" width="820" alt="Homeboard launches a known activity. The activity requests levels and the game thread applies the reply. A standalone Android Dream has no session.">

The working precedent is [Crab Choir](../../wflevels/crab_choir/README.md). Homeboard’s [session code](../../../homeboard-tv/launcher/app/src/main/java/com/gathin/tvhome/CrabChoirSession.java) checks a specific package, activity and sending UID. The [native host](../../android/screensaver/src/main/cpp/dream_host.cc) explicitly gates Choir input. Installing a different level alone cannot unlock the feed.

| Entry | First picture | If the signal stops |
|---|---|---|
| Desktop study | Known trace or the still hall, chosen by the tester | Rewind the trace explicitly. Use silence for the unattended path. |
| Android system Dream | Silent room with slow changes in architectural light | There is no subscription. Keep the scene alive until the system dismisses it. |
| Homeboard preview or saved idle choice | Start in the same quiet room. Open the link only for an eligible companion. | Settle to the rest pose, keep the player untouched and resume on the next fresh frame. |
| Proposed Cathedral inspector | Show time, source state, eight received values and three applied gains | Freeze the last trace for inspection, mark expiry and prove that the live scene went to rest. |

**Implemented integration.** Signal Cathedral has its own package, Dream registration and level assets. It compiles [ChoirActivity](../../android/screensaver/src/choir/java/org/worldfoundry/screensaver/ChoirActivity.java) directly from the Choir source set. Homeboard accepts the second package with the same exact activity class and checks the target UID. Only levels and the motion flag travel from the local player.


**Receiver reuse.** The existing host already publishes 600–608 on the game thread. The [HOWTO](../howto/audio-reactive-screensavers.md) documents how to use that path without engine changes. The inspection reply and three-gain display below remain design proposals. Choir’s inspection commands are specific to Choir.

### Distinguish rest from a broken connection

<img src="2026-12-22-signal-cathedral/lifecycle.svg" width="820" alt="Four example states showing music, fresh silent levels, timeout and recovery. Both silent states settle visually, with different diagnostic labels.">

Use the Choir convention as a starting point in the separate process. Mailboxes 600–607 hold levels and 608 requests reduced motion. In its diagnostic build, Choir puts the input sequence in 609 and the director echoes it in 610. Verify reservations against the new level before assigning numbers. Keep the three gains in a separate reported field, with the sequence of the actual evaluation. Do not reuse Choir’s eight smoothed levels as a three-value reply.

Two failure modes matter. An absent host update expires at **300 ms**, following Choir. A live host can also receive fresh replies filled with zeros because the local sample is old. The eight numbers alone cannot distinguish a quiet passage from missing source data. Add a source-state flag and sample age to the proposed inspection reply. Until it exists, label that case **Zero input · source unknown**. Report transport freshness independently.

With no signal, raw biases can still produce a lit neuron. Keep that visible in the wiring view. In the native scene, fade the reactive layer toward a composed rest pose, stop launching sparks and keep the stonework readable. Preserve the last reduced-motion choice if the link expires. Never invent a beat to cover a failure.

<img src="2026-12-22-signal-cathedral/timing.svg" width="820" alt="One attack drives the three gains at the next decision while decorative sparks take longer to cross the room.">

A visitor should feel the hit before having time to follow a particle. Start with a **20 Hz decision rate**, recomputing from the newest frame only. Interpolate displayed intensities per rendered frame. Try an attack time constant of 60 ms and a release of 280 ms, with a separate 1.5-second fade to rest after expiry. Use `1 − exp(−Δt/τ)` as the blend fraction. On resume discard elapsed backlog. Measure onset alignment using a reference sweep and a synchronized recording. Treat these initial values as tuning choices.

## 5 · Control it from the sofa

<img src="2026-12-22-signal-cathedral/controls.svg" width="820" alt="Homeboard preview enters a listening view. Deliberate inspection allows freezing and return. A separate system Dream has no controls.">

**Design review.** Applying the [Alan Cooper design filter](../../../docs/howtos/alan-cooper-design-filter.md), assume the primary viewer has already chosen the music. One Preview action should show a finished room and leave that music alone. A cable drop or an interruption should require no repair from the viewer. This is a design assumption to test with people using an ordinary remote.

Use the [existing screensaver picker](../../../homeboard-tv/docs/how-to/screensaver.md). Highlighting a row previews its description without saving. Keep **Preview**, **Use this screensaver** and the debug **Inspect audio** action distinct. Launch inspection deliberately through the existing Homeboard entry. Within it, OK freezes or resumes, Left and Right browse frozen history, and Back unwinds inspection and restores the originating focus. Ordinary idle input remains the host’s dismissal action. A viewer should never accidentally mute a neuron during playback.

### Live settings for the proposed level

| Page | Controls and normal defaults | Acceptance |
|---|---|---|
| Listening | Atlas by default, Procession, Frost. Follow music on. Response strength at 100%. | Switching model on a frozen input repeats the figure above. Turning following off leaves playback untouched. |
| Camera | Flight by default, Still, Crossing, Rose. Normal speed, with half speed available. | Switching to a still view freezes the lens only. Resume without a teleport. |
| Detail | Balanced, Full or Quiet. Separately switch filaments, highlights, halos, orbit motion, dust and floor reflection. | Every switch changes one visible cost. Restore Balanced in one action. |
| Comfort | Follow host preference. Allow Less motion at the level. | Either reduced-motion request wins. Use Still, slower intensity changes, stationary rings and no sparks or drifting dust. |
| Display | Shared **Show framerate** off normally, **Mipmapping** on. | Verify live on the form and from supported command-line overrides. |
| About | Signal Cathedral, level version and bundled opening art. | Read-only fields and image work without network access. |

Use the generated settings form. Check TV and phone where supported, valid and invalid overrides, reopen, reset and a fresh launch. Record which values the host preserves. Keep tap targets, focus and status text readable without relying on colour. Ordinary viewers never need to see a mailbox, a training slider or a permission prompt.

## 6 · Build it in small, testable pieces

### A · A room worth watching in silence

- [ ] Start an independent `wflevels/signal_cathedral/` from the [editable baseline](../../wflevels/baseline/README.md) and [level-building guide](../level-building.md). Keep the director, camera keys, coefficient source, trace and settings beside the editable scene. Use a standalone package first.
- [ ] Block out one bay, the rose, one lantern from each family and the floor. Make linked instances for the remaining bays. Author the shot and light positions in Blender. Use wire-only helper volumes, hide them in renders and keep the camera route inside its room.
- [ ] Follow the [lighting guide](../howto/lighting.md). Paint the quiet floor and glass detail into reusable textures. Give cores their own emissive slots. Start with no per-neuron point lights. Try at most three localized pools in a separate comparison. A painted pool is acceptable if a moving light costs too much.
- [ ] Capture the editor and runtime side by side at 0, 31 and 60 seconds. Match scale, exposure, lens, palette, centres and timing. Note any differences from browser glows. Recheck the closest approach with halos and dust off.

### B · Make one calculation visible

- [ ] Reproduce the opening trace using the [reference coefficients and readings](2026-12-22-signal-cathedral/reference.json). Use the existing [neural-forth operations](../../engine/neural-forth/tensor.h) as the first candidate. Verify the selected zForth build enables `WF_NEURAL_FORTH` and can call the words from a real director. Start with a fixed input and one output before connecting actors.
- [ ] Retain coefficient tensors for the session. The [tensor implementation](../../engine/neural-forth/tensor.c) allocates new results and has 64 slots. Release each temporary after its final read, including on an interrupted scene change. If the per-tick allocator or dispatch is unsuitable, test generated scalar dot products with bounded lookup tables in the level script. No new engine primitive is assumed.
- [ ] Evaluate all three models on zeros, eight single-band sweeps, all-on, the reference downbeat and every one-unit mute. Compare all eight hidden values and three outputs to the reference, targeting absolute error at most 0.001. Report any fixed-point approximation separately. Check no value escapes its range and that the live handle count stays bounded over an hour.
- [ ] Drive the geometry from exactly that evaluated snapshot. Preserve distinct traces for input, computed gains and drawn intensities. A successful send proves only that the sender ran.

### C · Protect the frame rate

<img src="2026-12-22-signal-cathedral/detail.svg" width="820" alt="Full, Balanced and Quiet draw the same network with decreasing numbers of travelling highlights.">

Start with static, thin strips along the 72 curves and a small reusable pool of moving highlights. At 12 segments and two triangles per segment, the base network is **1,728 triangles** before joins, glass or orbits. Avoid assigning a new actor to every segment. In Balanced, rank by absolute contribution and cap travelling highlights at eight. Prefer the current winner until a challenger exceeds it for two consecutive ticks. The full illustration can show more active edges than the proposed TV budget.

- [ ] Prove that the available level controls can drive intensity, sign, visibility and position. If per-strand modulation is unavailable, keep the full static web and move signed markers along selected edges. Record the difference from the study before requesting an engine change.
- [ ] Lead the comparison with **FPS over time**. Record device, build, actual resolution, camera keys, audio trace, settings and capture method. Warm for one 96-second flight. Measure three identical flights per condition. Alternate the order and repeat with a fixed camera at the most expensive view.
- [ ] Start from Balanced. Change just one of core animation, strands, spark count, glass, halo, dust, reflections or local lights at a time. Keep exposure and camera fixed. Separately time the director with a prerecorded gain trace versus live inference. Use the live controls throughout.
- [ ] Initial target on the routine Chromecast HD test is 30 FPS or better in at least 95% of one-second windows with no recurring stall at a crossing. Also check another class of device before choosing defaults. Report any rendering-time breakdown as normalized scanline equivalents at 60 Hz and 1,125 scanlines per frame, distinct from physical scanout. No device performance has been measured for this plan.

### D · Connect the hosts and leave it running

- [ ] Package the quiet Dream first. Exercise preview, automatic start, sleep, wake, dismissal, relaunch and an hour without input. Confirm no new sound, leaked player, visible seam, bright flash, parked bright overlay or growing memory. Check interruptions and repeated returns.
- [ ] With the host work reviewed, use [Sound Check](../../../homeboard-tv/docs/how-to/sound-check.md) and a dedicated Cathedral test. Match each source sequence to a received and applied frame. Test a sweep, alternating channels, fresh zeros, a deliberately missing reply, late delivery, out-of-order replies and recovery during a song. Include regression checks for Crab Choir.
- [ ] Use container builds and the shared [device coordinator](../device-coordinator.md). Record one frozen package per test build, route, controls, screenshots, FPS plots and lifecycle logs. Use the [screensaver checklist](../howto/screensaver-level-checklist.md) for the release review. If a Homeboard feature ships, update its guide and public page in that implementation change.

## What would make this a keeper?

Show the same eight bars twice, once with Procession and once with Frost, in the same room with the camera locked. Ask a listener **which part of the building heard the snare**. Then let them freeze the note and follow a single strand to find out.

If the two views disagree, fix the rendering. If nobody cares to look inside, the room still has to be beautiful enough to leave on.

---

*Study files.* The [original field guide](../../../homeboard-tv/docs/investigations/2026-12-22-a-brain-small-enough-to-draw.md) and [World Foundry game-network investigation](../investigations/2026-12-22-neural-networks-for-games.md) explain the scale of the network. Homeboard and workspace links assume the sibling checkouts. The browser study and all illustrations travel with this plan.
