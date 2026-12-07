# Asian Arowana level audit, 2026-12-07

**Correction and retest:** the first one-slot APK launched the older three-slot level from `menu-cd.iff`; the corrected one-slot build passed the device session described below. Shared controller verification and bundle integration remain before deployment. Coordinator job J‑1241210129b9 measured the
installed Aquarium app on chromecast-test-01, selecting `aquarium_arowana`.
The [capture](device-baseline/screenshot.png) shows the Arowana scene. After
45 seconds of warmup, 30 seconds averaged **29.97 presented FPS**, with
30.0 FPS in each fixed five-second window. The display refresh interval was
16.683333 ms. The measured whole-app memory snapshots were GL mtrack 18,408
KiB, PSS 64,126 KiB and RSS 117,316 KiB; these are neither texture-only
allocations nor peaks. [Raw evidence](device-baseline/) includes the full
timing and memory data.

The generator now explicitly authors the Level Settings holder and enables
Show framerate. The [matching production desktop scratch build](production-build.log)
shows that setting enabled and a Mipmapping setting enabled in the
[form](settings-open.png). The form has also been exercised on the updated device diagnostic build, as described below. The normal scene uses generated opaque flat colours;
the [scan of all 21 cooked mesh files](mesh-texture-audit.json) found no image
references. No image mip chain or off/on/off
timing comparison is warranted for this default content. As a runtime check,
the candidate's [final device-session log](candidate-runtime-last-session.log)
contains no `material: texture=` records. The candidate's 32-bit native
library contains that diagnostic string; in its source the engine emits it
when constructing a texture-mapped material. This supports the flat-colour
classification for the observed session, but is not a GPU residency trace.

The production scratch cook contains one room, a 4×16 PERM page and an empty
0×0 Room0 page. The one-room cook and engine support belong to previously
approved commit `b7ebf8f5d`, which is reachable from `origin/2026-new-level`
but not this checkout's current HEAD. The checkout's current Textile source
still makes a nonempty room page, so a build from it is not equivalent to the
candidate. Integrate the existing approved branch work while preserving the
dirty checkout before producing the final bundle. Actual runtime placement and load peaks were not measured. The original candidate's [RAM descriptor](cooked-allocation.json) declares
`VRPG` 0×0 and contains no `SLOT` field: the production engine defaults to
three logical room-asset slots. The authored wrapper now specifies one slot.
The [new cooked descriptor](one-slot-cooked.json) retains `VRPG` 0×0 and
specifies one 6,000,000-byte room-asset slot. The engine's allocation formula
therefore predicts a 12,000,000-byte smaller asset arena than the prior
candidate. This is a calculated allocation change, not a measured process or
GPU memory difference; the actual process and GPU allocations and their peaks are not measured. The desktop [samples](pause-values.json) for the auto-driven
screensaver show its level clock held at 6.198740 seconds for 7.91 seconds
with settings open, then advancing to 9.458384 seconds after closing. An
earlier gameplay-mode test also held the visible body position for eight
seconds. A separate [long visit](long-pause/pause-values.json) held both the
clock and fish body fixed for 63.16 seconds, then advanced them on resume
without charging the open interval. The [FPS control was switched off](settings-toggle.png) and
[back on](settings-restored.png); the [script](settings-toggle.py) and
[after-close capture](after-close.png) are retained. Device results are described below.

An additional [apply attempt](settings-apply-attempt/) did not reliably capture
the form closing after switching FPS off: the supposed post-apply screenshot
still shows the form. It does not verify that the changed FPS value was applied
to the scene or persisted on reopening. A [retry](settings-apply-retry/) that
waited for the watched clock was still inconclusive: the supposed post-apply
image remained the form. The watched-clock condition alone was not sufficient
evidence of the visual transition. A subsequent state-capture sequence showed
the [scene without the FPS overlay](settings-state/05-off-scene.png), the
[reopened form retaining Off](settings-state/07-off-reopened.png), and the
[overlay restored](settings-state/09-scene-0.png) after switching back on.
The immediately following capture unexpectedly showed the form again
([full event sequence](settings-state/events.json)); the screenshot timing
inconsistency remains unexplained; the updated device sequence below verifies the transitions.

