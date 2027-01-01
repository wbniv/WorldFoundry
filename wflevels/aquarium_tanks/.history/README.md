| Date | Change |
|------|--------|
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/97e0a9ce0) | Document mailboxes in JavaScript, a build without the font, and varied plants |
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/5b071626d) | Android APKs are built in a container, and the release gate requires it |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/bd5b0b458) | Docs: check plan statuses, TODO.md and long guides against the code |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/85370c3dd) | Docs: sweep TODO.md, HOWTOs and level READMEs against the current tree |
| [2026-11-22](https://github.com/wbniv/WorldFoundry/commit/778008db4) | Retire the standalone Aquarium app: drop the android/app aquarium flavor and what hung off it |
| [2026-10-05](https://github.com/wbniv/WorldFoundry/commit/1feaf974f) | Implement single-mesh lionfish rig and suction feeding |
| [2026-10-04](https://github.com/wbniv/WorldFoundry/commit/8d165c7c7) | Record plant atlas resolution profiles and retain 256 default |
| [2026-10-04](https://github.com/wbniv/WorldFoundry/commit/e45a7ac18) | Reconcile plant docs with implemented runtime and final texture measurements |
| [2026-10-04](https://github.com/wbniv/WorldFoundry/commit/0aa37847d) | Add seeded growing plant tank, settings and leaf textures |
| [2026-10-02](https://github.com/wbniv/WorldFoundry/commit/9cef6dded) | Integrate aquarium tanks, feeding, and flowing betta fins |

<!--history-meta v1
97e0a9ce0	author	Will Norris
97e0a9ce0	added	9
97e0a9ce0	deleted	0
97e0a9ce0	files	1
97e0a9ce0	body	Written ahead of the code on this branch, for the tank on the unlock\npage of the TM.30 assistant and the two other betta tanks.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqRMVFiTqSLP43c4ZSn
5b071626d	author	Will Norris
5b071626d	added	1
5b071626d	deleted	2
5b071626d	files	1
5b071626d	body	docker/Dockerfile.android-build (wf-android-build:local) holds the pinned SDK,\nNDK 26.2.11394342, JDK 21 and the Android Rust targets. scripts/android-gradle.sh\nruns Gradle in it, with the Gradle cache in the volume wf-gradle-cache and the\nhost's debug keystore read-only, and every caller goes through it. Each release\nAPK carries assets/wf-build-stamp.json; the gate's container-build check fails an\nAPK that host Gradle built.\n\nRemoved: the Taskfile's JAVA_HOME search and ANDROID_HOME entries, and\nandroid-sdk-install as a build dependency. TODO.md: the three lines the deferral\nhook added with the plan are taken out again.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
bd5b0b458	author	Will Norris
bd5b0b458	added	1
bd5b0b458	deleted	1
bd5b0b458	files	1
bd5b0b458	body	Reads the text rather than only links: 35 plan status lines, TODO.md items\n(7 done, 27 updated, 20 duplicate Inbox lines removed), the HOWTOs and the\nlonger guides, and six plan index rows.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
85370c3dd	author	Will Norris
85370c3dd	added	1
85370c3dd	deleted	1
85370c3dd	files	1
85370c3dd	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
778008db4	author	Will Norris
778008db4	added	1
778008db4	deleted	1
778008db4	files	1
778008db4	body	Will, 2026-11-22: one Aquarium APK, the combined app. The flavor org.worldfoundry.wf_game.aquarium, its\nsrc dir (res, manifest, assets), build-apk-diagnostic, the chromecast-aquarium alias and the aquarium\nmenu dependency of build-apk are removed. wf_args.txt moves to wflevels/aquarium-wf_args.txt (13\nconsumers repointed) and the phone-pad layout to wfsource/source/hal/phonepad/aquarium-layout.json.\nEleven device scripts are archived as .txt under docs/reference/device-harnesses (four were duplicates\nof existing copies). tests/test_aquarium_android.py now guards the remaining flavors and that the old\none stays gone. The same 10 tests fail as on the untouched tip; none is new. Plan:\ndocs/plans/2026-11-22-one-aquarium-apk.md.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQdpzaEWB9yHz5H9v3
1feaf974f	author	Will Norris
1feaf974f	added	51
1feaf974f	deleted	1
1feaf974f	files	1
1feaf974f	body	Add selective native fin/jaw deformation, shared 256px texture maps and stable\nper-fish palettes. Preserve translucent batching across palette changes and\nintegrate transient suction, swept mouth capture and intraoral transport.\n\nInclude rebuilt Aquarium assets, the updated A3 poster, documented engine\napproval and permission rule, and baseline/final profiles on both Chromecasts.\nFix the separately approved debug-bridge command initialization and bounds.\n\nValidation: 57 tests passed; native feeding checks and all eight selector,\nBack-to-menu and Home/resume checks passed on both Chromecasts. Final normal\nAPK restored and verified on both devices. Cast1 retains about 30 FPS; cast2\nruns about 40 FPS versus 60 in the controlled baseline, as reported.
8d165c7c7	author	Will Norris
8d165c7c7	added	15
8d165c7c7	deleted	0
8d165c7c7	files	1
e45a7ac18	author	Will Norris
e45a7ac18	added	12
e45a7ac18	deleted	6
e45a7ac18	files	1
0aa37847d	author	Will Norris
0aa37847d	added	8
0aa37847d	deleted	0
0aa37847d	files	1
9cef6dded	author	Will Norris
9cef6dded	added	38
9cef6dded	deleted	0
9cef6dded	files	1
9cef6dded	body	Package the seven-tank selector with tiger-barb schooling, the new tank assets, lionfish goldfish feeding, and the optimized opaque betta fin rig. Preserve the Asian Arowana tank.\n\nMake short Back return from a selected level to its selector; Back on the selector exits. Update pairing help and retain verified desktop/device captures, profiling comparisons, and the runtime-mesh A3 betta poster.\n\nValidation: 172 aquarium, renderer, feeding, and menu regression tests passed; one skipped. The texture RGBA test passed. Desktop and Chromecast selection/Back/resume checks and fin-motion captures passed; installed release hashes were verified.
-->
