# How a Japanese maple leaf grows

**Design recommendation for World Foundry, 31 December 2026**

Choose the leaf’s shape while it is still in the bud. Grow its blade and stalk, open its folds and eventually release it from the twig. Keep the same vein layout and lobe count throughout. A mature tree gets a fresh generation of leaves each spring, so its age should never multiply the size of every leaf.

[Landscape A3 field guide](../reference/japanese-maple-poster/japanese-maple-a3.pdf) · [Crown generation and geometry notes](../reference/japanese-maple-poster/README.md)

## Evidence and limits

| Observation | Consequence for the model |
|---|---|
| [Critchfield (1971), p. 264](https://research.fs.usda.gov/download/treesearch/32750.pdf#page=26) reports Meijknecht’s observation that the first leaves of *Acer palmatum* have their basic outline by about 0.5 mm in length inside the winter bud. | Precompute the mature outline. Give the first leaves a folded pose inside the bud. The 0.5 mm figure describes length inside a bud, not visible blade width at bud break. |
| [HortFlora](https://hortflora.rbg.vic.gov.au/taxon/ad9c508e-5340-11e7-b82b-005056b0018f) describes blades 50–100 mm wide with stalks 30–40 mm long. [Flora of China](https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=200013064) gives different ranges. | Use the garden description for this tree. Keep a separate profile for a different cultivar or population. |
| [Oregon State](https://landscapeplants.oregonstate.edu/plants/acer-palmatum) describes opposite leaves, deep lobes and double serrations. | Attach leaves in pairs. Give each blade one connected surface with a toothed outline. |
| [A Japanese maple field study, figure 2.4](https://edepot.wur.nl/360141#page=33) shows spring leaf expansion preceding wood growth in the observed season. | Schedule bud opening independently of trunk thickening. |
| [University of Florida](https://ask.ifas.ufl.edu/publication/FP009) describes cultivar-dependent seasonal colour. | Use the poster’s swatches as an artist’s palette for one green-leaved tree. Keep pigmentation independent of size. |

Critchfield’s detailed shoot measurements concern other maples. Early leaves and a later flush are useful modelling options. Start with a single spring flush. Enable a second flush only when the intended tree warrants it. The sources do not establish a universal opening angle, expansion duration or width curve for Japanese maple.

## One leaf through a season

Use three clocks. The perennial skeleton changes across years. A seasonal clock schedules bud break, colour change and leaf drop by twig. Local age controls the expansion of each newly exposed leaf. A shoot that opens late can carry small leaves beside mature ones.

Give each pair a stable identity from the tree seed, year, shoot and node. Derive each leaf’s dimensions and slight asymmetry from its side of the pair. Store emergence time, expansion duration, mature blade width and length, stalk length and template index. Derive the pose from time so scrubbing, pausing and changing cameras preserve the same tree.

### A worked example

These are **animation targets** for a blade 70 mm wide with a 35 mm petiole. Width means the span across the blade if gently flattened. A folded blade appears narrower. The age fractions describe the interval from first emergence to full expansion.

| Stage | Fraction of interval | Flat width | Stalk | Pose |
|---|---:|---:|---:|---|
| Winter bud | Before emergence | Concealed | Concealed | Show bud scales only |
| Emerging | 0 | 7 mm | 3 mm | Lobes held close together |
| Unfurling | 0.25 | 21 mm | 12 mm | Tips separate and the stalk extends |
| Expanding | 0.50 | 42 mm | 24 mm | Outer lobes open, some cupping remains |
| Mature | 1 | 70 mm | 35 mm | Slight arch under the blade’s weight |
| Autumn | After expansion | 70 mm | 35 mm | Pigment changes while the blade keeps its size |
| Falling | At release | 70 mm | 35 mm | Keep the final pose and let the stalk detach |

For a prototype, interpolate each column separately between adjacent rows. Set t = clamp((time − emergence) / duration, 0, 1). Use a positive duration and hide the blade before emergence. For smoother motion use monotone cubic interpolation through the same samples. Applying smoothstep to every interval would stall the leaf briefly at each intermediate pose. A single smoothstep across the whole interval also misses the specified intermediate widths.

## Geometry and motion

1. **Build once.** Fan five or seven major veins from the stalk junction. Join adjacent tips through deep notches, then add alternating small and large teeth. Triangulate the concave outline with constrained edges along the main veins. Share vertices across the folds so the blade cannot split.
2. **Anchor the stalk.** Evaluate the current position and orientation of the node on the growing twig. Extend the petiole from that point. Bind the blade origin to its free end. Scaling from the blade centre would pull the leaf off the twig.
3. **Open the blade.** Scale the flat template to the current dimensions. Bend the two sides towards one another around the central vein and relax the fold as the leaf opens. Keep a slight bend along each main vein. Apply wind last, with zero displacement at the attachment. Fold angles are art controls.
4. **Release once.** When the stalk detaches, copy the world pose and current velocity before switching to falling motion. Preserve the full blade dimensions. Curl and rotation can change its silhouette.
5. **Start the next season.** Retain the branches and bud locations, then generate the next cohort from the new year’s seed. A leaf should never shrink back into a bud.

## A practical prototype

Use one seven-lobed template on a short shoot with three opposing pairs. Stagger emergence along the shoot and expose live controls for expansion duration, pair delay, folding, pigment phase and wind. Freeze the clock at each poster stage. Compare the same poses in Blender and the runtime using a shared camera and a ruler. Check the base with the twig moving and inspect edge-on views for gaps or inverted faces.

For a whole crown, test shared mesh instances up close, simplified folded blades in the middle distance and twig clusters far away. Carry the same age and seasonal state through every transition. Compare a repeated moving camera route with the same seed and settings. Record FPS over the full route and the slowest repeatable stretch, especially when the camera passes through overlapping leaves.

The poster generator draws planar approximations of these poses. A 3D growth simulation and its performance remain untested.
