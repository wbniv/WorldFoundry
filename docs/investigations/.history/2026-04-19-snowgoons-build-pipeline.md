| Date | Change |
|------|--------|
| [2026-04-19](https://github.com/wbniv/WorldFoundry/commit/6106d4280) | docs(investigations): snowgoons build pipeline — Blender to wf_game |

<!--history-meta v1
6106d4280	author	Will Norris
6106d4280	added	293
6106d4280	deleted	0
6106d4280	files	1
6106d4280	body	End-to-end walkthrough of every program in the snowgoons build chain,\nwith inputs, outputs, and what each tool does:\n\n  Blender + wf_blender addon\n    → iffcomp-rs (.lev → .lev.bin)\n    → levcomp-rs (.lev.bin → .lvl + asset.inc + .iff.txt + .ini)\n    → textile-rs (.ini → atlases + .bin bundles)\n    → iffcomp-rs (.iff.txt + .bin payloads → snowgoons.iff, LVAS)\n    → iffcomp-rs (cd_snowgoons.iff.txt → cd.iff, for normal boot)\n       OR (snowgoons-standalone.iff.txt → snowgoons-standalone.iff, for -L)\n    → wf_game\n\nIncludes the full snowgoons.iff.txt template, the packed-asset-ID\nbit-field layout and FOURCC type-code table, byte-identity scorecard\nagainst the oracle, and links to the deeper-dive plans and\ninvestigations (iffcomp-offsetof arithmetic, path-base-rot Euler\ngarbage, textile-rs validation, blender-roundtrip oracle deps,\nlevcomp-common-block two-phase).\n\nCo-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>
-->
