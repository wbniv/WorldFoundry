# Advent 24 Buildings: Inspect houses, a way to go from house to house up close

**Will, 2026‑12‑17:** "i need a way to move between viewing the advent houses in detail for verification purposes / what can we add to camera and controls to achieve this?", then "write up plan and implement full plan to show roof, sides, all days, etc".

**Status, 2026‑12‑17:** built. The script matches the model in 50,491 frames and the levels and the app build. All 120 views are looked at on the desktop, the Advent tests pass, and the app is on cast1. Will accepted it on the TV: “ok”. Done. Rank T4.

## Context

Twelve houses were corrected on 2026‑12‑17 and wait for Will’s look on the TV ([building detail](2026-12-03-advent-building-detail.md)). The level has a close-up for every door, but it doesn’t serve for checking houses:

- Left and Right do nothing in a close-up: the way to the next house leads back through the wide view.
- It ends by itself after about 13 s.
- Future days only shake: on 17 December, 18 to 24 can’t be visited.
- It looks at the door and keeps moving. Roofs and side walls are mostly out of the picture.

## Approach

A checkbox, **Inspect houses**, on the Camera page of Level Settings, off by default. With it on, OK on any house flies there and the camera stays until a key is pressed.

| Button | Tap | Hold |
|---|---|---|
| Left, Right | The house before, the house after, in the same view (24 and 1 are neighbours) | Turn round the house, to 110° either side |
| Up, Down | The next view, the view before | Closer, further away |
| OK | Back to the wide view | Level Settings, as now |

The five views, in order:

| View | What it is for |
|---|---|
| Whole house | The front and its place in the row |
| Door | Straight on. An open door shuts here, so it can be compared with its painted ring |
| Left side, right side | The side walls, seen past the neighbours |
| Roof | From above the front |

- **All 24 days.** A future house can be visited on any date, also outside December. Its door stays shut, so no surprise shows.
- **A tap counts when the key comes up** (within 0.5 s), so holding a key to turn the camera doesn’t also change the house.
- **The view is kept** from house to house, so one view can be compared along the whole village. A new house or view starts without the turn and zoom.
- **No engine change.** The level’s script, its reference model and one line in the settings holder.

```mermaid
stateDiagram-v2
    [*] --> Wide
    Wide: Wide view<br/>directions move the marker
    Fly: Flight<br/>1.2 to 2.5 s, over the roofs
    House: At a house<br/>camera stands still
    Wide --> Fly: OK
    Fly --> House: arrived
    House --> House: hold a direction<br/>turn, zoom
    House --> Fly: tap a direction<br/>next house or view
    Fly --> Fly: tap again<br/>change of mind
    House --> Wide: OK, or the setting switched off
```

### Where the camera stands

The houses are 10.4 m apart and up to 9 m wide, so a camera straight beside one would stand in its neighbour. Roofs and some walls are single meshes shared by many houses, so a neighbour can’t be hidden. Instead [`find_inspect_shots.py`](../../wflevels/advent_24_buildings/find_inspect_shots.py) reads the built scene and, for each of the 120 views, tries several hundred places and keeps the one that sees most of the part in question (90 rays each), with the eye at least 0.8 m from anything solid. It writes `inspect_shots.py`, which the model and the script both read. It must be run again when a house changes shape.

A flight blends the point looked at, the angles and the distance, not the eye’s position, so the camera swings round a house and not through it. Between houses it also rises.

### Files

| File | Change |
|---|---|
| `wflevels/advent_24_buildings/find_inspect_shots.py`, `inspect_shots.py` | New: the search and its result |
| `layout.py`, `timeline.py`, `forth.py` (same folder) | The numbers, the model, the script |
| `wfsource/source/oas/adventsettings.oas`, `.oad`, `.ht` | The checkbox |
| `tests/verify_advent_24_buildings_forth.py`, `tests/test_advent_inspect.py` | Script against model; the rules above |
| `scripts/check-advent-24-buildings.py --inspect` | The desktop pictures of all 120 views |

## Mockups

[![Day 19, whole house, with the remote and the settings row](2026-12-17-advent-inspect-houses/inspect-houses.png)](2026-12-17-advent-inspect-houses/inspect-houses.html)

The level’s own house models with the planned keys, views and flights. Use the arrow keys and Enter, or the buttons: tap to change house or view, hold to turn or zoom, and click the **Inspect houses** row to switch it off. The words beside the picture are only in the mockup; on the TV the number on the door tells the day. Its light and colours are simpler than the level’s. [Open the interactive mockup](2026-12-17-advent-inspect-houses/inspect-houses.html); built by [`build_mockup.py`](2026-12-17-advent-inspect-houses/build_mockup.py).

![The wide view, and day 19 whole, day 19 from the right and the roof of day 24](2026-12-17-advent-inspect-houses/views.png)

## Out of scope

Phone and tablet: a drag turns and a pinch zooms here too, but touch has never had a way to choose a house.

