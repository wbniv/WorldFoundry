# Yule Lads’ Cove loading trace, cast2, 2026-12-14

The final Clocks APK (`ec2a379788d8967456e91435d68c1ced8c0324c56775a157456e023b60707364`) passed the bundle, roster, and artwork byte checks. Coordinator job J‑5ede25d9a393 installed and launched it with `org.worldfoundry.screensaver.LEVEL=iceland_cuckoo_village`; the first level frame was presented. The selected bundle stores the IFF uncompressed.

| Event | Device log time | Elapsed from load start |
|---|---:|---:|
| Load start, level 18 | 02:02:35.000 | 0 ms |
| Loading art first drawn | 02:02:35.089 | 89 ms |
| Permanent assets 10/10, then unknown 0/0 | 02:02:35.272 | 272 ms |
| First level frame presented | 02:02:35.849 | 849 ms |
| Completion indicator drawn | 02:02:35.854 | 854 ms |

The measured asset phase covers about 0.27 seconds; scene preparation and first presentation take another 0.58 seconds. The Android overlay shows a numeric fraction only while assets have a count. After the 0/0 event it shows an unfilled animation and “Preparing scene…”. The frame after presentation says “Ready” before dismissal. The coordinator's ordinary end screenshot captures the level after loading; this trace establishes the event sequence, not a visual inspection of the overlay at each event.

The prior APK, before the “Ready” label change, was checked by J‑101e1246db72: load start 01:54:16.389, assets 10/10 at 16.727, and first presentation at 17.341. The source log files remain in the local job evidence directories.
