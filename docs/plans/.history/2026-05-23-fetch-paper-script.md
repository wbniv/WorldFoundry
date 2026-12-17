| Date | Change |
|------|--------|
| [2026-05-25](https://github.com/wbniv/WorldFoundry/commit/84418c7c2) | docs(plans): Waves B–E of status sweep — stamp/accurate-ize the rest |
| [2026-05-23](https://github.com/wbniv/WorldFoundry/commit/1625ce115) | docs(plans): add reprint-request emails for 4 remaining paywalled papers |
| [2026-05-23](https://github.com/wbniv/WorldFoundry/commit/acfe25b2b) | feat(papers): rows 5+9-12 in fetch-paper.py; ILL+email drafts for 4 paywalled papers |
| [2026-05-23](https://github.com/wbniv/WorldFoundry/commit/fe55ab9b8) | feat(scripts): add fetch-paper.py — row #1 Unpaywall + input normalisation |

<!--history-meta v1
84418c7c2	author	Will Norris
84418c7c2	added	2
84418c7c2	deleted	0
84418c7c2	files	1
84418c7c2	body	Every plan now carries an accurate Status (0 remaining with none). Breakdown:\n- Wave E: 28 no-status plans stamped (mostly DONE — the verify agent badly\n  under-reported completion; spot-checks corrected ~10 false-OPENs incl.\n  voice/video calling, android phase 2, blender test-matrix, debug-print-actors,\n  per-level palette, camera pullback, mm-2 level, wf-workspace-setup).\n- Wave B: 16 genuine backlog plans given accurate PARTIAL/OPEN text (the real\n  remaining work — video capture, steam SDK, lua-on, neural-forth examples,\n  asset-provider, codemagic budget, fetch-paper, …).\n- Wave C: apt-worldfoundry-org marked DONE — apt.worldfoundry.org serves HTTP 200\n  (external infra; no in-repo artifact by design).\n- Wave D: the 4 docs/qbert/plans duplicates marked DONE (features shipped).\n- runtime-long-audit → DONE (F1–F6 + pass-2; only F7 left); walker-rom-grounded\n  → ABANDONED (low-ROI, 89761d17).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
1625ce115	author	Will Norris
1625ce115	added	130
1625ce115	deleted	0
1625ce115	files	1
1625ce115	body	Author status research: Sugeno died Aug 2023 (so Takagi 1985 has no living\nknown contact); Jang is at NTU Taiwan (not NTHU). Emails written for:\n- Jang 1993 → jang@csie.ntu.edu.tw (verify on NTU CSIE page)\n- Takagi 1985 → Tomohiro Takagi (address TBD; ILL fallback)\n- Zadeh 1965 → eecsoffice@eecs.berkeley.edu (BISC/EECS archives)\n- Mamdani 1975 → archives@qmul.ac.uk (QMUL Archives)\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
acfe25b2b	author	Will Norris
acfe25b2b	added	81
acfe25b2b	deleted	0
acfe25b2b	files	1
acfe25b2b	body	Row 5 (CORE): DOI-query with Jaccard title filter (threshold 0.5) to exclude\nmis-tagged records. CORE CDN dead (404/403) for all 4 old papers.\nRows 9-10: Google .edu + ResearchGate search URL emit.\nRows 11-12: ILL request + author email drafts in docs/papers/.drafts/.\nDeceased-author note for Zadeh + Mamdani drafts.\n\nVerified: all 4 remaining papers (Zadeh 1965, Mamdani 1975, Takagi 1985,\nJang 1993) return MISS on rows 1-5; drafts ready for manual send.\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
fe55ab9b8	author	Will Norris
fe55ab9b8	added	128
fe55ab9b8	deleted	0
fe55ab9b8	files	1
fe55ab9b8	body	Iteration 1 of the closed-access paper acquisition script.\nResolves DOI / arXiv ID / quoted title → canonical metadata via Crossref,\nthen queries Unpaywall for an OA PDF URL, validates and saves to docs/papers/,\nand auto-updates the README tables. --no-write flag for dry runs; --batch for\nmultiple papers.\n\nVerification results recorded in the plan: Unpaywall has neither Kosko 1986\n(author-hosted, not indexed) nor Zadeh 1965 (Elsevier paywall). Script machinery\ncorrect; row #2 (OpenAlex) needed next.\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
-->
