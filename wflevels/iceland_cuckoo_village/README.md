# Yule Lads' Cove (grey-box)

An Icelandic cuckoo clock village (idea 13): thirteen Yule Lads in bays cut into a turf bank above a cove, a clock in
the timber gable of the central farmhouse, and a clockwork puffin in a burrow beside the dial. At the hour all
thirteen walk out to their marks, advance along the lane while each acts out his own mischief, and go home; the
puffin bobs the hour. Sheep-Cote Clod, Door Slammer and Candle Beggar take the quarters.
[Plan](../../docs/plans/2026-12-02-icelandic-cuckoo-village.md) ·
[village HOWTO](../../docs/howto/cuckoo-clock-village.md)

**State: phases 2 and 3 (grey-box and clock first).** Placeholder blocks, no skydome, no settings holder, no sound,
not in the 3D Clocks bundle. The level id `iceland_cuckoo_village` never changes once saved Dream choices use it.

| File | What it is |
|---|---|
| `layout.py` | every number: imports the plan's `layout_data.py` and adds the bays' frames, homes and doorsteps, the cast and their gestures, the hatch and puffin, the Journey's look points, the mailboxes |
| `timeline.py` | the reference model: every pose from the local clock; `python3 timeline.py` runs its self-test |
| `forth.py`, `director.py` | compile the same formulas to the level's zForth director |
| `scene.py`, `materials.py` | the grey-box geometry (pure Python) and its flat colour atlas |
| `clearance.py` | build gate: the Journey and its near plane clear the scene (all 24 houses); the front view sees the dial, hatch, puffin, 13 lads and 13 marks |
| `generate.py`, `build.sh` | the Blender export and the build (Blender container, then levcomp and iffcomp) |
| `capture.py`, `contact.py` | real-engine desktop captures at any local time, each checked against `timeline.py` before it is taken; contact sheets |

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

`capture.py` takes `--still`, `--houses N` and `--lights-off`. They set the **override cells** that stand in for the
plan's settings until the phase-5 `IcelandVillageSettings` holder exists: global user mailboxes 299 (non-zero:
Still), 298 (non-zero: Houses = value − 1) and 297 (non-zero: Window lights off); 0 is the plan's default (Journey,
13 houses, lights on). Phase 5 replaces the director's three words `ic-still`, `ic-houses` and `ic-lights` with
`property@` reads of the holder.

## The show (local time)

| When | What |
|---|---|
| `:00`–`:03` | gates open; all thirteen walk out of their bays to thirteen fixed marks on the curved lane |
| `:03`–`:16` | the line advances 1.6 m to the left in four steps (one every 3 s, walked in 1.5 s) while each repeats his gesture, staggered 0.23 s from his neighbour |
| `:16`–`:22` | they turn to their bays, walk to a point on each bay's axis past the open gate leaves, turn to face the camera and back in |
| `:22`–`:23.5` | gates close |
| `:01`, then every 1.4 s | the puffin bobs, 1 to 12 times (12 at noon and midnight; the last starts at `:16.4`); it is back in by `:18.8` and the hatch shut by `:23.5` |
| `:15`, `:30`, `:45` | Sheep-Cote Clod, Door Slammer, Candle Beggar: 8 s solo, out 1.95 m along the bay's axis and back |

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

## Not yet (later phases)

No skydome (a plain sky box stands in; phase 4 paints the panorama), no final art, no sound, no settings holder
(phase 5), not in the 3D Clocks bundle, not measured on a Chromecast (phase 6).
