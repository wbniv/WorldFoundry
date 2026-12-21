# Marigold Plaza: a Día de Muertos cuckoo village

Concept proposal, 2026‑12‑12. A fictional Mexican pueblo celebrates remembrance in a candlelit square. The picture is generated concept art, not a level capture or a finished layout. See the [village building guide](../howto/cuckoo-clock-village.md) and [original ideas](2026-12-01-cuckoo-village-ideas.md).

![A marigold-filled pueblo with a clock, skeleton musicians, dancers and an hour dog](cuckoo-village-concepts/mexican-pueblo.png)

Skeleton mariachis and catrinas parade past marigolds and family ofrendas. A Xoloitzcuintli emerges from a hatch above the dial and calls the hour. The square is festive and affectionate, with room for quiet remembrance as well as music.

## Directions for the 3D modeller

- Use the painting for color, silhouette and atmosphere; expand the village beyond its decorative frame into several streets and a hillside for the camera journey. Begin with a grey box at least as large as the German village (38 × 24 units), then size the route and performance square together.
- Make the dial, hands, dog, hatch doors and performers separate movable parts. Place four distinct performers in visible resting bays: guitarist, trumpeter, violinist and catrina dancer. Give the musicians readable arm pivots and the dancer a turn and skirt silhouette; leave clear space for their return routes.
- Keep the dial, hatch and parade unobstructed in the held performance view; the dial should occupy at least 10% of frame height. Plan a clear foreground route and a separate path up the hillside for the touring camera. Avoid copying the painting's crowded figures literally.
- Build a small reusable kit of plaster façades, tile roofs, arches, steps and flower clusters; vary color and arrangement. Use texture detail for papel picado and marigold masses, with selected modeled foreground accents. Treat candle flames and water as optional effects, and test overdraw and draw calls on target hardware.
- Use original, respectful details: ofrendas commemorate people, and Día de Muertos is a living tradition. Research a specific regional inspiration and seek informed cultural review before release; do not copy real family portraits or religious artwork from the picture.

## Suggested live settings

Defaults are proposals for the finished scene; preserve the normal show when measuring. Independently benchmarkable features should have their own live switch.

| Setting | Proposed default | Purpose |
|---|---|---|
| Camera | Journey | Journey or Still, both holding the performance view for shows. |
| Time of day | Local clock | Normal day/night cycle; optional preview override. |
| Parade | On | Enable the troupe and its hourly show. |
| Marigold density | Full | Full, reduced or off; compare foliage cost. |
| Candle glow | On | Toggle glow and flicker together for a performance comparison. |
| Fountain | On | Toggle animated fountain and its water effects. |
| Sound | Off until available | Expose only when original or licensed audio exists. |

The clock and hour count remain readable with decorative effects off. Final ranges and defaults require implementation and device testing.
