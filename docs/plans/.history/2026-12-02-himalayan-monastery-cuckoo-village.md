| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/e920ea8a8) | Cloudgate Gompa: rebuild with the planted-hoof walk and repack WF Clocks; plans record the gait research and results |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/b3e3dbb22) | Yak gait study: film the Gompa caravan yak's four-leg walk in the engine |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/8faa3d1c8) | Gompa: repack the bundle with independent yak legs; plan results and cast1 cost |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/557dc24af) | Gompa plan: close second yak shot, fur volume, the V fix, cast1 cost |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/c8be43f76) | Gompa: the hour call pushes the camera in on the stable yak |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/1c90546c3) | Gompa plan: the yaks as the stars, before and after, cast1 numbers |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/f3c06f116) | Monastery plan: cast2 deploy deferred by Will |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/363ba602d) | Gompa plan: third pass results, cast1 gate 2, Pixel deployed |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/1646201ca) | Cloudgate Gompa: second-pass plan results, cast1 gate 2 PASS (59.9 fps), HOWTO pitfalls |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/216486fb1) | Monastery plan: record packaging and device results; HOWTO known gap note |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/a4caad986) | Build Cloudgate Gompa, the Himalayan monastery cuckoo village (first release) |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/fbda83bd3) | Monastery plan: record Will's answers; add snow setting and realistic-version TODO |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/6cfbb64dd) | Spike: prayer flags are cheap as one deformed mesh per string |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/ec3a0760b) | Monastery plan: a mix of rectangular prayer flags and triangular pennants |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/961e510f2) | Monastery plan: the camera plan, floating laps and timed event shots |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/0d271d1b8) | Monastery plan: yaks all the time, and the full animation list |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/6a120c8b3) | Plan the Cloudgate Gompa cuckoo village (Himalayan monastery) |

<!--history-meta v1
e920ea8a8	author	Will Norris
e920ea8a8	added	9
e920ea8a8	deleted	3
e920ea8a8	files	1
e920ea8a8	body	The study plan's new "Planted hooves" section gives the data (Tijssen et al. 2021\ncattle kinematics, MSU footfall order, swing-time reviews), the chosen duty factor\n0.75 and 0.70 m stride with the rejected alternatives, and every verification step\nwith its output. The Gompa plan records the fix under the gait study's finding.\nOnly the director changed in monastery_village.lev; the bundle's other levels are\nbyte-identical.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
b3e3dbb22	author	Will Norris
b3e3dbb22	added	14
b3e3dbb22	deleted	0
b3e3dbb22	files	1
b3e3dbb22	body	A standalone study level (wflevels/yak_gait_study/, in the manner of flag_spike):\nthe village's lead caravan yak, its own meshes and yak sheet, walks on a striped\nground in a seamless 14.4 s loop. A one-programme clockexpr director poses it with\nthe village's own timeline.yak_legs (imported, not copied) and tracks it with the\ncamera, side-on then three-quarter front; the zForth director matches the Python\nreference in the real VM (108 frames, worst 0.071 mm, 0 mismatches).\n\ncapture.py renders each frame as its own engine run with the wall clock frozen at\nthat instant (the clock follows real time and cannot be stepped), six at a time in\nthe Linux container under xvfb; ffmpeg on the host cuts an mp4 (both shots), a GIF\n(one side-on cycle) and two PNG strips into the Gompa plan's yaks/ folder.\n\nFound and recorded, not changed: a planted hoof slides about 24 cm per step (the\nhip swing covers 51 cm of the 75 cm the body walks in a stance); the desktop view\nis a fixed 60 degree field with a 1 m near plane, so the low side shot crops a\nblack band below the hooves.\n\nPlan: docs/plans/2026-12-03-yak-gait-study.md. Built from a clean worktree of HEAD.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
8faa3d1c8	author	Will Norris
8faa3d1c8	added	22
8faa3d1c8	deleted	0
8faa3d1c8	files	1
8faa3d1c8	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
557dc24af	author	Will Norris
557dc24af	added	33
557dc24af	deleted	0
557dc24af	files	1
557dc24af	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
c8be43f76	author	Will Norris
c8be43f76	added	10
c8be43f76	deleted	0
c8be43f76	files	1
c8be43f76	body	The camera dollies from the front view to a raised shot over the courtyard\nwhile the yak calls, then eases back before the show ends (11 s in, 11 s out).\nThe yak shot joins the clearance check.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
1c90546c3	author	Will Norris
1c90546c3	added	35
1c90546c3	deleted	0
1c90546c3	files	1
f3c06f116	author	Will Norris
f3c06f116	added	4
f3c06f116	deleted	0
f3c06f116	files	1
f3c06f116	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
363ba602d	author	Will Norris
363ba602d	added	21
363ba602d	deleted	3
363ba602d	files	1
363ba602d	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
1646201ca	author	Will Norris
1646201ca	added	53
1646201ca	deleted	24
1646201ca	files	1
1646201ca	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
216486fb1	author	Will Norris
216486fb1	added	9
216486fb1	deleted	0
216486fb1	files	1
216486fb1	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
a4caad986	author	Will Norris
a4caad986	added	26
a4caad986	deleted	1
a4caad986	files	1
a4caad986	body	wflevels/monastery_village/: terraced village, switchback stair, cliff monastery with a gate-tower dial, flag strings\n(engine fin deformer), long horns, masked dancers, drummer, hour yak and herd, snow with a Winter months/On/Off\nsetting, skydome from a Codex panorama, Journey with quarter shots. One clockexpr programme is both the reference model\nand the zForth director (3629 frames in the real VM, worst 0.64 mm). MonasterySettings registered after\nLanternBridgeSettings. Open items (sound, doors, caravan, gate 2 device measurement) are in the plan's Built section.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
fbda83bd3	author	Will Norris
fbda83bd3	added	9
fbda83bd3	deleted	5
fbda83bd3	files	1
fbda83bd3	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
6cfbb64dd	author	Will Norris
6cfbb64dd	added	3
6cfbb64dd	deleted	3
6cfbb64dd	files	1
6cfbb64dd	body	Measured on cast1: coarse fin-deformed strings add about 0.3 ms CPU for\n240 flags; one actor per flag adds about 10 ms.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
ec3a0760b	author	Will Norris
ec3a0760b	added	2
ec3a0760b	deleted	0
ec3a0760b	files	1
ec3a0760b	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
961e510f2	author	Will Norris
961e510f2	added	34
961e510f2	deleted	2
961e510f2	files	1
961e510f2	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
0d271d1b8	author	Will Norris
0d271d1b8	added	36
0d271d1b8	deleted	11
0d271d1b8	files	1
0d271d1b8	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
6a120c8b3	author	Will Norris
6a120c8b3	added	182
6a120c8b3	deleted	0
6a120c8b3	files	1
6a120c8b3	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
-->