The three-slot level was checked in a single owned cast1 session,
J‑b4b8bef70061, using the diagnostic APK SHA-256
`b353585e65d6c2a9b422c73fef6aa2ff1421bf0c48c2bb0504156538e97b5d8c`.
The [one-slot cooked level](one-slot-cooked.json) differs from the preceding candidate only in its RAM sector, but was not the level launched in this session. Test-only synthetic input exercised the form: the
[reopened form](one-slot-frames/reopened.jpg) retained FPS Off and the
[scene](one-slot-frames/fps-on-scene.jpg) showed the overlay restored. The
[device log](one-slot-device/one-slot/run-1/logcat.txt) reports the simulation
held at time 10.426776 and step 395 for six seconds while settings were open,
then resumed at 13.293033 and step 567. The test app's captured scene shows
the level loaded normally; the input path is synthetic, not physical remote.
After 50 seconds warmup, including the settings exercise, the launched three-slot level's 30-second
window averaged **59.37 FPS**, with five-second windows 59.6, 59.6, 59.0,
59.4, 59.2 and 59.6 FPS. The [whole-app memory snapshot](one-slot-device/one-slot/run-1/meminfo.txt)
reports GL mtrack 28,056 KiB, PSS 85,434 KiB and RSS 129,624 KiB. This
instrumented APK captures multiple frames and is not a controlled memory or
FPS comparison against the release candidate. Actual allocation peaks and
texture residency are null: the existing measurements do not expose them.
The [receipt](one-slot-device/receipt.json) confirms the full app was restored.

The corrected one-slot APK, SHA-256 `f8b550c7d9ceafde153b0a71b4e78ee5cd61f169b31e240d7645359aa00f004f`, was checked to contain the one-slot level in both launch assets. Job J‑524f55eb8754 then rendered [Arowana](one-slot-device-fixed/one-slot/run-1/idle.png) on cast1 at 1920×1080. The elapsed simulation held at 10.495096 and step 395 for six seconds in settings, then advanced to 13.378473 and step 568 after closing, using synthetic in-app input. Following 50 seconds warmup, the 30-second window averaged **59.07 FPS**; the fixed five-second windows were 59.0, 59.6, 58.8, 58.4, 59.4 and 59.2. Whole-app snapshots were GL mtrack 27,524 KiB, PSS 85,215 KiB and RSS 126,700 KiB; actual peaks are not measured. This instrumented run is not a controlled comparison with the prior build. The [receipt](one-slot-device-fixed/receipt.json) confirms restoration of the full Aquarium app.

Job J‑b5296d8aac0b exercised the corrected diagnostic build on cast1 with
test-only Java code sending synthetic keys through the app's `dispatchKeyEvent`
handler. The coordinator owned the whole run and its
[receipt](device-settings-synthetic/receipt.json) confirms restoration of the
full Aquarium APK. The diagnostic APK SHA-256 is
`98901236192ae9d391fe50ec7842c482c1bc2ba1202d391d3d6db918c2b05b71`.
The captured surface sequence shows the [settings form](device-settings-frames/settings-open.jpg),
[FPS switched off](device-settings-frames/fps-off-form.jpg), the
[scene with no FPS overlay](device-settings-frames/fps-off-scene.jpg),
[Off retained after reopening](device-settings-frames/reopened.jpg), and the
[overlay back on](device-settings-frames/fps-on-scene.jpg). The two form
captures six seconds apart are identical; the overlay hides the scene, so
they do not prove the fish or simulation clock paused on the device. The
[timeline](device-settings-frames/timeline.json), [reconstruction script](device-settings-frames/extract-snapshots.py),
[test activity](context-build/SettingsExerciseActivity.java) and raw
[logcat](device-settings-synthetic/settings/run-1/logcat.txt) retain provenance.
These synthetic in-app events do not verify OS or physical-remote delivery.

Job J‑8f5449e8f703 checked the simulation on cast1 using the same synthetic
settings interaction and the existing read-only diagnostic bridge from within
the test app. The diagnostic APK had SHA-256
`8e86bf9eb9155b7ffcec22342f1e644440a037d670a99b218d7c572287e2a48c`;
it adds Android internet permission for the loopback listener and uses the
[test-only probe activity](context-build/PauseProbeActivity.java). The
[device log](device-pause-probe/pause/run-1/logcat.txt) reports the form open
and paused at simulation time 10.495249 and step 395 at both samples, six
seconds apart. After closing the form, it reports unpaused, time 13.379480
and step 568, with the changed FPS setting committed. The selected player is
a stationary invisible actor, so its position is not evidence of fish motion;
the desktop long-visit test separately observed the fish body. The
[receipt](device-pause-probe/receipt.json) confirms that the full Aquarium APK
was restored. This is elapsed simulation time, not time of day.

