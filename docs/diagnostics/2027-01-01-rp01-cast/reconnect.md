# Cast1 phone reconnect investigation

1 January 2027 · [Original regression run](README.md)

**Cast1 passed all 22 checks twice on the original Baseline APK.** Both passes included the invalid draft reconnect, cancellation after Home, and the reset shortcut. The earlier intermittent failures remain unexplained on hardware. They occurred at two different stages. Only the connection refusals followed Home.

## Measurements

These coordinator jobs used the same [frozen APK](README.md#frozen-apk-sha-256-digests). Ports come from the app process's phonepad listener logs. The draft capture runs between confirming the edits on the phone and sending Apply. The durations below cover the screenshot through the thermal query in the command log. They measure evidence collection, not gameplay.

| Device and job | Initial port | After Home | Draft capture | Of which engine log | Result |
|---|---:|---:|---:|---:|---|
| cast1 J‑ac3444d8fe39 | 8766 | unknown | 12.97 s | 9.83 s | 19 passed, connection refused |
| cast1 J‑ab0add311b59 | 8766 | never reached | 27.37 s | 22.88 s | 14 passed, broken pipe on Apply |
| cast1 J‑d6e07da2752a | 8766 | never reached | 14.15 s | 10.83 s | 14 passed, broken pipe on Apply |
| cast1 J‑c0f348387867 | 8766 | unknown | 15.85 s | 12.55 s | 19 passed, connection refused |
| cast1 J‑f13aaf6b7bf4 | 8765 | 8765 | 14.19 s | 10.69 s | 22 passed |
| cast1 J‑423da08a59d1 | 8765 | 8765 | 12.70 s | 9.44 s | 22 passed |
| cast2 J‑aded8f04dd83 | 8765 | 8765 | 2.75 s | 0.23 s | 22 passed |

Use `task chromecast:evidence JOB=J-f13aaf6b7bf4 OUT=/tmp/cast1-reconnect` with the appropriate ASCII job ID. Compare `baseline-checks.json`, `commands.json`, the process logs and the validator traceback in `receipt.json`. Keep raw logs private because the listener advertises a session PIN.

## Connection refused after Home

In both failures the validator had already restored the invalid draft over a new socket. After Home it verified the original process and released input. Opening a third TCP connection failed before a WebSocket handshake. The last process log was captured before Home, so neither the new listener port nor its readiness at that instant is known.

All four earlier cast1 runs logged an address conflict on 8765. The [Android activity](../../../wfsource/source/hal/android/native_app_entry.cc) stops the listener on pause. Each resume tries the default 8765 first and [up to nine successive ports](../../../wfsource/source/hal/phonepad/phonepad.h). The coordinator's `validators/plant_checks.py` caches the first URL on the adapter. The [browser controller](../../../wfsource/source/hal/phonepad/controller.html) also retries its original host and port. If 8765 becomes free, both clients can keep trying 8766. The [desktop fixture](../../../wfsource/source/hal/phonepad/host/phonepad_host.cc) pins the selected port across resume, so its ordinary lifecycle test misses that case.

[Loopback replay](listener-replay.cc) with the production server confirmed that keeping the preferred port busy retained the fallback. Freeing it during pause moved the listener back to the preferred port. Trying the previous port first retained the original URL in that case. This demonstrates a mechanism without establishing which process held 8765 or what port the failed runs reopened.

## Broken pipe during Apply

Both runs read back 8 and 0.5 before capture. The next write failed in `baseline_checks.py` at Apply. This was before the intentional disconnect. Every cast1 draft capture transferred 4,000,000 bytes of engine log. Just 1,423 bytes followed the start of the current run including the marker. Cast2 transferred 1,424 bytes total. Similar capture durations produced opposite results on cast1.

The validator sends a heartbeat every 250 ms and stores any heartbeat exception separately. The [server](../../../wfsource/source/hal/phonepad/phonepad.cc) releases held input and closes with 4002 after more than one second without a frame. The [heartbeat replay](heartbeat-replay.py) kept the socket alive through 112 heartbeats without reading replies. A deliberate 2.5 s gap caused 4002 and then a broken pipe. No failing device capture recorded the final heartbeat gap or close code. The real browser sends a mask every 50 ms. These tests exercise the protocol without a physical handset.

## Recommended next changes

1. In the coordinator, record the current process's listener port and readiness after resume **before** retrying. Compare the cached and advertised destinations. Report a changed URL separately so a successful retry cannot hide a stranded browser. Never record the PIN.
2. Capture the draft screenshot promptly and defer heavy log transfers until after Apply. Record maximum heartbeat gap, heartbeat exception and any received close reason. Collect a bounded, redacted lifecycle log on failure. Keep the one-second safety release.
3. For an engine change requiring approval, remember the last successful listener port for the activity lifetime. Prefer it on resume, then try the normal bounded range if occupied. Cover both occupancy transitions and display the current endpoint if it changes. Retest with the same validator on both devices.

## Local reproduction

The first host suite run had five socket timeouts and 49 passes. All 54 passed on the direct loopback rerun without code changes. Run from the engine checkout. These commands use loopback only.

```bash
D=docs/diagnostics/2027-01-01-rp01-cast
out=$(mktemp -d)
g++ -std=c++17 -Iwfsource/source "$D/listener-replay.cc" wfsource/source/hal/phonepad/phonepad.cc -o "$out/listener"
"$out/listener"
PYTHONPATH=tests python3 -c 'from phonepad_harness import build_host; from pathlib import Path; import sys; build_host(Path(sys.argv[1]))' "$out"
python3 "$D/heartbeat-replay.py" "$out/phonepad_host"
python3 -m pytest -q tests/test_phone_controller.py
```
