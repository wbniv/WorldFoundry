| Date | Change |
|------|--------|
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/608040b81) | Test six Færy Garden bank sections on cast1 and keep the split off |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/308290ede) | Test split Færy Garden riverbanks against the full moving cast1 lap |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/01ede6d44) | Filter secondary lights per static draw and validate both orders on cast1 |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/61fb4c303) | Specialize interpolated GL lighting for Færy Garden |
| [2026-12-24](https://github.com/wbniv/WorldFoundry/commit/932c9f868) | Enable unreachable-light skipping in Færy Garden and document cast1 night laps |
| [2026-12-23](https://github.com/wbniv/WorldFoundry/commit/2dfe51d55) | Record the Færy Garden night lighting and visibility experiment |
| [2026-12-22](https://github.com/wbniv/WorldFoundry/commit/0d76f383c) | Document cast1 night GPU costs and the paired Færy Garden material trial |
| [2026-12-22](https://github.com/wbniv/WorldFoundry/commit/13be91177) | Reduce Færy Garden density and profile Cottage Walk by day and night |

<!--history-meta v1
608040b81	author	Will Norris
608040b81	added	31
608040b81	deleted	4
608040b81	files	1
608040b81	body	Join the inner and outer strips in each reach. Preserve both measured layouts in the diagnostics and document the unchanged five-second minimum and more frequent long gaps.
308290ede	author	Will Norris
308290ede	added	32
308290ede	deleted	2
308290ede	files	1
308290ede	body	Keep the whole layout by default. Reuse the baked charts for twelve independent bank sections, verify identical images and record the extra draw cost alongside the GPU savings.
01ede6d44	author	Will Norris
01ede6d44	added	207
01ede6d44	deleted	0
01ede6d44	files	1
61fb4c303	author	Will Norris
61fb4c303	added	30
61fb4c303	deleted	2
61fb4c303	files	1
61fb4c303	body	Keep the general shader available for per-pixel lighting and expose a live rendering switch. Include the cast1 nighttime comparison, desktop image checks and rebuilt level assets.
932c9f868	author	Will Norris
932c9f868	added	53
932c9f868	deleted	2
932c9f868	files	1
932c9f868	body	Record the reverse-order lighting test, translucent wing comparisons and renderer regression measurements. Update the level defaults, generated assets and setting checks.
2dfe51d55	author	Will Norris
2dfe51d55	added	31
2dfe51d55	deleted	2
2dfe51d55	files	1
0d76f383c	author	Will Norris
0d76f383c	added	65
0d76f383c	deleted	8
0d76f383c	files	1
0d76f383c	body	Compare moving bench timings with the earlier fixed Journey lighting controls. Keep the original cottage order after fewer draws failed to improve worst-case playback.
13be91177	author	Will Norris
13be91177	added	221
13be91177	deleted	0
13be91177	files	1
13be91177	body	Keep five residents including the lantern keeper, thin decorative flowers and clear the oak canopy. Skip porch selection when no lights can spill. Record cast1 lap profiles and the desktop cottage material experiment separately from the proposed renderer changes.
-->
