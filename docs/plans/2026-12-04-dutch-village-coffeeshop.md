# Dutch village: add a coffeeshop

**Date:** 2026‑12‑04 · **Tier:** T3 (one level, settled design) · **Level:** `wflevels/dutch_cuckoo_village` (Tulpenkade)

Will, 2026‑12‑04: "add coffeeshop to dutch village", then, when I first read that as a café: "not a coffee house, a coffeeshop. something which is totally legal and normal". So this is the Dutch kind of coffeeshop, a licensed shop of the sort every Dutch town has. It is drawn the way a passer‑by sees it from the street: a sign, a leaf emblem, a menu board, a bicycle outside. Nothing is shown being used, so there is no smoke; the only steam comes from a coffee cup. Smoke wisps would be one more small animated mesh if you want them.

[![Coffeeshop mockup](2026-12-04-dutch-village-coffeeshop/coffeeshop.png)](2026-12-04-dutch-village-coffeeshop/coffeeshop.html)

## Where it goes

The front quay row is `rows[0] = (y −0.22, x = −10.7 … 4.29)` in `town.py:build`. House number 3 (`x −4.08`, width 1.38, height 2.31, a stepped gable) stands beside the bridge landing, one gap away from the footbridge at x −5.9. That is the natural corner: people walk off the bridge straight onto its terrace.

Its front wall is at `y −0.995` and the quay edge is at `y −1.70`, so the terrace is 0.7 m deep. Tables are 0.28 m across, in scale with the 1 m figures. The bollard at (−2.9, −1.38) is clear.

**Keep the house.** Its mesh `Gable03` stays where it is, so actor indices, the lit-pane stagger and `actor-map.json` do not move. The coffeeshop is *added around it* in two new meshes.

```mermaid
flowchart LR
    B[build: rows loop] --> G[Gable03<br/>house unchanged]
    B --> K[Coffeeshop<br/>static dressing]
    B --> S[CupSteam<br/>animated]
    K --> A[awning, tables,<br/>chairs, sign, board, pots]
    S --> D["director: rise loop"]
```

## What gets built

| Part | Mesh | Recipe |
|---|---|---|
| Awning | `Coffeeshop` | 11 slats of 0.25 m, red and cream, sloping from 1.15 m down to 1.00 m, projecting 0.55 m; the weigh house's slat loop, rotated |
| Terrace | `Coffeeshop` | two `column_z` tables (r 0.14, brass top), four `board` chairs, one cup (`cylinder_y`) |
| Fascia sign | `Coffeeshop` | a green board above the awning, a cream leaf emblem and the word as a row of letter bars. **Changed from a hanging blade sign:** the neighbouring house starts 0.2 m from this one's right wall, so a blade sign would have cut into it |
| Menu board | `Coffeeshop` | an A‑frame of two `board`s in `dark` with `cream` chalk lines |
| Bicycle | `Coffeeshop` | two thin `cylinder_y` wheels, a frame of `spar`s, leaning on the wall by the door; the most Dutch detail in the plan |
| Planters | `Coffeeshop` | two `oak` boxes with the village's tulip ellipsoids in `red` and `yellow` |
| Steam | `CupSteam` | three small cream ellipsoids above the table cup; each rises 0.22 m and fades by scale over a 3 s loop, offset by a third |
| Window glow | existing `LitWindows` | already comes with `house()`; no new visibility actors |

No new material keys (the atlas has a fixed 8‑column layout), no new settings object (an engine‑permission change), no new VRAM textures.

```mermaid
stateDiagram-v2
    [*] --> Day
    Day --> Evening: lit-window stagger on
    Evening --> Night
    Night --> Day
```

Steam loops at all hours, as the weigh house's balance and the barge do. Window glow follows the village's existing day/night stagger, so the coffeeshop lights up with its neighbours.

## Risks and checks

- **Camera clearance.** The build samples every Journey leg against the mesh. The awning (1.0–1.15 m up, 0.55 m out) is low enough that the quay‑level legs must clear it; the build fails loudly if not, and I would move the awning rather than the route.
- **Frame budget.** About 1 500 triangles, one extra animated mesh. Cast1 has its budget pass for Dutch Cuckoo Village; re‑measure after the change.
- **Winch.** House 3 is taller than 1.7 m and so carries a hoist; keep it, it suits a shopfront loft.

## Verification

