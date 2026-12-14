# Yule Lads’ Cove: screensaver checklist audit

**Audit date:** 2026-12-12. **Result: not yet a complete pass.** This report tracks fixes and subsequent desktop and Cast1 verification as well as the original audit. Reapply the [level checklist](../howto/screensaver-level-checklist.md) and [Homeboard checklist](../howto/homeboard-screensaver-integration-checklist.md) to the final build.

## PC review, 2026-12-14

Will accepted the revised house placement and camera journey. The following checks use the current standalone level and the desktop engine at 1280 × 720, with the camera held still and the date set to 14 December; they do not establish physical-TV viewing-distance legibility or interactive settings UI behavior.

**Follow-up:** Version 1.5.9 enlarges and brightens the seasonal shoe and increases Roman label height with tighter spacing. Compare the [earlier midnight view](../diagnostics/yule-pc-review-2026-12-14/00-00-00-stillroman.png) with the [revised shoe and Roman face](../diagnostics/yule-pc-review-2026-12-14/00-00-00-stillrevised.png), and the [shoe switched off](../diagnostics/yule-pc-review-2026-12-14/00-00-00-stillrevised-off.png). The revised level passed its dial-fit and camera-clearance checks; physical-TV viewing-distance acceptance remains open.

| Check | PC result |
|---|---|
| Clock and lighting | Real-engine captures at [midnight](../diagnostics/yule-pc-review-2026-12-14/00-00-00-still.png), [dawn](../diagnostics/yule-pc-review-2026-12-14/06-00-00-still.png), [noon](../diagnostics/yule-pc-review-2026-12-14/12-00-00-still.png), [dusk](../diagnostics/yule-pc-review-2026-12-14/18-00-00-still.png), and [23:00](../diagnostics/yule-pc-review-2026-12-14/23-00-00-still.png) matched the reference poses to 0.0 mm at the capture precision. The zForth/reference comparison passed 5,766 frames with no mismatches, including time boundaries and setting changes. These are still frames, not a visual review of the transition in motion. |
| Numerals | The Arabic face is readable on the PC in the held 720p view. The [Roman midnight face](../diagnostics/yule-pc-review-2026-12-14/00-00-00-stillroman.png) is noticeably smaller; [runes at midnight](../diagnostics/yule-pc-review-2026-12-14/00-00-00-stillrunes.png) were also captured. The reference checks confirmed the selected dial ring at midnight and noon for all three styles. Viewing-distance legibility remains a judgment for a physical display. |
| Seasonal shoe | The reference pose and visibility matched with the setting [on](../diagnostics/yule-pc-review-2026-12-14/18-00-00-still.png) and [off](../diagnostics/yule-pc-review-2026-12-14/18-00-00-stillarabic-shoe-off.png). In the full 720p scene it is too small to identify confidently; these are separate animated captures, not a controlled pixel-difference measurement. |
| Settings | The desktop engine accepted the house-count override, produced 13 default houses and six with the override, and rejected 999. The script VM tested feature and smoke parameters against the reference; the focused settings suite passed 12 tests. In the live PC form, Still, 10 houses and Arabic were [selected](../diagnostics/yule-pc-review-2026-12-14/yule-changed-settings.png) and appeared in the [scene](../diagnostics/yule-pc-review-2026-12-14/yule-changed-scene.png). Window lights and Seasonal events switched [off](../diagnostics/yule-pc-review-2026-12-14/yule-lights-season-off.png); all eight Scene effects switches showed [off](../diagnostics/yule-pc-review-2026-12-14/yule-effects-off-1.png) in the form, including [sea and boat motion](../diagnostics/yule-pc-review-2026-12-14/yule-effects-off-2.png), and were restored. The checks do not establish each switch's individual visual effect, or exercise every Smoke parameter through the form. |

## PC effects and motion follow-up, 2026-12-14

These results supersede the earlier PC verification gaps below. The tests used
the current standalone level and PC engine, with launch overrides to isolate
each effect, then exercised all 12 Smoke fields through the real settings form.
The [case list](../diagnostics/yule-effects-pc-2026-12-14/cases.json) records
the fixed camera and individual overrides; still images show one instant and do
not by themselves prove animation or physical-TV presentation.

