# Tide Harbour lunar phase and glow, 2026‑12‑14

Tide Harbour now uses the [shared lunar model and halo](../../howto/cuckoo-clock-village/moon-phase-and-glow.md). The Moon and Moon glow settings default On; the glow is hidden with the moon and scales with calculated illumination. The artistic nighttime path remains: the level does not calculate moonrise or moonset.

Desktop engine captures, 1920 × 1080, fixed camera, Thai time, with both settings On. The engine clock was frozen at each date. They are visual checks of the generated level, not Chromecast performance measurements.

| 3 January 21:00, near full | 10 January 21:00, waning | 18 January 21:00, near new |
| --- | --- | --- |
| ![Moon near full](20260103T210000-1920x1080.png) | ![Waning moon](20260110T210000-1920x1080.png) | ![Moon near new](20260118T210000-1920x1080.png) |

At the same full-moon instant, [Moon glow Off](glow-off/20260103T210000-1920x1080.png) removes the halo while the disc remains.

The shared phase tests compare the model against 2026 primary lunar phases. The Tide Harbour real-VM tests cover clock changes, live moon/glow switches and opacity, and the existing full director comparison passes. The on-screen FPS in these desktop frames is a point reading from an instrumented desktop engine, not a device performance result.

The Clocks release APK (SHA-256 `22588148eb738fe7584f9736d1a763ac1303037764c8156b7711025e6eae0be7`) passed its bundle, rotation, roster and loading-art audit and contains both Android ABIs. Cast1 job J‑e1e182a94bfd reused that exact APK, launched Tide Harbour directly and completed with cleanup; the [daytime screenshot](cast1-tide-day/screenshot.png) and [receipt](cast1-tide-day/receipt.json) are retained. Job J‑6ea8064e410d installed the APK but opened the chooser, so it is installation evidence only. These daytime checks cannot establish moon or glow appearance or performance. At night, measure Moon and Moon glow on and off independently in the same running build with the camera fixed, record the settings and FPS windows, and capture the result.

Implementation commit `95dda5da4` adds the live Moon, Moon glow and Night preview settings. An earlier cast1 scripted profile used daytime settings and is invalid for this comparison; its corrected profile was canceled after the network change. The [comparison notes](cast1-comparison/README.md) record those checks, the Pixel hotspot limitation and the coordinator candidate.

Later on 2026‑12‑14, cast1 reconnected. Job J‑d85d4335ef6a verified the moon and glow switches and recorded three same-build nighttime FPS windows. Job J‑d40b70afc73e repeated all three and returned to the baseline. See the [follow-up results and evidence](cast1-comparison/README.md#cast1-follow-up-20261214).
