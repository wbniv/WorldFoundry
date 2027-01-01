# Keep the TV phone controller connected across Home

[Investigation and measurements](../diagnostics/2027-01-01-rp01-cast/reconnect.md) · 1 January 2027

A reviewer should be able to return to Baseline after Home and use the open controller page again. The validation run must distinguish a restored page from a new connection that needed a different address. Keep the session PIN private and the one-second input release intact.

## Implementation

1. In the coordinator's existing Android `baseline-settings` check, take the draft screenshot while the values are visible. Collect large logs after Apply when the first client has disconnected. Preserve the existing state assertions and the normal final capture. Record heartbeat gaps and any connection error without copying endpoints, PINs or raw frames into diagnostics.
2. After Home, check the original process and read its latest resumed listener announcement with a bounded wait. Validate the destination against the owned device. Report changed ports and failed readiness separately. Never replay a mutation to recover a socket. Keep CLI, MCP and desktop behavior aligned through the shared validator. This is a repair to one check with no new catalogue outcome.
3. With explicit engine approval, remember the working port for the activity lifetime. Try it first on resume and retry the normal range if occupied. Retain the same PIN, private interface binding and disconnect behavior. Match the host fixture to Android and test both transitions under actual loopback contention.

## Acceptance and evidence

* Test stale and missing announcements, wrong hosts, port changes, interrupted writes, capture ordering and redaction in the coordinator container. Submit the changes through the coordinator's reviewed deployment process before claiming installed results.
* Run the native controller suite, including the one-second release and the browser reconnect path. Rebuild a diagnostic Baseline APK for the TV ABI when engine code changes. Record its digest.
* Check `task chromecast:queue` and use the command below on both available TV versions. Watch to completion, download the evidence, and verify cleanup and readiness. Do not interrupt reservations. Keep hardware acceptance pending if a required build or coordinator version is unavailable.

```bash
task chromecast:check DEVICE=chromecast-test-01,chromecast-test-02 APP=baseline APK="$APK" VALIDATOR=baseline-settings ASYNC=true
task chromecast:watch BATCH="$BATCH"
task chromecast:evidence BATCH="$BATCH" OUT="$OUT"
```

Expect the saved values 8 and 0.5 after cancel, the invalid 90000 draft preserved through socket reconnect, the unsaved 7 discarded on Home, and the same process with released input and working reset shortcut. Compare listener ports, heartbeat timing and error types against the earlier jobs. Exclude unrelated phone UI, device configuration and timeout changes.

## Implementation and acceptance · 1 January

[Device evidence](../diagnostics/2027-01-01-rp01-cast/resume-fix.json) · World Foundry `410b6b1d1` · chromecast-coordinator `0fb33916`

Android remembers the previous listener port across Home. It tries that port first within 8765–8774, then tries each other candidate in order. The controller still releases held input after one second of silence. If another process has taken the old port, an open browser page may require rescanning the TV code.

| TV | Baseline settings | Listener before and after Home | Cleanup |
|---|---|---|---|
| cast1 J‑99138af31a8a | 22 of 22 | 8765 → 8765 | Ready |
| cast2 J‑968af353817d | 22 of 22 | 8765 → 8765 | Ready |

The new APK ran with the previously installed coordinator. Both runs preserved the invalid draft on reconnect and discarded the unsaved edit after Home. Both devices reported ready again in the queue. Neither run encountered a busy port. On loopback, Chrome reconnected after the preferred port became free. A separate test took the previously used port and verified the listener fell back to the original base port.

The host fixture now loads the font before reporting readiness. The native controller suite passed 55 tests after that correction and the Android wiring suite passed 16. The browser check ran separately in installed Chrome because Playwright's bundled browser was absent.

The coordinator's `operation.check` validator now captures the draft picture before Apply, leaves heavy transfers until disconnect, and obtains a fresh listener from the same process after Home. It reports changed ports even when reconnect succeeds. All 131 selected container tests passed. Offline replay of the new listener check on both final process logs found the correct ports. No catalogue outcome was added or closed.

## Installed verification · 1 January

**PASS** for Baseline reconnect on cast1 and cast2. Coordinator 0.1.491 (`f8dcdd21`) passed the reviewed in-place upgrade. The queue resumed with reservations and recovery state preserved. The pinned runtime build and 80 release and validator tests passed. The same frozen Baseline APK ran again with the installed validator.

| TV | Checks | Port before and after Home | Longest recorded heartbeat gap |
|---|---|---|---|
| cast1 J‑d8d052b058e4 | 22 of 22 | 8765 → 8765 | 311 ms |
| cast2 J‑c448e971316f | 22 of 22 | 8765 → 8765 | 302 ms |

Both draft screenshots show the connected phone. Only the screenshot was collected before Apply. The full logs were present after disconnect. Both validators observed pause, resume and a ready listener in the original process. Both devices returned to ready after cleanup. The original broken pipes remain unexplained.

The separate two-shard candidate suite started as coordinator run `20270101-122121-2907676`. These hardware results cover the Baseline validator only.