Installed-app settings job J‑f7e20e37abaa failed with `target-left-foreground`:
its [settings-open capture](installed-settings/input-frame-002.png) shows
the fish rather than a form, and Back returned to the launcher. Cleanup
completed. Candidate benchmark job J‑1c622002ea34 completed on cast1. Its
[screenshot](candidate/candidate/run-1/idle.png) shows the scene and FPS
overlay. After 35 seconds of warmup, the 30-second window averaged **59.31
FPS**; fixed five-second windows were 59.2, 59.4, 59.6, 59.2, 59.4 and
59.2 FPS. Whole-app snapshots were GL mtrack 10,888 KiB, PSS 56,540 KiB and
RSS 110,760 KiB. This is a separate build and engine, so its difference from
the installed 29.97 FPS baseline is not attributed to any individual change.
The runtime log is append-only and includes earlier tanks; its final candidate
session records a 1920×1080 viewport, but does not establish individual GPU
page allocations.
The candidate APK does not contain the debug context-drop JNI entry or the
runtime-diagnostics asset marker, so the coordinator's diagnostic context-drop
test cannot establish recovery for this APK. A compatible diagnostic build and
an owned test with restoration are still required. A separate 32-bit diagnostic
build was made from the same production source with `WF_RUNTIME_DIAGNOSTICS=ON`;
its [test-only activity](context-build/AquariumActivity.java) calls the existing
[native hook](context-build/DropGlContextReceiver.java) once after 25 seconds.
It has APK SHA-256
`3d253ca85badd6b524640759eb2ae25c69178411b806c9861c88dfca3e7dd190`.
Job J‑661da3856e5e ran that build, but failed with `target-left-foreground`
before warmup or a context-drop observation. The [receipt](context-failed/receipt.json)
confirms the full Aquarium APK was restored and the device was ready. The
package-scoped diagnostic job J‑553d209b5781 reported a native crash. The
temporary app's `TankPlayer.nativeRun` Java signature was from the older local
checkout and did not match the newer production native library; this is a
concrete build mismatch, though the exit record does not identify the crash
site. The temporary app was rebuilt with matching production Java sources.
Job J‑a7a5ab7d41d7 then ran the corrected diagnostic APK
(`670e60f58d21bed5c0332093392260cb31e14ca671a9fc695329a6fdde5cb195`):
the [device log](context-fixed/context/run-1/logcat.txt) records the requested
drop, `EGL_CONTEXT_LOST (debug drop)` and an in-place rebuild; the later
[capture](context-fixed/context/run-1/idle.png) shows the Arowana scene and
FPS overlay. The [receipt](context-fixed/receipt.json) verifies the full
Aquarium APK was restored. This establishes one simulated context-loss recovery
on cast1 in the diagnostic build, not a naturally occurring driver loss or a
release FPS comparison.
The [receipt](candidate/receipt.json) verifies restoration of the
full Aquarium APK. The candidate APK SHA-256 is
`0bef3a99b6897ebb73ac85c2d240e4e88000763ea38712c74a68efad87e1b5dd`;
the requested restore is
`6470f9b71dc23b964843d341fa6f6404273a6ee9d07d3c2331b60527ef894022`.
The candidate retains the previously tested Lionfish APK's engine and replaces
its single-level CD and manifest with Arowana. Its standalone level SHA-256 is
`90b394dbfcbf34a857c8af619f1ff2b762cde2174842d2e305ea9506e5990dd8`.
Shared physical-remote delivery remains a bundle-level check. The
coordinator's scripted `check` workflow does not accept a restoration APK,
and `variant-benchmark` does not accept scripted input, so a supported owned
session that combines these is still needed. An isolated coordinator source
change is prepared in `/tmp/arowana-coordinator-work` on branch
`arowana-owned-settings`, with integration target coordinator `main`; it has
not been deployed. Python compilation and a local validation of the
[proposed device recipe](candidate-settings-recipe.json) passed (12 key edges,
8 captures). A focused rootless-container selection subsequently passed 237
tests; the ordinary capability drift audit passed while semantic reviews
remained pending. The first test image build ran out of space. A later full
candidate run was interrupted during a fresh image build to protect the nearly
full filesystem, before full-suite tests started. A later retry stopped before
tests because a concurrently changed shared image tag caused an export
collision. A further full-suite attempt on 2026-12-07 built its image and
started both test shards, but was interrupted when free host space fell to
1.1 GiB; it did not complete. Its transcript is
`/tmp/arowana-coordinator-work/docs/diagnostics/container-20261207-104712-1333077.log`.
The release, installed service and physical-device gates remain open. Do not deploy an updated bundle until its remaining shared checks pass.

`pytest -q tests/test_arowana_motion.py tests/test_swim_deform.py
tests/test_aquarium_arowana.py`: 14 passed.
