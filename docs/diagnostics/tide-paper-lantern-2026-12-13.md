# Tide Harbour paper sky lantern check, 2026-12-13

Will requested a new nighttime paper lantern effect, separate from the river krathongs, with live On/Off and frequency/number settings. The level now has eight reusable rising lantern actors. **Paper lanterns** defaults On, **Paper lantern count** ranges from 0 to 8 (default 4), and **Paper lantern rate** selects Slow, Normal (default), or Frequent. The actors show only while the local sun is below the horizon.

| Configuration | Evidence | Observation |
|---|---|---|
| Default at 21:00, 1920 × 1080 | [Desktop capture](tide-paper-lantern-desktop-2026-12-13/20261213T210000-1920x1080.png) | Three of four phased lanterns are visible; each has a warm paper body and darker rim. The fourth is in its hidden launch/exit phase. |
| Off at 21:00, 1280 × 720 | [Desktop capture](tide-paper-lantern-desktop-off-2026-12-13/20261213T210000-1280x720.png) | No sky lanterns. Other night scene elements remain. |
| Count 8 and Frequent at 21:00, 1280 × 720 | [Desktop capture](tide-paper-lantern-desktop-max-2026-12-13/20261213T210000-1280x720.png) | Seven lanterns are visible, distributed across the sky; one is in the hidden phase. The dial remains clear. |
| First, smaller prototype on cast1 | [Cast1 capture](tide-paper-lantern-cast1-2026-12-13/screenshot.png), J‑8ef6a0c9ed08 | The prototype appeared as tiny orange dots. This led to enlarging the mesh and spreading the lantern positions. It is **not** evidence for the final geometry. |
| Final APK on tablet, daytime | [Profile](tide-paper-lantern-tablet-profile-2026-12-13/summary.json) and [capture](tide-paper-lantern-tablet-profile-2026-12-13/screenshot.png), J‑92fe9c3a8b53 | After a 10-second warmup, 60 seconds measured **60.84 presented FPS**, p95 16.51 ms at a 60 Hz refresh, with no missed refreshes or sampling holes. The sky is daytime, so the lantern actors are hidden; this is a package/launch and daytime performance check. |

The real zForth VM comparison passed 81 frames on the final source: worst position difference 0.489 mm, worst rotation 0.0017 degrees, zero color steps, with 40 tide scans. The generated settings and phone capability fields passed their static checks; the nighttime On/Off and count cases passed in the settings VM test. The rebuilt Clocks APK passed the bundle, roster, loading-art, and both-ABI checks. Final APK SHA-256: `9e701d256bd170b418679c25f37f892f5f8a9a91e813d8097842cf5e7735d136`.

The final enlarged APK's cast1 check J‑744d74af271d stopped during installation with `transport-unavailable`; the coordinator recovered the device. A cast1 night profile of the same frozen APK was submitted as J‑c1efe9aff919 for the remaining nighttime FPS window. Desktop screenshot counters are single samples, not FPS-over-time measurements.

**Follow-up, 2026-12-14:** The submitted profile and installation history above are an earlier build's record. The revised lantern path keeps actors visible until they move offscreen. On a later frozen APK (`4bb959a83f38fa9c9aea2fc63772d6b228720f46e3629ac87280f582cacc13ef`), fixed-camera cast1 night profiles measured **57.25 presented FPS On** and **56.84 FPS Off** over separate 60-second windows after a ten-second warmup, with no sampling holes. The [release sweep](../investigations/2026-12-13-clocks-checklist-sweep.md) links the screenshots and jobs. Full exit-and-reuse motion footage remains open.
