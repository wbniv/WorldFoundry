| Date | Change |
|------|--------|
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/d61065532) | Night halo plan: cast1 restored to its previous Clocks APK and read back |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/10cc252ad) | Loading screens: the screensaver preview draws none either; device results in the plan |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/f26219a5a) | Plan: the Night halo for every level, and no loading screen in a screensaver |

<!--history-meta v1
d61065532	author	Will Norris
d61065532	added	1
d61065532	deleted	1
d61065532	files	1
d61065532	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
10cc252ad	author	Will Norris
10cc252ad	added	45
10cc252ad	deleted	12
10cc252ad	files	1
10cc252ad	body	The first version tested DreamService alone, and the preview activity (what\nscreensaver-show starts) is an ordinary activity that still drew the loading screen.\nTankPlayer.setScreensaver(true) is now called by ScreensaverPreviewActivity.\n\nOn cast1 with the new Clocks APK: the app draws the loading screen (Minute Machine);\nthe preview activity logs loading start and presented with no artwork drawn. Not seen\non a device: the halo's look (check and record jobs start after the loading screen),\nthe system Dream, the Aquarium APK, the Pixel.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
f26219a5a	author	Will Norris
f26219a5a	added	116
f26219a5a	deleted	0
f26219a5a	files	1
f26219a5a	body	Covers 50a359937: the default indicator, the screensaver rule, diagrams, a mock-up of\nthe halo over three levels' art, and the device checks still to run (steps 3 to 6).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
-->
