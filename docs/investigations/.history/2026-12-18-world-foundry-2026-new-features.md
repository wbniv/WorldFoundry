| Date | Change |
|------|--------|
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/75460e0e0) | Features report: other sections' pictures and wording, clocks table with screenshots |
| [2026-12-19](https://github.com/wbniv/WorldFoundry/commit/3ef5276f0) | Features report: Engine strip shows Jolt, level of detail, lighting and live editing |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/24453c87c) | Translucency checked on macOS Metal and WebGL 2 against the Linux references |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/2f9e7bd28) | Plan index: every row in one of the seven categories; pages show their source file |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/193e5048a) | Report and press release in World Foundry's look: logo, colours, fonts, picture rows |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/00834028d) | New-features report: drop the Chromecast coordinator, a separate project |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/b989a975b) | New-features report: level of detail and mipmapping second and third |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/db5fa7b49) | New-features report: hosting the engine above changing a running level |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/b7bd64cc5) | New-features report: the HUD is not a general feature yet |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/bdda9b71c) | New-features report: lighting, collision mailboxes and culling above the memory fixes |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/c3dec1608) | New-features report: the Mario levels are after the originals, not faithful copies |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/22b1597b4) | New-features report: plain words for the editor and engine jargon |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/634c218ae) | New-features report: each section ordered by impact, dates kept |
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/03dd5df23) | Investigations: every new World Foundry feature of 2026, by area, linked to its plan |

<!--history-meta v1
75460e0e0	author	Will Norris
75460e0e0	added	51
75460e0e0	deleted	42
75460e0e0	files	1
75460e0e0	body	Scripting, Platforms and Content summary rows reworded; new strips for\nplatforms, settings, tools and wf-edit; the clocks table gains a\nscreenshot column, which replaces the aquarium and clocks strips.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
3ef5276f0	author	Will Norris
3ef5276f0	added	1
3ef5276f0	deleted	1
3ef5276f0	files	1
3ef5276f0	body	Replaces the Engine picture (all panels but the shrimp) with two rows of\nreal captures: mipmapping, shrimp, Jolt (the Astra marble), the editor\nwith the live level, the object picker, key lighting before and after,\nand Advent's distance LOD on and off. The LOD pair is new: the rebuilt\nAdvent level with the camera held at its far limit, shot at the same\nsecond of the level clock. scripts/capture-engine-feature-shots.py takes\nit and scripts/build-engine-strip.py composes the strip.\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQ9uDjrg9ufGTdbTgg
24453c87c	author	Will Norris
24453c87c	added	1
24453c87c	deleted	1
24453c87c	files	1
24453c87c	body	Blue Shrimp and Jellyfish at frame 20: Metal matches Linux GL to within\n13 and 1 stray edge pixels of 304 000 (Codemagic build 6b247c9d); a WebGL 2\nbuild in headless Chrome renders the same translucent shells and bells with\nno GL errors. CMake gains WF_WEB_EXTRA_LEVELS (empty by default) to preload\nextra levels into a test web build. iOS was not run.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
2f9e7bd28	author	Will Norris
2f9e7bd28	added	3
2f9e7bd28	deleted	3
2f9e7bd28	files	1
2f9e7bd28	body	13 hand-written rows had drifted to Proposal, Engine, Infrastructure, Build\nor no category; the report misread them as uncategorised. python-tui-lib's\ncheck-plan-index.sh now flags such rows. wf-brand-html.py puts the\nMarkdown file's repo path, linked to GitHub, above each page's title.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
193e5048a	author	Will Norris
193e5048a	added	25
193e5048a	deleted	0
193e5048a	files	1
193e5048a	body	scripts/wf-brand-html.py renders Markdown with md-to-html.sh, then applies\nworldfoundry.org's colours and embeds its Anton and Space Grotesk fonts\n(docs/brand, OFL). scripts/make-photo-strip.py joins a section's captures\ninto one wide, short row. The report gets a row per section; the press\nrelease gets the logo and links the live web demo.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
00834028d	author	Will Norris
00834028d	added	0
00834028d	deleted	9
00834028d	files	1
00834028d	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
b989a975b	author	Will Norris
b989a975b	added	2
b989a975b	deleted	1
b989a975b	files	1
b989a975b	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
db5fa7b49	author	Will Norris
db5fa7b49	added	1
db5fa7b49	deleted	1
db5fa7b49	files	1
db5fa7b49	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
b7bd64cc5	author	Will Norris
b7bd64cc5	added	1
b7bd64cc5	deleted	1
b7bd64cc5	files	1
b7bd64cc5	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
bdda9b71c	author	Will Norris
bdda9b71c	added	3
bdda9b71c	deleted	3
bdda9b71c	files	1
bdda9b71c	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
c3dec1608	author	Will Norris
c3dec1608	added	1
c3dec1608	deleted	1
c3dec1608	files	1
c3dec1608	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
22b1597b4	author	Will Norris
22b1597b4	added	12
22b1597b4	deleted	12
22b1597b4	files	1
22b1597b4	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
634c218ae	author	Will Norris
634c218ae	added	63
634c218ae	deleted	63
634c218ae	files	1
634c218ae	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
03dd5df23	author	Will Norris
03dd5df23	added	216
03dd5df23	deleted	0
03dd5df23	files	1
03dd5df23	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
-->
