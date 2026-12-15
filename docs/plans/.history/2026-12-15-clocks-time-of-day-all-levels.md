| Date | Change |
|------|--------|
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/149dfabca) | Six clocks: Time of day for trains, pond, moon lantern, metronomes, lighthouse, mirrors |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/0b88ac0b8) | Time of day plan: Tide Harbour's evidence; take back the hook's TODO lines |
| [2026-12-15](https://github.com/wbniv/WorldFoundry/commit/8a881c1fa) | Tide Harbour: Time of day replaces Night preview; shared words and capture tool |

<!--history-meta v1
149dfabca	author	Will Norris
149dfabca	added	44
149dfabca	deleted	3
149dfabca	files	1
149dfabca	body	Their artwork was drawn unlit, so only what shines stays unlit and the two\nlights do the rest. Local is a white ambient light, which is the old picture\n(at most 0.02 % of pixels differ). Moon Lantern and Lighthouse keep their own\nlights in Local. The Moon Lantern's stone stays as bright as Local in every\nlook, because its hands are dark shadows on it.\n\nThe clocks build now rebuilds a level when its standalone wrapper, which holds\nthe memory sizes, changes. About versions 1.1.0.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
0b88ac0b8	author	Will Norris
0b88ac0b8	added	32
0b88ac0b8	deleted	0
0b88ac0b8	files	1
0b88ac0b8	body	The pre-commit hook captured five old deferrals of the Tide Harbour plan into\nTODO.md. They are not part of this work.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
8a881c1fa	author	Will Norris
8a881c1fa	added	89
8a881c1fa	deleted	0
8a881c1fa	files	1
8a881c1fa	body	Local, Dawn, Day, Dusk and Night change the sky, the lights, the windows and\nthe lanterns. The hands, the tide, the moon's phase and the calendar stay on\nreal time. Local is unchanged: 0.00 % of pixels at 10:08 and at 22:08.\n\nclock_common/time_of_day.py holds the words every clock will use, and\nscripts/capture-clock-looks.py changes the value through the level's own form\nin one running engine and compares the frames. About version 1.1.0.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
-->
