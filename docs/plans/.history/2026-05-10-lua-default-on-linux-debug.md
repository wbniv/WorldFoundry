| Date | Change |
|------|--------|
| [2026-05-25](https://github.com/wbniv/WorldFoundry/commit/84418c7c2) | docs(plans): Waves B–E of status sweep — stamp/accurate-ize the rest |
| [2026-05-10](https://github.com/wbniv/WorldFoundry/commit/169ff4f17) | build(lua): default Lua on in Linux debug build (debugger unblock) |

<!--history-meta v1
84418c7c2	author	Will Norris
84418c7c2	added	1
84418c7c2	deleted	1
84418c7c2	files	1
84418c7c2	body	Every plan now carries an accurate Status (0 remaining with none). Breakdown:\n- Wave E: 28 no-status plans stamped (mostly DONE — the verify agent badly\n  under-reported completion; spot-checks corrected ~10 false-OPENs incl.\n  voice/video calling, android phase 2, blender test-matrix, debug-print-actors,\n  per-level palette, camera pullback, mm-2 level, wf-workspace-setup).\n- Wave B: 16 genuine backlog plans given accurate PARTIAL/OPEN text (the real\n  remaining work — video capture, steam SDK, lua-on, neural-forth examples,\n  asset-provider, codemagic budget, fetch-paper, …).\n- Wave C: apt-worldfoundry-org marked DONE — apt.worldfoundry.org serves HTTP 200\n  (external infra; no in-repo artifact by design).\n- Wave D: the 4 docs/qbert/plans duplicates marked DONE (features shipped).\n- runtime-long-audit → DONE (F1–F6 + pass-2; only F7 left); walker-rom-grounded\n  → ABANDONED (low-ROI, 89761d17).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
169ff4f17	author	Will Norris
169ff4f17	added	217
169ff4f17	deleted	0
169ff4f17	files	1
169ff4f17	body	The canonical Linux dev build (task build → engine/build_game.sh)\nwas explicitly disabling Lua via the Taskfile env override\n(WF_LUA_ENGINE: none). build_game.sh:81 already defaults to lua54\nwhen unset, so removing the override lets the default through.\n\nThis unblocks the LUA ENGINE → Lua remote step debugger TODO:\nMobDebug needs a Lua host to bind to, and dev builds are the only\nplace the debugger will ever run (mobile/console builds keep Lua\noff via the CMakeLists.txt:28 Android/iOS override).\n\nWF_LUA_ENGINE=none task build still wins, preserving the\n"all engines optional" principle.\n\nPhased plan in docs/plans/2026-05-10-lua-default-on-linux-debug.md\ncovers Phase A (this commit), Phase B (vendor MobDebug+LuaSocket,\ninstall debug hook), Phase C (VS Code launch config + smoke test).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
-->