1. `bash wflevels/dutch_cuckoo_village/build.sh` succeeds, including the camera clearance check.
2. `pytest -q tests/test_dutch_cuckoo_village.py` passes.
3. `python3 wflevels/dutch_cuckoo_village/capture.py build-docker/coffeeshop 10:00:10 18:00:08` in the container engine: the awning, tables and sign are visible at 10:00 and the windows glow at 18:00.
4. A still capture shows steam above the table cup; two captures a second apart show it at different heights.
5. Profile on cast1 or the tablet: frame time unchanged within noise.

## Result (2026‑12‑04, branch `dutch-coffeeshop`)

Built with `build.sh` (camera clearance check passed) and `pytest -q tests/test_dutch_cuckoo_village.py` (2 passed). Captures from the container engine, default Journey, rain on:

| 10:00:10 | 18:00:08 |
|---|---|
| <img src="2026-12-04-dutch-village-coffeeshop/built-10-00.png" width="460"> | <img src="2026-12-04-dutch-village-coffeeshop/built-18-00.png" width="460"> |

The coffeeshop is the yellow house left of the clock tower with the red and cream awning. The original Journey passed too far away to read the sign.

## Journey adjusted (2026‑12‑04)

A new knot after the landing, `(−3.30, −4.10, 2.90)` looking at `(−4.05, −1.00, 0.95)`, takes the camera low over the canal and 3 m from the coffeeshop's awning, then on towards the footbridge as before. The build's clearance check passes (1.22 m minimum eye distance, all near‑plane samples clear). The lap now has 11 legs, so each leg is a little shorter. The coffeeshop pass falls about 20 s into each 219 s lap (10:00:44 on the first).

<img src="2026-12-04-dutch-village-coffeeshop/journey-close-10-00-48.png" width="700">

Awning, leaf sign, terrace tables and the tulip planters read clearly. The bicycle sits behind the left planter and the steam is too small to see at this distance; the cast1 profile is still to do.

## Leaf signs (2026‑12‑04)

**Removed 2026‑12‑17.** Will: "also get rid of the hanging sign from de dampkring; that's very out-of-character". The red and yellow projecting sign, its leaf and its arm are gone; the blue oval over the door stays.

Will: "i thought there was going to be a leaf sign". The first leaf was two small ellipsoids and read as a ring. It is now a cream disc with a seven‑finger leaf (seven thin triangles and a stem), on the fascia and again on a flag sign hanging from an arm off the landing‑side wall, so it reads from the bridge and the canal. Clearance check unchanged (1.22 m).

<img src="2026-12-04-dutch-village-coffeeshop/journey-close-leaf.png" width="700">

## More bicycles and a mill fix (2026‑12‑04)

Will: "seems like there should be more bicycles, too (dutch style bikes, ofc)". A `bicycle()` helper builds an *omafiets*: ring wheels, a low step‑through frame, upright handlebars, saddle, mudguards, rear rack, kickstand, and a front crate on some. It is drawn 1.35 times its real proportion because the village is toy scale and the first, true‑size bikes read as scribbles on the paving. Seven bikes in one static `Bicycles` mesh: two at the coffeeshop's landing wall, one at the east quay lamp post, two in the courtyard and by the pump, two in front of the weigh house. Brighter frames (yellow, red, cobalt, green) so they show against the pavement. A bike by the quay's west lamp post was dropped: it overlapped the coffeeshop's terrace table.

<img src="2026-12-04-dutch-village-coffeeshop/bikes-square.png" width="700">

The same pass moved the polder mill south: its gallery ran 0.17 m into the back‑row house at x 9.8 (Will: "windmill directly in front of the house, perhaps even touching it"). The first move, to y 1.13, still left only 0.27 m ("still seems rather close ... when you have space in front of it"), so it now stands at y 0.45, centred in the free strip between the quay edge and the house: 0.96 m from the house and 1.03 m from the quay edge.

## Roof texture tiling (2026‑12‑05)

Will: "adjust tiling on roof textures; shingles/tiles present too big". Each roof texture covers 2 m of roof from a 256 px atlas tile, so a pantile or slate course looked large against 0.64 m figures. `house_textures.build_atlas` now repeats each roof texture 2×2 inside its tile (`ROOF_REPEAT = 2`), so shingles and tiles are half the size at the same texel density per metre. Walls are unchanged. The textures are tileable, so the repeats show no seams. If 2 is still too coarse, 3 is possible at the cost of sharpness (85 px per repeat).

