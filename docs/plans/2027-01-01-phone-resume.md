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
