| Date | Change |
|------|--------|
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/382fd1254) | Start the gallery's music with one click on the card, and keep the page's place |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/613d0f34b) | Give each sound-reactive demo its own piece, and Spectrum garden its own card |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/ef3fc78b7) | Play public domain music into the four sound-reactive demos of the WF 2.0 gallery |
| [2027-01-02](https://github.com/wbniv/WorldFoundry/commit/52fec5b8d) | Plan music for the sound-reactive demos in the WF 2.0 gallery, with a working browser prototype |

<!--history-meta v1
382fd1254	author	Will Norris
382fd1254	added	7
382fd1254	deleted	4
382fd1254	files	1
382fd1254	body	The card's click opens the audio and hands it to the level, so the piece plays\nas soon as the level appears. Closing a level no longer lets the browser\nrestore a position 110 pixels off; the page restores its own.\n\nMusopen's website terms are read and recorded: its site forbids reuse, so the\nfiles come from the Internet Archive's public domain copy.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
613d0f34b	author	Will Norris
613d0f34b	added	20
613d0f34b	deleted	5
613d0f34b	files	1
613d0f34b	body	Crab Tanks opens with Mountain King, Crab Choir with the Figaro overture,\nSignal Cathedral with The Magic Flute and Spectrum garden with Vltava. Spectrum\ngarden was only reachable from a feature card that never named it.\n\ncheck.py can now run against the deployed gallery; both checks pass there.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
ef3fc78b7	author	Will Norris
ef3fc78b7	added	83
ef3fc78b7	deleted	24
ef3fc78b7	files	1
ef3fc78b7	body	Crab Tanks, Crab Choir, Signal Cathedral and Spectrum garden now show "Play\nwith music" instead of a joystick that did nothing there. The page measures the\npiece with Homeboard's formulas and writes the same level inputs a TV would.\nThree pieces, hosted with the gallery and downloaded only when asked for.\n\nThe frame counter is off on these levels. check.py gains --music and --gpu.\nbamboo_tipper_pond's image entry is refreshed after its rebuild.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
52fec5b8d	author	Will Norris
52fec5b8d	added	158
52fec5b8d	deleted	0
52fec5b8d	files	1
52fec5b8d	body	Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPvBDrRFhhj8ZVgcfm
-->
