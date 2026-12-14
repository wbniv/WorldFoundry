| Date | Change |
|------|--------|
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/7544a9e72) | Advent: VRAM-fixed build 0752d352 on the Pixel (launch verified) |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/d6703efb7) | Advent: VRAM-fixed build 0752d352 deployed on cast1 (launch verified); tablet offline, Pixel left as is |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/e52060dd2) | Advent Depth haze: cast1 device check PASS with the VRAM-fixed APK (Off and On captures); devices restored |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/7d652ec0b) | Advent camera plan: fixed APK build stopped at the 2 GB disk floor; devices restored; Condo is the only other app capping perm at 1024 |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/9b74d54bc) | Advent: wf_args.txt keeps only the room slot, so the 2048x1920 perm page loads (the app aborted at launch on cast1) |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/3fdc4113e) | Advent camera plan: no-break spaces in the device check note |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/4dec043ca) | Advent Depth haze: cast1 device check recorded (FAIL: the eed92974f build leaves the screen at launch; cast1 restored) |
| [2026-12-05](https://github.com/wbniv/WorldFoundry/commit/2de07dbd0) | Advent: Depth haze checkbox, the camera's fog moved live through FOG_NEAR and FOG_FAR system mailboxes |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/0ed01d30c) | Advent: the camera runs on its own clock so the tour pass pans evenly; More forest candles setting; framerate on by default |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/571b5e34d) | Advent camera: a touch turn is 6 times a key (90 degrees a second), the dolly stays at 3 |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/7d84b379a) | Plan: the faster touch is in the candles APK, installed on cast1 |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/7c40cd64d) | Advent camera: a touch steer is three times as fast as a held key |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/573a149b3) | Plan: the touch-camera build measured on cast1 at 31.3 fps |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/ef369d5aa) | Advent camera: touch drag turns, pinch dollies (phase C4) |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/d059dbaf6) | Plan: the combined build (arc, steering ease, wall fix, day 13) measured on cast1 at 31.8 fps |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/5ecc58d23) | Plan: the switchable yaw is dropped (the yaw stays baked in) |
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/8cbe3f21f) | Advent camera: the close-up swings round the plaque and pushes in over the open-door hold |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/917062131) | Plan: the camera build measured on cast1 at 32.5 fps (39.4 before) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/eecbbb5c7) | Advent camera: Orbit and tour, hold-the-D-pad steering and a faint depth haze |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/e259257ba) | Plan: camera decisions recorded (all recommendations) |
| [2026-12-03](https://github.com/wbniv/WorldFoundry/commit/1cd93667f) | Plan: Advent camera motion, effects and user control; the switchable building yaw |

<!--history-meta v1
7544a9e72	author	Will Norris
7544a9e72	added	2
7544a9e72	deleted	0
7544a9e72	files	1
7544a9e72	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
d6703efb7	author	Will Norris
d6703efb7	added	2
d6703efb7	deleted	0
d6703efb7	files	1
d6703efb7	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
e52060dd2	author	Will Norris
e52060dd2	added	2
e52060dd2	deleted	0
e52060dd2	files	1
e52060dd2	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
7d652ec0b	author	Will Norris
7d652ec0b	added	3
7d652ec0b	deleted	1
7d652ec0b	files	1
7d652ec0b	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
9b74d54bc	author	Will Norris
9b74d54bc	added	10
9b74d54bc	deleted	0
9b74d54bc	files	1
9b74d54bc	body	Since b7ebf8f5d a one-room level cooks into the perm page; Advent's is 2048x1920 and its wf_args.txt\nstill capped perm at 1024x1024, so every launch hit VideoMemory's FatalError (SIGABRT on cast1, exit\nhistory J-12b06d53ac70; message reproduced on the desktop engine). Per the perm-VRAM plan an app keeps\nonly its slot. Regression test tests/test_advent_vram_args.py.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
3fdc4113e	author	Will Norris
3fdc4113e	added	1
3fdc4113e	deleted	1
3fdc4113e	files	1
3fdc4113e	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
4dec043ca	author	Will Norris
4dec043ca	added	2
4dec043ca	deleted	0
4dec043ca	files	1
4dec043ca	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
2de07dbd0	author	Will Norris
2de07dbd0	added	6
2de07dbd0	deleted	0
2de07dbd0	files	1
2de07dbd0	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
0ed01d30c	author	Will Norris
0ed01d30c	added	4
0ed01d30c	deleted	0
0ed01d30c	files	1
0ed01d30c	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
571b5e34d	author	Will Norris
571b5e34d	added	2
571b5e34d	deleted	2
571b5e34d	files	1
571b5e34d	body	Will, on the Pixel and the tablet: zoom is ok, rotate is too slow with touch.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
7d84b379a	author	Will Norris
7d84b379a	added	1
7d84b379a	deleted	1
7d84b379a	files	1
7d84b379a	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
7c40cd64d	author	Will Norris
7c40cd64d	added	2
7c40cd64d	deleted	2
7c40cd64d	files	1
7c40cd64d	body	Will on the tablet: touch works, but it requires too much motion for too little\nchange. TOUCH_GAIN = 3 multiplies the touch twins' steering rates in the reference\nmodel and the director (45 degrees and 27 m a second), and the gesture anchor\ncloses on a still finger in 0.08 s instead of 0.12 s so the camera stops sooner.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
573a149b3	author	Will Norris
573a149b3	added	1
573a149b3	deleted	1
573a149b3	files	1
573a149b3	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
ef369d5aa	author	Will Norris
ef369d5aa	added	45
ef369d5aa	deleted	2
ef369d5aa	files	1
ef369d5aa	body	A one-finger drag and a two-finger spread or pinch become four spare joystick\nbits (EJ_BUTTONB_E..H) that the Advent director reads as twins of the held D-pad\nkeys: same rates, limits and glide back, but they start at once and ease in over\n0.2 s, and never move the door focus. level_gestures.h is the pure recogniser\n(a floating stick whose anchor trails the finger), wired into the phone and\ntablet host for the Advent app only. The level outputs are not regenerated here:\nthe next Advent build carries the new director.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
d059dbaf6	author	Will Norris
d059dbaf6	added	1
d059dbaf6	deleted	1
d059dbaf6	files	1
d059dbaf6	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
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
