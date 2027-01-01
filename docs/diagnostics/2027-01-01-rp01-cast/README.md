# RP01 cleanup on Chromecast

[Follow-up investigation](reconnect.md) · Cast1 passed 22 of 22 twice on the same APK. The table below records the original attempts.

1 January 2027 · Engine change `672a4ffe1` · Test checkout `ac2fd16a9`

| Device | Planted Tank selector | Live readback | Baseline settings and reconnect | Runtime Diagnostics |
| --- | --- | --- | --- | --- |
| cast1 | J‑a48c41ad36f5 | J‑95569be2c0a1 | Partial · J‑ac3444d8fe39 and J‑c0f348387867 | J‑90a6bbf2dce5 |
| cast2 | J‑7a65e0a81caf | J‑f9be69e48800 | J‑aded8f04dd83 | J‑0d789a8302ce |

[Selected evidence](results.json) includes the engine launch records, validation results and measured clock steps. Retrieve full captures through `task chromecast:evidence JOB=...` using the ASCII job IDs in that file.

## Aquarium release

The [selector sequence](selector.json) opens Planted Tank settings from the TV level picker. Frames 4 and 7 show the focused actions. Regenerate launched the displayed seed 0 on both devices. New random seed launched 263829646 on cast1 and 1734236582 on cast2. Both launches on each device logged OAD as the source and the selector override enabled. Back returned from the first tank to the selector.

The [live sequence](live.json) starts the tank normally. Compare frames 4, 5 and 7 for the original speed, the edit, and the value after Back and reopening settings in the same level. Both devices showed 1×, 2× and 2× respectively.

## Baseline diagnostic build

Cast2 passed all 22 settings checks. Cast1 passed 19 of 22 in two runs. Both devices passed all 19 diagnostics checks.

* `baseline-settings` checks TV input and release, paused picker navigation, stale sessions, owner isolation and Home/resume. The coordinator used the phone controller protocol. It saved 8 and 0.5, submitted 90000 outside the allowed range, disconnected and reconnected. The same session retained the invalid draft and its validation error. Cancel and reopen recovered 8 and 0.5. The fixture has no editable bounded text row. No physical handset UI was exercised.
* `baseline-runtime-options` checks draft isolation, TV apply, phone cancel, the actual game clock at 20 Hz, 37 Hz and realtime, read-only fields, and frame and script profiler output. The lower-right FPS counter was visible, absent, then visible again in both sets of captures.

## Interrupted attempts

Cast1 settings J‑24e1c286df43 and cast2 diagnostics J‑0b4349acb789 stopped before validation. Each command log contains one Back key command. The engine recorded a down/up pair hiding the phone panel followed by an unmapped Back pair and activity teardown. The origin of the extra events remains unresolved. The coordinator recovered both devices automatically.

On cast1, J‑ac3444d8fe39 and J‑c0f348387867 each passed 19 checks including draft reconnect, saved-value readback and retained process identity after Home. A separate phone connection attempt after resume returned connection refused. The validator stopped before checking cancellation of the pending edit and the reset shortcut.

Two other cast1 runs, J‑ab0add311b59 and J‑d6e07da2752a, read the edited values before hitting a broken pipe on Apply. None of the initial cast1 settings attempts completed. The Android activity restarts its listener on resume and the validator caches its first URL. The evidence lacks a post-resume endpoint, so a port change remains unconfirmed. Next, record the listener port before and after Home and compare with the validator’s destination. Keep the failed runs separate from the successful draft reconnect.

## Frozen APK SHA-256 digests

* Aquarium release — `375ba3400c459bc4e6e4a1acda6110a055e517802050ac712afbbd87b0107c9f`
* Baseline diagnostic — `b919570a6acf59ba39e5c8cc6e3856506e1ca6d617594e2f86eb5b5fa3dc1b64`
