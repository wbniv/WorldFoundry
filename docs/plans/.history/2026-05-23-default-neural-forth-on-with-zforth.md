| Date | Change |
|------|--------|
| [2026-05-25](https://github.com/wbniv/WorldFoundry/commit/84418c7c2) | docs(plans): Waves B–E of status sweep — stamp/accurate-ize the rest |
| [2026-05-23](https://github.com/wbniv/WorldFoundry/commit/d074c098d) | build(neural-forth): auto-ON when WF_FORTH_ENGINE=zforth (engine + editor) |

<!--history-meta v1
84418c7c2	author	Will Norris
84418c7c2	added	1
84418c7c2	deleted	1
84418c7c2	files	1
84418c7c2	body	Every plan now carries an accurate Status (0 remaining with none). Breakdown:\n- Wave E: 28 no-status plans stamped (mostly DONE — the verify agent badly\n  under-reported completion; spot-checks corrected ~10 false-OPENs incl.\n  voice/video calling, android phase 2, blender test-matrix, debug-print-actors,\n  per-level palette, camera pullback, mm-2 level, wf-workspace-setup).\n- Wave B: 16 genuine backlog plans given accurate PARTIAL/OPEN text (the real\n  remaining work — video capture, steam SDK, lua-on, neural-forth examples,\n  asset-provider, codemagic budget, fetch-paper, …).\n- Wave C: apt-worldfoundry-org marked DONE — apt.worldfoundry.org serves HTTP 200\n  (external infra; no in-repo artifact by design).\n- Wave D: the 4 docs/qbert/plans duplicates marked DONE (features shipped).\n- runtime-long-audit → DONE (F1–F6 + pass-2; only F7 left); walker-rom-grounded\n  → ABANDONED (low-ROI, 89761d17).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
d074c098d	author	Will Norris
d074c098d	added	42
d074c098d	deleted	0
d074c098d	files	1
d074c098d	body	CMake: WF_NEURAL_FORTH migrates from option(... OFF) to\ncmake_dependent_option that defaults ON when zforth is selected, OFF\notherwise. wf_edit inherits via the wfengine static lib — no editor-\nspecific change needed.\n\nbuild_game.sh: reads WF_NEURAL_FORTH env (default 'auto' = ON when\nzforth, OFF for other engines), compiles the six neural-forth C sources\n(dictionary, tensor, autograd, fuzzy, nn, slot) and links them into\nwf_game. Verified: nf_init / nf_dispatch / nf_tensor_* / nf_fuzzy_* are\npresent in the wf_game binary.\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
-->
