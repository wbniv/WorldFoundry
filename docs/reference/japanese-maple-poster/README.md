# Generating a Japanese maple

[Try the growth controls in your browser](timing.html). Scrub to a particular age or play the two-minute sequence at six times normal speed. Choose Upright, Gnarled or Spreading and switch off the leaves to compare the forks. Gnarled shows the level’s six wood poses projected from the front. The other two forms reshape the same branches by adjusting trunk bend, branch reach and lift. Small leaf symbols stand in for sprays of autumn foliage. These controls only affect the preview.

[Open the landscape A3 field guide](japanese-maple-a3.pdf). Print at actual size and check the width between the dimension marks with a ruler. The central autumn illustration shows the low fork and root flare. The smaller profiles below come from the [Japanese maple level](../../../wflevels/japanese_maple/README.md) and share a scale. Each shows the bottom two metres of the stem, roots and first two boughs. Width is the horizontal span of the lowest trunk ring, excluding the projecting roots.

The [cast1 screenshot](cast1.png) shows the running level with autumn leaves and the rulers. The poster frames the capture above the FPS counter. The coordinator captured the current display without launching or changing the app in job J‑f6517017a212.

**Stage timing is live in both levels.** [Compare seeds 42 and 43](../../../wflevels/japanese_maple/README.md#retiming-the-tour) for two different trunks and branching patterns. This browser sketch uses the first specimen. See the [trunk comparison and proposed tree forms](../../plans/2026-12-31-japanese-maple-trunk.md) for measurements and options for generating other shapes.

See [how a Japanese maple leaf grows](../../investigations/2026-12-31-japanese-maple-growth.md) for the evidence, animation targets and folding model behind the seven stages. The main anatomy drawing prints at actual size. The growth sequence uses a smaller common scale with a magnified view of the emerging leaf.

## How the level blends two poses

The [director](../../../wflevels/japanese_maple/director.py) reads simulation age in seconds from `TREE_AGE`. Its `m-age-ramp` word takes a duration followed by a starting age and returns progress from 0 to 1. The poster adds `stage-ramp` so the reader can supply two named times in chronological order. It subtracts the start from the end and puts the duration and start in the order `m-age-ramp` expects. The printed example computes the branch weight directly from playback time. In the level, `m-time` first maps playback to `POSE_AGE`. Then `m-ramp` uses the fixed pose endpoints. [Compare both zForth calculations](../../plans/2027-01-02-runtime-japanese-maple.md#the-extra-forth).

The three sliders show the [growth schedule](../../../wflevels/japanese_maple/tree.py) as editable parameters. The `@` word fetches a time in seconds from a named cell. The defaults for `T_SHOOTS`, `T_BRANCHES` and `T_CROWN` are 10, 30 and 60 seconds. Each time must follow the previous one and precede the fixed pose at 90 seconds. These values retime existing poses. The level maps playback age to the authored timeline for both the camera and the pose weights.

At 45 seconds with the defaults, the first ramp has finished and the second is halfway through. Subtraction leaves 0.5 in `BRANCH_WEIGHT`. The crown pose receives the other half. Move `T_CROWN` from 60 to 75 seconds in the preview. At the same age the branch pose now contributes two thirds of the shape and the crown contributes one third.

## Rebuild and check

Run these commands from this directory with Blender, Python 3, ReportLab, Shapely 2, Lato and DejaVu Sans Mono installed. The check also uses Poppler, Pillow and a C compiler.

```sh
python3 generate.py
python3 check.py
blender --background --factory-startup --python-exit-code 1 --python export_preview.py
```

The last command rebuilds `timing-data.js` from the level generator. Keep that file beside `timing.html` to open the preview offline.

The generator runs [profiles.py](profiles.py) in Blender, merges the projected faces into vector silhouettes and checks the named intervals against the director in [the standalone level](../../../wflevels/japanese_maple-standalone.iff). The test defines the [mailbox names](mailboxes.py) and allocates three adjustable timing cells. It runs the Forth extracted from the PDF at every whole second on three schedules using the [swarming poster’s zForth host](../swarming-poster/zfhost.py). The large tree is the original transparent illustration from `autumn-maple.png`.

## Other ways to generate the crown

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