| Check | Result and evidence |
|---|---|
| Smoke visibility, surf, grass and sky | The baseline and corresponding disabled views show [smoke](../diagnostics/yule-effects-pc-2026-12-14/smoke-off.png), [surf](../diagnostics/yule-effects-pc-2026-12-14/surf-off.png), [grass](../diagnostics/yule-effects-pc-2026-12-14/grass-off.png) and [sky](../diagnostics/yule-effects-pc-2026-12-14/sky-off.png) removed. [Baseline](../diagnostics/yule-effects-pc-2026-12-14/baseline.png). |
| Waterfall and shore puffins | The front view obscures these, so the same camera-journey position was used for each on/off pair: [waterfall on](../diagnostics/yule-effects-pc-2026-12-14/waterfall-on-journey.png), [off](../diagnostics/yule-effects-pc-2026-12-14/waterfall-off-journey.png); [puffins on](../diagnostics/yule-effects-pc-2026-12-14/puffin-on-journey.png), [off](../diagnostics/yule-effects-pc-2026-12-14/puffin-off-journey.png). Both switches visibly work. |
| Clockwork show | At 10:00:10, the [on view](../diagnostics/yule-effects-pc-2026-12-14/show-on-journey.png) shows the lads out on the lane; the [off view](../diagnostics/yule-effects-pc-2026-12-14/show-off-journey.png) leaves them in their bays. The director VM additionally checks that the actors stop receiving show motion and resume when switched back on. |
| Sea and boat motion | The PC engine's actor values matched the reference at seconds 03 and 04, with motion off and on; the off values stayed fixed and the on values changed. [Measurements](../diagnostics/yule-effects-pc-2026-12-14/motion-engine-values.json). |
| Sky detail and preview | Full detail and each Local/Dawn/Day/Dusk/Night override were accepted. [Dawn](../diagnostics/yule-effects-pc-2026-12-14/preview-dawn.png), [day](../diagnostics/yule-effects-pc-2026-12-14/preview-day.png), [dusk](../diagnostics/yule-effects-pc-2026-12-14/preview-dusk.png), [night](../diagnostics/yule-effects-pc-2026-12-14/preview-night.png). Dawn and dusk intentionally use the same midpoint lighting. |
| Smoke settings | All 12 fields responded to a change and were restored in a dedicated PC session; the [first](../diagnostics/yule-effects-pc-2026-12-14/ui-smoke-visibility.png), [drift](../diagnostics/yule-effects-pc-2026-12-14/ui-smoke-drift.png) and [last](../diagnostics/yule-effects-pc-2026-12-14/ui-smoke-fade-out.png) illustrate the form. For 11 wind, timing, spacing, drift, rise, opacity, size, growth and fade overrides, the actual PC engine's smoke position, rotation and scale matched the reference within 0.00002 in their respective units. [Measurements](../diagnostics/yule-effects-pc-2026-12-14/smoke-engine-values.json). Close-up views show the [baseline](../diagnostics/yule-effects-pc-2026-12-14/smoke-close-base.png), [zero drift](../diagnostics/yule-effects-pc-2026-12-14/smoke-close-drift.png) and [zero opacity](../diagnostics/yule-effects-pc-2026-12-14/smoke-close-opacity.png). Opacity is write-only, so the numeric readbacks do **not** verify opacity itself: the zero-opacity image visibly removes smoke, and the director VM checks the fade and opacity writes. |
| Day/night transitions | The PC's accelerated wall clock produced [dawn](../diagnostics/yule-effects-pc-2026-12-14/dawn-transition.mp4) and [dusk](../diagnostics/yule-effects-pc-2026-12-14/dusk-transition.mp4) clips, each made from 65 captured frames at 5 fps; this is a sampled time-lapse, not real-time footage. Lighting, sky and lamps move between the expected states. Faint sky-dome triangle seams were visible during crossfades, a [previously documented shared-sky artifact](../../wflevels/iceland_cuckoo_village/README.md#sky-crossfade-seams). [Contact sheet](../diagnostics/yule-effects-pc-2026-12-14/transitions-contact.png). |

