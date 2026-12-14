# Cast1 moon comparison

## Cast1 follow-up, 2026‑12‑14

After reconnection, J‑c4c67ed7afe4 reached the night scene but subsequently returned to the chooser; its mixed-scene profile is invalid. J‑d85d4335ef6a used the same frozen APK (SHA-256 `590d573a47532edd7dba5639573262b3b8aa3360b2e1bf4a923c7e24b978ed6f`) and reached three verified comparison states before its final repeat also returned to the chooser. The [evidence](cast1-night-revised/) includes the recipe, setting screens, gameplay captures, presentation timestamps and cleanup receipt. Both jobs completed and the coordinator reported cast1 ready.

Night preview was On, camera drift Off, and the river panel Off. With the camera held, the screenshots show the crescent and halo with both settings On, no moon with Moon Off, and the crescent without the halo with Moon On and Moon glow Off. Frames per second below are calculated from SurfaceFlinger presentation timestamps in 30-second windows relative to the measurement anchor, excluding the settings and capture transitions:

| Window (seconds) | Moon | Moon glow | FPS |
| --- | --- | --- | ---: |
| 100–130 | On | On | 57.64 |
| 190–220 | Off | On (hidden with moon) | 58.71 |
| 286–316 | On | Off | 58.77 |

These are sequential windows, with animated lanterns and other scene activity; the small differences do not establish a causal performance cost. The intended repeat and settings restoration sequence failed to navigate correctly, so do not use later windows or the aggregate FPS. The application returned to the chooser and coordinator cleanup completed.

### Confirmed repeat

J‑d40b70afc73e repeated the same APK and recipe on cast1. Captures confirm camera drift Off, river panel Off, Night preview On, each Moon and Moon glow state, and a return to both On. The same 30-second windows were calculated from presentation timestamps:

| Window (seconds) | Moon | Moon glow | First run FPS | Repeat FPS |
| --- | --- | --- | ---: | ---: |
| 100–130 | On | On | 57.64 | 58.81 |
| 190–220 | Off | On (hidden with moon) | 58.71 | 59.21 |
| 286–316 | On | Off | 58.77 | 59.11 |
| 377–407 | On | On again | Invalid | 58.47 |

The repeat supports the visual switching result and shows all measured states near 59 FPS. The differences are small relative to run-to-run and scene variation; they do not establish a causal performance cost. The camera and river panel were restored in their setting captures. The final settings navigation did not verify Night preview restoration; its final frame still shows night. The job completed and coordinator cleanup reported cast1 ready. [Repeat evidence](cast1-night-repeat/) contains all screenshots, timestamps and the receipt.

Exploration J‑753189185362 showed the live settings and the phase-dependent crescent at night. The river panel is disabled for the comparison because its timed side swap also changes the camera. Night preview fixes the sky at 21:00; the moon phase and dial retain the real local date and time.

The first scripted profile J‑c9dc025a762f is **invalid for the moon comparison**: its purported night-setup capture shows the About section and the ensuing scenes are daytime. Its values must not be used as nighttime performance. Setup probe J‑7b456d9984b0 establishes that longer input spacing selects the actual controls and produces the night scene. The corrected profile uses those timings and records every state and the restoration.

The corrected profile J‑de591a46d16c was canceled while queued after the network change made cast1 unreachable. Will authorized using the Pixel instead. The coordinator’s Pixel readd J‑9d664e699e32 could not find its wireless-debugging advertisement on the new network.

The computer is on the Pixel's hotspot. The earlier physical hotspot checkpoint in the coordinator plan verified mDNS reconnect and an explicit address already saved by that reconnect; it expressly left the no-advertisement gateway scan untested. This attempt found no mDNS advertisement, but J‑9d664e699e32 produced no hotspot diagnostic and finished in under five seconds. Installed coordinator 0.1.406 creates `AndroidOperations(ctx)` during connection, whose default workflow is `inspect`; `_report_hotspot` requires workflow `readd`. Thus the gateway scan is skipped before the workflow-specific operations object is constructed. This is a connection-path defect, not evidence that a gateway scan ran or that wireless debugging is disabled. An explicit readd at the previously recorded hotspot port, J‑2a1a50c84868, failed `transport-unavailable`; the current port is unknown. A regression test should exercise a real readd through the runner's connection path with no advertisement, assert the bounded gateway diagnostic, and check that ordinary connection workflows do not scan. The existing failed receipt and discovery attempts are preserved in `../pixel-readd/`.

Will subsequently observed that the Pixel's Wireless debugging screen says “Unavailable (Wi-Fi disconnected)” while the phone supplies the hotspot. A scan cannot reach a service that Android has not started; the desired disconnected travel scenario therefore remains blocked independently of the missing diagnostic. A candidate patch against coordinator main `7ce662f452a849da824c29012485dc253ace190f` is saved at `../pixel-readd/hotspot-candidate.patch`: it uses the connection context's actual workflow and scans at most once across the discovery retries. Its runner/lifecycle regression first failed against unchanged source (one failed, one passed), then the focused rediscovery and gateway files passed in the rootless container (86 passed; transcript `/tmp/coordinator-hotspot-readd-review/docs/diagnostics/container-20261214-131839-2064347.log`). The candidate has not been integrated, publicly accepted, deployed, or physically verified. A USB transport is implemented but remains a separately deferred hardware acceptance slice; the enrolled Pixel currently uses TLS, so a cable alone does not establish a supported switch.

The Tide Harbour implementation is commit `95dda5da4`. The coordinator candidate is commit `857cc901` in the isolated checkout `/tmp/coordinator-hotspot-readd-review`; it is not in the main coordinator checkout. Will had no cable on this trip and may pack a data cable on future trips. USB testing would still need a coordinator-owned, verified path. The canceled profile and the earlier daytime profile do not supply a nighttime FPS comparison; the later cast1 results are recorded above.
