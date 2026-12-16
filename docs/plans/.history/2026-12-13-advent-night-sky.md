| Date | Change |
|------|--------|
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/dd704cfc5) | Advent night sky: 30 fps on cast1 with every sky feature on or off |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/04d119d71) | Advent 24 Buildings: a night sky that can be seen, with a proven moon phase |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/fdf4f0e97) | Add Advent night sky and live scene controls |

<!--history-meta v1
dd704cfc5	author	Will Norris
dd704cfc5	added	3
dd704cfc5	deleted	3
dd704cfc5	files	1
dd704cfc5	body	The recipe no longer carries the APK's path, which the coordinator refuses.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
04d119d71	author	Will Norris
04d119d71	added	240
04d119d71	deleted	4
04d119d71	files	1
04d119d71	body	Stars, moon and halo now stand where the wide shot and the moving camera\nsee them, clear of the haze; the moon turns with the camera so it stays\nround. The phase is checked in the zForth VM against USNO data for 2026\nto 2050 (and 2060, 2080, 2099): at most 1.96 degrees off. The nearest of\nthe 32 shapes is shown. 40 158 triangles became 35 114, and the 38 000\ncap is back. Dusk, the default, is unchanged.\n\nTwo bugs fixed on the way: from 21 December the desktop engine drew GAME\nOVER, because a lit front used its HUD mailbox 420; and closing Level\nSettings after opening it with the remote flew the camera to a door.\n\nadvent-sky-fps.py writes the cast1 recipe; it has not been run.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
fdf4f0e97	author	Will Norris
fdf4f0e97	added	152
fdf4f0e97	deleted	0
fdf4f0e97	files	1
-->
