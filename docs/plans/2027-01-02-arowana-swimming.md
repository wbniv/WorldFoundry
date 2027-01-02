# Asian Arowana · Steering a long fish

**Implemented · 2 January 2027** · [Try the current tank](https://preview.worldfoundry.org/v2/play/?demo=aquarium_arowana) · [Model and rig](2027-01-02-asian-arowana.md) · [Original tank](2026-10-02-asian-arowana.md)

**You decide where to swim and when to stop. The fish decides how to get there.** Hold Right to cruise across the tank. Press Left and watch the head lead a broad turn, the body bend and the tail sweep through last. Let go halfway through and the fish should coast along its new heading.

![The current jade and gold arowana in the World Foundry browser player](../release-2/media/aquarium_arowana.webp)

Keep one fish, the bare tank and the freedom to do very little. There is no score, food to chase, prescribed route or time limit. The point is to feel the size and rhythm of the animal through the controls.

## Result

At 30 Hz the [recorded turn](2027-01-02-arowana-swimming/turn-path.tsv) separates the passes by **48.7 cm** after four seconds, up from 19.7 cm. Leftward speed exceeded 5 cm/s after 2.10 s and the fish aligned after 3.50 s. The controller tests cover 20, 30 and 60 Hz. The browser replay included a reversal, dive and recovery without a rejected pose or a corrective push at the sampled frames. The desktop engine passed 165 samples across six directions, reversals, corner recovery and button sequences. Both TV runs completed. Hands-on feedback is still pending.

### TV steering check · 2 January 2027

| On-screen FPS | Start · 16 s | Turning · 22.9 s | Coasting · 27 s | After dive · 33 s |
|---|---:|---:|---:|---:|
| Cast1 · J‑86053922683a | 57.8 | 59.6 | 58.3 | 64.6 |
| Cast2 · J‑fbeb222bab7b | 38.7 | 30.1 | 29.9 | 30.1 |

These are four counter readings per device, insufficient to identify frame spikes or the slowest repeatable stretch. Both devices ran the same Aquarium release APK (digest prefix `262ace708e4f`) with the default steering settings and automatic camera. The coordinator selected Asian Arowana, held Right from 18 to 21 s, Left from 21.1 to 26.1 s and Down from 29 to 30.8 s. Both captures show the fish facing right at the start, turning in the wider camera, coasting left after release and settling lower in the tank.

## Original baseline

The original model was **65 cm long**. On a reversal in open water it slowed from 28 to 9 cm/s and shifted only **19.7 cm** across the tank in four seconds. The head and tail can swing a long way while the middle barely travels. Try carrying more speed through the turn before changing the controls or adding animation.

![Overhead comparison of the measured 19.7 cm reversal and a proposed 48 cm turn at the same scale](2027-01-02-arowana-swimming/turn.svg)

**What we measured.** At revision `35829d775`, I ran the generated zForth in the [controller test harness](../../tests/test_arowana_motion.py) with the remote profile. Start at the centre facing right, hold Right for three seconds, then hold Left. The [30 Hz trace](2027-01-02-arowana-swimming/reversal.tsv) starts at the switch. Coordinates are relative to the body origin at that instant. The harness integrates velocity and mocks mailbox I/O. These are controller results, independent of rendering.

| Normal speed | 20 Hz | 30 Hz | 60 Hz |
|---|---:|---:|---:|
| Leftward speed first exceeds 5 cm/s | 2.35 s | 2.33 s | 2.35 s |
| Heading comes within 7.2° of left | 3.30 s | 3.30 s | 3.28 s |

**What to try.** A 24 cm radius at about 21 cm/s gives a half-circle in 3.6 seconds. That puts the returning fish 48 cm closer to or farther from the viewer. Ease into and out of the arc. Compare the paths of the head, body and tail together. The sketch is a tuning target, and its dashed guides are for the plan only.

## What makes it an arowana

The [Dallas World Aquarium](https://dwazoo.com/animal/asian-arowana/) describes surface feeding in shaded shallows. The [Singapore freshwater fauna guide](https://emid.nus.edu.sg/Inland/vguide_pond.pdf#page=67) shows the fish in profile near the surface. Use that posture as the reference for a calm pass. The sources establish feeding behaviour. They give no turning radius, stroke timing or preferred cruising depth for this tank.

- **Cruise.** Start a little above midwater, with the back nearly level. Keep the head steady and carry the stroke from the waist into the tail. Try a starting height of 75 cm in the 120 cm tank, inside the existing safe centre range of 36.5–83.5 cm. Leave the chosen height alone once the player steers.
- **Turn.** Let the head begin the change immediately. The rear half trails into the bend and straightens progressively on exit. Use the two long pectorals to show asymmetric braking. Check the inside and outside fins from both directions.
- **Glide and rest.** On release, ease the tail stroke down with speed. Keep the gentle pectoral scull, breathing jaw and paired barbels alive at rest. Under the current 30 Hz controller, releasing after three seconds of cruise adds about 11.6 cm of travel. Preserve that useful stopping distance for the first trial.
- **Burst.** Keep the short, deliberate acceleration on a fresh button press. Give the tail a stronger beat and let it settle back into phase. Holding the button cannot repeat the burst. Leave jumping and feeding out of this study.

## How steering should feel

| Input | Expected response |
|---|---|
| Left or Right | Ask for a heading. Accelerate along the nose, with no sideways slide or reverse gear. |
| Opposite direction | In open water, sweep around. Beside glass, choose the side with room and slow into a tighter turn. A new direction or release interrupts the request. |
| Up or Down in Side mode | Climb or dive while moving forward. Level out before the surface or floor. |
| Up or Down in Depth mode | Swim away from or towards the viewer. Preserve depth steering through a reversal. |
| Release | Stop asking for a turn, damp the remaining yaw and coast to rest. Stay there until the next input. |
| Hold toward a wall | Ease to a stop. Accept an inward correction immediately, even at zero forward speed. |

Keep the [existing controls](../../wflevels/aquarium_arowana/README.md#controls). The remote uses OK for a burst and Up + OK for a mode change. The touch profile uses A for mode and B for burst. Check the gallery's actual bindings before printing a browser hint. After a mode change or resume, require neutral input before accepting another command.

## Implementation order

1. **Reproduce the pass.** Record the same reversal, a mid-turn release, a dive and a corner escape in the current WebGL player. Use a fixed overhead view for path diagnosis and the normal moving cameras for judgment. Plot the nose, body origin and tail tip. A turn can meet the timing tests and still look stiff.
2. **Change the open-water turn first.** In [arowana_motion.fth](../../wflevels/aquarium_tanks/arowana_motion.fth), coordinate `ar-gait` and `ar-steer-yaw`. The current braking turn uses a separate yaw limit. Changing the cruise radius alone will miss it. Check both candidate arcs against the safe centre bounds, including entry and exit. Prefer the side the player requested, then the clearer side, with camera presentation as a tie-breaker. Hold that choice until the request changes or the arc becomes unsafe.
3. **Protect the edges.** Blend toward the existing tight turn as clearance runs out. Keep predictive speed caps, full animated clearance, and the ability to rotate away from a wall when stopped. Keep velocity aligned with the current facing. Leave the shared [aquarium controller](../../wflevels/aquarium/aquarium_swim.fth) unchanged.
4. **Match the rig to the track.** In [arowana.py](../../wflevels/aquarium_tanks/arowana.py), compare the bend against recent headings along the path. Delay the turn bias down the spine, waist, tail stalk and tail while keeping the stroke continuous. Retain one 12-joint POSE update per tick. Recheck the weighted mesh bounds after each adjustment. Add the same turn to the [Blender preview](../../wflevels/aquarium_arowana/arowana.blend) alongside the existing cruise loop.
5. **Check framing and autonomy separately.** Keep the whole turn readable, including both barbels and the tail at its widest point. If the close/wide cut hides the bend, hold the wider view through that pass. Keep the [screensaver driver](../../wflevels/aquarium_arowana/screensaver_player.fth) separate. It can request the same manoeuvres automatically. The playable fish always waits for input.

Use the existing `ArowanaSettings` mechanism for independent live comparisons of turn width, trailing bend and elevated start on reset. Keep Speed at Normal for the reference runs and preserve current defaults until review. Test a framing change on its own switch if needed. No new engine or renderer work is planned.

## Update the A3 poster

Keep the two credited photographs, anatomy plate, historical range map and research references. Replace the speculative motion strip with a World Foundry capture of the new fish and an overhead track from the same 30 Hz reversal as the table. Label the simulation, identify the 65 cm model and explain the turn in plain language. Use the measured path from the rebuilt controller. Reserve the 48 cm sketch for this plan.

Regenerate the [offline poster](../reference/asian-arowana-poster/poster.html), [print PDF](../reference/asian-arowana-poster/asian-arowana-a3.pdf) and [preview](../reference/asian-arowana-poster/poster.png). Check image loading, panel fit, photo credits and the single 297 × 420 mm page. Keep the poster separate from the playable web gallery.

## Acceptance

- Repeat the reversal at 20, 30 and 60 Hz. Aim for 40–55 cm of separation at four seconds in clear water. Retain the current response limits of under three seconds to exceed 5 cm/s leftward and under 4.5 seconds to align. Reverse in both directions and interrupt at a quarter, half and three quarters of the turn.
- Exercise the six tank faces, corners, bursts, held and released directions, mode changes and resume at all three Speed settings. Require zero corrective pushes, no clipping or stuck turns, and a successful pose result in mailbox 799. Verify the [mesh tests](../../tests/test_aquarium_arowana.py) and both standalone and screensaver builds.
- Compare matched passes in the browser and on desktop. For TV checks, use the coordinator on both Chromecasts. Record FPS over time with settings and camera route, including the slowest repeated turn. Keep FPS off published images.
- Have someone steer across the tank, turn once and stop beside the glass. Ask whether the fish went where they intended and where the movement looked unnatural. If only the camera lost the fish, fix the framing before retuning the stroke.

**Proposed gallery copy**

> Steer an Asian arowana around the tank. Feel its long body sweep through a turn, then let go and watch it glide to a stop.
