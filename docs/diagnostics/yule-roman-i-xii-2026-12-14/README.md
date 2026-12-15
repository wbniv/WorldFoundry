# Yule Lads' Cove Roman dial, 2026‑12‑14

The Roman Numerals setting now draws one I–XII ring all day, using visibility cell 289. Runes and Arabic retain their early and late rings. The sky and window lights remain the scene's day/night cues.

These 1920 × 1080 desktop-engine captures use the rebuilt standalone level, a fixed camera and Roman numerals. The clock was frozen at each local time. The capture script checked the director's poses and dial visibility against the reference model; the worst reported position difference was 0.0 mm at each time.

| Dawn | Day | Dusk | Night |
| --- | --- | --- | --- |
| [05:59](05-59-00-still.png), [06:00](06-00-00-still.png) | [10:08](10-08-00-still.png) | [17:59](17-59-00-still.png), [18:00](18-00-00-still.png) | [22:08](22-08-00-still.png) |

The 47 focused tests passed, including the real zForth director comparison across all hours and Numerals styles. The Blender build passed its Journey clearance gate and rebuilt the standalone level; the Clocks bundle was repacked. The captures used the first standalone build, without the rotation timer; the packaged level was then rebuilt with `WF_ROTATION_TIMER=1` and the Clocks APK passed its bundle, roster, rotation and loading-art audit. These are desktop visual checks, not television-viewing-distance or device performance results. The counters visible in these internal captures are point readings from the desktop engine, not performance measurements.

Cast1 job J‑7efb850b5d49 installed and launched the rebuilt release APK (SHA-256 `ab4801ee4b2bbd9379127020c728a7c9abc60e1e3e1cba01bb054db62a73e8c0`) and showed the default runes. Repeated held-OK inputs did not open settings during that session, so the Roman selection and its TV legibility were not verified there. The job completed with coordinator cleanup and cast1 reported ready. [Device evidence](cast1/) records the launch, inputs and captures.

Follow-up J‑c4d543d77d8c used the same APK through the normal Clocks chooser. Held OK opened [Yule's settings](cast1-chooser/input-frame-009.png); the live Numerals control selected [Roman](cast1-chooser/input-frame-011.png), and the [running scene](cast1-chooser/input-frame-013.png) showed I–XII. Camera motion and Numerals were restored to Journey and Runes, respectively ([settings capture](cast1-chooser/input-frame-017.png)), and coordinator cleanup completed. This is a device screenshot; readability at a physical TV viewing distance has not been separately assessed. The Numerals help text in the settings capture still describes Roman as 24-hour and needs correction.

The different launch paths explain the earlier failure: the first job passed the `LEVEL` extra, which starts `LauncherActivity` in `PLAY_LEVEL`; the follow-up started the chooser in `MENU` mode. `LauncherActivity.dispatchKeyEvent` forwards remote keys only in `MENU` mode, and `dream_host.cc` accepts and pumps those keys only while `menuMode` is true. The direct-launch job's accepted coordinator key events therefore did not establish that the game received them. The settings form itself works when the level is entered from the chooser. Direct-level remote input needed Android app host changes and regression coverage; Dream and preview behavior should be assessed separately rather than inferred from this test.

**Follow-up:** the Android app host now forwards direct-launch remote input and the Numerals help has been corrected. Cast1 verified both changes and the chooser regression; see the [direct-input evidence](../clocks-direct-input-2026-12-14/README.md). The preceding paragraph describes the pre-fix implementation.

**In-room reading check, 2026‑12‑15: PASS.** Cast1 showed the level through the screensaver preview (J‑9c0907b5f911) with Numerals at Roman and Camera motion at Still, in the Local look at about 20:26 (night). Will, at the TV: "yes, i can read the time and numerals". The viewing distance was not measured, and daylight and the Journey camera were not part of this check. Both settings were then restored to Runes and Journey and read back.
