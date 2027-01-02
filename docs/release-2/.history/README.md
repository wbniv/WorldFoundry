| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/2af4da17d) | Smooth the return to cards across viewport changes and verify mobile gallery navigation |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/9ece29187) | Ready the gallery with Ragdoll pile for publishing |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/827314f62) | Show Ember and Pepe in two live views of the same embedded study |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/9f5431c1b) | Park the PILOT language card and show the built Marigold Plaza |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/339bc71a7) | Try Soda fizz for calculated shadows and hide About sheets from both galleries |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/382fd1254) | Start the gallery's music with one click on the card, and keep the page's place |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/613d0f34b) | Give each sound-reactive demo its own piece, and Spectrum garden its own card |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/ef3fc78b7) | Play public domain music into the four sound-reactive demos of the WF 2.0 gallery |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/d4c381514) | Launch the actual Baseline starter level from both gallery cards |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/d136b967b) | Verify touch launches and card restoration at three study positions |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/7fcb2fb99) | Add ten host studies, wire live player controls and gate the two Android sessions |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/cb9cd538c) | Replace shared demo launches with a dedicated study catalog and five interactive levels |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/f337d2771) | Move the entire Demos catalog off the release page and link to the separate gallery |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/1d55c01fb) | Give playable demos and feature examples a dedicated page in the private preview |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/d850754ba) | Open WF release cards into the live browser engine and restore the grid on close |
| [2027-01-01](https://github.com/wbniv/WorldFoundry/commit/8351c17fa) | Expose task deploy-preview from the World Foundry checkout |
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/d7963586b) | Refresh the pond gallery capture and track its level and capture dependencies |
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/f7c91781d) | Keep hidden release cards in JSON and refresh debugger, Moon, editor and robot artwork |
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/6649ebb37) | Illustrate all 169 release cards and track their reviewed artwork sources |
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/dc9da0644) | Accept visible FPS counters in release artwork and keep 34 more demo captures |
| [2026-12-31](https://github.com/wbniv/WorldFoundry/commit/5d964ecc1) | Give each scripting language a release card and track artwork by source |

<!--history-meta v1
2af4da17d	author	Will Norris
2af4da17d	added	6
2af4da17d	deleted	2
2af4da17d	files	1
9ece29187	author	Will Norris
9ece29187	added	4
9ece29187	deleted	4
9ece29187	files	1
9ece29187	body	The release page shows 91 cards, not 92. Update the counts in the docs and\nhand publishing to the agent that runs the preview deploy.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
827314f62	author	Will Norris
827314f62	added	3
827314f62	deleted	3
827314f62	files	1
9f5431c1b	author	Will Norris
9f5431c1b	added	5
9f5431c1b	deleted	1
9f5431c1b	files	1
339bc71a7	author	Will Norris
339bc71a7	added	2
339bc71a7	deleted	2
339bc71a7	files	1
382fd1254	author	Will Norris
382fd1254	added	1
382fd1254	deleted	1
382fd1254	files	1
382fd1254	body	The card's click opens the audio and hands it to the level, so the piece plays\nas soon as the level appears. Closing a level no longer lets the browser\nrestore a position 110 pixels off; the page restores its own.\n\nMusopen's website terms are read and recorded: its site forbids reuse, so the\nfiles come from the Internet Archive's public domain copy.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
613d0f34b	author	Will Norris
613d0f34b	added	3
613d0f34b	deleted	3
613d0f34b	files	1
613d0f34b	body	Crab Tanks opens with Mountain King, Crab Choir with the Figaro overture,\nSignal Cathedral with The Magic Flute and Spectrum garden with Vltava. Spectrum\ngarden was only reachable from a feature card that never named it.\n\ncheck.py can now run against the deployed gallery; both checks pass there.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
ef3fc78b7	author	Will Norris
ef3fc78b7	added	6
ef3fc78b7	deleted	2
ef3fc78b7	files	1
ef3fc78b7	body	Crab Tanks, Crab Choir, Signal Cathedral and Spectrum garden now show "Play\nwith music" instead of a joystick that did nothing there. The page measures the\npiece with Homeboard's formulas and writes the same level inputs a TV would.\nThree pieces, hosted with the gallery and downloaded only when asked for.\n\nThe frame counter is off on these levels. check.py gains --music and --gpu.\nbamboo_tipper_pond's image entry is refreshed after its rebuild.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
d4c381514	author	Will Norris
d4c381514	added	1
d4c381514	deleted	1
d4c381514	files	1
d136b967b	author	Will Norris
d136b967b	added	1
d136b967b	deleted	1
d136b967b	files	1
7fcb2fb99	author	Will Norris
7fcb2fb99	added	4
7fcb2fb99	deleted	2
7fcb2fb99	files	1
cb9cd538c	author	Will Norris
cb9cd538c	added	15
cb9cd538c	deleted	2
cb9cd538c	files	1
f337d2771	author	Will Norris
f337d2771	added	2
f337d2771	deleted	2
f337d2771	files	1
1d55c01fb	author	Will Norris
1d55c01fb	added	2
1d55c01fb	deleted	0
1d55c01fb	files	1
d850754ba	author	Will Norris
d850754ba	added	20
d850754ba	deleted	0
d850754ba	files	1
8351c17fa	author	Will Norris
8351c17fa	added	9
8351c17fa	deleted	0
8351c17fa	files	1
d7963586b	author	Will Norris
d7963586b	added	11
d7963586b	deleted	1
d7963586b	files	1
f7c91781d	author	Will Norris
f7c91781d	added	4
f7c91781d	deleted	0
f7c91781d	files	1
6649ebb37	author	Will Norris
6649ebb37	added	8
6649ebb37	deleted	6
6649ebb37	files	1
dc9da0644	author	Will Norris
dc9da0644	added	1
dc9da0644	deleted	1
dc9da0644	files	1
5d964ecc1	author	Will Norris
5d964ecc1	added	16
5d964ecc1	deleted	0
5d964ecc1	files	1
-->
