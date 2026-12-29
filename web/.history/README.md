| Date | Change |
|------|--------|
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/05e58a02f) | web/README: update from the working tree |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/b1e605d15) | docs(web): plan + README reflect publish to /v2/play/ and fullscreen fix |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/06797647f) | fix(web): moon_site01 renders — pass its VRAM-override args from the shell |
| [2026-06-12](https://github.com/wbniv/WorldFoundry/commit/e5d53c083) | feat(web): deploy bundle + fix task build-web; record ASYNCIFY tax |

<!--history-meta v1
05e58a02f	author	Will Norris
05e58a02f	added	4
05e58a02f	deleted	0
05e58a02f	files	1
05e58a02f	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
b1e605d15	author	Will Norris
b1e605d15	added	18
b1e605d15	deleted	9
b1e605d15	files	1
b1e605d15	body	- Plan: Phase 6 marked done (P6.4 profiling measured; published to\n  worldfoundry.org/v2/play/ — committed there as d825379, live on next v* tag).\n  Added fullscreen-blank and task-build-web/status-bar fixes to the bug list.\n- README: Deploy section rewritten — the site is Astro on Cloudflare Workers\n  Static Assets (not Pages), embedded at /v2/play/ via an Astro page + iframe,\n  shipped by a v* tag. Publish recipe updated.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
06797647f	author	Will Norris
06797647f	added	10
06797647f	deleted	3
06797647f	files	1
06797647f	body	moon_site01's 1024² NAC terrain texture overflowed the default VRAM slot\n(texture.cc:74 RangeCheckExclusive: width 1024 vs slot 256), showing a black\nframe. NOT web-specific — native needs the same switches (task run-moon). The\nshell now carries a per-level arg map (LEVEL_ARGS) and passes moon's\n--vram-width=4096 --vram-height=2048 --vram-slot-width=1024 --vram-slot-height=1024\nthrough Module.arguments. Verified rendering in headless Chrome\n(screenshots/2026-06-12-web-moon-site01-render.png). Corrects the earlier\n"reproduces on native / data-specific assert" note in the plan.\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
e5d53c083	author	Will Norris
e5d53c083	added	69
e5d53c083	deleted	0
e5d53c083	files	1
e5d53c083	body	- task build-web was broken: emsdk_env.sh has bashisms Task's POSIX shell\n  (mvdan/sh) can't source, so under errexit the build aborted before emcmake\n  ever ran (manual bash builds masked it). Run it through the system bash.\n- task bundle-web: stage build-web/ → dist/web/ (+ index.html) for Cloudflare\n  Pages; web/README.md documents build/run/embed/deploy. dist/ is gitignored.\n- P6.4 ASYNCIFY-tax: filled the investigation's v1 column from measurement —\n  wasm 3.11 MB / 982 KB gz, 3,995 instrumented functions. ASYNCIFY_ONLY/\n  IGNORE_INDIRECT narrowing is NOT viable (HALStart reaches RunGameScript via\n  PIGS function-pointer dispatch → an indirect frame is on the unwind stack),\n  which is the empirical case for the v2 inversion (Phase 7).\n\nCo-Authored-By: Claude Opus 4.8 (1M context) <noreply@anthropic.com>
-->
