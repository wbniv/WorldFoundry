| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/5d36acbcd) | Restore TODO.md and the night sky plan that d792cd874 overwrote |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/d792cd874) | Advent night sky closed; Gompa measured at 24 houses on cast1 |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/bd0450889) | Advent: Will accepts Inspect houses, the chimney smoke and the moon; both items done |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/7054c0951) | Advent: Will approved the natural stars |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/f2fa0c289) | Advent plans: verified on the desktop engine and on cast1 |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/875033ece) | Advent 24 Buildings: both levels rebuilt, with tests and before/after pictures |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/62660b63a) | Advent stars: 30 fps on cast1 with 240 large stars, and with snow and the moving camera |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/6d502ebb2) | Advent 24 Buildings: each star twinkles on its own, five star settings, real smoke |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/dd704cfc5) | Advent night sky: 30 fps on cast1 with every sky feature on or off |
| [2026-12-16](https://github.com/wbniv/WorldFoundry/commit/04d119d71) | Advent 24 Buildings: a night sky that can be seen, with a proven moon phase |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/fdf4f0e97) | Add Advent night sky and live scene controls |

<!--history-meta v1
5d36acbcd	author	Will Norris
5d36acbcd	added	6
5d36acbcd	deleted	6
5d36acbcd	files	1
5d36acbcd	body	d792cd874 was built from files read before bd0450889 and undid its\nInspect houses and night sky closures. Both files are bd0450889's again.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
d792cd874	author	Will Norris
d792cd874	added	6
d792cd874	deleted	6
d792cd874	files	1
d792cd874	body	Will said the open look at the smoke and moon is already done. Layout 2's\nstep 6, re-run on layout 3: about 28 fps at Houses 24, under the 30 floor.\nThe cloud sea default is still Will's to pick.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
bd0450889	author	Will Norris
bd0450889	added	4
bd0450889	deleted	4
bd0450889	files	1
bd0450889	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
7054c0951	author	Will Norris
7054c0951	added	4
7054c0951	deleted	2
7054c0951	files	1
7054c0951	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
f2fa0c289	author	Will Norris
f2fa0c289	added	44
f2fa0c289	deleted	2
f2fa0c289	files	1
f2fa0c289	body	Three launches of advent-45f1e3a97.apk hold 30 fps at the defaults and at\nNight (one Night window at 29.9). Records the tests, the copper roof in motion,\nand what is known about the second key press that twice did nothing.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
875033ece	author	Will Norris
875033ece	added	42
875033ece	deleted	2
875033ece	files	1
875033ece	body	Round arches in seven pieces, paid for with the back sides of the forest trees\n(37,928 of 38,000 triangles). Copper seams run from corner to corner. New tests\nmeasure the door rings in the art, the glass of every front, the battlements,\nthe dormers, the side walls and the copper roof. Plans and README updated.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
62660b63a	author	Will Norris
62660b63a	added	18
62660b63a	deleted	4
62660b63a	files	1
62660b63a	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
6d502ebb2	author	Will Norris
6d502ebb2	added	71
6d502ebb2	deleted	0
6d502ebb2	files	1
6d502ebb2	body	Will: "the stars don't twinkle" and "the smoke is stuck".\n\n- Every star is its own actor with its own period and phase; they share six\n  small meshes. Up to 240 of them; the first 80 stand where they stood.\n- New live settings: Star count, Star size, Twinkle strength, Twinkle speed,\n  Twinkle style (Breathe or Sparkle).\n- The twinkle's defaults are stronger and quicker: down by 80% (was 32%), in\n  about 3 s (was 5 s).\n- Chimney smoke is five see-through puffs a chimney that rise, grow, drift and\n  fade, not one rigid clump that slid up and jumped back.\n- Door 18's chimney was buried under its gable; it clears the roof now.\n- advent-sky-fps.py --set stars measures the new settings on a Chromecast.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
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
