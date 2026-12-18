# World Foundry device checks — 2026-10-30

This directory holds coordinator-owned evidence for the Planted Tank Dream and Aquarium screensaver. All tests below used `chromecast-test-01`; cast2 was left to Will.

## Frozen APKs

| App | Local APK | SHA-256 | Cast1 install |
| --- | --- | --- | --- |
| Planted Tank Dream | `/tmp/wf-planted-screensaver-2026-10-30.apk` | `b8bd0dae325fc16bf676c162b050bb66798c941c94a17875eb9eb82ca4da9a6b` | [J‑4d820942eb72](planted-install/receipt.json): installed, launcher verified |
| Aquarium screensaver | `/tmp/wf-aquarium-screensaver-2026-10-30.apk` | `a1aad738acb28e327ef92cf8f94ba9721e70aa49542f4e36c9fce37bc0e83ff6` | [J‑eca9872dd07e](aquarium-install/receipt.json): installed, launcher verified |
| Aquarium saltwater fix | `/tmp/wf-aquarium-saltwater-2026-10-30.apk` | `b53cb87a8737b0a0ba1b181ba8facf7b4d9f617905b64f5bf04f545652c1f0d9` | [J‑d51a03ab78af](aquarium-saltwater-check/receipt.json): installed and run; exact hash verified |

Both APKs were built offline from the current bundles, and `scripts/check-apk-page-alignment.py` passed for each. The Pixel install attempts reached installation but failed launcher verification because the phone was locked; they are not device-run evidence. Will then unlocked the Pixel for the timing run.

## Cast1 state and Aquarium check

- [Inventory J‑e3aee02783ab](inventory/screensaver.json): the original selected Dream was Seahorse Grid; the Dream was not running. Screensaver enabled, sleep activation enabled, idle timeout 10 minutes.
- Aquarium was temporarily selected. [Setting J‑9fc5792ba08d](aquarium-setting/screensaver.json) changed its saved `tank` from `random` to `aquarium_plants` and read it back.
- [Check J‑5162289d5929](aquarium-check-1/receipt.json) used the exact frozen Aquarium APK and completed on cast1. Its [logcat](aquarium-check-1/logcat.txt) shows `PLANTS settings-source=RPRP` at 19:45:43.825 local time, confirming that the corrected catalog is loaded. That run chose `water=freshwater`; it does not yet establish that saltwater occurred. The [capture](aquarium-check-1/screenshot.png) shows the Planted tank rendering.
- Two further current-build checks also chose freshwater ([second](aquarium-check-2/logcat.txt), [third](aquarium-check-3/logcat.txt)). This was deterministic: the canonical Planted catalog initializes `Water type` to `0`, and the Aquarium screensaver provider exposes only `tank` and `orientation`. Merely attaching the catalog could not produce saltwater.
- `scripts/build-aquarium-screensaver-levels.py` now writes a variant-only binding whose `Water type` initial value is `1`. The canonical playable Planted level keeps its freshwater default and selectable waters. The variant and packed bundle both decode to saltwater (`tests/test_aquarium_screensaver_catalog.py`, 9 passed), and the new APK passes page alignment.
- [Check J‑d51a03ab78af](aquarium-saltwater-check/receipt.json) installed the new exact-hash APK and logged `PLANTS settings-source=RPRP … water=saltwater` at 20:05:48.945 local time. The [capture](aquarium-saltwater-check/screenshot.png) shows the purple urchin and seahorses. The [live preview J‑3890cc4b3308](aquarium-saltwater-preview/screensaver.png) shows the same saltwater scene. **Aquarium saltwater: PASS.**

The original `tank=random` and Seahorse Grid Dream were restored after both test sequences (J‑afecd9be76d8 / J‑f1f02aca5010, then J‑639e15d992d7 / J‑ec58a3468e78). [Final readback J‑350dd38443c2](cast1-after/screensaver.json) matches the initial Dream selection and its settings; no preview or Dream was running.

## Pixel default timing

[Inventory J‑da9fef792413](pixel-inventory/screensaver.json) found the Planted Dream selected with 1× growth, 120-second hold, and no active Dream. [Recording J‑e9c176fa8578](pixel-timing/receipt.json) used the exact frozen Planted APK, held one owned 360-second session, and completed without a runtime failure. Its `wf.log` has two consecutive new tank entries, both with `speed=3`; the second entry is timestamped 19:59:10.413 in [logcat](pixel-timing/logcat.txt). The activity launch completed at 19:53:54.727 in [commands](pixel-timing/commands.json), giving **315.686 seconds from launch completion to the next tank log**. A [short video excerpt](pixel-timing/reload.mp4) shows the scene resetting near that time. The capture's first tank log timestamp fell out of the device log ring before evidence collection, so the exact log-to-log interval was not retained. This is strong timing evidence but does not by itself satisfy the plan's strict reload-to-reload criterion.

[Pixel readback J‑23f0fb092686](pixel-after/screensaver.json) matches the initial Dream selection, settings, enabled state, and idle timeout. No saved value was changed for the timing run.

An additional [cast1 record J‑14fae76751cc](cast1-timing/receipt.json) ran the same frozen APK for 400 seconds at its saved 1× and 120-second settings. It completed and captured six in-session frames, but `RECORD=false` did not retain an app log or video. Those frames do not establish two reload timestamps. The queued [restoration J‑610b101c344f](cast1-timing-restore/receipt.json) completed and reselected the original Seahorse Grid Dream. This attempt leaves the strict timing criterion open.

A second Pixel recording [J‑0c61baa338c3](pixel-timing-retry/receipt.json) ran while all 35 coordinator wake pulses succeeded ([commands](pixel-timing-retry/commands.json)). It captured two playable MP4 segments, but its video validator rejected the second segment's portrait dimensions of 1008×2244 (the old height limit was 2160). The third segment and final app logs were not retained, so this attempt cannot close timing. The coordinator's automatic [cleanup J‑b52860e41f3f](pixel-timing-recovery/receipt.json) resolved the job's recovery state. [Readback J‑1332d5091586](pixel-after-retry/screensaver.json) confirms the original Planted Dream selection and saved 1×/120-second settings. A local coordinator patch now checks the long and short video edges independent of orientation; it successfully parsed the recovered portrait segment, but has not been deployed.

## Remaining acceptance work

- Retain both first and second tank timestamps in one owned session to close the strict 315 ± 5 second reload-to-reload criterion; the Pixel run retained the second timestamp and video reset only. Pixel's original settings were verified after the run.
- Run 50 tanks at 8× and hold 5 seconds with one process ID, no crash, and PSS spread below 4 MiB after warmup. The coordinator caps `check` at 120 seconds, while this takes about 25 minutes. Its long owned `record` session can last 1800 seconds on TV but currently captures PSS only at the end, so the full memory criterion needs a coordinator-owned sampling workflow or extension. No direct device control is permitted.
- Cast2 held/released gameplay input checks await Will's cast2 session and a coordinator-ready device.
