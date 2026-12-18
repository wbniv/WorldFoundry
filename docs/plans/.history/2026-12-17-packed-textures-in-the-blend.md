| Date | Change |
|------|--------|
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/955905821) | Packed textures plan: two design notes are not deferred work; transcript |
| [2026-12-17](https://github.com/wbniv/WorldFoundry/commit/0bd582818) | Blender exporter: textures packed in the .blend are written out |

<!--history-meta v1
955905821	author	Will Norris
955905821	added	1
955905821	deleted	6
955905821	files	1
955905821	body	Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
0bd582818	author	Will Norris
0bd582818	added	166
0bd582818	deleted	0
0bd582818	files	1
0bd582818	body	A mesh holds only its texture's file name, and textile needs a file of that\nname beside it, so a level whose textures were packed in its Blender file\ncould not be built without the loose files too. The export now writes each\npacked texture its meshes use, byte for byte. It refuses, before writing\nanything, when a different file it did not write is already there, when\ntextile cannot read the format, when two textures share a name, and when one\nwas painted on since it was packed.\n\nBaseline is the worked example: its textures are packed, and the level built\nfrom baseline.blend alone is byte-identical to the committed one.\n\ninstall.sh now links every module; its fixed list had left out three that the\nexporter imports. install-blender.sh downloads with Python where there is no\ncurl, as in the Blender image.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNpfJ8nbYox2z1KzCP
-->
