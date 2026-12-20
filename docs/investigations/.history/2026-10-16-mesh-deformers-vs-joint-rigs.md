| Date | Change |
|------|--------|
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/04a28f05c) | Complete cast1 seahorse close-view baselines and population graph |
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/7e8ac5dbf) | Measure cast1 seahorse population baseline |
| [2026-10-16](https://github.com/wbniv/WorldFoundry/commit/25a57d734) | Use Blender face normals throughout engine and assets |
| [2026-10-16](https://github.com/wbniv/WorldFoundry/commit/f394d62f0) | Document stale face normals under deformation; DFRM updates them |
| [2026-10-16](https://github.com/wbniv/WorldFoundry/commit/2dbebee64) | Compare mesh deformers with joint rigs for animated meshes |

<!--history-meta v1
04a28f05c	author	Will Norris
04a28f05c	added	17
04a28f05c	deleted	1
04a28f05c	files	1
7e8ac5dbf	author	Will Norris
7e8ac5dbf	added	39
7e8ac5dbf	deleted	10
7e8ac5dbf	files	1
25a57d734	author	Will Norris
25a57d734	added	10
25a57d734	deleted	2
25a57d734	files	1
25a57d734	body	Remove exporter hand reversal, migrate tracked IFF payloads from explicit per-model decisions, fix mixed fin shells and direct geometry, and update authoring guides and current documentation.\n\nValidate exact migrated bytes, saved Blender scenes, DFRM parity, desktop GL guards and both Android ARM builds. Device and Metal rendering remain pending; known validation gaps are recorded with the evidence.
f394d62f0	author	Will Norris
f394d62f0	added	38
f394d62f0	deleted	2
f394d62f0	files	1
f394d62f0	body	Face normals are computed once at load (rendobj3.cc:286) and drive the\nsoftware back-face cull and flat lighting, so a deformer that only moves\nvertices culls and lights with rest-pose normals. A coiled seahorse tail\nwould show holes. The plan's DFRM evaluator now rotates each deformed\nface's rest normal by its sample frame, with a test; the five existing\ndeformers keep stale normals as a deferred follow-up. The investigation\nexplains how culling works, why GPU skinning collides with the static\npath, and the ways out; it also corrects a citation to the real cull\nloop (static_mesh.cc:773-809).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
2dbebee64	author	Will Norris
2dbebee64	added	141
2dbebee64	deleted	0
2dbebee64	files	1
2dbebee64	body	Investigation for Will: the DFRM generic deformer being built in the\nseahorse Phase 1 versus a skeleton with skinning, clips, IK and sockets.\nCovers the shared pose stage, per-animal fit, Chromecast costs (Mali-G31,\nGLES 3.2; CPU streaming dominates; GPU skinning obstacles), reuse of the\ncompiled-in but unused Jolt skeleton module, and a recommendation: keep\nPhase 1, run a joint-rig spike before Deformer phase 2.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
-->
