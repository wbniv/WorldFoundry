| Date | Change |
|------|--------|
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/19845d5bc) | Give the Triple-axis Tourbillon a starry sky |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/08ce51f65) | Docs: sweep stale statuses and broken links in plans and top-level docs |
| [2026-11-24](https://github.com/wbniv/WorldFoundry/commit/7ed6d60c5) | Check in Aquarium and Clocks development build inputs |

<!--history-meta v1
19845d5bc	author	Will Norris
19845d5bc	added	4
19845d5bc	deleted	0
19845d5bc	files	1
19845d5bc	body	Mesh mattes replace the flat brown background with a night sky: a Milky Way,\n1,600 faint stars, 240 bright stars in 24 groups that twinkle as a function of\nthe clock, and a shooting star now and then. New live settings: Sky (Stars,\nFollow Time of day, Plain), Twinkle (Off, Real, Lively) and Shooting stars.\n\nThe brass UVs are inset one texel now that the atlas has neighbours. The\ncontainer engine build copies top-level wflevels include files again.\n\nDesktop checks pass except pixel identity under Plain (brass differs by at\nmost 8/255). cast1 before the sky: 18.4 to 18.9 fps; with it: not measured yet.\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
08ce51f65	author	Will Norris
08ce51f65	added	1
08ce51f65	deleted	1
08ce51f65	files	1
08ce51f65	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvLbCk1N6KgKCsoio
7ed6d60c5	author	Will Norris
7ed6d60c5	added	57
7ed6d60c5	deleted	0
7ed6d60c5	files	1
-->
