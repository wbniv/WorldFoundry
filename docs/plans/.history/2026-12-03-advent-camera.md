| Date | Change |
|------|--------|
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/5ecc58d23) | Plan: the switchable yaw is dropped (the yaw stays baked in) |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/8cbe3f21f) | Advent camera: the close-up swings round the plaque and pushes in over the open-door hold |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/917062131) | Plan: the camera build measured on cast1 at 32.5 fps (39.4 before) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/eecbbb5c7) | Advent camera: Orbit and tour, hold-the-D-pad steering and a faint depth haze |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/e259257ba) | Plan: camera decisions recorded (all recommendations) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/1cd93667f) | Plan: Advent camera motion, effects and user control; the switchable building yaw |

<!--history-meta v1
5ecc58d23	author	Will Norris
5ecc58d23	added	1
5ecc58d23	deleted	1
5ecc58d23	files	1
5ecc58d23	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
8cbe3f21f	author	Will Norris
8cbe3f21f	added	1
8cbe3f21f	deleted	1
8cbe3f21f	files	1
8cbe3f21f	body	Over the hold the eye swings +-12 degrees round the plaque and pushes in 12 %, eased at both ends so it joins the fly-in and the\nfly-out without a jump; the app flies out from where the arc had got to, and the Dream rests at the arc's end through its\nfly-out. Off when Camera motion is Still. The director matches the reference over 31 000 frames of the zForth VM; two new unit\ntests pin the continuity. The previous build (eased steering and the side-wall fix) measured 32.0 fps on cast1.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
917062131	author	Will Norris
917062131	added	1
917062131	deleted	1
917062131	files	1
917062131	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
eecbbb5c7	author	Will Norris
eecbbb5c7	added	1
eecbbb5c7	deleted	1
eecbbb5c7	files	1
eecbbb5c7	body	The wide shot now orbits the village (+-30 degrees over 72 s) instead of sliding 8 m, with a low tour pass along the front\nshelf every 90 s (in the Dream always, in the app after 60 s idle); holding a direction for 0.5 s turns or dollies the camera\nwithin limits and it glides back 4 s after release. New live settings: Camera motion (Still, Drift, Orbit, Orbit and tour) and\nCamera control. The generated director matches timeline.py over 31 000 frames of the zForth VM. A faint haze is set at build\ntime (the engine has no runtime fog write). The VM harness's property@ stub now uses mailboxes 1000+N, clear of the\ndirector's own cells, and the steering cells moved clear of the plaque-centre table.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
e259257ba	author	Will Norris
e259257ba	added	6
e259257ba	deleted	6
e259257ba	files	1
e259257ba	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
1cd93667f	author	Will Norris
1cd93667f	added	77
1cd93667f	deleted	0
1cd93667f	files	1
1cd93667f	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
-->
