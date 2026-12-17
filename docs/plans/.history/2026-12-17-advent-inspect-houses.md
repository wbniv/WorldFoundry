| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/a19f63564) | Advent Inspect houses: open doors count as obstacles, roofs seen from the front |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/0d6a3b65a) | Advent: Inspect houses, a way to go from house to house up close |

<!--history-meta v1
a19f63564	author	Will Norris
a19f63564	added	47
a19f63564	deleted	19
a19f63564	files	1
a19f63564	body	Day 4's right side was hidden by day 5's open door; the camera search had only\nknown the doors shut. Roof views stay within 20 degrees of straight on. A test\nholds the first. The setting's help text now fits its line. Results recorded.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
0d6a3b65a	author	Will Norris
0d6a3b65a	added	140
0d6a3b65a	deleted	0
0d6a3b65a	files	1
0d6a3b65a	body	Will: "i need a way to move between viewing the advent houses in detail for\nverification purposes", then "show roof, sides, all days, etc". A checkbox on\nthe Camera page, off by default. OK flies to a house and stays; Left and Right\nchange house, Up and Down change view (whole, door, left, right, roof), holding\nturns and zooms. Every house can be visited on any day; future doors stay shut.\n\nfind_inspect_shots.py searches the built scene for the place that sees most of\neach of the 120 views past the neighbours, and checks that no flight goes\nthrough a wall. No engine change.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
-->
