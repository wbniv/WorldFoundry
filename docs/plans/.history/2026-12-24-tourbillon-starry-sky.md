| Date | Change |
|------|--------|
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/43aca8f6a) | Close the tourbillon textures and starry sky: shipped, 43.5 to 50.1 fps on cast1 |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/29a11d43c) | Record the verdict on the starry sky on cast1 |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/949bdee72) | Record cast1 frame rates with the starry sky and connected rings |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/29815d72a) | Plan connected rings for the Triple-axis Tourbillon |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/53e0d59e5) | Record the starry sky on the Pixel and cast2, and the verdict |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/a7606ef9e) | Record that cast1 had no room for the pack with the starry sky |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/19845d5bc) | Give the Triple-axis Tourbillon a starry sky |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/810364edd) | Plan a starry sky for the Triple-axis Tourbillon |

<!--history-meta v1
43aca8f6a	author	Will Norris
43aca8f6a	added	16
43aca8f6a	deleted	5
43aca8f6a	files	1
43aca8f6a	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
29a11d43c	author	Will Norris
29a11d43c	added	1
29a11d43c	deleted	1
29a11d43c	files	1
29a11d43c	body	Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
949bdee72	author	Will Norris
949bdee72	added	8
949bdee72	deleted	7
949bdee72	files	1
949bdee72	body	17.94 to 18.32 fps over three launches, installed and verified by hash. No\nslower than before the rings, still under the 30 fps floor.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
29815d72a	author	Will Norris
29815d72a	added	2
29815d72a	deleted	0
29815d72a	files	1
29815d72a	body	None of the rings is mounted on the one outside it, and the outer ring passes\nthrough its side posts. The plan hangs each on pins in bearings, with a mockup.\nAlso records the one cast1 launch with the starry sky (17.53 fps).\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
53e0d59e5	author	Will Norris
53e0d59e5	added	6
53e0d59e5	deleted	2
53e0d59e5	files	1
53e0d59e5	body	Both installs are verified by installed hash. Step 9 passes on "looks good".\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
a7606ef9e	author	Will Norris
a7606ef9e	added	10
a7606ef9e	deleted	3
a7606ef9e	files	1
a7606ef9e	body	Three installs were refused with INSTALL_FAILED_INSUFFICIENT_STORAGE, so the\nsky has no cast1 frame rate. The device kept the earlier pack (hash read back).\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
19845d5bc	author	Will Norris
19845d5bc	added	127
19845d5bc	deleted	15
19845d5bc	files	1
19845d5bc	body	Mesh mattes replace the flat brown background with a night sky: a Milky Way,\n1,600 faint stars, 240 bright stars in 24 groups that twinkle as a function of\nthe clock, and a shooting star now and then. New live settings: Sky (Stars,\nFollow Time of day, Plain), Twinkle (Off, Real, Lively) and Shooting stars.\n\nThe brass UVs are inset one texel now that the atlas has neighbours. The\ncontainer engine build copies top-level wflevels include files again.\n\nDesktop checks pass except pixel identity under Plain (brass differs by at\nmost 8/255). cast1 before the sky: 18.4 to 18.9 fps; with it: not measured yet.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
810364edd	author	Will Norris
810364edd	added	164
810364edd	deleted	0
810364edd	files	1
810364edd	body	The clock has only a flat brown colour matte behind it. The plan replaces it\nwith camera-centred Mesh mattes: a gradient sphere with a Milky Way, static\nfaint stars, 24 twinkle groups and a shooting star, behind a new Sky setting.\nLive mockup and a fresh desktop capture are in the plan's bundle.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
