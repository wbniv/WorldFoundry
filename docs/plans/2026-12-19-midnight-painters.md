# The Midnight Painters · Café and farmsteads

[Open the interactive layout](2026-12-19-midnight-painters/layout.html) · [Earlier concept painting](../investigations/cuckoo-village-concepts/van-gogh-auvers.png) · [Artist catalogue and visual study](../investigations/van-gogh-reference/index.html)

![Countryside plan showing eight outlying farms and the view towards the café and clock house](2026-12-19-midnight-painters/layout.png)

## Desktop engine review

[Painted texture catalogue](../../wflevels/midnight_painters/textures/README.md) · [Renderer feasibility study](../investigations/midnight-painters-rendering.md)

The four painters [leave their bays](2026-12-19-midnight-painters/engine/walk.png), [raise their canvases](2026-12-19-midnight-painters/engine/lift.png) and close ranks. Each canvas shows part of the same painted sky. A star moves across the joined picture while the owl counts the hour. The current standalone has 173 actors and 41,567 model triangles excluding the three sky mattes. The desktop checks cover the performance, seven views and a sampled Journey. Device performance remains unmeasured.

![Four painters join their panels below the owl at 22:00](2026-12-19-midnight-painters/engine/hour.png)

[10:08](2026-12-19-midnight-painters/engine/day.png) · [Dusk](2026-12-19-midnight-painters/engine/dusk.png) · [Half past](2026-12-19-midnight-painters/engine/solo2.png) · [Café terrace](2026-12-19-midnight-painters/engine/Cafe.png) · [Western farm](2026-12-19-midnight-painters/engine/Farm.png)

## Two scales

**Countryside** covers 144 × 156 m, nine times the area of the original layout. The dashed box marks the **Village** view, 48 × 52 m. Switching the map scale leaves the current camera alone. The lane enters from the south, curves across open grass and opens onto the café terrace west of the clock. The four diamonds mark the painters’ positions and the red paths lead back to their doorways.

The northern fields climb from Y = 14 m to a plateau 8.16 m above the lane at Y = 38 m. The ridge stacks are individual volumes. The camera can travel behind them. The fields continue another 60 m beyond the crest.

## A tour through the paintings

The village combines places that Van Gogh painted at different times. The roofline comes from Auvers-sur-Oise, the café from Arles and the tall cypresses from Saint-Rémy. The clock and parade are inventions. Select a camera and open **Compare with** to see the original work below the view.

| Camera | Work | What to look for |
|---|---|---|
| [Café](2026-12-19-midnight-painters/layout.html#cafe) | [Terrace of a Café at Night, F467](../investigations/van-gogh-reference/art/467.jpg) | Look east from the west end of the lane. Lamp light under the long yellow awning picks out three round tables, six chairs and a patch of paving. The dark street recedes past the clock. |
| [Farm](2026-12-19-midnight-painters/layout.html#farm) | [Farmhouse in Provence, F565](../investigations/van-gogh-reference/art/565.jpg) | Follow a pale drive through two gateposts to the long ochre farmhouse at F1. Low walls enclose a yard. Warm roofs and dark shutters distinguish the farmhouses from the slate-roofed cottages. |
| [Cypresses](2026-12-19-midnight-painters/layout.html#cypresses) | [Country Road in Provence by Night, F683](../investigations/van-gogh-reference/art/683.jpg) | Look up the winding southern road. The dark, bending spires interrupt the sky at different heights. |
| Ridge | [Wheat Field with Cypresses, F717](../investigations/van-gogh-reference/art/717.jpg) | Look back across uneven pairs of cypresses and the garden lane. Keep breaks between groups so the roofs remain visible. |
| Aerial | [The Harvest, F412](../investigations/van-gogh-reference/art/412.jpg) | Follow the changing widths of the fields and the branches of the farm roads. The closest two farmhouse centres are 35.8 m apart. |
| Show | [View of Auvers-sur-Oise, F799](../investigations/van-gogh-reference/art/799.jpg) | The café and clock anchor a low band of roofs with small stacks in the gap above them. |
| [Lane](2026-12-19-midnight-painters/layout.html#lane) | [The Yellow House, F464](../investigations/van-gogh-reference/art/464.jpg) | The open street gives the painters room to cross in front of the yellow café and pale clock house. |

![The café terrace beside the parade lane at night](2026-12-19-midnight-painters/cafe.png)

## Density settings

| Setting | Range | Proposed default | Behaviour |
|---|---|---|---|
| Cypresses | 0–96 | 64 | Add individual trees in fixed order. First establish the skyline and bends, then fill in uneven groups. The count is independent of houses and round garden trees. |
| Houses | 0–24 | 12 | Each group of three adds two cottages and one outlying farmhouse with its drive and courtyard. The default gives eight cottages and four farms, the maximum 16 cottages and eight farms. The café, clock house and four bays remain at zero. |

The review opens at maximum density. **Use defaults** sets the two sliders without changing the camera. **Sites** shows placement numbers. F1–F8 on the map are farms in placement order. C numbers identify individual cypresses.

The [standalone level](../../wflevels/midnight_painters/README.md) uses the same sites and placement order. The director reads the exported settings catalogue. Haystacks can be bare, sparse or full independently of the house and cypress counts.

## Stacks and sightlines

Keep the entire [village](2026-12-19-midnight-painters/layout.html#show) clear of haystacks, including the gardens and both sides of the lane. All 37 stacks sit in the countryside. The layout check rejects a stack if any part of its footprint touches the village boundary.

| Layer | Sites | Use |
|---|---:|---|
| South | 4 | Use the looping strokes of [F809](../investigations/van-gogh-reference/art/809.jpg) where the large stack meets the stubble beside the southern road. |
| West | 4 | Give each slumped pair a shared blue shadow, following [F563](../investigations/van-gogh-reference/art/563.jpg). |
| Ridge | 11 | Small groups above the roofs, 52.7–64 m forward of the front camera along +Y. |
| Outlying | 18 | Harvest stacks near farm gates and across the outer fields. |

The preview displays ground distances from the front camera, including lateral displacement. A ridge stack counts as visible when at least 20 pixels survive the depth test at 1440 × 810. With every site enabled, the counts at lateral offsets of −4, −2, 0, +2 and +4 m are 8, 8, 6, 7 and 8. All four painters remain visible at every sampled offset. Hold the show at (0, −12, 3.32) m, where the shared dial check gives 15.5% of picture height.

The dashed route follows the proposed Journey. The layout check samples each straight segment at 101 points against ground height and site cylinders. The smallest sampled gap is 3.32 m. Recheck the final geometry, walls, lens corners, room bounds, distances to the far clip and animated turns in the engine. The shaded model tests massing and visibility. The lighting and stars in the two night studies are illustrative.

## Rebuild

Run `task village:mockups -- docs/plans/2026-12-19-midnight-painters`. Edit [layout_data.py](2026-12-19-midnight-painters/layout_data.py) for site coordinates. It runs the shared checks and writes [layout.json](2026-12-19-midnight-painters/layout.json) for both views.