## Wider, De Dampkring look, and a fry stall (2026‑12‑05)

Will: "make the coffee shop a bit wider and look like de dampkring", "we also need a fry stall", and for the stall "model … should be [this map link]". The link resolves to [Vlaams Friteshuis Vleminckx](https://www.google.com/maps/place/Vlaams+Friteshuis+Vleminckx/@52.3684204,4.8746223,14.61z/data=!4m6!3m5!1s0x47c609c1c960c15b:0x7249bc1642186222!8m2!3d52.3678913!4d4.8909863!16s%2Fg%2F1tq4q8rd), the Amsterdam chip shop.

**What I could and could not confirm.** I found no source that describes the exterior of De Dampkring or of Vleminckx in words, and I cannot see photographs. The one lead, [Lonely Planet's coffeeshop article](https://www.lonelyplanet.com/articles/amsterdam-best-coffeshops-first-timers), describes a *different* Handboogstraat shop (dark khaki paint, large windows with logos behind blinds). So this is an interpretation, not a copy: a dark‑painted, wider shopfront with big display windows, a black fascia with gold lettering bars, and a dark door; and a small, narrow chip hatch with a sauce menu board, paper‑cone sign and a queue. **Send a street photo of each and I will match them.** No logos or readable names are reproduced; lettering stays as abstract bars.

| Change | Detail |
|---|---|
| Wider | house 3: width 1.38 → 1.95 m, centre x −4.08 → −4.30 (0.15 m clear of the next house, 1.0 m landing strip kept) |
| Dampkring look | dark brick wall (`w_dark`), black pilasters, a black fascia with gold letter bars and the leaf, two framed display windows, a dark door with a brass handle, a dark green canopy with a gold edge in place of the red and cream stripes |
| Fry stall | a footprint search (every mesh's vertices on a 0.2 m grid) found the square at (−2.3, 2.3) free by at least 0.3 m on every side; a cream stall 1.3 × 0.9 m, a serving hatch with an oak counter, a red fascia with yellow letter bars, a sauce menu board, a big paper cone of chips on the roof, a vendor and two customers queuing |

```mermaid
flowchart LR
    R[request] --> W[house 3 wider + dark wall]
    R --> D[Dampkring shopfront dressing]
    R --> F[Frietkraam in the square]
    W --> D
    F --> C[camera clearance check]
    D --> C
```

Verification: build and clearance check, the Dutch village tests, captures of the coffeeshop pass and of the square.

**Built (2026‑12‑05, branch `coffeeshop-dampkring-frietkraam`).** Clearance check passes (1.22 m); the two Dutch village tests pass. The Journey passes the stall only briefly and from above, at about 10:01:38.

| Coffeeshop, 10:00:46 | Fry stall in the square, 10:01:38 |
|---|---|
| <img src="2026-12-04-dutch-village-coffeeshop/dampkring-pass.png" width="460"> | <img src="2026-12-04-dutch-village-coffeeshop/frietkraam-pass.png" width="460"> |

**Fry stall moved (2026‑12‑05).** Will: "can't see front of fry stall cuz of camera/angle". The Journey's cameras all pass north of the original spot (−2.3, 2.3) and see the stall's back; three new Journey knots failed the build's near‑plane check. An east‑side spot at (7.5, 2.5) turned out to stand in the side canal (my free‑space scan skipped water). With Will's choice (#1) the stall now stands at (−2.15, 4.20), where the weigh house's small cheese table stood (the table is removed), facing −y, so the camera at (−2.15, 2.74, 3.6) and the legs before it look at its hatch and queue. One bicycle moved 0.75 m east to clear it. Bicycles are now brown or black.

## De Dampkring from a real photograph (2026‑12‑06)

Will: "it doesn't look much like de dampkring". He was right: the 2026‑12‑05 version was a guess (black pilasters, black fascia, green canopy) made without a photo. Wikimedia Commons has one:

<img src="2026-12-04-dutch-village-coffeeshop/reference-dampkring.jpg" width="700">

*"Original Dampkring Coffeeshop, Amsterdam", The Drug Users Bible, 2018, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/), from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Original_Dampkring_Coffeeshop,_Amsterdam.jpg). Downscaled to 960 px.*

It is nothing like the guess. The shopfront is ornate carved Art Nouveau joinery in warm, varnished honey‑coloured wood, set into a red‑brown brick house with white sash windows. The model follows the photo's proportions, measured across the 985 px shopfront and scaled to the 1.95 m house:

| In the photo | In the model |
|---|---|
| red‑brown brick, white sash windows above | wall `w_red`; the house's own cream‑framed windows |
| honey varnished wood everywhere | a new material `varnish` (164, 94, 44), with the wood grain |
| three tall windows on the left over a pale plinth with carved scrolls and an orange roundel | three 0.17 m panes in varnished sashes over a pale plinth, with a scroll line in slate and an orange disc |
| arched stained‑glass transoms over them, blue with an orange‑and‑gold centre | three round‑arched panels in a new `stained` blue (58, 96, 178), each with a yellow diamond |
| centre: glazed entrance door; narrow side panel with notices | glazed door with a darker lower panel and brass handle; a side panel with two notices and a green sticker |
| above it, a dark‑blue oval sign with gold script and **COFFEESHOP** under it, in an orange cartouche | an orange ellipse, a cobalt ellipse inside, gold lettering bars and a small line of bars below (no real lettering, no logo) |
| right: a panelled wooden door with a small window and letterbox, under a square stained panel | the same |
| four turned columns on carved brackets, each with a green‑glass bead and gilded rings | four balusters: bracket, gold ring, swelling shaft, a new `teal` bead (48, 150, 128), gold ring, capital |
| gilded carved scrolls on the pilasters in the sign band | gold strips with scroll knobs over each column and between the transoms |
| grey sloping canopy with a garland and small lights | a slate canopy, a green garland with small yellow lights |
| a red projecting sign with a yellow oval | the flag sign becomes red with a yellow border and a yellow oval, and **the leaf moves onto the oval** (Will asked for a leaf sign; the real sign has text there) |

Not in the photo but kept for the village: the terrace tables and the cup steam (moved 0.1 m further out so the columns clear them), the menu board (moved out to the terrace) and the bicycles. The tulip planters are removed: they stood where the shopfront now projects. At night the shop windows and door glass glow with the house's lit‑window stagger.

Coplanar layers are kept at least 1 cm apart, because layers closer than that flickered on the device (Lantern Bridge).

**Review changes (2026‑12‑06).** Will: "much better! 2 changes".

1. ~~"white tile/art section at bottom is about 3 times taller than it should be"~~: the plinth is now 0.105 m (was 0.31), with the scroll line and roundel scaled to it; the three windows reach down to it (glass 0.265–0.97 m). The night glow follows.
2. ~~"the decoration over the rightmost door looks like a swedish flag … the things coming from the center are silver extensions in 3d. look for some more pictures"~~: a full‑resolution crop of the first photo and a second photo, ["Dampkring Coffeeshop" by JustineTheQueen](https://www.flickr.com/photo.gne?id=3392581613) (CC BY 2.0, via [Openverse](https://openverse.org/)), show it is a **round‑arched niche** with a cream ground, a blue square in a gilt frame and red roses below, and in front of it a **silver frame round amber glass** with a green jewel, from which **four sculpted silver arms** reach out in 3D, each ending in a gilt boss. The three small arches over the windows carry the same ornament, so all four panels now use one `medallion()`: the arms stand 2 cm forward of the blue, and the amber glass glows at night. A new material `silver` (178, 182, 190).

<img src="2026-12-04-dutch-village-coffeeshop/medallion-reference-and-model.jpg" width="700">

*Top left: the panel over the right door, cropped from the first photograph. Top right: the window transoms, cropped from JustineTheQueen's photograph. Below: the model at 10:00:50.*

**The top of the house (2026‑12‑06).** Will: "the bottom of the de dampkring looks great! now make the top match (levels, no winch, window coverings, etc.)". Photos of the facade ([Ank Kumar, CC BY‑SA 4.0](https://commons.wikimedia.org/wiki/File:Amsterdam,_Holland_(Ank_Kumar,_Infosys)_11.jpg), and the first photograph) show plain brick, the first floor's four tall white sash windows in two pairs, pale blinds drawn most of the way down behind the glass, and no hoist. The house no longer uses the village's `house()`: `dampkring_house()` builds two upper floors of four sash windows with the blinds (glowing at night), stone sill courses, a flat stone cornice and a flat roof, with no gable and no hoist. **Assumption:** no photo found shows anything above the first floor, so the second floor repeats the first and the top is a plain cornice like its neighbours'. A 2007 photo ([flo21, CC BY‑SA](https://www.flickr.com/photo.gne?id=1425326181)) shows painted panels in those windows instead of blinds; the current blinds are used.

**The fry stall after Vleminckx (2026‑12‑06).** Will gave the link again: "model the fry stall from [Vlaams Friteshuis Vleminckx]". Photos ([Salim Virji, CC BY‑SA 2.0](https://www.flickr.com/photo.gne?id=399203453), [the queue](https://www.flickr.com/photo.gne?id=402523412), [adactio, CC BY](https://www.flickr.com/photo.gne?id=8752220962)) show a ground‑floor shop, not a hut: a cream front under a burgundy awning with a scalloped edge, a cream sign lettered in dark red (HOMEMADE FRIES · ANNO 1887 · VLEMINCKX · SAUSMEESTERS · VEGETARIAN · PRICE NOT INCLUDES SAUS), a wide serving opening with a stainless counter onto a white‑tiled interior (fryers, a menu board, servers in white), two black glazed doors opened out, the white upright VLAAMS FRITES HUIS sign on one, and a rope queue line on chrome posts. The stall is rebuilt as an open shell so the interior shows, with all of that and brick above; the paper cone on the roof, red fascia, sauce A‑board and bin are gone (not in the photos), and one customer walks off with a red‑and‑white cone. New material `maroon` (118, 30, 40). From the Journey's height the awning hides most of the sign; the sides, doors, upright sign and queue show.

<img src="2026-12-04-dutch-village-coffeeshop/dampkring-top-and-vleminckx.png" width="700">

## Next round: no terrace, one perm page, decals, better fry‑stall signage, real opening hours (2026‑12‑06)

Will, 2026‑12‑06:
- "there are 0 tables outside in front of de dampkring (need to smoke inside ;-) )"
- "combine to single PERM texture AND expand (and then add the decals like in the real de dampkring windows)", "window screen decals from de dampkring"
- "with the increased texture space, make better signage for the fry stall, including the menu itself"
- "the fry stall should open and close based on the same hours as the actual fry shop (closing the upper area window/doors). animate the opening and closing"

[![Planned perm page, decals, signage and the fry stall open and closed](2026-12-04-dutch-village-coffeeshop/perm-page-and-fry-hours.png)](2026-12-04-dutch-village-coffeeshop/perm-page-and-fry-hours.html)

### 1. ~~No terrace~~ (done, built and captured)

The two tables, their chairs, the cup and its steam are removed (the `CupSteam` meshes and their director line go with them). The A‑board menu stays on the pavement; it is not a table. Say if it should go too.

### 2. One perm page, expanded: needs your call on `perm-vram`

Today the level cooks two 16‑bit pages: **Room0** 1280 × 1024 (the houses atlas and the colour atlas) and **Perm** 1024 × 768 (the three skies). The engine finds a mesh's texture only on its own room's page (`AssetManager::LookupTexture` asserts otherwise), and the Clocks app fixes the slot sizes at start‑up (perm 1024 × 1024), so this cannot be done by moving pictures alone.

The design for exactly this is already approved and **built**, on the unmerged branch `perm-vram`: [Engine: a level with one room keeps its textures in the permanent page](2026-12-04-single-room-levels-use-perm-vram.md) (you, 2026‑12‑04: "For levels with only 1 room, we can allocate only the PERM VRAM and none of the rooms' VRAM"; on the preallocation: "sounds perfect!"). Its status line: phases 2–3 built and tested in the container (13/13 slot tests, the moon's room changes, Gompa recooked into one perm page), cast1's limits measured (`GL_MAX_TEXTURE_SIZE` 16383, four 2048² pages without error), **stopped at your size review**: the core diff is about 275 lines against the ~150 the plan set. Its last commit is 2026‑12‑05 02:37, it is 8 commits ahead of `2026-new-level` and 63 behind, and no session is working in it.

With it, the Dutch village (one room) cooks into a single perm page with no room page, sized to its contents in powers of two. Adding the new textures takes it to **2048 × 2048** (16 MiB at 16 bits on the GPU), laid out as in the mockup: the houses atlas, the colour atlas and the skies as now, plus the new signage, menu and window‑screen decals, with a quarter free.

```mermaid
flowchart LR
    A["today<br/>Room0 1280×1024<br/>+ Perm 1024×768"] --> B{"perm-vram<br/>merged?"}
    B -- "yes" --> C["one-room cook:<br/>everything in Perm"]
    C --> D["+ Vleminckx sign, menu, upright sign<br/>+ Dampkring window-screen decals"]
    D --> E["Perm 2048×2048,<br/>no room page"]
    B -- "not yet" --> F["fallback: the new art in the houses<br/>atlas's 6 free 256² cells, pages unchanged"]
```

**Options:**
- **(a) Merge `perm-vram` first** (after your review of its diff), then cook the village into one perm page and add the art. This is what you asked for.
- **(b) Do the art now without the engine change:** the houses atlas (1024 × 1024, a 4 × 4 grid of 256² cells) has six free cells, enough for the Vleminckx sign, the menu, the upright sign and the two decals at 256², with the pages unchanged; it moves to the perm page when `perm-vram` lands.

### 3. Dampkring window‑screen decals

From the 2007 photo ([flo21](https://www.flickr.com/photo.gne?id=1425326181)): each upper window's **lower sash** carries an Art Nouveau arch, a teal and red frame round an orange field with a pale blue flower; the **upper sash** a stained‑glass mosaic of green, red, purple and amber squares. They become two textures (lower 256 × 384, upper 256 × 192), drawn procedurally in a script so they rebuild from the repository, and replace the plain panes and the blinds of `dampkring_house()`. (Correction: the current photos show plain glass with reflections, not blinds.)

### 4. Better signage for the fry stall, with the menu

The lettering bars become real textures: the cream sign with its dark red serif lettering (HOMEMADE FRIES · ANNO 1887 · VLEMINCKX · SAUSMEESTERS · VEGETARIAN · PRICE NOT INCLUDES SAUS), the menu board inside on the back wall (Vlaams Friteshuis; small, medium, large; the sauces), and the upright VLAAMS FRITES HUIS SINDS 1957 on the door. Text from the photos; the menu's sizes and sauces follow the shop's photos, and any prices are illustrative.

### 5. ~~Open and closed by Vleminckx's hours, animated~~ (done: built, director test passes)

From the shop's own site, [vleminckxdesausmeester.nl](https://vleminckxdesausmeester.nl/en/): **Monday to Wednesday and Friday to Sunday 11:00–19:00, Thursday 11:00–20:00**, in the device's local time like the clock.

- The two black doors become their own meshes, each pivoting on its hinge at the opening's edge. Open, they stand square to the front as now; closed, they meet across the opening and shut the serving window.
- They swing a quarter turn over about 6 s at 11:00 and at closing (eased).
- The queue (two people, the customer walking off with a cone) is a separate mesh, shown only while open.
- The weekday comes from `WALL_DAY` (days since 2000‑01‑01, a Saturday): weekday = (`WALL_DAY` + 5) mod 7 with Monday 0, so Thursday is 3.

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Opening: 11:00
    Opening --> Open: doors at 90° after ~6 s, queue shown
    Open --> Closing: 19:00, or 20:00 on Thursday
    Closing --> Closed: doors shut after ~6 s, queue hidden
```

```mermaid
sequenceDiagram
    participant C as clock (WALL_DAY, WALL_HOUR, WALL_MINUTE, WALL_SECOND)
    participant D as director (fry-hours)
    participant L as left door
    participant R as right door
    participant Q as queue
    C->>D: minutes of the day, weekday
    D->>D: f = ease((t − 11:00) / 6 s) × (1 − ease((t − close) / 6 s))
    D->>L: heading −0.25·f turn
    D->>R: heading +0.25·f turn
    D->>Q: visible while f > 0.5
```

### Verification (this round)

1. `build.sh` passes, including the Journey clearance check; `pytest -q tests/test_dutch_cuckoo_village.py` passes.
2. Captures in front of De Dampkring show no tables, cup or steam.
3. Captures of the fry stall at 10:59:58 (closed), 11:00:03 (half open), 11:00:10 (open), 18:59:58 (open), 19:00:10 (closed), and on a Thursday at 19:30 (open) and 20:00:10 (closed).
4. After `perm-vram`: the cook writes only `Perm.tga`, 2048 × 2048, and no `Room0.tga`; the level renders as before at desktop and on cast1 within its frame budget.
5. The window decals and the new signage show on the Journey passes.

**Built (2026‑12‑06).** Items 1 and 5 are in: the build and the Journey clearance check pass, and `tests/test_dutch_cuckoo_village.py` now drives the director through the hours: shut at 10:59:58, swinging at 11:00:02, open at 11:00:10, 15:00 and 18:59:58, shut at 19:00:10, open on a Thursday at 19:00:10 and 19:30, shut at 20:00:10, half way at 19:00:04, and the queue's visibility with them. The Journey passes the stall at about 10:01:46 in each quarter hour, so before 11:00 it is shut and after it is open, with the queue:

<img src="2026-12-04-dutch-village-coffeeshop/fry-closed-open.png" width="700">

Items 2–4 wait on the `perm-vram` decision above.

**The fry shop moves to the front row (2026‑12‑06).** Will: "we don't see into the fry stall in the camera flyby", then "move it to the front row! fries are soooo important!!!" and "maybe not exactly next to de dampkring, eh? or do you mean across the street?". In the square no low pass could see in: the town hall (7.6 m tall, back at y 1.81) stands 1.9 m in front of it with the queue between, and the clearance check (now naming what it hits) failed on the town hall, a house roof or the stall's own awning every time. Front‑row house 5 (x 2.49), across the town hall from De Dampkring, now *is* the shop: its ground floor is the open Vleminckx shopfront (as the real one is a ground‑floor shop), brick and two white windows above. The doors open onto the quay, the queue lines up along it beside the right‑hand door, the lamp post that stood in front of the left door moves beside the town hall, and the freestanding hut in the square is gone; the weigh house gets back its cheese table and its bicycle. A new Journey knot low over the open canal, (2.49, −3.40, 1.55) looking at (2.49, −0.60, 0.75), looks in under the awning; the check passes (1.22 m). At 12:00:43:

<img src="2026-12-04-dutch-village-coffeeshop/fry-shop-front-row.png" width="700">

## Vleminckx as it is today, and its menus (2026‑12‑06)

Will: "the 'doors' are dutch doors, facepalm. (ish). there is no bottom of the doors! and they are white", "they could be dark green on the outside, shrug", "you haven't added texture maps for the actual contents inside (menus --- left is sizes and prices and right is sauces and prices)", "the menus are on the inside so shown when doors open, obvs ;-)", "find the images", "you have primary sources? use them ;-D".

**Sources.** The Flickr photos used so far date from 2008–2013 and show the old shop (full‑height dark green doors, a burgundy awning). The shop's own site, [vleminckxdesausmeester.nl](https://vleminckxdesausmeester.nl/en/), is the primary source for today: its facade, queue and corner photos (2025–26), its [sauce guide](https://vleminckxdesausmeester.nl/en/sauce-guide/) and [how to order](https://vleminckxdesausmeester.nl/en/how-to-order/) pages, and the hours already used. Its photos are used as reference only and are not copied into this repository.

**Today's front, from the site's photos.**
- White‑painted shopfront; the cream sign with its dark red lettering (ANNO 1887 · VLEMINCKX · SAUSMEESTERS · VEGETARIAN · PRICE NOT INCLUDES SAUS) as before; a **7 DAY'S OPEN** hours card beside it; house number 33.
- A **red** retractable awning with a white edge (no longer burgundy), and a neon **HOMEMADE FRIES** cone sign projecting at the top left.
- The serving window has **Dutch doors: upper leaves only, no bottom**, swung open square to the front; **dark green outside, white inside**. Their inner faces carry the printed panels, so they show only while the doors are open: in the photos one reads FRITESHUIS VLEMINCKX SAUSMEESTERS with a **Drinks** list (Coca‑Cola Regular, Coca‑Cola Zero, Fanta Orange, Sprite, Minute Maid Apple Juice, Chaudfontaine Still, Chaudfontaine Sparkling), the other **HOMEMADE** with a cone of fries marked with the three Amsterdam crosses, **SINCE 1957** and stars. Per Will, the **menus** are on those inner faces: **left, the sizes and prices; right, the sauces and prices**.
- Below the window a white wall with a tiled lower panel; inside, white tiles, a shelf of drinks, the fryers, servers in white shirts and black aprons.
- The queue: chrome posts with a **red** rope.

**The menus' contents, from the site.**
- **Fries**, three sizes: small, medium, large, in the paper cone.
- **Sauces**, the regular wall: 1 fries sauce · 2 mayonnaise · 3 tomato ketchup · 4 curry ketchup · 5 satay sauce · 6 sambal sauce · 7 joppie sauce · 8 piccalilly · 9 apple sauce · 10 special mix (curry ketchup, mayonnaise, onions) · 11 special mix (tomato ketchup, mayonnaise, onions) · 12 oorlog mix (mayonnaise, satay sauce, onions). The Belgian wall: 13 Belgian mayonnaise · 14 samurai · 15 American · 16 tartar · 17 andalouse · 18 hannibal · 19 cocktail · 20 garlic · 21 mustard · 22 spicy ketchup · 23 barbecue.
- **Prices: not published.** The site lists sizes and sauces but no prices on any page, and none of the found photos shows a readable price. **Open question for Will:** give the prices (for example from a recent photo), or use clearly illustrative ones.

**Changes to make.**
1. The doors become upper‑half leaves over the serving window only (counter to the window head), dark green outside, white inside; they still swing on the hours (item 5 above, unchanged).
2. Textures, in the one perm page once `perm-vram` is merged (it is being merged now): the left door's inner panel (sizes and prices), the right door's inner panel (sauces and prices), the cream sign (real lettering instead of bars), the hours card, and the neon cone sign. Drawn by a script from the text above, so they rebuild from the repository; the Drinks and HOMEMADE panels can follow if wanted.
3. Today's front: white walls, the red awning with a white edge, the neon cone sign, a red rope on the queue posts, black aprons on the servers.

```mermaid
flowchart LR
    S["vleminckxdesausmeester.nl<br/>photos + sauce list + sizes + hours"] --> T["menu text<br/>(prices: open question)"]
    T --> G["texture script<br/>(rebuilds from the repo)"]
    G --> P["perm page<br/>(after perm-vram)"]
    P --> D["door inner panels:<br/>left sizes, right sauces"]
    D --> O["shown while the doors are open<br/>11:00 to 19:00 (20:00 Thu)"]
```


**Menu photo research (2026-12-06).** A [recent customer photograph of the sauce menu](https://menu02.restaurantguru.com/m1/Vlaams-Friteshuis-Vleminckx-menu-ucz.jpg), listed as added one month ago on [Restaurant Guru](https://restaurantguru.com/Vlaams-Friteshuis-Vleminckx-Amsterdam/menu), shows a white multilingual board with black text, red accents, two sauce columns and prices: one sauce €1.10, two sauces or a double portion €1.60; starred items €2.00. This is a photographed menu, not confirmation of present prices. The shop’s [own site](https://vleminckxdesausmeester.nl/en/) gives the sauce names and hours. Find a legible fry-price board and inspect Google Maps menu photos before finalizing the art.


**Implemented in the fry-stall checkout (2026-12-06).** The front-row shop has upper-only, dark-green shutters with white inside faces and a separately drawn menu texture on each inner face: fries and prices on the left, sauces and prices on the right. Their existing time-driven animation and queue visibility remain in use. The fascia and hours card are textured; the awning is red with a white edge, the server has a black apron, and the queue has a red rope. A projecting cone identifies the shop. `fry_signage.py` paints these assets into four unused 256-pixel cells of the house atlas and `house_textures.py` includes them whenever the atlas is rebuilt.

The left board follows [this customer photo](https://menu02.restaurantguru.com/m1/Amsterdam-Vlaams-Friteshuis-Vleminckx-menu-zhb.jpg), listed as added three months ago on [Restaurant Guru](https://restaurantguru.com/Vlaams-Friteshuis-Vleminckx-Amsterdam/menu): small €3.90, medium €4.90, large €5.90 and tray €5.40. The sauce photograph above shows €1.10 for one sauce and €1.60 for two. These are dated photographic references, not verified current prices. The design simplifies the photograph to fit the miniature. The earlier open question about whether to invent prices is superseded by these photos. Google Maps menu-tab photos have not been verified here.

The level builds and the existing director and canal-clearance tests pass. Desktop open/closed captures show the shutters and interior. The checkout still cooks separate Room0 and Perm pages: the requested perm-vram integration is not present on this branch and remains outstanding. No device test has been performed for this update.

**Shutter opening update:** The upper shutters now swing 169.2° from closed, nearly flat against the facade, superseding the earlier quarter-turn description. The inner menu UVs were corrected for the outward-facing view. The level build, desktop capture, and both Dutch village tests pass.
