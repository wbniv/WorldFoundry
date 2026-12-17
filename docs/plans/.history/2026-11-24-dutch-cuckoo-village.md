| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/4033e9569) | Dutch village: roofs wear roof textures, not the fry shop's signs |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/0c3bb42b0) | Dutch village: Rain setting (On/Off, default On, live); phone settings asset and registry row |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/51e87602b) | Dutch Cuckoo Village: cast1 frame rate with the house textures |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/4aca75613) | Dutch Cuckoo Village: Codex-painted brick, plaster and roof textures on every house |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/b562df337) | Dutch Cuckoo Village: cast1 budget, nothing in the canals, hoists on every tall house |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/d4ff5fe3d) | Dutch deploy note: punctuation |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/13e86e10f) | Dutch skydome deploy: installed on the Pixel |
| [2026-12-02](https://github.com/wbniv/WorldFoundry/commit/7d0c26e38) | Plan the Yukemuri Onsen cuckoo village; record the Dutch deploy |
| [2026-12-01](https://github.com/wbniv/WorldFoundry/commit/757024a20) | Dutch Cuckoo Village: day/night polder skydome |
| [2026-11-24](https://github.com/wbniv/WorldFoundry/commit/6c710afee) | Extend Tulpenkade’s front tulip fields and smooth the rainfall |
| [2026-11-24](https://github.com/wbniv/WorldFoundry/commit/2e3609364) | Build Tulpenkade Dutch cuckoo clock with a roof-clearing camera journey |
| [2026-11-24](https://github.com/wbniv/WorldFoundry/commit/bb5afed8d) | Plan Dutch Cuckoo Village and its animated canal town |

<!--history-meta v1
4033e9569	author	Will Norris
4033e9569	added	12
4033e9569	deleted	0
4033e9569	files	1
4033e9569	body	The roof list was "every texture after the walls", so it took in the four\nshop signs added on 2026-12-06. It now picks roofs by name. The hall, weigh\nhouse, boat shed and mills use the pantile and slate textures too.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
0c3bb42b0	author	Will Norris
0c3bb42b0	added	3
0c3bb42b0	deleted	2
0c3bb42b0	files	1
0c3bb42b0	body	Will 2026-12-12: "go ahead and add setting, sure". The water sub-HOWTO wants every effect with a\ncost to have a live On/Off setting so it can be measured A/B/A on cast1; the Dutch rain had none.\n\n- DutchCuckooVillageSettings gains Rain (131, checkbox, live, default 1), appended after Window\n  lights; .ht/.oad regenerated for this holder only (prep + oas2oad, no objects.* change)\n- director.py: quay-wet reads Rain with property@ (default 1). On runs the weather words exactly\n  as before; Off writes 0 to every rain mailbox (RAIN_CELLS: runoff 216, ring frames 217-224,\n  flights 230-253) and skips the flight and ring words\n- the settings asset moves from wflevels/dutch_cuckoo_village/settings-capabilities.json to\n  android/screensaver/src/clocks/assets/dutch-cuckoo-village-settings.json (build.sh --out), as\n  Tide Harbour, Anamorphic Shards and Yule Lads' Cove do; LevelSettingsRegistry gets the\n  dutch_cuckoo_village row, so the phone and the coordinator can set its fields\n- capture.py: --rain on|off and --level; perm page 2048x1024 (the level's perm page is now\n  2048x1024, so the old 1024x1024 limit stopped the engine)\n- tests: the VM test turns Rain Off mid-shower (every rain cell 0, live) and back On (the same\n  cells as before); LevelOverridesTest checks the Dutch row\n- plan, README and water.md (the gap line and open item) say so\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
51e87602b	author	Will Norris
51e87602b	added	1
51e87602b	deleted	0
51e87602b	files	1
51e87602b	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
4aca75613	author	Will Norris
4aca75613	added	7
4aca75613	deleted	0
4aca75613	files	1
4aca75613	body	Will: "the house walls and roofs could use texture improvement. give more space and have codex make a\nvariety new and upgraded textures". Codex (gpt-6.1-terra, high) painted ten tileable textures: five brick\nwalls, cream plaster, orange and black pantiles, blue diamond slate and grey slate. house_textures.py packs\nthem into houses-atlas.png (4 x 4 tiles of 256 px), on its own page in a room page widened to 2048 x 1024 (the\n3D Clocks package's slot); capture.py passes the matching slot size. Each house takes one wall and one roof so\nneighbours differ; roof prisms' gable ends are now wall; faces map at a constant 2 m per tile with roof\ncourses along the eaves. dutch-panorama-source.png, which the build reads, was never committed: now tracked.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
b562df337	author	Will Norris
b562df337	added	17
b562df337	deleted	0
b562df337	files	1
b562df337	body	- Single-sided material and only the dome layers the time needs (day by day, night by night, all three\n  through dawn and dusk): cast1 32.6 -> 43.8 fps on the front view, 44.0 on the Journey (J‑b16528f44735).\n  A frame diff against the old double-sided build shows no missing faces.\n- Will: "some objects extend into the water". The tenth back-row house stood 0.15 m in the side canal\n  (now x 5.74), the boat shed's legs stood in it (now x 5.9 with rails and boat), and the quay coping and\n  bollards sat half over the water and across the side canal's mouth. Glints, wake, lamp reflections and\n  rain rings now stand 3-4.5 cm above the water. New test: nothing but boats, bridges, the landing stage and\n  the slipway rails may reach over a canal below 0.6 m.\n- Will: "all tall buildings in dutch village need winch/hoist". 21 of 28 houses now carry a loft door, a\n  hoist beam near the gable top with a brace, a pulley block and a hooked rope.\n- scripts/level-build.sh forwards DUTCH_* (budget probes: DUTCH_DOUBLE_SIDED, DUTCH_SKY_ALL, DUTCH_STILL).\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPppk9jKe5BWyufKyH
d4ff5fe3d	author	Will Norris
d4ff5fe3d	added	1
d4ff5fe3d	deleted	1
d4ff5fe3d	files	1
d4ff5fe3d	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
13e86e10f	author	Will Norris
13e86e10f	added	1
13e86e10f	deleted	1
13e86e10f	files	1
13e86e10f	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
7d0c26e38	author	Will Norris
7d0c26e38	added	2
7d0c26e38	deleted	0
7d0c26e38	files	1
7d0c26e38	body	Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
757024a20	author	Will Norris
757024a20	added	10
757024a20	deleted	0
757024a20	files	1
757024a20	body	Codex-painted panorama, shared sky_dome.py builder, light envelope on the\nlocal clock, self-lit windows, 1024 texture pages and a 48 MB room. The\nHOWTO records the skydome recipe, village size and concept-art rules.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
6c710afee	author	Will Norris
6c710afee	added	3
6c710afee	deleted	3
6c710afee	files	1
2e3609364	author	Will Norris
2e3609364	added	23
2e3609364	deleted	1
2e3609364	files	1
bb5afed8d	author	Will Norris
bb5afed8d	added	291
bb5afed8d	deleted	0
bb5afed8d	files	1
-->