The director VM compared 5,766 frames with zero mismatches, including effects,
show and Smoke settings. PC captures do not replace a physical-TV acceptance
check or prove every extreme value over a complete smoke or wind cycle. The
[close-up contact sheet](../diagnostics/yule-effects-pc-2026-12-14/smoke-contact.png)
collects the smoke setting comparisons; the full-resolution frames and
reproduction scripts are in the [evidence folder](../diagnostics/yule-effects-pc-2026-12-14/README.md).

**Sky regression, 2026-12-14:** The closer layer spacing in version 1.5.10
looked clean in sampled PC and Cast1 stills, but a Lenovo tablet at Dawn showed
severe interference across the sky. An early wider-spacing 1.5.11 candidate also
showed interference in the tablet's [still-camera frame](../diagnostics/input-frame-J-f970af97d810-019.png).
Neither spacing is accepted. The 1.5.10 full bundle was installed on Cast1,
Cast2, the Pixel and the tablet; that candidate was installed for tablet
testing only. Returning to the original spacing removed the dense interference
in a [tablet Dawn/Still view](../diagnostics/input-frame-J-89b99355bbe4-005.png),
but the original faint seam remains. Replacement batch B‑6a33188349b4 installed
on all four devices; launcher verification was complete on two when the install
watch ended, and Cast2's continuation was held for personal use. See the
[sky evidence](../diagnostics/yule-sky-seam-2026-12-14/README.md).

A later transparent-base candidate showed no obvious stripes in sampled tablet
Dawn and Dusk views, or a Cast1 Dawn still. Its tablet recording and tests are
described in the evidence; Cast1 lost connectivity during cleanup, and the
candidate still needs broader device verification before deployment.

## Confirmed gaps

