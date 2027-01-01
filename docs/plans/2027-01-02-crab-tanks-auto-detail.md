# Crab Tanks · Automatic crab detail

**Proposal · 2 January 2027** · [Device measurements](../diagnostics/2027-01-01-crab-tanks/README.md) · [Level guide](../../wflevels/crab_tanks/README.md)

**Let the running scene decide.** Start with the light crabs. If the device sustains at least 55 FPS, try full detail once. Keep it only if it preserves the observed frame rate and smoothness. A device that starts at 120 FPS should still feel like a 120 FPS device after the switch.

## What changes on screen

| Light · current default | Full · smoother shells and claws |
|---|---|
| ![Light crabs in a mixed chord](../diagnostics/2027-01-01-crab-tanks/mix.png) | ![Full crabs in a mixed chord](../diagnostics/2027-01-01-crab-tanks/full-detail.png) |
| 11,326 triangles per frame | 23,188 triangles per frame |

Both rigs already ship in the bundle. Keep every crab on its waterline. Change only the visible meshes and which rig receives the pose. Leave the decoder, camera, mipmapping, lights, bubbles, reduced motion and audio envelopes alone.

## Expected choices

These are predictions from the existing replays. The automatic selector has yet to run on hardware.

| Device | Light FPS | Full FPS | Expected Auto result | Reason |
|---|---:|---:|---|---|
| [Cast1](../diagnostics/2027-01-01-crab-tanks/README.md) | 29.96 | 26.14 | Light | Full fell to 25.8 FPS in the slowest matched stretch. |
| [Cast2](../diagnostics/2027-01-01-crab-tanks/README.md) | 30.06 | 30.02 | Light | Both held 30, but Light had fewer long gaps. |
| [Lenovo Tab P11 Pro](../diagnostics/2027-01-01-crab-tanks/tablet/README.md) | 60.72 | 60.83 | Likely Full | The lowest five-second window was 58.8 FPS with Light. |
| [Pixel 8 Pro](../diagnostics/2027-01-01-crab-tanks/pixel/README.md) | 119.99, 119.97 | 119.98, 119.82 | Likely Full | The slowest full-detail window still rendered at 118.3 FPS. |

Values cover the moving camera. TV and Lenovo results count presentations. Pixel values are engine FPS for the two passes because the display trace had sampling gaps. [Live MP3 playback on Lenovo](../diagnostics/2027-01-01-crab-tanks/tablet/live/README.md) reached 60.75 rendered FPS with Light. Full still needs the same live check.

**Why 55 FPS?** It gives a 60 Hz device some tolerance and keeps the current TVs out of the trial. It is a conservative product choice. A 30 FPS cap can conceal unused capacity, so powerful capped devices may stay on Light. Users can choose Full directly. Avoid model lists, RAM cutoffs and assumptions based on refresh rate alone.

## Live setting

Replace **Tanks → Full crab detail** with one three-way setting. Keep Light as the build default during validation. Propose Auto as the shipping default only after the device checks pass.

```text
Tanks
  Crab detail     [ Auto ]   [ Light ]   [ Full ]
  Active mesh     Full
  Decision        Full held 60.4 FPS · Light baseline 60.8 FPS
```

The last two lines illustrate diagnostic output. Expose them through named Director state and the existing debug bridge. No new runtime UI is required. Light and Full apply on the next frame and bypass all automatic decisions. Persist the user's mode only. Returning to Auto starts a fresh measurement.

## Decision path

```text
Auto starts
    │
    ▼
Light warm-up · 3 s
    │
    ▼
Light baseline · two 3 s windows ── unstable or below 55 ──► Stay Light
    │
    ▼
Full trial · settle 1 s, measure two 3 s windows
    ├── cadence drops or gaps increase ────────────────────► Stay Light
    ▼
Keep Full · check each 5 s
    └── two consecutive bad windows ───────────────────────► Stay Light
```

