| Date | Change |
|------|--------|
| [2026-05-25](https://github.com/wbniv/WorldFoundry/commit/84418c7c2) | docs(plans): Waves B–E of status sweep — stamp/accurate-ize the rest |
| [2026-05-19](https://github.com/wbniv/WorldFoundry/commit/4fdc6e3b6) | docs(bridge): push DAP Phase C re-eval 2026-05-05 → 2026-05-26 |
| [2026-05-11](https://github.com/wbniv/WorldFoundry/commit/865c71334) | docs(qbert): switch arcade name to Q✱bert (U+2731), add death-anim plan + arcade capture |
| [2026-05-05](https://github.com/wbniv/WorldFoundry/commit/74008c548) | chore: accumulated session work — docs, qbert scripts, engine tweaks |
| [2026-05-04](https://github.com/wbniv/WorldFoundry/commit/cc6b518e4) | docs: add 2026-05-05 re-evaluation TODO for Phase C deferral |
| [2026-05-03](https://github.com/wbniv/WorldFoundry/commit/08f0c87d8) | feat(debug-bridge): Phase B2 — reload_script (zForth hot-swap) |
| [2026-05-03](https://github.com/wbniv/WorldFoundry/commit/0b8ec36c9) | feat(debug-bridge): Phase B1 — set_shader (GLSL hot-reload) |
| [2026-05-03](https://github.com/wbniv/WorldFoundry/commit/cac7c9a8f) | docs: add plan for debug-bridge gap features (set_mailbox, inject_input, set_shader, reload_script, breakpoints) |

<!--history-meta v1
84418c7c2	author	Will Norris
84418c7c2	added	1
84418c7c2	deleted	1
84418c7c2	files	1
84418c7c2	body	Every plan now carries an accurate Status (0 remaining with none). Breakdown:\n- Wave E: 28 no-status plans stamped (mostly DONE — the verify agent badly\n  under-reported completion; spot-checks corrected ~10 false-OPENs incl.\n  voice/video calling, android phase 2, blender test-matrix, debug-print-actors,\n  per-level palette, camera pullback, mm-2 level, wf-workspace-setup).\n- Wave B: 16 genuine backlog plans given accurate PARTIAL/OPEN text (the real\n  remaining work — video capture, steam SDK, lua-on, neural-forth examples,\n  asset-provider, codemagic budget, fetch-paper, …).\n- Wave C: apt-worldfoundry-org marked DONE — apt.worldfoundry.org serves HTTP 200\n  (external infra; no in-repo artifact by design).\n- Wave D: the 4 docs/qbert/plans duplicates marked DONE (features shipped).\n- runtime-long-audit → DONE (F1–F6 + pass-2; only F7 left); walker-rom-grounded\n  → ABANDONED (low-ROI, 89761d17).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
4fdc6e3b6	author	Will Norris
4fdc6e3b6	added	1
4fdc6e3b6	deleted	1
4fdc6e3b6	files	1
4fdc6e3b6	body	Re-eval done 2026-05-19: keep deferred. Recent debugging pain was all\nC++ (snowgoons rendobj3 overread, the && short-circuit bug), not\nscript-level, so the "script bug >1h without a debugger" gate hasn't\nfired. Logged the outcome in the plan's Status block.\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
865c71334	author	Will Norris
865c71334	added	3
865c71334	deleted	3
865c71334	files	1
865c71334	body	Sweep replaces ASCII `Q*bert` with `Q✱bert` (U+2731 HEAVY ASTERISK) across\ndocs/, TODO.md, and wf-status.md. ASCII `*` is a CommonMark emphasis delimiter\nthat supports intraword emphasis; two `Q*bert` occurrences in the same document\npair into an italic span, breaking subsequent rendering. URLs that point at\n`https://en.wikipedia.org/wiki/Q*bert` keep ASCII `*` (real Wikipedia path).\n\nAdds plan + arcade-faithful curse-bubble reference for the player death\nanimation work: a MAME capture script that drives demo-mode death, a 30-fps\nPNG extract of the curse-bubble frame, and a plan that bundles tumble + splat\n+ curse bubble into one self-contained 30-tick state-machine change.\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
74008c548	author	Will Norris
74008c548	added	1
74008c548	deleted	1
74008c548	files	1
74008c548	body	docs: new plans and investigations (qbert palette, round-clear, fall/lives,\n  cube-palette, camera-path revival, qbert-autopilot, zforth-coroutines);\n  updated level-building.md, level-design-troubleshooting.md, scripting-languages.md;\n  reference screenshots for per-round palette; session transcripts\n\nscripts/research/mame/qbert_palette_capture.lua: fix nil palette_dev —\n  emu.register_start is deprecated and fires before devices are ready;\n  moved DIP set + device lookup to frame 1 inside register_frame_done\n\nwflevels/qbert_practice/blender_create_qbert.py: apex respawn signal (mb[426])\n  replacing broken INDEXOF_X/Y/Z director writes\n\nengine/stubs/zfconf.h: dict size bump\nwfsource/source/mailbox/mailbox.inc: global mailbox range cap 0..998\nwfsource/source/gfx/gl/display.cc, main.cc: display/startup tweaks\nwflevels/marble-madness/*.iff, wfsource/source/game/cd.iff: binary level artifacts\n\nCo-Authored-By: Claude Sonnet 4.6 <noreply@anthropic.com>
cc6b518e4	author	Will Norris
cc6b518e4	added	1
cc6b518e4	deleted	1
cc6b518e4	files	1
cc6b518e4	body	Phase C (DAP debugger) is deferred per the plan; this puts a concrete\ndate on the next check-in instead of leaving it open-ended. Mirror in\nauto-memory project_followup_dap_phase_c.md so it surfaces in future\nsessions.\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
08f0c87d8	author	Will Norris
08f0c87d8	added	12
08f0c87d8	deleted	9
08f0c87d8	files	1
08f0c87d8	body	Hot-reload a per-actor zForth script over the bridge. Other actors are\nunaffected; broken Forth surfaces as\n{"op":"error","what":"script_compile","idx":N,"log":"..."} and the prior\noverride stays live.\n\nDesign (per docs/plans/2026-05-03-debug-bridge-gap-features.md, agreed\nwith user 2026-05-03):\n- Append-leak dictionary management; ~100–200 reload budget per session\n  before zForth aborts on dict overrun (ZF_DICT_SIZE=64 KB). Acceptable\n  because this is a dev/debug feature only; restart the engine after a\n  long iteration session.\n- Override map keyed by actor_idx (not src pointer), so we never touch\n  Common::Script. RunScript consults the override before falling through\n  to the existing src-pointer cache.\n- Helper-word collision is correct-by-construction: zForth allows\n  redefinition (new wins for *future* compiles); other actors' wrappers\n  were already compiled against the prior dict address, so they keep\n  using the old definitions.\n\nEngine changes:\n- scripting_forth.hp: ReloadActorScript / ClearActorScriptOverride(s)\n  on the forth_engine plug interface.\n- scripting_zforth.cc: g_actorOverride map + zf_result→string error map.\n  Reload compiles a fresh _wfsRldN wrapper word from a session-monotonic\n  counter; on success registers the override; on zf_eval failure leaves\n  prior override intact.\n- debug_server.cc: RELOAD_SCRIPT op + drain handler. Tracks\n  gLastReloadSource[idx] so undo_step can recompile the prior source\n  (also leaks dict bytes — acceptable for debug). New ChangeRecord::SCRIPT\n  records prior source for undo. revert_all clears all overrides.\n- debug_server.cc: common.Script guard — SET_PROP rejects writes to it\n  with "use reload_script instead" (the prior path silently corrupted\n  the resolved Script handle).\n\nTests (tests/test_phase_b2.py, all 4 pass against qbert_practice;\nfull Phase A+B suite remains 10/10 green):\n- happy path drives a sentinel mailbox via override\n- broken Forth → error reply, prior override preserved\n- common.Script set_prop rejected\n- revert_all clears overrides; subsequent reloads still succeed\n\nNote: actor 1 in qbert_practice has no per-frame script; tests target\nactor 5 (one of the script-running actors found by probe).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
0b8ec36c9	author	Will Norris
0b8ec36c9	added	26
0b8ec36c9	deleted	17
0b8ec36c9	files	1
0b8ec36c9	body	Lets the bridge swap the modern GL backend's shader program at runtime.\nOn compile/link failure the old program stays live and the GL info-log\ncomes back as {"op":"error","what":"shader_compile","log":"..."}.\n\nSpike finding: there's no shader cache to manage — backend_modern.cc\nholds a single _prog with embedded kVS/kFS strings. Reload is just\n"compile two strings, link, swap _prog, re-fetch the 12 uniform locations."\n~80 LOC instead of the plan's predicted 1–2 days.\n\nChanges:\n- renderer_backend.hp: virtual ReloadProgram(vert, frag, log) with no-op\n  base impl so backends without a shader program degrade gracefully.\n- backend_modern.cc: split CompileShader/LinkProgram into non-aborting\n  Try* variants; keep the aborting wrappers for LazyInit (startup compile\n  failure is still fatal); factor uniform-location fetch into a helper\n  shared between LazyInit and ReloadProgram.\n- debug_server.cc: SET_SHADER op + drain handler. parse_jstr now decodes\n  standard JSON escapes (needed for multi-line GLSL); json_str now\n  re-encodes them on the way back so logs don't break the line protocol.\n- tests/test_phase_b.py: happy path + broken-GLSL path; verifies the\n  engine survives a bad shader push.\n- tests/debug_bridge_client.py: wait_for now starts at the current inbox\n  length so back-to-back ops don't match the prior reply.\n- docs/plans: Status block + revised B1 section reflecting spike findings.\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
cac7c9a8f	author	Will Norris
cac7c9a8f	added	241
cac7c9a8f	deleted	0
cac7c9a8f	files	1
cac7c9a8f	body	Five remaining bridge capabilities split into three phases:\n- Phase A (set_mailbox + inject_input) — landed in 63f01d7 / 1e0098e\n- Phase B (set_shader + reload_script) — pending\n- Phase C (DAP breakpoints) — deferred to its own plan\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
-->