| Check | Finding and evidence | Next step |
|---|---|---|
| About page | **TV pass; phone layouts rendered, device display unverified.** Cast1 job J‑e823378b76a9 [captured the About page](../diagnostics/yule-audit-2026-12-12-pages/input-frame-003.png). The current 1.5.3 card produced a phone-sized [landscape rendering](../diagnostics/yule-audit-2026-12-12-pages/phone-layout-153.png); an earlier 1.5.1 card was rendered in [portrait](../diagnostics/yule-audit-2026-12-12-pages/phone-portrait-layout.png). These use the engine's touch-layout draw lists, not a phone GPU or an actual phone interaction. | Verify display and interaction on a supported phone. See the [example](../howto/cuckoo-clock-village.md#settings-and-sound). |
| Seasonal events | **Built; TV visual acceptance pending.** Seasonal events controls a window shoe on 11–24 December, based on [Visit Iceland's account](https://www.visiticeland.com/article/christmas-in-iceland/). A separate shoe baked into a house mesh appeared all year and ignored the setting; it has been removed in version 1.5.2. The year-round show remains. The script VM checks date boundaries and both switch positions, including century years; desktop captures confirm the shoe visibility mailbox for [on](../diagnostics/yule-audit-2026-12-12-seasonal/on-152.png) and [off](../diagnostics/yule-audit-2026-12-12-seasonal/off-152.png). Cast1 job J‑0db41c6a44d9 shows the setting [On](../diagnostics/yule-audit-2026-12-12-seasonal-tv-off/input-frame-002.png) and [Off](../diagnostics/yule-audit-2026-12-12-seasonal-tv-off/input-frame-003.png). The corresponding still-camera scene images differ in a 15 × 12 pixel area at the farmhouse window, consistent with the shoe appearing and disappearing; this is too small to establish legibility at viewing distance. The pre-test APK was restored by J‑17933b59a306. | Verify that the decoration is legible on TV; decide whether to add another researched event. |
| Feature controls | **Implemented; device measurements pending.** Live controls independently switch chimney smoke, surf foam, waterfall streaks, grass, shore puffins and sky, pause the clockwork show, and stop sea or boat motion. The real script VM checks each off and on. Smoke also follows house count; the sky control leaves lighting active. [Level description](../../wflevels/iceland_cuckoo_village/README.md) · [schema](../../wfsource/source/oas/icelandvillagesettings.oas) | Verify the controls on device and measure individual cost in the same running build. |
| Frame rate | **Reduced sky improves the Cast1 dusk result; broader acceptance remains open.** The current default measured **29.97 → 29.97 → 29.96 engine FPS** in three windows with Still camera and Dusk preview. Before the default change, job J‑3e3c1efa5330 measured **8.79–11.53 engine FPS** on the moving Journey. These are engine FPS, not presented FPS. The test base matches the local Clocks release APK and its stripped release native library, as detailed below. [Current evidence](../diagnostics/yule-audit-2026-12-12-reduced-default/) · [earlier probe](../diagnostics/yule-audit-2026-12-12-check/) · [historical 40.6–47.0 FPS record](../plans/2026-12-02-icelandic-cuckoo-village.md#cost-on-cast1-20261211). | Verify a freshly built release APK, measure presented FPS and investigate performance in other conditions. |
| Numeral legibility | **Improved on desktop and seen on Cast1; 720p device check pending.** The dial and its labels are 45% larger. Compare the 720p Roman [before](../diagnostics/yule-audit-2026-12-12-numerals/roman-before-720p.png) and [after](../diagnostics/yule-audit-2026-12-12-numerals/roman-after-720p.png); Arabic [AM](../diagnostics/yule-audit-2026-12-12-numerals/arabic-am-720p.png) and [PM](../diagnostics/yule-audit-2026-12-12-numerals/arabic-pm-720p.png) are also captured. The enlarged rune dial appears in a [Cast1 scene capture](../diagnostics/yule-audit-2026-12-12-full-pack/input-frame-003.png). Label-fit and scene-clearance checks pass. | Check the enlarged dial in motion and at 720p on target displays. |

## Incomplete or not established

The frozen probe base APK SHA‑256 is
`742468eaa10b503e73b4501ce05364d75d706d5beab0aec9c0d711ac163276ba`,
identical to the local `screensaver-clocks-release.apk`. Its packaged
`armeabi-v7a/libwf_dream.so` SHA‑256
`12286c2de0bdf2e983dd9a16ef83f94099fcdc89cabba23e7c4daaec7c50248c`
matches the local stripped `clocksRelease` intermediate. The APK manifest has
no debuggable flag, and the local Release CMake cache names `Release`. These
checks establish the matching release artifacts, not that the APK was freshly
built from the current source or which compiler flags produced those bytes.

The test APK's SHA‑256 is:

```text
1e89fed1bd417779ad2b7cc18e8558edd8214138732762a29b2e941c52194d00
```

### Sky comparison on Cast1

Job J‑1d5c8e681cf9 used a later frozen one-level APK, SHA‑256:

```text
46d69fe072b411c27f1a32fd0b17fdaaf00ab4f30a11736031a63ac80c681eac
```

The same running build used the **Still** camera, normal scene defaults and the
FPS overlay. At approximately 18:26 local time, the TV form switched Sky On,
Off, then On. These are engine frame counts divided by the measured window
durations, not presented FPS. Windows overlapping the form or a transition are
excluded; times are seconds from the input score's device-uptime anchor.

| Phase | Window from anchor | Engine FPS over time |
|---|---|---|
| Sky on | 25.5–40.7 s | 11.40 → 11.72 → 12.40 |
| Sky off | 75.9–95.9 s | 46.15 → 45.46 → 46.50 → 46.83 |
| Sky on again | 131.0–141.1 s | 11.97 → 11.50 |

The [setting captures](../diagnostics/yule-audit-2026-12-12-sky-aba/input-frame-003.png)
and [restored setting](../diagnostics/yule-audit-2026-12-12-sky-aba/input-frame-005.png)
show the switch; the [on](../diagnostics/yule-audit-2026-12-12-sky-aba/input-frame-001.png),
[off](../diagnostics/yule-audit-2026-12-12-sky-aba/input-frame-004.png) and
[on again](../diagnostics/yule-audit-2026-12-12-sky-aba/input-frame-006.png)
captures show the held camera. The on/off/on pattern identifies the drawn sky
as the main cost in this test, not its underlying GPU or CPU mechanism. The
test occurred during the dusk transition; it does not establish day or night
costs, nor performance of a release engine freshly built from current source. The exact pre-test Clocks
APK was restored by coordinator job J‑484dd34939df.

The level now provides a live **Sky detail** choice: Full retains the previous
64 × 24 mesh, while Reduced uses 16 × 8 and shares the same
artwork. Desktop 720p captures at the same camera and frozen 18:00 show
[Full](../diagnostics/yule-audit-2026-12-12-sky-detail/full-720p.png) and
[Reduced](../diagnostics/yule-audit-2026-12-12-sky-detail/reduced-720p.png).
The panorama shifts at the edges with the coarser geometry. Will approved
Reduced as the default after the comparison; Full remains selectable. A live
**Time of day** preview, default Local, permits a
controlled dusk comparison without changing the clock or the device time.

Job J‑389df2d28624 compared Full → Reduced → Full in one running build with
Still camera, Dusk preview, FPS visible and the other effects at their defaults.
The test APK SHA‑256 is:

```text
140dc6904520278525833e76ca0aa0b19df5c4284e90361ff2f60ec20fc7034e
```

| Phase | Window from input anchor | Engine FPS over time |
|---|---|---|
| Full | 60.3–80.5 s | 11.67 → 11.69 → 12.48 → 12.68 |
| Reduced | 125.9–150.9 s | 29.97 → 29.96 → 29.97 → 29.97 → 29.98 |
| Full again | 191.0–201.1 s | 11.42 → 11.13 |

These are engine FPS in approximately five-second windows, excluding the form
and transitions, not presented FPS. [Full](../diagnostics/yule-audit-2026-12-12-sky-detail-aba/input-frame-002.png),
[Reduced](../diagnostics/yule-audit-2026-12-12-sky-detail-aba/input-frame-005.png)
and [Full again](../diagnostics/yule-audit-2026-12-12-sky-detail-aba/input-frame-007.png)
show the same camera. The evidence includes the setting captures and recipe.
Reduced reaches roughly 30 engine FPS in this dusk test; presentation, other
times of day, and the visual tradeoff still need assessment. Coordinator job
J‑2924a1020e44 restored the pre-test app.

The rebuilt level with Reduced authored as the default was checked separately
in Cast1 job J‑3ef301cf20c9 (one-level test APK SHA‑256
`646b94f59003e29254f60c490a23474f55ded08b859751583c403a26c38b97ff`).
The [settings capture](../diagnostics/yule-audit-2026-12-12-reduced-default/input-frame-002.png)
shows Reduced selected without changing that field. With Still camera and Dusk
preview, the three complete post-form windows at 65.2–80.2 seconds from the
input anchor measured **29.97 → 29.97 → 29.96 engine FPS**; these are not
presented FPS. The [scene capture](../diagnostics/yule-audit-2026-12-12-reduced-default/input-frame-003.png)
shows the result. A desktop engine run also verified the authored default
without a Sky detail command-line override against the visibility mailboxes;
a second run verified the explicit Full override against those mailboxes.

| Check | Evidence or limitation | Next step |
|---|---|---|
| Level launch paths | Cast1 job J‑345b474ca77f selected [Yule Lads' Cove as entry 19](../diagnostics/yule-audit-2026-12-12-full-153/input-frame-002.png) and [launched version 1.5.3](../diagnostics/yule-audit-2026-12-12-full-153/input-frame-003.png) from a temporary full-pack APK. Dedicated preview job J‑23379f4b258e [rendered the level](../diagnostics/yule-audit-2026-12-12-preview-show/screensaver.png), and system Dream job J‑f39a0ff7f324 captured it with `isPreview=false` as described below. These used local release APK code and temporary test assets. Existing [companion evidence](../../../homeboard-tv/docs/plans/2026-11-26-screensaver-companion-contract.md) covers Clocks with other choices, not this level. | Verify remaining settings and a freshly built full-pack APK. Pack-wide Homeboard and rotation checks belong to the [bundle checklist](../howto/screensaver-bundle-checklist.md). |
| Live performance comparisons | The level now exposes independent controls for the effects listed above. Sky and sky detail have been compared in the same running build; the other effects have not. | Compare remaining features in the same running build, recording FPS windows, camera, settings and APK digest. |
| Command-line settings | **Desktop checks pass.** The [level README](../../wflevels/iceland_cuckoo_village/README.md#build-test-capture) documents repeatable `--property` overrides and the Android host distinction. The [real-engine verifier](../../tests/verify_iceland_cli_overrides.py) observed the default 13 houses, six with a valid override, and 13 after rejecting 999. Separate real-engine captures checked camera, lights and seasonal overrides; `task test-launch-overrides` passes the generic validation cases. | Android settings use the provider path; verify those on device where applicable. |
| Settings UI | Cast1 job J‑995e921be726 opened the form, showed the Display, Scene effects and About tabs, and changed Window lights from On to Off in the form. [Captures](../diagnostics/yule-audit-2026-12-12-settings/). In-level edits do not currently persist across launches; general persistence is tracked in [TODO](../../TODO.md) and its [plan](../plans/2026-11-27-persist-level-settings.md). Android's separate saved launch overrides have their own path. | Navigate and exercise the remaining fields, apply changes and verify their effects; treat general persistence as future work, not a level-specific failure. |
| Level build and assets | The [manifest](../../wflevels/clocks-menu.manifest) lists the level. The [asset provenance inventory](../../wflevels/iceland_cuckoo_village/README.md#asset-provenance) identifies procedural scene geometry, palette and sky, generated About artwork and no audio. Dependency tests cover these inputs, and an isolated build-node test confirms changes to the seasonal script, shared sky and About image each trigger a rebuild. The selected level's real incremental update rebuilt successfully, and a second run reported both the level and capabilities up to date. A full independent license review and end-to-end level rebuild after an input change remain unverified. | Complete the license review and end-to-end rebuild check; verify APK contents under the [bundle checklist](../howto/screensaver-bundle-checklist.md). |
| Clock and visual acceptance | Desktop captures and model tests cover day/night and three 24-hour dial styles. An earlier [preview screenshot](../diagnostics/yule-audit-2026-12-12-preview-show/screensaver.png) shows a Journey view obscured by nearby geometry; the route was raised and checked as described below. The clearance gate checks physical clearance and the near plane, not whether distant scenery dominates the frame. Current-device midnight, noon, transitions and actor motion remain unverified. Arabic uses `00` at midnight; Will clarified that the `00`–`23` rule applies to Arabic numerals. Roman XXIV and the 24th rune are permitted. | Review the revised Journey in motion and check the clock on target displays. |
| Rendering artifacts | The [sky guide](../howto/cuckoo-clock-village/day-night-and-sky.md) records faint triangle edges during crossfades. The [water guide](../howto/cuckoo-clock-village/water.md) notes foam can approach within 1 cm of the sea and was not checked on device. | Assess both on the current device build. |

Full-pack Cast1 job J‑0513d9db6fc0 held the camera Still at night and changed
Chimney smoke On → Off → On in the same running build. The captures show
[smoke](../diagnostics/yule-audit-2026-12-12-full-smoke-aba/input-frame-003.png),
[no smoke](../diagnostics/yule-audit-2026-12-12-full-smoke-aba/input-frame-006.png),
and [smoke restored](../diagnostics/yule-audit-2026-12-12-full-smoke-aba/input-frame-008.png).
The overlay was visible, but this APK did not enable frame-window profiling;
the screenshots alone do not establish the feature's performance cost.

Full-pack job J‑46fb812c632e repeated the comparison with frame-window
profiling, Still camera, Dusk preview, Reduced sky, 13 houses, FPS overlay and
the other scene effects at their defaults. The same running build was used
throughout. Its APK SHA‑256 was
`15c74dc4f88a2d288c71be580d08f64277eb91be1cc6eb151d4278e7d0ed0f27`;
it contains the 19 locally built levels and the local release APK's existing
engine, with profiling enabled, rather than a fresh build of all source.

| Chimney smoke | Window from input anchor | Engine FPS over time |
|---|---|---|
| On | 110.6–135.7 s | 29.99 → 29.97 → 29.96 → 29.96 → 29.97 |
| Off | 160.7–180.7 s | 29.97 → 29.96 → 29.99 → 29.96 |
| On again | 205.7–215.7 s | 29.97 → 29.97 |

These are engine frame counts divided by window duration, not presented FPS;
windows overlapping settings or transitions are excluded. The
[on](../diagnostics/yule-audit-2026-12-12-full-dusk-smoke-aba/input-frame-004.png),
[off](../diagnostics/yule-audit-2026-12-12-full-dusk-smoke-aba/input-frame-007.png)
and [restored](../diagnostics/yule-audit-2026-12-12-full-dusk-smoke-aba/input-frame-009.png)
captures confirm the held view and visible toggle. The near-identical 30 FPS
plateau means this test does **not** resolve the smoke's underlying rendering
cost; another comparison with sufficient performance headroom is needed.

Job J‑7ee3698eec9e repeated the same comparison with **Sky Off**, retaining
Dusk lighting, Still camera, 13 houses, FPS overlay and the other effects at
their defaults. It reused the same full-pack profiling APK. This gives the
smoke comparison more headroom, although the scene is not the normal default.

| Chimney smoke | Window from input anchor | Engine FPS over time |
|---|---|---|
| On | 110.6–135.7 s | 51.49 → 50.79 → 52.19 → 51.71 → 52.37 |
| Off | 160.7–180.7 s | 58.95 → 59.07 → 59.22 → 58.52 |
| On again | 205.8–215.8 s | 49.91 → 48.38 |

In this view disabling smoke gained roughly 7–10 engine FPS compared with
the two on periods. The off result approaches the display-rate ceiling, so
the underlying rendering cost could be larger. These are engine FPS, not
presented FPS; form and transition windows are excluded. The captures show
the [on scene](../diagnostics/yule-audit-2026-12-13-sky-off-smoke-aba/input-frame-004.png),
[off settings](../diagnostics/yule-audit-2026-12-13-sky-off-smoke-aba/input-frame-006.png),
[off scene](../diagnostics/yule-audit-2026-12-13-sky-off-smoke-aba/input-frame-007.png)
and [on again](../diagnostics/yule-audit-2026-12-13-sky-off-smoke-aba/input-frame-009.png).
This result identifies smoke as a worthwhile optimization target; it does not
measure its isolated cost in the normal sky-on scene.

Version 1.5.3 enlarges the seasonal shoe inside the window and keeps it readable
at night with a light trim. Matching 1080p desktop captures show it [on](../diagnostics/yule-audit-2026-12-12-seasonal/on-153-night.png)
and [off](../diagnostics/yule-audit-2026-12-12-seasonal/off-153-night.png); the
changed window region spans 28 × 20 pixels, compared with 15 × 12 in the older
Cast1 captures. This is a desktop-to-device comparison, so it does not establish
the exact device size or legibility from a viewing distance. The rebuilt level
passed clearance and the focused tests. A [720p desktop frame](../diagnostics/yule-audit-2026-12-12-seasonal/on-153-night-720p.png)
shows the decoration as a small coloured shape; a current Cast1 visual check
and legibility assessment are pending. Cast1 job J‑6071c5404f8a captured the
current [shoe on](../diagnostics/yule-audit-2026-12-12-seasonal-tv-153/input-frame-001.png)
and [off](../diagnostics/yule-audit-2026-12-12-seasonal-tv-153/input-frame-004.png)
with the setting changed in between. It is visibly distinguishable in the
captured frame; actual viewing-distance acceptance is still unverified.
Full-pack job J‑bc3596de25a6 also selected the level and changed Seasonal
events from [On](../diagnostics/yule-audit-2026-12-12-full-settings-153/input-frame-004.png)
to [Off](../diagnostics/yule-audit-2026-12-12-full-settings-153/input-frame-005.png).
Its camera was moving, so those scene captures do not form a fixed-view
on/off comparison.

The real desktop engine also matched the shoe visibility mailbox at the 2026
window boundaries: [10 December](../diagnostics/yule-audit-2026-12-12-seasonal/dec10-153.png)
off, [11 December](../diagnostics/yule-audit-2026-12-12-seasonal/dec11-153.png)
on, [24 December](../diagnostics/yule-audit-2026-12-12-seasonal/dec24-153.png)
on, and [25 December](../diagnostics/yule-audit-2026-12-12-seasonal/dec25-153.png)
off. Those are frozen-date desktop runs. A separate [real-engine rollover
check](../../tests/verify_iceland_season_rollover.py), using an accelerated
wall clock without restarting at midnight, observed the shoe switch from off
to on on 11 December and from on to off on 25 December.

Further Icelandic calendar research identified Þrettándinn on 6 January,
when communities mark the end of Christmas with bonfires and folklore, and
Sumardagurinn fyrsti in April. [Visit Reykjavík](https://visitreykjavik.is/mark-christmass-end-bonfires-reykavik)
describes the former; [Visit Iceland](https://www.visiticeland.com/article/iceland-in-the-summer/)
describes the latter. Neither event is implemented in this level. A future
event needs an authored visual and a verified date rule; the year-round Yule
Lads show should not be mistaken for a date-specific depiction of their arrival
or departure.

Cast1 job J‑f39a0ff7f324 also activated the system Clocks Dream with
`isPreview=false` and [captured Yule Lads' Cove](../diagnostics/yule-audit-2026-12-12-dream/dream.png)
from the one-level revised test APK. The coordinator restored the journaled
Dream settings and foreground. The app installed before the test had SHA‑256
`848e7480cd9bc04864150437c13c7579823570f1ffaebf4431f07c0dffa9b67f`;
reinstalling it was deferred because another session took ownership. A later
seasonal test recorded the same pre-test hash and coordinator job J‑17933b59a306
reinstalled it successfully.

The rear Journey route is now raised above the roofs and looks toward the
cove. The [20:20:20 desktop frame](../diagnostics/yule-audit-2026-12-12-preview-show/raised-20-20-20.png)
and six neighboring captures clear the close ridge obstruction, with a more
top-down view. The rebuilt route passes the full eye and near-plane clearance
gate, and the director VM matches its reference in 5,755 frames. Cast1 job
J‑9716955726da ran the rebuilt level with Journey and default settings for four
minutes; eight [sampled views](../diagnostics/yule-audit-2026-12-12-raised-journey/)
include the raised section. The last contiguous frame-profile segment in its
appended log contains 48 approximately five-second windows. Selected engine
FPS values from its start are **41.7** (0–5 s), **47.7** (15–20 s), **44.8**
(75–80 s), **47.2** (150–155 s), and **50.7** (220–225 s). The segment ranges
from 41.7 to 50.7 engine FPS; these are not presented FPS. The test APK used an
existing local release APK's engine, not freshly rebuilt from current source. The still
captures do not verify visual smoothness in motion. The pre-test APK was another
temporary probe; restoration was deferred because another device session took
ownership immediately after the test.

## Checks performed

| Check | Result | Scope |
|---|---|---|
| Clocks settings audit | Yule Lads’ Cove reports type, fields, level, director, phone and test present, with hold A + phone. | The non-strict command exited 0; it separately reports 13 of 19 roster levels incomplete, so this is not a pack-wide pass. |
| Metadata and level settings tests | **32 passed, 1 failed.** The Advent chooser test expects the plain Dream XML, but Advent declares its own. | An unrelated bundle-level test failure, retained here as the result of the command run; it does not establish a Yule Lads’ Cove defect. |
| Source and documentation review | Inspected the level manifest entry, settings schema, README, plan and Homeboard companion contract. | Previous measurements are historical evidence, not measurements of the current checkout. |
| About, settings and geometry | **45 passed:** current About, settings, dependency, face and dial checks. An intermediate broader run had **42 passed, 2 failed** because the shared dependency auditor rejected a new `cloth_texture` import in the separately modified Monastery level; explicit mappings for its two shared cloth modules fixed those failures, and the clean-build archive now includes them. The script VM compared **5,755 frames with no mismatches**, including each control off and on, seasonal date boundaries, sky detail and time-of-day preview. | The rebuilt Reduced default was checked on Cast1 and in the desktop engine as described above. |

Commands run from the repository root:

```sh
python3 scripts/audit-level-settings.py --roster clocks
python3 -m pytest -q \
  tests/test_screensaver_preview_metadata.py \
  tests/test_screensaver_chooser_metadata.py \
  tests/test_iceland_cuckoo_village_settings.py
```