1. **Measure once per rendered frame.** Read the [diagnostic FPS mailbox](../scripting-languages.md#diagnostic-frame-rate) once in Director setup, before visiting the eight columns. It reports the latest completed monotonic frame interval as FPS, including pacing. Accumulate the reciprocal of each valid reading. Window FPS equals frame count divided by accumulated seconds. Averaging instantaneous FPS would underweight slow frames.
2. **Establish a baseline.** Both Light windows must reach 55 FPS and the slower must reach 95% of the faster. Use the lower window FPS as baseline B. Otherwise stay on Light for this session. A quiet scene may qualify, so monitoring continues when playback begins.
3. **Test the cost directly.** Switch all eight crabs together. Attribute the previous frame to the previous mesh. Record the transition spike separately, then allow one second for the switch to settle. Both Full windows must sustain at least max(55, 0.95 × B) FPS. That means 57 FPS at a 60 FPS baseline and 114 FPS at 120. Abort early if a complete one-second trial block falls below 80% of B.
4. **Check smoothness.** Count intervals longer than 1.5 / B seconds using the same threshold in both modes. Retain a small histogram of the Light intervals until B is known, or make a second pass over a bounded sample buffer. Reject Full if more than 1% of its frames are slow or its slow-frame share exceeds Light by over 0.5 percentage points. Count actual intervals in diagnostics and report the worst spike separately.
5. **Prevent repeated switching.** While Full is active, use the same FPS and slow-frame limits over five-second windows. Two consecutive failures latch Light for the session. Avoid periodic upgrade attempts. A new scene, a changed render size, or explicit re-entry into Auto starts a fresh evaluation. Zero FPS indicates an invalid sample or lifecycle reset. Clear partial windows, ignore consecutive zeros and warm up again when valid data resumes. Never let stale data promote Full. Missing telemetry leaves Auto on Light.

These are initial thresholds for testing. The trial takes about 16 seconds from launch to a decision. An unusually busy startup can leave a fast device on Light. The one-trial rule limits visible changes and makes this tradeoff predictable.

## Implementation

- [Settings schema](../../wfsource/source/oas/crabtankssettings.oas) · Use the existing live radio-button mechanism. Regenerate the schema and header. Map Light to 0, Full to 1 and Auto to 2. Test stored overrides, resetting settings and selection changes during playback.
- [Generator](../../wflevels/crab_tanks/tanks.py) and [Director](../../wflevels/crab_tanks/director.fth) · Resolve the mode once, then write the existing mutually exclusive visibility flags. Give state, counters, thresholds and decision reasons Forth names. Keep the diagnostic clock isolated from gameplay timing. Verify the mailbox advances once per rendered frame on each target before enabling Auto.
- [Replay](../../wflevels/crab_tanks/replay.py) and [checks](../../wflevels/crab_tanks/check.py) · Replace the old boolean and script substitution. Preserve forced Light and Full passes for comparisons. Add an independent Auto run that logs its decisions. Keep live mode selection available in the same build.
- The first version needs no new engine API. If the frame signal proves unsuitable, keep manual modes available and document the missing measurement before proposing any engine change.

### Forth sketch

```forth
: sample-cadence
  INDEXOF_FRAMERATE read-mailbox
  dup 0 <= if drop reset-window exit then
  1 swap / add-frame-interval ;

: choose-crabs
  crab-detail auto-mode = if sample-cadence then
  resolved-full? dup full-visible write-mailbox
  0 = 1 & light-visible write-mailbox ;
```

The named helpers above are proposed words. The existing animation clock continues to drive movement. Never clamp the measured interval with the animation delta limit.

## Verification and rollout

| Check | Evidence to save | Acceptance |
|---|---|---|
| Synthetic cadence | Decision trace for steady 30, 60, 90 and 120 FPS, a 120 → 60 drop, zeros, isolated stalls and sustained slowdown | No promotion at 30. Reject the halved cadence. Recover from resets without flapping. |
| Live overrides | Screenshots immediately before and after each mode change, including during a trial | Exactly one rig per column, no missing frame, unchanged waterline and no reset of the audio envelopes. |
| Matched replay | Same APK, FPS visible, same camera path and input sequence for Light, Full and Auto. Repeat on both TVs, Lenovo and Pixel. | Record the full run, every five-second bin, the slowest matched moving stretch, trial cost and worst frame spike. Compare fixed views separately. |
| Real use | Quiet Dream, local Homeboard playback, pause, reconnect, reduced motion, rotation and a 15-minute warm run | Audio still drives every tank. Confirm fallback under sustained load and no repeated trials during steady playback. |

For the moving replay, include Cast1’s 40–45 second stretch and the busy 26–50 second passage on every device. Show FPS over time first. Report spikes as normalized scanlines at each measured refresh rate using 1,125 scanlines per refresh. Record sampling holes separately. Use the coordinator for physical jobs and confirm the Pixel is unlocked first.

**Ship gate.** On both TVs, Auto must stay Light without a probe. On Lenovo and Pixel, verify that Full retains at least 95% of matched Light FPS in the full run and slowest repeatable moving stretch, with no repeatable spike regression. Save the traces and picker screenshots under `docs/diagnostics/`. If a gate fails, keep Light as the default and adjust the rule from measured evidence.
