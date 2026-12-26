| Date | Change |
|------|--------|
| [2026-12-25](https://github.com/wbniv/WorldFoundry/commit/c160ec0e0) | Compare our lighting with six other engines and rank what is missing |
| [2026-12-21](https://github.com/wbniv/WorldFoundry/commit/ec7ce6d44) | Compose morph targets, weighted joints and procedural waves in one CPU pose |
| [2026-12-21](https://github.com/wbniv/WorldFoundry/commit/d1ffe5da3) | Distinguish engineering rigor from specialist tooling in the engine comparison |
| [2026-12-20](https://github.com/wbniv/WorldFoundry/commit/fe3e01d90) | Compare six game engines and plan offline mesh reuse for Wind Orchard |

<!--history-meta v1
c160ec0e0	author	Will Norris
c160ec0e0	added	3
c160ec0e0	deleted	3
c160ec0e0	files	1
c160ec0e0	body	The survey reads each engine's own documentation, with its low-end path\nfirst, against an inventory taken from our code. It ranks the gaps for the\ntourbillon's lamp controls and a lighting roadmap. The engine comparison's\nlighting section now mentions point lights, bloom and lightmaps, and links\nto the survey.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
ec7ce6d44	author	Will Norris
ec7ce6d44	added	3
ec7ce6d44	deleted	3
ec7ce6d44	files	1
ec7ce6d44	body	Export bind data and wave attributes from Blender and drive the complete pose through a single zForth submission. Keep immutable rest geometry, isolate posed copies and update face normals after the final stage.\n\nAdd a runnable spotted ray, regression coverage for each stage combination, and the animation design and authoring guide.
d1ffe5da3	author	Will Norris
d1ffe5da3	added	47
d1ffe5da3	deleted	2
d1ffe5da3	files	1
d1ffe5da3	body	Document World Foundry’s engineering evidence, six specialist workflows and acceptance tests for a shared production trial.
fe3e01d90	author	Will Norris
fe3e01d90	added	353
fe3e01d90	deleted	0
fe3e01d90	files	1
-->
