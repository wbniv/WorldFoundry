| Date | Change |
|------|--------|
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/5b071626d) | Android APKs are built in a container, and the release gate requires it |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/b61f19085) | Document grounded shader and Sea Stars Cast1 results across renderer and level guides |
| [2026-12-22](https://github.com/wbniv/WorldFoundry/commit/3f8326f66) | Add per-material Cel shading, ground all three Baseline rows and highlight Sea Stars caustics |
| [2026-12-22](https://github.com/wbniv/WorldFoundry/commit/c7abffd02) | Measure Phong CPU and GPU cost on Cast1 and fix 32-bit mailbox conversion |
| [2026-12-22](https://github.com/wbniv/WorldFoundry/commit/a217f82cf) | Add Phong shading, matched Baseline teapots and level catalogue with profiling evidence |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/0bd582818) | Blender exporter: textures packed in the .blend are written out |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/70ec10025) | Mesh mattes are drawn after the solid world: Gompa at Dusk 21 -> 27 fps |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/e124f16f8) | Baseline gets a sky: three Mesh mattes from 3 x 6 pixel textures |
| [2026-11-22](https://github.com/wbniv/WorldFoundry/commit/f4bc6d786) | Global level settings, phase 4: the docs and the starting level say the global sheet is automatic |
| [2026-10-31](https://github.com/wbniv/WorldFoundry/commit/0e4965c15) | Declare the baseline tests' build dependencies; check committed outputs are fresh |
| [2026-10-31](https://github.com/wbniv/WorldFoundry/commit/57ea118dc) | Baseline settings: two owners, Field types and Runtime settings |
| [2026-10-31](https://github.com/wbniv/WorldFoundry/commit/7203249cd) | Main cd.iff: one manifest lists its levels; rebuild the stale bundle |
| [2026-10-31](https://github.com/wbniv/WorldFoundry/commit/df39b24d5) | Baseline: add a ladder of eight Utah teapots (52 to 16 256 faces) |
| [2026-10-30](https://github.com/wbniv/WorldFoundry/commit/bf6bf9a38) | Add authored level memory configuration |
| [2026-10-06](https://github.com/wbniv/WorldFoundry/commit/dec3bf391) | Add verified baseline to the main CD at level 7 |
| [2026-10-06](https://github.com/wbniv/WorldFoundry/commit/8064c7603) | Connect baseline and planted tank to a shared runtime settings host |
| [2026-10-06](https://github.com/wbniv/WorldFoundry/commit/ef6806c23) | Implement reusable World Foundry baseline level and verification toolkit |

<!--history-meta v1
5b071626d	author	Will Norris
5b071626d	added	1
5b071626d	deleted	1
5b071626d	files	1
5b071626d	body	docker/Dockerfile.android-build (wf-android-build:local) holds the pinned SDK,\nNDK 26.2.11394342, JDK 21 and the Android Rust targets. scripts/android-gradle.sh\nruns Gradle in it, with the Gradle cache in the volume wf-gradle-cache and the\nhost's debug keystore read-only, and every caller goes through it. Each release\nAPK carries assets/wf-build-stamp.json; the gate's container-build check fails an\nAPK that host Gradle built.\n\nRemoved: the Taskfile's JAVA_HOME search and ANDROID_HOME entries, and\nandroid-sdk-install as a build dependency. TODO.md: the three lines the deferral\nhook added with the plan are taken out again.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
b61f19085	author	Will Norris
b61f19085	added	6
b61f19085	deleted	0
b61f19085	files	1
3f8326f66	author	Will Norris
3f8326f66	added	8
3f8326f66	deleted	8
3f8326f66	files	1
c7abffd02	author	Will Norris
c7abffd02	added	52
c7abffd02	deleted	0
c7abffd02	files	1
a217f82cf	author	Will Norris
a217f82cf	added	48
a217f82cf	deleted	10
a217f82cf	files	1
0bd582818	author	Will Norris
0bd582818	added	6
0bd582818	deleted	0
0bd582818	files	1
0bd582818	body	A mesh holds only its texture's file name, and textile needs a file of that\nname beside it, so a level whose textures were packed in its Blender file\ncould not be built without the loose files too. The export now writes each\npacked texture its meshes use, byte for byte. It refuses, before writing\nanything, when a different file it did not write is already there, when\ntextile cannot read the format, when two textures share a name, and when one\nwas painted on since it was packed.\n\nBaseline is the worked example: its textures are packed, and the level built\nfrom baseline.blend alone is byte-identical to the committed one.\n\ninstall.sh now links every module; its fixed list had left out three that the\nexporter imports. install-blender.sh downloads with Python where there is no\ncurl, as in the Blender image.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
70ec10025	author	Will Norris
70ec10025	added	1
70ec10025	deleted	1
70ec10025	files	1
70ec10025	body	Drawn first with no depth test, the three sky layers were blended over the\nwhole screen, including everything the world then covered. Now the matte pass\nruns after the first room's solid faces with every pixel pinned to the far\ndepth, so it lands only where the screen is still empty; translucent world\nfaces stay queued and go over it.\n\ncast1, three launches: 25.32, 27.18, 27.39 fps (21.74, 19.99, 20.97 before),\nsame CPU time and uploads. Desktop frames match. cast1 is back on the shipped\nClocks app. The Metal side is ported but not compiled (own TODO item).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
e124f16f8	author	Will Norris
e124f16f8	added	48
e124f16f8	deleted	5
e124f16f8	files	1
e124f16f8	body	Mesh mattes plan, steps 7 and 8. Baseline's background is now three nested\ndomes (Night, Day, Warm) driven by the device clock, or held at Dawn, Day,\nDusk or Night by a Time of day setting. The setting sits on a new holder\nclass, BaselineSettings (clocktime.inc plus the global settings). The sky's\nactors come after every earlier one, so no actor index moved.\n\nThe textures are as small as the engine samples cleanly. CalcVRAMuv keeps\nonly the whole part of u*(w-1), the filter blends the texels round that\ncorner, and a triangle whose three u are all 1 is wrapped back to 0; so n\ncolour stops take 3 x (n+2) pixels. 1x4 and 2x8 came out flat and dark.\ntests/test_baseline_sky.py guards the rule.\n\nDocs: a Backgrounds section in level-building, a table of sky symptoms in\nlevel-design-troubleshooting, the Matte entry of the actor reference, the\nday/night and translucency HOWTOs, and Baseline's README (the textures and\ntheir stats), scene contract and contract check.\n\nbaseline-standalone.iff also picks up b7ebf8f5d: a one-room level packs its\natlas into the permanent page.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
f4bc6d786	author	Will Norris
f4bc6d786	added	9
f4bc6d786	deleted	0
f4bc6d786	files	1
f4bc6d786	body	Will, 2026-11-22: "update docs, update starting templates". level-building.md Settings actors and the baseline README\nexplain Show framerate, the default holder levcomp adds, the opt-out, and the two edits that add a global.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQdpzaEWB9yHz5H9v3
0e4965c15	author	Will Norris
0e4965c15	added	4
0e4965c15	deleted	0
0e4965c15	files	1
0e4965c15	body	Cloning or branching and running the baseline and settings suites failed with\na bare linker error or CalledProcessError: about ten test modules link\nagainst, or run, build outputs that no checkout contains (the wf_attr_edit\nlibrary and catalog, oas2oad, cdpack, and the cooked Planted Tank catalog),\nand nothing declared them. A temporary worktree used to push this branch gave\n27 failures and errors for exactly that reason. Separately, the committed\nbaseline outputs (level bundles, settings catalogs, actor map, main cd.iff)\nhad no check that they match their inputs; the main cd.iff had been stale for\ntwo weeks unnoticed.\n\n- Taskfile: build-test-tools builds the four Rust outputs (a no-op when up to\n  date); prereq-planted-settings builds the Planted Tank catalog once;\n  test-baseline depends on both and runs the baseline and settings suites.\n- tests/conftest.py: a suite that names one of those outputs (BUILD_OUTPUTS)\n  is skipped when it is missing, with the command that produces it in the\n  reason. It finds the outputs by scanning each module, so the list cannot\n  drift from the tests, and leaves modules that cargo-build their own tools\n  alone.\n- scripts/baseline-fresh.py, task baseline:fresh: rebuild the baseline and\n  the main cd.iff in place and compare the SHA-256 of all 14 committed\n  outputs before and after. Exit 0 fresh, 1 stale (files left rebuilt, listed),\n  2 a build step failed. It rebuilds in place because the baseline's build is\n  host-only; it only judges the files it owns.\n- docs/level-building.md and the baseline README describe both.\n\nVerified: on the same sources a clean worktree with no build outputs gave 27\nfailures and errors before, and now gives 30 passed, 76 skipped, exit 0, each\nskip naming its command; task test-baseline in this tree passes 106; and the\nfreshness check was seen to fail: changing room_asset_bytes flagged exactly\nthe 8 dependent files and exited 1, and restoring it returned all 14 to\nbyte-identical with HEAD.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
57ea118dc	author	Will Norris
57ea118dc	added	27
57ea118dc	deleted	10
57ea118dc	files	1
57ea118dc	body	The baseline exported three identical settings owners (five sample fields,\nan empty section and the runtime sheets, three times) and had no settings\nwith one of every type. It now exports two, both target actors in CONFIG at\n(2, -4, 1), so Pick in 3D still shows the "Objects here" list on a device:\n\n- FieldTypes ("Field types", actor 19): 27 fields, one per case in\n  docs/plans/2026-10-29-touch-settings-examples.json, in six sections.\n  wflevels/baseline/field_types.py is the single source (a stable field id,\n  section and descriptor per example id; labels and values come from the\n  JSON). It has its own schema so Apply is not routed through the\n  runtime-options check, which refuses Apply when process globals differ.\n- RuntimeSettings ("Runtime settings", actor 20): Runtime Options (79 rows),\n  Level Memory (4) and Level Behavior (2), moved over once. Git sees the\n  sheets as renames of the old ones.\n\nRemoved from the level: SampleSettings, SampleSettings2, SampleSettings3, the\nfive-field sample sheet, the empty section and the settings-gallery preset\n(and its task). The 118-field gallery stays as a build-time fixture:\nverify.py still checks every declared descriptor type, every presentation\ncode and the OAD framing, and the generic host tests cook it.\n\nThe reviewed baseline.blend is edited in place, not regenerated:\ngenerate.py --settings-owners <blend> removes the three owners and adds the\ntwo, and refuses to run twice (build() creates the same two).\n\nFindings that shaped it, both in the plan:\n- An action key nobody registered is ignored, not an error\n  (Host::apply returns before commit or close), so the Action row ships\n  inert and is recorded as a gap. tests/baseline_owners_test.cpp shows it on\n  the cooked catalog.\n- With all 85 runtime rows authored read-only, Runtime settings would not\n  be editable. The engine lists only editable owners in the chooser and\n  registers the runtime-options consumer only for them, so the owner would\n  have vanished and Pick in 3D never appeared. One row, runtime_show_fps, is\n  authored editable; after install, sync sets every row's read-only flag from\n  the backend. This is the one deviation from the plan and needs Will's OK.\n\nThe main cd.iff and the APK are rebuilt. The validator change for the device\nchecks is a patch file in the plan folder, not applied to the coordinator\nrepo, which Will deploys.\n\nVerified on the host: 106 tests pass across the eight affected modules; the\ncatalog read-back shows two objects (25 rows through the capabilities reader,\nwhich drops Action and Spacer; 27 raw) and 85; task baseline:verify, and\ntask baseline:check 155 of 155 on two runs; the desktop session loads the\nbaseline from the main bundle as level 7, 167 of 167. Not done: device\nacceptance (needs the patch deployed); the bridge read of a runtime value\n(the desktop build has no property read operation; launch-override probes and\nthe harness sync stand in). One of the agent's seven desktop runs failed\n"native player grounded at spawn" with the evidence overwritten; it is\nunexplained. Already failing and untouched: test_object_properties\ncatalog_replacement_on_flag_only_baseline_ram, test_phase_a, test_baseline_icon\nand test_engine_smb_menu_chain_and_return.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
7203249cd	author	Will Norris
7203249cd	added	2
7203249cd	deleted	1
7203249cd	files	1
7203249cd	body	Adding a level to wfsource/source/game/cd.iff meant editing a hand-written\nlist in the Taskfile, a second copy in tests/level_menu_harness.py, and\nhard-coded names and indices in wflevels/baseline/verify.py. The copies had\ndrifted: the committed bundle held an old baseline and a stale qbert entry\n(its level was committed 2026-10-27, cd.iff on 2026-10-17), the checker\nexpected 9 TOC entries against the bundle's 10 (the UIFT font), and\ntest_identical_without_manifest[cd.iff] was failing.\n\nwflevels/main-cd.manifest is now the one list, in TOC order (position = level\nindex), with the rules for changing it: append only, because shell.fth boots\nlevel 0, the SMB flag and axe chain levels by index, and scripts and device\nchecks name an index (the baseline is 7). It reuses the level-menu manifest\ngrammar without title or prompt (this bundle has no menu).\n\n- scripts/cd_manifest.py reads and validates it (standalone files only, no\n  duplicates, printable names, files must exist).\n- scripts/build-main-cd.py packs it; `task build-cd-iff` calls it instead of\n  a hand-written cdpack command. The rebuilt bundle is byte-identical to what\n  the old command produced (SHA-256 797a5bf12b43...): the refactor changes no\n  bytes.\n- verify.py and level_menu_harness.py read the manifest; the baseline's level\n  index comes from it, not a literal 7, and verify.py now checks the UIFT\n  entry (a chunk header plus the font file).\n- tests/test_main_cd_manifest.py: the manifest is valid and ordered, the\n  loader rejects each kind of bad manifest, the committed bundle matches it,\n  the build script reproduces the committed bytes, and no hand-written copy\n  of the list reappears.\n- docs/level-building.md: "Adding a level to the main cd.iff".\n\nThe bundle is rebuilt: the baseline entry grows by 788480 bytes (the teapots)\nand the qbert entry is refreshed to its committed level.\n\nVerified: test_main_cd_manifest.py and test_level_menu.py, 44 passed; the\ndesktop session loads the baseline from the bundle as level 7, 162 of 162\nchecks. test_engine_smb_menu_chain_and_return still fails at its screenshot\nstep (the menu chain itself passes); it runs smb-menu-cd.iff and the engine,\nnot this bundle, and fails the same way twice, so it is left for its owner.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
df39b24d5	author	Will Norris
df39b24d5	added	11
df39b24d5	deleted	0
df39b24d5	files	1
df39b24d5	body	The baseline had no curved, many-face mesh to measure renderer, memory and\nload-time cost against. It now has eight Utah teapots in a row at y = 10, one\nper tessellation level (n = 1, 2, 3, 4, 6, 8, 12, 16): 52, 240, 552, 992,\n2256, 4032, 9120 and 16256 faces, 33500 in all, each with a standing label\nboard. They are visual-only platform actors in a new TEAPOTS collection,\ncreated last so actor ids 1-21 do not move (the new actors are 22-30).\n\nReference data: Newell's 32-patch Bezier teapot, vendored verbatim as\nwflevels/baseline/data/teapotCGA.bpt (source, hash and provenance in\ndata/README.md). Cross-checked against the three.js TeapotGeometry table:\nall 32 patches identical, same order. wflevels/baseline/teapot.py tessellates\nit with no Blender dependency. Every level has 64n^2 - 8n faces except n = 1,\nwhich has 52: four more triangles are collinear and are dropped.\n\nWinding needs no correction. A prototype suggested mixed patch orientation;\nan orientation pass written for it flipped zero triangles at every level, so\nit was removed. The tests check consistency and outward winding per shell,\nwith a mutation test showing the checks fail on broken winding.\n\ngenerate.py gains add_teapots() (also run by build()) and --add-teapots\n<blend>, which appends the collection to the reviewed baseline.blend without\nregenerating it and refuses to run twice.\n\nMemory: the full ladder did not fit the authored 4000000-byte room budget\n(Lmalloc out of memory loading Room 0). It needs about 6.7 MB per slot, so\nmemory-settings.json now authors room_asset_bytes = 8000000. The settings\ncatalogs and bindings carry that value; nothing else in them changed.\n\nVerified: tests/test_baseline_teapots.py (30), task baseline:verify and\ntask baseline:check (118 descriptor checks plus every structural and native\ncheck, 60 FPS on the desktop). Not done: the Pixel install is queued behind a\ncoordinator maintenance window and cast2 is unreachable (needs its Wireless\ndebugging address), so the frame rate on the devices is unmeasured. The main\ncd.iff is not rebuilt: it already drifted (qbert entry, and verify.py --bundle\nexpects 9 TOC entries, now 10); recorded in the plan.\n\nAlso adds the plan for cleaning the baseline settings down to two owners\n(Field types, the 27 sensible type x showAs cases; and Runtime settings), with\nreal cast1 captures of Pick in 3D. Plan only; nothing in it is built.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqSWpcGmU9ZTVy7HDyx
bf6bf9a38	author	Will Norris
bf6bf9a38	added	10
bf6bf9a38	deleted	1
bf6bf9a38	files	1
dec3bf391	author	Will Norris
dec3bf391	added	13
dec3bf391	deleted	4
dec3bf391	files	1
8064c7603	author	Will Norris
8064c7603	added	10
8064c7603	deleted	8
8064c7603	files	1
ef6806c23	author	Will Norris
ef6806c23	added	93
ef6806c23	deleted	0
ef6806c23	files	1
-->
