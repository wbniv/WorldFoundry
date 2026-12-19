# The Midnight Painters

*Village screensaver concept · After Auvers-sur-Oise · 19 December 2026*

![Four painters walk between curling gold wheat stacks and a low village of slate roofs. An owl looks down from the clock house under a whirling blue sky.](cuckoo-village-concepts/van-gogh-auvers.png)

Each painter brings home a piece of the night sky. On the hour, the four turn towards us and lift their canvases edge to edge. A single star trails a ribbon of blue across all four frames.

*Generated concept painting of the approach to the clock house. The four matching stars in the painting are placeholders for the four parts of the panorama.*

## The expanded village

The [revised layout](../plans/2026-12-19-midnight-painters.md) adds the yellow café terrace from F467 on the left of the clock, groups of cypresses from F683 and F717, and eight gated French farmhouses based on F565. The earlier painting above predates these changes. In the [current view](../plans/2026-12-19-midnight-painters/layout.html#show), the lane and gardens stay clear and the only haystacks visible from town are in distant fields. Use the Café, Cypresses and Farm cameras to compare the new geometry with each painting.

## From the paintings to the village

The [visual study and works catalogue](van-gogh-reference/index.html) led to four references used together in the [image prompt](van-gogh-clock-concept/auvers-prompt.txt). The imaginary village borrows the roofs and fields of Auvers-sur-Oise in northern France. Its night sky comes from Saint-Rémy. The clock house, owl and procession are inventions.

| Reference | What carries into the scene |
|---|---|
| [Field with Wheat Stacks, F809](van-gogh-reference/art/809.jpg) | The left stack collapses into the field in great looping strokes. Carry the curve across its edge so it almost disappears into the stubble. |
| [View of Auvers-sur-Oise, F799](van-gogh-reference/art/799.jpg) | A low, uneven ribbon of slate roofs separates the near field from the green ridge. Let the clock occupy one broad gable. |
| [The Starry Night, F612](van-gogh-reference/art/612.jpg) | The energy of the sky returns in the road and wheat. Leave the roofs quiet between them. |
| [Wheat Stack under a Cloudy Sky, F563](van-gogh-reference/art/563.jpg) | Give the pair on the right a single low patch of blue shadow almost as large as the stacks. |

The [palette study](van-gogh-clock-concept/auvers-palette/palette-study.html) measures the full painting. Use deep indigo `#151e39` against wheat yellow `#ebca4b` for the hands and dial, then reverse that pairing for the owl in its hatch.

## The painters and the owl

| Solo | Performer | Movement and piece of the panorama |
|---|---|---|
| Quarter past | Straw hat with a folded easel | Plants the easel and tips up the first picture, the bent tree. |
| Half past | Red kerchief with a long brush | Sweeps the brush up the rising blue curve. |
| Quarter to | Blue beret with round spectacles | Squints, tilts the frame and straightens the crest of the wave. |
| On the hour | Ochre apron with a star lantern | Raises the last panel and lights the yellow star. |

Give each painter a visible resting bay in the doorways on either side of the clock house. Each quarter solo lasts eight seconds. At the hour the lantern leads them out. They join the picture by the eighth second, hold it through the last possible call, then peel away in pairs and settle by the twenty-fourth second.

The little owl opens its shutters and bobs once per hour counted, starting one second past the hour and repeating every 1.4 seconds. Its silhouette must carry the count with sound off. Drive every pose from local time so a viewer arriving halfway through the show sees the right picture.

## A walk through the hayfields

[Interactive village layout](../plans/2026-12-19-midnight-painters/layout.html) · [Site dimensions and sightline checks](../plans/2026-12-19-midnight-painters.md)

Start the four-minute Journey on the bend in the road. Turn between the cottages, pass the gardens and climb to the fields behind the village. Lose the clock for a while. Descend past the western fields and turn back onto the open lane. The painters come back into view against the café and clock house.

| Depth | What the camera passes | What to watch for |
|---|---|---|
| Verge | The curls of yellow and green at the bottom of the frame | Broad strokes slide quickly across the lower corners. |
| South field | A great wave of ochre beside the road | Its ragged shoulder sweeps past a distant farmhouse as the camera travels sideways. |
| West field | Two slumped masses over one blue shadow | The nearer heap moves across its neighbour and briefly joins it into a single shape. |
| Far field | Small gold marks above the roofs | They drift slowly against a nearly still green ridge. |

Build the layers at different depths and let camera motion create the parallax. Hold the stacks still. Keep all haystacks outside the 48 × 52 m village.

## Directions for the 3D modeller

- Keep the 48 × 52 m village inside a 144 × 156 m landscape. Spread the eight farmhouses along separate drives beyond the village. Keep buildings in the model and the distant ridge and sky on the shared dome.
- The dial spans about a sixth of this painting’s height. Keep it above 10% in the held view. Check the owl, panels and painters’ feet at maximum house and stack density.
- Use broad interlocking patches of paint on irregular volumes. Keep the grain of the brush visible at TV distance and test mipmaps on fields, road and roofs. Give the clock independent hands and scripted hour marks.
- Follow the shared daylight cycle and stagger the windows at dusk. For a summer variation, set a harvest supper in the gardens behind the cottages.

## Suggested live settings

| Setting | Proposed default | Review |
|---|---|---|
| Camera motion | Journey | Switch to Still for the show composition. |
| Houses | 12 of 24 | Eight cottages and four farms by default. Keep the café and clock at zero. |
| Cypresses | 64 of 96 | Add individual trees in a fixed order along roads and fields. |
| Haystacks | Full | Compare sparse, full and bare fields on the same camera pass. |
| Wheat movement | On | Check that a breeze leaves the stacked straw still. |
| Window lights | On | Check the balance between the cottages and the dial. |
| Time of day | Local | Preview dawn, day, dusk and night. |
| Seasonal events | On | Compare the harvest supper with the ordinary square. |

[Full painting](cuckoo-village-concepts/van-gogh-auvers.png) · [Earlier wooden village study](cuckoo-village-concepts/van-gogh.png) · [Village HOWTO](../howto/cuckoo-clock-village.md)