## Verification

1. `python3 wflevels/advent_24_buildings/timeline.py --selftest` and `tests/verify_advent_24_buildings_forth.py` in the container: the script follows the model in every house and view, with taps, holds, a change of mind in flight, and the setting switched off.

   ```
   $ python3 wflevels/advent_24_buildings/timeline.py --selftest
   timeline selftest: PASS (0 failures)
   $ python3 tests/verify_advent_24_buildings_forth.py
   dream: 1044 frames, worst position 2.39e-03 m, worst heading 1.83e-05 rev, 0 mismatches
   app: 50491 frames, worst position 9.40e-04 m, worst heading 2.36e-05 rev, 0 mismatches
   PASS
   ```

   **PASS.**

2. `tests/test_advent_inspect.py`: all 24 days can be visited on any date, future doors stay shut, a hold never changes the house, no time limit.

   ```
   $ python3 -m pytest -q tests/test_advent_inspect.py
   ..........                                                               [100%]
   11 passed in 14.26s
   ```

   **PASS.** The eleventh test came from step 4: no open door next door stands in a sight line.

3. `find_inspect_shots.py`: how much of each part is in sight, and no flight goes through a wall.

   ```
   FLIGHTS through a wall: 0 of 360 []
   whole [(0.51, 14), (0.57, 16), (0.58, 7), (0.58, 18)] median 0.79
   door [(1.0, 1), (1.0, 2), (1.0, 3), (1.0, 4)] median 1.0
   left [(0.74, 19), (0.79, 16), (0.8, 7), (0.81, 12)] median 0.86
   right [(0.57, 1), (0.66, 18), (0.7, 12), (0.77, 2)] median 0.86
   roof [(0.68, 7), (0.73, 5), (0.73, 23), (0.76, 20)] median 0.88
   ```

   **PASS.** The lists are the four lowest shares in sight, with their days. The first search had 6 flights through a wall; a least rise of 2 m and side views of 90° at most removed them. The check is of the planned path: the engine’s camera follows it a little behind and cuts corners.

4. Desktop pictures of all 120 views, looked at one by one.

   ```
   $ python3 scripts/check-advent-24-buildings.py --inspect --out /build/inspect/shots2
     ok   back in the wide view, marker on: 1 (want 1)
   PASS
   ```

   **PASS**, on the second walk, looked at on contact sheets, one per view. The first walk showed two faults. Day 4’s right side was hidden by day 5’s open door, because the search had only known the doors shut; it now counts the open doors too, and a test holds it. Days 11 and 16 had their roofs seen from 40° round, unlike the others; roof views now stay within 20°.

5. The whole Advent test set.

   ```
   $ python3 -m pytest -q tests/test_advent*.py
   526 passed in 1925.70s (0:32:05)
   ```

   **PASS**, on the build before step 4’s two corrections. After them, steps 1 and 2 were run again and pass; the other Advent tests were not.

6. cast1: install, check the installed hash, and the frame rate with the setting off.

   ```
   installed_sha256 35a3c735be1a8d5db0d7fb3b38c3fbc048bdb9a43b92aff069a0c0d15ff7d23d, status verified
   $ python3 scripts/advent-sky-fps.py --set night --window 72 analyse inspect-off
   inspect-off on=30.7 Night=29.9 on=30.0
   ```

   **PASS.** Job J‑dda1ee5987bd, one launch; the build before gave 31.3–31.8, 29.9–30.0 and 30.0 in three. With the setting on, going round days 17, 18, 24 and 1 with the remote’s keys (job J‑7145bfadc30a, the build before the shorter help text), the whole run averaged 35.4 fps. The setting was off again at the next launch.

7. Will’s look on the TV.

   Will, 2026‑12‑17, asked whether the keys and views work: “ok”. **PASS.**

### Checklist

- [x] **Steps recorded.** All seven.
- [x] **Tests.** `test_advent_inspect.py` 11 passed; Advent set 526 passed (see step 5).
- [x] **Regression guard.** The open-door test fails on the old camera places (“day 5's open door hides day 4, right”) and passes on the new.
- [x] **Baseline failures.** None in the Advent set.
- [x] **Generated files fresh.** `.oad`, `.ht`, `.lev`, `.blend` and `inspect_shots.py` rebuilt after the last change to each source.
- [x] **Real target.** cast1, with the remote’s keys.
- [x] **Before and after evidence.** Frame rate, step 6.
- [x] **Shared state restored.** The new app stays on cast1 on purpose; the jobs changed no setting for good.
- [x] **Docs.** This plan, its mockup and the level’s README.
- [x] **TODO.** Moved to Done.
- [x] **Commits.** On `2026-new-level`.
- [ ] **Cleanup.** The worktree goes when Will has approved the houses themselves (the building detail item).

**Not verified:** touch; the Pixel and the tablet; the whole Advent set again after step 4’s corrections; on the TV, only days 17, 18, 24 and 1 were photographed.
