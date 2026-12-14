# Yule Lads' Cove Roman dial, 2026‑12‑14

The Roman Numerals setting now draws one I–XII ring all day, using visibility cell 289. Runes and Arabic retain their early and late rings. The sky and window lights remain the scene's day/night cues.

These 1920 × 1080 desktop-engine captures use the rebuilt standalone level, a fixed camera and Roman numerals. The clock was frozen at each local time. The capture script checked the director's poses and dial visibility against the reference model; the worst reported position difference was 0.0 mm at each time.

| Dawn | Day | Dusk | Night |
| --- | --- | --- | --- |
| [05:59](05-59-00-still.png), [06:00](06-00-00-still.png) | [10:08](10-08-00-still.png) | [17:59](17-59-00-still.png), [18:00](18-00-00-still.png) | [22:08](22-08-00-still.png) |

The 47 focused tests passed, including the real zForth director comparison across all hours and Numerals styles. The Blender build passed its Journey clearance gate and rebuilt the standalone level; the Clocks bundle was repacked. The captures used the first standalone build, without the rotation timer; the packaged level was then rebuilt with `WF_ROTATION_TIMER=1` and the Clocks APK passed its bundle, roster, rotation and loading-art audit. These are desktop visual checks, not television-viewing-distance or device performance results. The counters visible in these internal captures are point readings from the desktop engine, not performance measurements.

Cast1 job J‑7efb850b5d49 installed and launched the rebuilt release APK (SHA-256 `ab4801ee4b2bbd9379127020c728a7c9abc60e1e3e1cba01bb054db62a73e8c0`) and showed the default runes. Repeated held-OK inputs did not open settings during that session, so the Roman selection and its TV legibility were not verified there. The job completed with coordinator cleanup and cast1 reported ready. [Device evidence](cast1/) records the launch, inputs and captures.
