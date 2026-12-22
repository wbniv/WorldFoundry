| Date | Change |
|------|--------|
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/679604131) | Prove the Walden duck models in the desktop engine |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/6ba47c1f4) | Rig the Walden ducks with POSE and give them legs and feet |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/69c06ca7b) | Add four textured Walden duck models and their plumage atlas |

<!--history-meta v1
679604131	author	Will Norris
679604131	added	45
679604131	deleted	5
679604131	files	1
679604131	body	task walden-ducks-engine exports the committed .blend through the\nstandard exporter, level compiler and texture cook, runs the review\nlevel headless in the container and compares engine captures with a\ndrawing of the exported mesh. A subagent built and ran it and reported\n6 passed: outlines overlap fully, the atlas is the right way up, tail,\nleg and head pulses on the black duck match at four headings, all 27\nchannels pass, and a neutral block returns to rest. I have looked at the\ncaptures; I have not rerun the 7 to 17 minute suite myself.\n\nAlso corrects the Walden Ducks level plan: life-size ducks did not trip\nthe small-triangle assertion, so the level is scaled four times for the\nengine's fixed 1 m near plane instead.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
6ba47c1f4	author	Will Norris
6ba47c1f4	added	59
6ba47c1f4	deleted	24
6ba47c1f4	files	1
6ba47c1f4	body	One nine-joint skeleton for all four: body, tail, neck, neck2, head and a\nleg and foot on each side, bound as docs/howto/pose-rigging.md describes\nwith aligned bones and one owner for each hard part. Only the neck blends.\n\nThe build now runs the exporter's collect() on each rig and pulses every\njoint 0.05 turns both ways on each axis: carried vertices must land on the\nrigid turn about the hinge, the rest must stay still, and the mesh must\nreturn to rest. models.json records pivots, channel order and what a\npositive turn does. The review sheet gains a posed row with the hinges.\n\nAlso corrects the plan's step 1 record, which held four pixel counts typed\nfrom memory instead of the run's output.\n\nStill Blender only: not exported, cooked or run in the engine.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
69c06ca7b	author	Will Norris
69c06ca7b	added	61
69c06ca7b	deleted	0
69c06ca7b	files	1
69c06ca7b	body	American black duck (56 cm), wood duck drake (51 cm) and hen (48 cm) and\ncommon merganser drake (66 cm), 532 to 556 triangles each, built by\ntask walden-ducks: textures.py paints each side view from the poster's\ndrawing code and packs a 1024 x 512 atlas, generate.py lofts the same\noutlines into meshes in the Blender container and renders a review sheet.\n\nart.duck gains an outline option so a texture carries no drawn edge.\n\nReviewed in Blender only: not yet exported, cooked or run in the engine.\nTODO.md and docs/plans/README.md carry other people's uncommitted work;\nonly my lines are staged.\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMwFQ6ccdpbpsRCBAH
-->
