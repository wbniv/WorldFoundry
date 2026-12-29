| Date | Change |
|------|--------|
| [2026-12-29](https://github.com/wbniv/WorldFoundry/commit/dad2a9ab2) | WebAssembly engine size: report, measurement scripts, two size switches |

<!--history-meta v1
dad2a9ab2	author	Will Norris
dad2a9ab2	added	483
dad2a9ab2	deleted	0
dad2a9ab2	files	1
dad2a9ab2	body	The web engine is 2.41 MB of wasm (0.76 MB on the wire with Brotli); Jolt is\n41% of it. The report breaks it down by component, compares it with the native\nAndroid libraries and with other engines, measures what makes it smaller, and\nproposes how to build the engine for one level set.\n\n- docs/investigations/2026-12-29-webassembly-engine-size.md: the report\n- scripts/wasm-size-breakdown.py: attributes a wasm's code and data to objects\n- scripts/wasm-size/: container builds of each variant, sizes, a headless\n  browser smoke test, and function-coverage profiling with wasm-split\n- CMake: WF_REL_OPT, WF_JOLT_OPT, WF_WEB_LINK_OPT, WF_WEB_EXTRA_LINK (defaults\n  are the flags used before), WF_JOLT_MINIMAL_TYPES and WF_LEVEL_SET_KINDS\n  (both off): prototypes measured by the report, no change to any build\n- TODO: the order of work, the Android export regression, the web build's\n  container gap\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQagEPKbpXVLuM9GAx
-->
