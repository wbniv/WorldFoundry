# Yule Lads' Cove (grey-box)

An Icelandic cuckoo clock village (idea 13): thirteen Yule Lads in bays cut into a turf bank above a cove, a clock in
the timber gable of the central farmhouse, and a clockwork puffin in a burrow beside the dial. At the hour all
thirteen walk out to their marks, advance along the lane while each acts out his own mischief, and go home; the
puffin bobs the hour. Sheep-Cote Clod, Door Slammer and Candle Beggar take the quarters.
[Plan](../../docs/plans/2026-12-02-icelandic-cuckoo-village.md) ·
[village HOWTO](../../docs/howto/cuckoo-clock-village.md)

**State: phases 2 to 5 (grey-box, clock first, dressing, settings).** Original procedural models, a procedural
skydome and the `IcelandVillageSettings` holder; no sound, not in the 3D Clocks bundle, not measured on a Chromecast.
The level id `iceland_cuckoo_village` never changes once saved Dream choices use it.

| File | What it is |
|---|---|
| `layout.py` | every number: imports the plan's `layout_data.py` and adds the bays' frames, homes and doorsteps, the cast and their gestures, the hatch and puffin, the Journey's look points, the mailboxes |
| `numerals.py` | the dial's three label styles (runes, Roman, Arabic): the rune row with its sources, the stroke glyphs and the fit check |
| `timeline.py` | the reference model: every pose from the local clock; `python3 timeline.py` runs its self-test |
| `forth.py`, `director.py` | compile the same formulas to the level's zForth director |
| `scene.py`, `materials.py` | the geometry (pure Python): bank and bays, gable and dial, the 13 lads and their props, puffin, turf farms, huts, fish racks and church, basalt cliff and headland, beach, waves, waterfall, stream, smoke, grass, lamps; and its flat colour atlas |
| `paint_sky.py`, `iceland-panorama-source.png` | the skydome's daylight panorama, painted procedurally (fixed seed); `clock_common/sky_dome.py` tints it for dusk and night |
| `clearance.py` | build gate: the Journey and its near plane clear the scene (all 24 houses); the front view sees the dial, hatch, puffin, 13 lads and 13 marks |
| `generate.py`, `build.sh` | the Blender export and the build (Blender container, then levcomp and iffcomp) |
| `capture.py`, `contact.py` | real-engine desktop captures at any local time and settings, each checked against `timeline.py` before it is taken; contact sheets |

## Build, test, capture

From the repository root:

```sh
bash wflevels/iceland_cuckoo_village/build.sh            # -> wflevels/iceland_cuckoo_village-standalone.iff
scripts/in-linux-container.sh python3 -m pytest -q tests/test_iceland_cuckoo_village.py
scripts/in-linux-container.sh scripts/build-wf-game-container.sh   # once: /build/wf-game/src/engine/wf_game
scripts/in-linux-container.sh bash -c 'xvfb-run -a -s "-screen 0 1280x720x24" python3 \
    wflevels/iceland_cuckoo_village/capture.py --engine /build/wf-game/src/engine/wf_game /build/iceland-caps \
    10:08:00 --still'
```

`capture.py` takes `--still`, `--houses N` and `--lights-off`, passed to the engine as
`--property=IcelandVillageSettings.<field>=<value>`. Rebuild the container engine after any change to the type
(`scripts/in-linux-container.sh scripts/build-wf-game-container.sh`), or it stops at "Missing editable descriptors".

## Settings (hold OK for one second; the phone's Dream form)

`IcelandVillageSettings` (`wfsource/source/oas/icelandvillagesettings.oas`, appended after `AdventSettings`):

| Field | Values | Default | What it does |
|---|---|---|---|
| Window lights | On / Off | On | windows and lamps glow from dusk to dawn in a fixed stagger |
| Camera motion | Journey / Still | Journey | the tour, or the front view held |
| Houses | 0 to 24 | 13 | the first n house sites with their windows and smoke; the bays and the show never change |
| Seasonal events | On / Off | On | **no effect yet**: no date-based event is built; the lads and the puffin appear all year |
| Numerals | Runes / Roman / Arabic | Runes | the dial's 24-hour labels: the Elder Futhark row in order (hour n is the n-th rune, 00 the 24th), XXIV and I–XXIII, or 00–23 (added 2026‑12‑11) |
| Show framerate, Mipmapping | | | the global sheet |

