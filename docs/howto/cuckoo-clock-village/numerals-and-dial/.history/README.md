| Date | Change |
|------|--------|
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/1bcec99d4) | Dial module: the German village, Yule Lads' Cove and Marigold Plaza build their numerals with it |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/c43158b97) | Improve Yule Lads Cove settings and audit |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/7d7c89b24) | Village HOWTO: numerals and the dial sub-HOWTO with a shared dial module |

<!--history-meta v1
1bcec99d4	author	Will Norris
1bcec99d4	added	1
1bcec99d4	deleted	1
1bcec99d4	files	1
1bcec99d4	body	bavaria.py takes its Roman labels, angles, 24-hour labels and seven-segment table from\ndocs/howto/cuckoo-clock-village/numerals-and-dial/dial_numerals.py; Yule Lads' Cove's numerals.py\nre-exports the module's runes, glyphs, sizes, strokes, boxes and fit, and scene.digits draws the\nmodule's seven_segment_boxes; Marigold Plaza's compose_dial.py calls compose_numerals.\nscripts/clock_dependencies.py tracks dial_numerals for cuckoo_village and iceland_cuckoo_village,\nwith a test. Dockerfile.linux-test installs fonts-liberation (own layer); the local tag is not\nrebuilt (4 GB free, under the 8 GB line), so TODO keeps that one step.\n\nProof: WF_ROTATION_TIMER=1 build.sh in the Blender container, in a sparse worktree of HEAD,\nbefore and after:\n  cuckoo_village-standalone.iff          8b317cd964fe7c59f2cd3578531b95a3ec06889916629d7178938a7eacd5436b both\n  iceland_cuckoo_village-standalone.iff  d4793676699dd019f4ccd8a5e22b68b4a17f62992dbd79ebf248ed2edd723c43 both\nMarigold: compose_dial.py run in a one-off linux-test container with fonts-liberation installed\n(copied tree, not committed) wrote dial-face-numerals.png with SHA-256\n98efaf9286ab03c9241d3be5ceadd5c98eb515ac82d4ccb418b8a7cefff848c3, the shipped file's; the module's\ncomposite tests passed there (2 passed).\nTests (linux-test container): 94 passed, 1 skipped, 2 failed; the failures are\ntest_cuckoo_village_settings.py's oad-staleness and live-fields checks, which read the oad through\nthe catalog binary and import none of the changed modules.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
c43158b97	author	Will Norris
c43158b97	added	1
c43158b97	deleted	1
c43158b97	files	1
7d7c89b24	author	Will Norris
7d7c89b24	added	34
7d7c89b24	deleted	0
7d7c89b24	files	1
7d7c89b24	body	docs/howto/cuckoo-clock-village/numerals-and-dial.md: D1, D6's three layouts\n(24-hour rings, 24-hour runes or Roman, Roman I-XII with a cue switching at a\nfixed hour), styles, legibility, compositing numerals by script, hands.\nnumerals-and-dial/: dial_numerals.py (labels, strokes, seven-segment boxes,\nfit, ring cells, aperture, hands, pixel estimate, compositing), a worked\nexample and 15 tests that rebuild Yule Lads' Cove's and the German village's\ndial data.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
