| Date | Change |
|------|--------|
| [2026-12-14](https://github.com/wbniv/WorldFoundry/commit/095eb2419) | Fix Yule dial helper comparison |
| [2026-12-14](https://github.com/wbniv/WorldFoundry/commit/b8bce40ff) | Correct clock day and night cue guidance |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/3fd1fbcdf) | Dial module: Roman is I-XII only, and require_cue makes the AM/PM cue a check |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/1bcec99d4) | Dial module: the German village, Yule Lads' Cove and Marigold Plaza build their numerals with it |
| [2026-12-13](https://github.com/wbniv/WorldFoundry/commit/c43158b97) | Improve Yule Lads Cove settings and audit |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/7d7c89b24) | Village HOWTO: numerals and the dial sub-HOWTO with a shared dial module |

<!--history-meta v1
095eb2419	author	Will Norris
095eb2419	added	1
095eb2419	deleted	1
095eb2419	files	1
b8bce40ff	author	Will Norris
b8bce40ff	added	4
b8bce40ff	deleted	2
b8bce40ff	files	1
3fd1fbcdf	author	Will Norris
3fd1fbcdf	added	4
3fd1fbcdf	deleted	3
3fd1fbcdf	files	1
3fd1fbcdf	body	dial_numerals.py: the public labels are labels/hour_label/rings with Roman I-XII\n(one ring all day, ROMAN_12_SIZE 0.58 m at r 1.80 m on Yule Lads' Cove's enlarged\ndial), runes and Arabic 24-hour; label_boxes, label_fit, tallest, LABEL_SIZES;\nring_cells takes one cell for Roman. require_cue(style, cue) fails loud for labels\nalone, a lit face alone and the 24-hour ring's own switch, and passes with the\naperture (which now takes an ignored minute); ARABIC_24H_IS_A_CUE (False) holds the\nopen question whether a readable 00-23 ring is the cue.\n\nYule Lads' Cove's numerals.py re-exports STYLES, SIZES, roman, label, ring, boxes\nand fit, and the level keys its 24-hour Roman ring on 'roman', so those names stay\nas a legacy shim (LEGACY_ROMAN_24) with their old behaviour until the level\nmigrates. Rebuilt in a sparse worktree of HEAD before and after, with\nWF_ROTATION_TIMER=1: Yule Lads' Cove 3b65e4ce...592be8 and the German village\n8b317cd9...d5436b both times.\n\nexample_dial.py draws every style with the aperture at 10:08 and 22:08; the\nsub-HOWTO and README follow (Roman I-XII sizes, the legacy row marked).\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ27txgGawkBNgGXnh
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