The director's words `ic-still`, `ic-houses`, `ic-lights` and `ic-numerals` read them with `property@ ( actor field -- value valid )`,
the field indices taken from the catalog tool at export (`actor-map.json` keeps them); an absent holder or field gives
the default. No Sound until the level has audio. The phone asset is
`android/screensaver/src/clocks/assets/iceland-cuckoo-village-settings.json` (made by `build.sh`); the level reaches
the Clocks roster in phase 6.

**Recipe corrections** made while following docs/level-building.md's "Adding a settings object to a level" for the
first time (2026‑12‑10, same commit): no apostrophes in names or strings, as well as no commas (`prep` swallowed
`Yule Lads' Cove,1` into the sheet name); build `oas2oad` fresh and pass the oracle's `--types` and `--objects-lc`
(the stale binary's `.oad` did not reproduce); `gen-oas-headers` regenerates all seven `objects.*` files, including
the four the recipe said to edit by hand (and it had `objects.lc` and `objects.names` the wrong way round); new files
under `wfsource/` can be hidden by a local `.git/info/exclude`; how to run the host tasks in a container; a VM test
needs `: property@ 178 sys ;`; the roster audit does not list a level that is not yet in the pack.

## The show (local time)

| When | What |
|---|---|
| `:00`–`:03` | gates open; all thirteen walk out of their bays to thirteen fixed marks on the curved lane |
| `:03`–`:16` | the line advances 1.6 m to the left in four steps (one every 3 s, walked in 1.5 s) while each repeats his gesture, staggered 0.23 s from his neighbour |
| `:16`–`:22` | they turn to their bays, walk to a point on each bay's axis past the open gate leaves, turn to face the camera and back in |
| `:22`–`:23.5` | gates close |
| `:01`, then every 1.4 s | the puffin bobs, 1 to 12 times (12 at noon and midnight; the last starts at `:16.4`); it is back in by `:18.8` and the hatch shut by `:23.5` |
| `:15`, `:30`, `:45` | Sheep-Cote Clod, Door Slammer, Candle Beggar: 8 s solo, out 2.3 m along the bay's axis and back |

Journey: four eased laps a quarter (223 s each, the plan's "about four minutes"), each from and back to the front
view, which holds for the show (24 s on the hour, 8 s at the quarters). Still: the front view.

## Grey-box changes to the plan's layout numbers

`layout_data.py` is unchanged and still passes its checks; the level overrides these, each found by a gate or the
first engine capture, and the HOWTO's layout checks still pass on the level's houses (`layout.checks()`).

1. **Front eye and dial**: from the plan's eye (0, −17.5, 8) the bowl's ends fall outside the 91.5° horizontal
   field (bays 1 and 13 were cut off in the first capture, and the procession's advance carries lad 1 further out).
   The eye moves back over the cove to (0, −26, 9) looking at (0, 5.5, 4.6); the dial grows from r 1.5 to 1.95 and
   rises to z 7.0 (into the pediment), 10.7 % of the picture height. `timeline.py`'s self-test now checks that every
   lad, prop and gate stays inside the picture's width. The alternative was to shorten the arc.
2. **Gates**: low wicket gates (0.75 m), so the lads stay visible in their bays between shows (HOWTO C3).
3. **Stream**: it ran down x = 18.6 to 19.6, across bay 13's doorstep and mark; it now runs east of the bank's end.
4. **Puffin ledge**: (−19, −4) sat on mark 1; the mechanical puffins' rock now stands on the beach at (−21, −10.2).
5. **House sites 19, 20 and 23** (fish sheds): on the front view's sightlines to marks 1, 2, 12 and 13 once Houses
   passed 18; moved seaward onto the beach, below those sightlines.

The Journey's keyframes gained look points and in-between stops (over the western terraces, along the ridge's foot,
past the stream's mouth, seaward of the sheds) for the clearance gate. The dial and lit windows use the prelit
material so they read at night; the puffin's burrow is light so the black bird reads against it.

## Phase 4: dressing

- **Cast at 1.5 times** (Will, decision 6): the lads stand 1.8 to 3.2 m tall, 38 to 66 px in the 720p front view at home
  and 45 to 77 px on their marks (the grey-box's were about 25 px); the puffin is 0.96 m, 19 px out on its shelf. Each
  lad has his own build (leg length, shoulders, belly, beard, nose, eyes, hat) as well as his robe and prop. To fit
  them the bay openings rose from 2.6 to 3.3 m, the bays deepened from 1.3 to 1.8 m, the bank to 3.9 m and the hatch to
  1.3 × 1.2 m (centre z 4.9); the bays' arc, pitch, width and count are the plan's. The terraces behind the bank rose
  (1.8 m by y = 7.5, 4.2 m at the ridge's foot) so the houses still show over it. The turns at :16 and :19 take 1 s.
- **Dial (HOWTO D6; Numerals, 2026‑12‑11):** one upright ring of 24-hour labels at a time, 00–11 before noon and
  12–23 after, in the Numerals style: runes (default, cells 287 and 288), Roman (289, 290) or the seven-segment Arabic
  digits it shipped with (281, 282), the German village's style. `numerals.py` holds the rune row, the Roman labels
  and the stroke glyphs (flat faces, two triangles a stroke; no font), and `python3 numerals.py` prints the mapping.
  At 720p the dial is about 80 px across: Arabic digits are 7 to 8 px tall, runes about 11 px, Roman about 6 px.
  Sixty minute ticks round the rim; the dial is prelit.
- **Skydome:** `paint_sky.py` paints open Atlantic across the front, distant low flat-topped volcanic slopes over moss
  behind, broken cloud; no buildings, people, animals or text. Radius 37, height 26, centre z 3.5, horizon 0.62; the
  Journey stays within 73 % of its radius (clearance.py checks). Only the layers a moment needs are drawn (cells 284 to
  286), as Lantern Bridge does.
- **Village:** three-gabled turf farms with timber fronts, white bargeboards, doors and windows (a shoe on one sill),
  turf huts, open fish-drying racks with fish hanging, a tarred timber church with white trim; chimneys with drifting
  translucent smoke (`IcelandCove-smoke`, `wf_opacity` 0.45) on every farm and hut (the smoke follows the Houses count;
  each chimney's stack ends inside its cap, because a shared top plane flickered: tests/test_iceland_cuckoo_village_faces.py); hexagonal basalt columns along the cliff and on the
  headland rock; foam lines running up the black beach; the waterfall's streaks and plunge pool; grass groups; five
  mechanical puffins on the ledge turning their heads; four lamps (cell 280, Window lights and night); the boat with a
  wheelhouse. Solid models are single-sided; water, foam and grass use a double-sided material; windows, lamps and
  the dial use the prelit material.

### Budget (desktop counts; not measured on a device)

| | Yule Lads' Cove | Lantern Bridge | Cloudgate Gompa |
|---|---|---|---|
| Actors (actor map) | 167 | 78 | 235 |
| Mesh actors drawn, day / night / dusk, Houses 13 | 112 / 126 / 123 | | |
| Mesh actors drawn, day, Houses 24 | 129 | | |
| Triangles drawn, day / dusk (dome included) | 20 510 / 26 374 | 14 140 (town, without the dome) | |
| Texture pages | one 1024 × 1024 permanent page (atlas and three sky layers) | 1024 pages | |
| Standalone file | 3.5 MB (ROOM 48 MB, as Lantern Bridge) | 3.1 MB | 55.8 MB |

Each mesh actor has one material, so mesh actors drawn is the draw-call count. Against Lantern Bridge (the cast1
reference that holds its frame rate) this is about 1.5 times the draw calls and triangles; Cloudgate, which needed a
30 fps pass, has more actors. If cast1 is short, the first reductions, none touching the thirteen: merge the 19 smoke
actors into a few groups (about −15 calls), merge the 24 lit-window actors into 8 stagger groups as Lantern Bridge
does (but then lights no longer follow the Houses count house by house), drop the grass groups and ledge puffins to
static meshes, and simplify the basalt columns (about 1 100 triangles).

### Known issue

During the dawn and dusk crossfades (05:30–06:30, 17:30–18:30) faint light lines trace the dome's triangle edges, with
one darker arc, visible at 1:1. Lantern Bridge shows the same artifact more faintly (captured 2026‑12‑09 for comparison),
so it comes from the shared `clock_common/sky_dome.py` translucent layers, probably made more visible by this
panorama's stronger cloud contrast. Not fixed here (shared builder; no engine changes). By day and by night (one
layer) there are no lines, seams or gaps.

## Not yet (later phases)

No sound (and so no Sound control), no seasonal event behind Seasonal events, not in the 3D Clocks bundle and not
measured on a Chromecast (phase 6).
