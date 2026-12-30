# Generating a Japanese maple

[Open the landscape A3 field guide](japanese-maple-a3.pdf). Print at actual size and check the width between the dimension marks with a ruler. Run `python3 generate.py` with ReportLab and the Debian Lato font package to rebuild the poster. The script draws the leaves and diagrams and embeds the transparent tree illustration from `autumn-maple.png`. The tree growth steps below are a proposal for a 3D generator.

See [how a Japanese maple leaf grows](../../investigations/2026-12-31-japanese-maple-growth.md) for the evidence, animation targets and folding model behind the seven stages. The main anatomy drawing prints at actual size. The growth sequence uses a smaller common scale with a magnified view of the emerging leaf.

## Start with the silhouette

For a still tree, I would use [Runions’ space colonization algorithm](https://algorithmicbotany.org/papers/runionsa.th2008.html). An artist can change the outline by moving target points. For a tree that grows over several seasons, [Palubicki and colleagues’ self-organizing model](https://algorithmicbotany.org/papers/selforg.sig2009.html) adds competition for light and redistribution of growth among shoots. This makes sense when the tree must react to pruning or shade.

1. Draw a short forked trunk and place overlapping, flattened ellipsoids above its limbs. Shift the largest ellipsoid off centre to give one side a longer reach. Seed each volume with random targets and save the seed for repeatable edits.
2. Assign each target to its nearest branch node within an influence radius. For each node, average the unit vectors pointing to its assigned targets. Extend one fixed step along the normalized mean. Skip a zero mean. Add all new nodes together, then remove targets within a capture radius of the skeleton.
3. As modelling defaults, try an influence radius of ten steps and a capture radius of two steps. Stop when no nodes advance or a step budget expires. If a lobe of the crown stays empty, check whether a starting limb reaches its influence radius. Use a spatial grid to keep the neighbour search local.
4. For growth over time, estimate light at each bud with upward rays through a canopy grid. Allocate longer shoots to exposed buds and retire persistently shaded tips. This is a simplified lighting heuristic. For a still asset, inspect the bare silhouette before adding foliage.
5. Work back from the tips. A useful taper rule at forks is r_parent^2 = r_left^2 + r_right^2 for two children. Smooth the resulting radii and sweep rings along the branches.

## Put leaves on the shoots

Place two leaves per node on young shoots, as shown in [Oregon State’s species description](https://landscapeplants.oregonstate.edu/plants/acer-palmatum). Rotate the pair together to vary its orientation. Avoid placing leaves directly on old trunk wood.

The poster follows [HortFlora’s garden description](https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f) for blade width and stalk length. Regional descriptions differ. [Flora of China](https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064) gives a blade width of 40–80 mm and a petiole of 20–60 mm. Choose one population or cultivar before sampling dimensions.

The drawing routine fans five or seven veins from the petiole. It puts each notch 37% of the way along the shorter neighbouring radius, bows each edge outwards and alternates small and large teeth. These are adjustable drawing choices. For a mesh, triangulate each lobe along its vein, bend the tip under its own weight and keep the base fixed. At distance, bake several outlines into a texture atlas.

Use the poster swatches as an artistic starting point. [Leaf colour varies by cultivar](https://ask.ifas.ufl.edu/publication/FP009). Give each twig a stable seasonal offset so neighbouring leaves turn together. In winter remove the blades and petioles and expose the paired buds.
