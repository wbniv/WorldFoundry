| Date | Change |
|------|--------|
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/a39c5b0c7) | Build the Walden Ducks level and prove it in the desktop engine |

<!--history-meta v1
a39c5b0c7	author	Will Norris
a39c5b0c7	added	95
a39c5b0c7	deleted	0
a39c5b0c7	files	1
a39c5b0c7	body	A cove with one flat water face, a north shore with rushes, a wooded\nwest bank and lily pads; the black duck hen with up to 12 ducklings, the\nwood duck pair and the merganser, each driven by the verified Forth\ndirector; a wake behind each adult; five camera views; light and sky\nfrom a private copy of the shared day-night module.\n\nAdds the waldenduckssettings settings object (Time, Season, Ducklings,\nView, Paddle, Wakes) by the level-building recipe. No other engine or\nexporter change.\n\ntask test-walden-ducks-engine, rerun by me: 12 passed in 161 s; 192\npositions match the timeline in 12 runs, worst 0.0001 cm of life size;\nDucklings 0, 7 and 12 show 0, 7 and 12; the director and bindings use\n35,537 of 131,072 bytes of dictionary. A subagent built it and measured\n43 to 45 FPS in a Release build with software rendering on this PC, and\n10 to 12 FPS in Debug with ASan. Nothing has run on a device.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
