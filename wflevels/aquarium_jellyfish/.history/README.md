| Date | Change |
|------|--------|
| [2026-12-26](https://github.com/wbniv/WorldFoundry/commit/023df3d34) | Aquarium settings IDs: checked in all 14 levels, and closed |
| [2026-10-30](https://github.com/wbniv/WorldFoundry/commit/d5a686a22) | Correct jellyfish companion test findings |
| [2026-10-30](https://github.com/wbniv/WorldFoundry/commit/967a73460) | Add jellyfish settings and 50-companion sweep |
| [2026-10-02](https://github.com/wbniv/WorldFoundry/commit/9cef6dded) | Integrate aquarium tanks, feeding, and flowing betta fins |

<!--history-meta v1
023df3d34	author	Will Norris
023df3d34	added	7
023df3d34	deleted	2
023df3d34	files	1
023df3d34	body	The IDs were already right since 041b80961 and 3f8326f66. This records the\ncheck: the generator, the registry tests, every level compiled again from\nits source, and every tank started with every phone setting changed.\n\nIt found that Jellyfish overflows the engine's see-through triangle queue\nabove 12 companions, which explains the unsolved failures in its README.\nAnamorphic Shards is right too; Wind Orchard still needs a rebuild.\n\nThe slider step test now asks for steps where a level declares them, as the\ntourbillon does.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqMvEdss8qsJZt9F1Uc
d5a686a22	author	Will Norris
d5a686a22	added	6
d5a686a22	deleted	4
d5a686a22	files	1
967a73460	author	Will Norris
967a73460	added	17
967a73460	deleted	0
967a73460	files	1
9cef6dded	author	Will Norris
9cef6dded	added	7
9cef6dded	deleted	0
9cef6dded	files	1
9cef6dded	body	Package the seven-tank selector with tiger-barb schooling, the new tank assets, lionfish goldfish feeding, and the optimized opaque betta fin rig. Preserve the Asian Arowana tank.\n\nMake short Back return from a selected level to its selector; Back on the selector exits. Update pairing help and retain verified desktop/device captures, profiling comparisons, and the runtime-mesh A3 betta poster.\n\nValidation: 172 aquarium, renderer, feeding, and menu regression tests passed; one skipped. The texture RGBA test passed. Desktop and Chromecast selection/Back/resume checks and fin-motion captures passed; installed release hashes were verified.
-->
