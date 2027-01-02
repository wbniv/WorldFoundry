# Asian Arowana · Demo mode

**Implemented · 2 January 2027** · [Current gallery tank](https://preview.worldfoundry.org/v2/play/?demo=aquarium_arowana) · [Steering measurements](2027-01-02-arowana-swimming.md) · [Model and rig](2027-01-02-asian-arowana.md)

**Open the card and the fish is already swimming.** Give it a few seconds and it turns toward the glass. The head comes around first, the scales catch the light and the tail follows. Leave it running as an aquarium or take over at any point.

![Current engine capture of the Asian arowana in profile](../release-2/media/aquarium_arowana.webp)

## Gallery behaviour

The [level](../../wflevels/aquarium_arowana/README.md#demo-mode) follows a continuous route at the current swimming height. The camera tracks the fish and gradually pulls back near each turn. The original close shot cut off the head before the switch to the wide view. A moving shot keeps the whole fish in frame through the reversal.

The gallery starts Demo automatically. Standalone play starts in Manual. The screensaver keeps its existing two-second rests. Use **Demo** in the gallery or **Demo → Automatic** in live settings to restart after taking over.

## The first pass

| Approximate time | What the viewer sees | What drives it |
|---|---|---|
| 0–3 s | A close side view of the fish cruising right, high in the water. | From the existing centre spawn, ask for Right at normal speed. |
| 3–7 s | The camera widens as the fish swings toward the viewer. Its fins fan and its tail bends last. | Near x = +8 world units, request Left while still moving. Hold through the turn. |
| 7–13 s | The fish crosses back on the nearer side. | Keep swimming left. Let the existing camera follow the crossing. |
| Next turn | The fish curves back into the tank and begins another pass. | Near x = −8, request Right. Choose the arc with room for the entire fish. |

These are timing targets. Position and heading determine when to turn. The [measured reversal](2027-01-02-arowana-swimming/turn-path.tsv) moved the fish 48.7 cm across the tank in four seconds. Use that separation to make the two passes look different.

![Overhead view of the earlier narrow turn and the wider target arc](2027-01-02-arowana-swimming/turn.svg)

Keep each pass level so the viewer can follow the bend from head to tail. The player controls dives and bursts.

## Taking the controls

The **Demo** toggle sits in the upper right of the player.

> Watch an Asian arowana sweep through a wide turn. Steer to take over, or choose Demo to let it swim again.

| Event | Response |
|---|---|
| Open the gallery tank | Demo starts on the first playable frame. |
| Steer, burst or switch depth mode | Hand over on that tick. Process the real input once, including its button edge. |
| Release the controls | Coast to rest. Stay in manual control even after a long pause. |
| Choose Demo again | Wait for held controls to clear, then swim from the current pose toward open water. |
| Pause, resume or return to the cards | Preserve the selected mode across a pause. Clear pending input on exit. |

A deliberate restart keeps the fish still for anyone inspecting the model. Opening the tank again starts a fresh demonstration.

## Implementation

1. **Drive the existing swimmer.** Extract the useful position checks from the [screensaver driver](../../wflevels/aquarium_arowana/screensaver_player.fth). Keep the screensaver’s two-second rests and separate input source. For the gallery, latch each destination until the fish reaches it. If the fish starts outside the route, choose the inward leg. Recover from a corner by steering toward open water.
2. **Keep one motion controller.** In [arowana_motion.fth](../../wflevels/aquarium_tanks/arowana_motion.fth), read physical controls first. Supply demo directions only when enabled and neutral. Keep synthetic directions out of the previous physical button mask. Leave speed, wall clearance, banking, camera and all twelve joints under the existing controller. Never write positions or replay a recorded pose.
3. **Expose a live Demo setting.** Wire it through [tank settings](../../wflevels/aquarium_tanks/tank_settings.py) and the [controller generator](../../wflevels/aquarium_tanks/arowana.py). Check mailbox allocation against the screensaver and rig. Default to manual in standalone play. Enable Demo once on gallery launch through the existing [browser mailbox bridge](../release-2/play/study-controls.js). Read back the actual mode so the toggle follows a manual takeover. Keep the screensaver independent. No engine changes planned.
4. **Refresh the gallery.** Rebuild the standalone IFF and screensaver variant, update [card copy](../release-2/demos.js), verify [media dependencies](../release-2/sources.json) and stage the browser bundle. Check the private preview after publication.

## Acceptance checks

- Run the [controller harness](../../tests/test_arowana_motion.py) at 20, 30 and 60 Hz for two minutes each. Record the first turn, lane separation and repeated crossings. Require travel in both directions, no wall corrections, no rejected poses and no stalls at the ends.
- Take over on a straight, mid-turn and near a corner. Check held and released directions, a single burst, the depth chord and explicit restart. Repeat with keyboard, touch and remote profiles. Run the existing screensaver input tests.
- Open the actual card on desktop and phone without touching a control. Capture the first crossing, the head-on turn and the return pass. Confirm the whole fish stays visible. Test pause, backgrounding, closing and reopening.
- Verify the published asset matches the tested build. Watch the first two turns on the password-protected gallery and confirm that manual steering still works.

## Verification · PASS · 2 January 2027

**PASS** for all 107 aquarium tests and 11 gallery tests. The regular tank and screensaver variant both built successfully.

The generated controller completed two minutes at each of 20, 30 and 60 Hz. Every 24-second window included both ends. The return lane was 40–55 cm closer to the viewer than the outbound lane. The harness checked the full tank envelope, pose updates and wall corrections on every tick. Burst takeover and restart passed for keyboard, remote and touch profiles.

The staged gallery ran in Chrome at 880 × 560 and 390 × 780. Both runs showed two reversals, keyboard takeover, a full stop and restart. In mobile emulation a touch on the joystick also cancelled Demo. Releasing it stopped the fish, tapping Demo resumed swimming and reopening the card started a fresh swim. These checks used browser emulation on the development computer.
