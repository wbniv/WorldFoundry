| Date | Change |
|------|--------|
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/b3e3dbb22) | Yak gait study: film the Gompa caravan yak's four-leg walk in the engine |

<!--history-meta v1
b3e3dbb22	author	Will Norris
b3e3dbb22	added	113
b3e3dbb22	deleted	0
b3e3dbb22	files	1
b3e3dbb22	body	A standalone study level (wflevels/yak_gait_study/, in the manner of flag_spike):\nthe village's lead caravan yak, its own meshes and yak sheet, walks on a striped\nground in a seamless 14.4 s loop. A one-programme clockexpr director poses it with\nthe village's own timeline.yak_legs (imported, not copied) and tracks it with the\ncamera, side-on then three-quarter front; the zForth director matches the Python\nreference in the real VM (108 frames, worst 0.071 mm, 0 mismatches).\n\ncapture.py renders each frame as its own engine run with the wall clock frozen at\nthat instant (the clock follows real time and cannot be stepped), six at a time in\nthe Linux container under xvfb; ffmpeg on the host cuts an mp4 (both shots), a GIF\n(one side-on cycle) and two PNG strips into the Gompa plan's yaks/ folder.\n\nFound and recorded, not changed: a planted hoof slides about 24 cm per step (the\nhip swing covers 51 cm of the 75 cm the body walks in a stance); the desktop view\nis a fixed 60 degree field with a 1 m near plane, so the low side shot crops a\nblack band below the hooves.\n\nPlan: docs/plans/2026-12-03-yak-gait-study.md. Built from a clean worktree of HEAD.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
-->
