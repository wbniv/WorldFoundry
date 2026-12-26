| Date | Change |
|------|--------|
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/023df3d34) | Aquarium settings IDs: checked in all 14 levels, and closed |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/0b13b5ceb) | Aquarium tank settings plan: Cleanup ticked, remote WIP branch deleted |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/c5661e1bd) | Aquarium tank settings plan: filled verification checklist |
| [2026-12-12](https://github.com/wbniv/WorldFoundry/commit/7c3d9141c) | TODO: Aquarium phone settings done; cast1 shows saved Population taking effect |
| [2026-12-11](https://github.com/wbniv/WorldFoundry/commit/4e94caa7a) | Aquarium tank settings: seven tanks place their holder; Speed and Population run |
| [2026-12-11](https://github.com/wbniv/WorldFoundry/commit/77dd7e3ae) | Aquarium tank settings: plan and Step 0 (which fields can be wired) |

<!--history-meta v1
023df3d34	author	Will Norris
023df3d34	added	24
023df3d34	deleted	0
023df3d34	files	1
023df3d34	body	The IDs were already right since 041b80961 and 3f8326f66. This records the\ncheck: the generator, the registry tests, every level compiled again from\nits source, and every tank started with every phone setting changed.\n\nIt found that Jellyfish overflows the engine's see-through triangle queue\nabove 12 companions, which explains the unsolved failures in its README.\nAnamorphic Shards is right too; Wind Orchard still needs a rebuild.\n\nThe slider step test now asks for steps where a level declares them, as the\ntourbillon does.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
0b13b5ceb	author	Will Norris
0b13b5ceb	added	1
0b13b5ceb	deleted	1
0b13b5ceb	files	1
0b13b5ceb	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
c5661e1bd	author	Will Norris
c5661e1bd	added	24
c5661e1bd	deleted	0
c5661e1bd	files	1
c5661e1bd	body	Restore jobs marked completed; checklist from the shared plan template\nwith tests rerun, baseline failures named, and what was not verified.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
7c3d9141c	author	Will Norris
7c3d9141c	added	16
7c3d9141c	deleted	1
7c3d9141c	files	1
7c3d9141c	body	Tiger Barbs Population 10 and Blue Shrimp Population 5, written through\nscreensaver-setting-set (Aquarium Dream selected for 56 s, then Clocks\nagain), each started by the LEVEL extra: about 10 barbs (default 49) and\nabout 5 shrimp (default 23) at 38 s, no crash. Plan step 6 records the\njobs; the launcher item's Aquarium LEVEL-start gap is closed too.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
4e94caa7a	author	Will Norris
4e94caa7a	added	68
4e94caa7a	deleted	1
4e94caa7a	files	1
4e94caa7a	body	Plan docs/plans/2026-12-11-aquarium-tank-settings.md; the types landed in 629791fbe.\n\n- wflevels/aquarium_tanks/tank_settings.py: places each tank's holder where the\n  generic LevelSettings was (no actor index moves) and rewrites the assembled\n  scripts, every rewrite asserting its site count. Speed: the tank's one time\n  word times a factor (0.5/1/2), every X/Y/ZSPEED write times it and every read\n  back divided by it, the factor in level-global cell 1890 polled from the\n  holder with property@ each frame; the speed caps double except in Tiger Barbs,\n  whose dart touches its cap at Normal. Population: Tiger Barbs' follow,\n  neighbour, startle, round-robin and pose loops run over the live count\n  (guarded, zForth's do runs once); Blue Shrimp residents stay live while\n  k*10 mod 23 is below the count; parked residents are hidden and skipped.\n- The four generators call it; actor maps gain a settings entry;\n  tank_dependencies.py lists it.\n- Rebuilt: Clownfish, Blue Shrimp, Betta, Lionfish, Arowana, Tiger Barbs and\n  Discus with scripts/aquarium-levels.sh in the public Blender image. Their\n  bytes also carry the drift every aquarium tank shows (each .lvl +1496 bytes,\n  Room0.tga empty since b7ebf8f5d); the five untouched tanks keep their\n  committed bytes and both bundles were packed from them (menu bundle checked\n  to hold HEAD's bytes of each).\n- tests/verify_aquarium_tank_settings_forth.py (real zForth VM, property@ as\n  syscall 178): Speed poll, an exact time warp of Player and Director, Population\n  park/unpark, and the new scripts equal HEAD's with no holder: 7 tanks, 0\n  failures. tests/test_aquarium_tank_settings_levels.py: 50 passed with the type\n  tests.\n- scripts/aquarium-settings-capture.py: deterministic desktop traces (input\n  confirmed taken before each step, keyed by simulated frame). At defaults every\n  touched tank's player trace equals HEAD's and every shot is pixel-identical\n  outside the framerate overlay, except 12 and 4 Lionfish pixels from its\n  re-cooked atlas. Slow/Fast give 0.45-0.5x and 2.1-2.4x the player's path.\n- Tests updated for the holders: test_aquarium_level (ClownfishSettings, the\n  speed boundary), test_lionfish_feeding (the holder name, property@ in its VM\n  host), test_aquarium_discus (reads the TGA header: Room0 is an empty page).\n- HOWTO section 5 tank table; the recipe notes the helper.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
77dd7e3ae	author	Will Norris
77dd7e3ae	added	82
77dd7e3ae	deleted	0
77dd7e3ae	files	1
77dd7e3ae	body	Plan docs/plans/2026-12-11-aquarium-tank-settings.md for the TODO item "Aquarium: a\nsettings object for the seven tanks that have none". Step 0 read each tank's\ngenerator, exported scripts and Forth: Speed is wired in all seven (one time word\nper tank, and the player's written velocity); Caustics is dropped everywhere (no\ntank has the layer: camera strength 0, no caustic mesh); Seed is dropped for\nArowana, Betta and Lionfish (layouts fixed at export); Population is wired for\nTiger Barbs and Blue Shrimp; Discus keeps Palette and gains Speed. No Seasonal\nevents field (no researched event yet). The TODO item records the table.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqPPT2SLYzteykNGTrK
-->
