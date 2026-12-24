# A starry sky for the Triple-axis Tourbillon

**Status:** planned 2026‑12‑24, nothing built. · **Asked:** "change turbillion's background (does it have any?) to be a skydome with stars that twinkle and such"

## Does it have a background now?

Only a flat colour. [`generate.py`](../../wflevels/triple_axis_tourbillon/generate.py) has one `Color` matte, `0x21180f` (a very dark brown), which clears the screen behind the clock. There is no sky mesh and no picture. An earlier background panel was removed ([first plan](2026-11-24-triple-axis-tourbillon.md)).

![Today: desktop engine, 22:08, flat brown behind the clock](2026-12-24-tourbillon-starry-sky/before.png)

## What you will get

The clock floating inside a sphere of stars:

- **A deep blue night sky** with a faint Milky Way across it.
- **About 1,600 faint stars** that hold still and **240 brighter ones that twinkle**, thirty of them four-pointed.
- **A shooting star** now and then, under a second long.
- **The stars stay at infinity.** The camera circles the clock and the sky turns behind it without sliding.

[![Mockup: the clock under the proposed night sky, with the new settings](2026-12-24-tourbillon-starry-sky/sky.png)](2026-12-24-tourbillon-starry-sky/sky.html)

The [live mockup](2026-12-24-tourbillon-starry-sky/sky.html) twinkles and lets you try the settings. It is today's engine capture with the brown cut out and the sky drawn by the page, using the plan's star counts and the engine's camera projection. It is **not** an engine capture, and the clock does not move in it.

## Decisions I have made for you

Each can be changed before or after the build.

| Decision | Why | If you want otherwise |
|---|---|---|
| **A whole sphere, not a dome on a horizon.** No ground. | The camera looks down: over its 60 s route, about 65% of the sky in the picture is below eye level. A half dome would leave that empty. | A dome with a dim ground or horizon. |
| **Sky = Stars by default**, whatever the time. | You asked for twinkling stars, and in daytime a sky that follows the clock would show none. | Default to **Follow Time of day**. |
| **Twinkle = Real by default**: little high up, more near the horizon. | Your correction on the Advent sky, "i think the stars twinkle too fast. model reality". The amounts come from that [measured table](2026-12-13-advent-night-sky.md#natural-twinkle-20261217). | **Lively** (twice the amount) is a setting. |
| **Stars are small shapes, not painted into a texture.** | A panorama stretched round a sphere gives about 3 texels a degree against about 18 screen pixels at 1080p, so painted stars would be soft blobs. | None proposed. |
| **The clock's own lights do not change.** | This is about the background. At Night the clock is already dim; against a lighter sky it may read as a silhouette. I will look at it on the TV. | Lift the night light a little. |
| **No moon.** | Not asked for. The repo can draw the real phase ([moon phase and glow](../howto/cuckoo-clock-village/moon-phase-and-glow.md)), which would suit a watchmaker's piece. | Say the word and it joins this plan. |

## Settings

Three new rows in the Triple-axis Tourbillon level settings:

| Setting | Values | Default | What it does |
|---|---|---|---|
| **Sky** | Stars, Follow Time of day, Plain | Stars | **Stars:** always night. **Follow Time of day:** blue by day, a warm band at dawn and dusk, stars at night, driven by the existing Time of day setting. **Plain:** today's brown. |
| **Twinkle** | Off, Real, Lively | Real | Lively doubles the real amount. |
| **Shooting stars** | On, Off | On | One roughly every 40 s to 90 s, at the same moments for the same clock time. |

[![Follow Time of day at dusk and by day, and Plain](2026-12-24-tourbillon-starry-sky/states.png)](2026-12-24-tourbillon-starry-sky/sky.html)

*Mockup states: Follow Time of day at Dusk, at Day, and Plain. The clock keeps its night lighting in all three pictures; in the engine its lights follow Time of day as they do now.*

## How it works

No engine code. The sky is built from **Mesh mattes**, which the engine draws round the camera's eye, behind the world, and only on pixels the clock left empty ([Backgrounds](../level-building.md#backgrounds--the-matte)).

```mermaid
flowchart TB
    subgraph SKY["Mesh mattes, drawn farthest first"]
        direction TB
        B["Base sphere, radius 100<br/>painted gradient and Milky Way<br/>(night; dusk and day for Follow)"]
        S["Faint stars, one mesh<br/>about 1,600, never change"]
        T["24 twinkle groups<br/>10 bright stars each,<br/>one colour, one material"]
        M["Shooting star, one streak"]
    end
    D["Director script,<br/>every frame"] -->|"visibility"| B
    D -->|"visibility"| S
    D -->|"opacity of each group"| T
    D -->|"visibility, turn, opacity"| M
    C["Wall clock<br/>minute and second"] --> D
    P["Settings:<br/>Sky, Twinkle, Shooting stars,<br/>Time of day"] --> D
    B --> S --> T --> M --> W["Then the clock, on top"]
```

- **The pieces are generated by a script** in the level's folder, seeded, so a rebuild gives the same sky. The base texture is painted procedurally at 512 × 256, or 1024 × 512 if the gradient bands.
- **Why 24 groups.** The engine can fade an actor's first material only, so each group is one actor of one colour. The Advent sky started with 4 groups and you saw no twinkling; it ended with one actor per star. 24 groups, each spread over the whole sphere, puts neighbours in different groups for much less than 240 actors.
- **Groups are banded by height.** Six groups in each of four bands (0° to 10°, 10° to 20°, 20° to 30°, above 30° from eye level), so low stars can twinkle more, as real ones do.

### Twinkle

Each group's brightness is a sum of three sines with different periods, a fixed function of the clock. Nothing is random at run time, so a restart, a clock jump or a resume shows the right picture at once. Every period divides an hour exactly, so nothing jumps when the hour turns.

```mermaid
sequenceDiagram
    participant C as Clock
    participant D as Director
    participant G as Twinkle group (of 24)
    C->>D: minute and second, with the fraction
    D->>D: t = minute × 60 + second
    D->>D: n = sum of three sines at this group's periods
    D->>G: opacity = steady + n × amount(band) × strength × night
    Note over D,G: Twinkle Off: strength = 0, stars steady. Sky Plain: every matte hidden
```

`night` is 1 for Sky = Stars. For Follow Time of day it is one minus the daylight value the level already computes for its lights (`tb-vday`).

### Sky setting

```mermaid
stateDiagram-v2
    [*] --> Stars
    Stars --> Follow: Sky = Follow Time of day
    Follow --> Plain: Sky = Plain
    Plain --> Stars: Sky = Stars
    state Follow {
        direction LR
        Night --> Dawn: 05:30
        Dawn --> Day: 06:30
        Day --> Dusk: 17:30
        Dusk --> Night: 18:30
    }
```

## Files

| File | Change |
|---|---|
| `wflevels/triple_axis_tourbillon/sky.py` (new) | Star positions, group and band for each star, twinkle periods. Pure Python, no Blender, so it can be tested. |
| `wflevels/triple_axis_tourbillon/generate.py` | Builds the mattes from `sky.py`, using the dome mesh in [`sky_dome.py`](../../wflevels/clock_common/sky_dome.py). Adds the sky words to the director. New actors go **after** the existing ones, so their numbers do not move. |
| `wfsource/source/oas/tourbillonsettings.oas` and its generated `.oad`, `.ht` | The three settings. New settings fields are pre-approved engine changes. |
| `android/screensaver/src/clocks/assets/triple-axis-tourbillon-settings.json` | Regenerated for the phone and TV settings screens. |
| `tests/test_tourbillon_sky.py` (new) | See Verification. |

**Two things to watch, because other sessions have uncommitted work in this tree.** `task gen-oas-headers` can rewrite Færy Garden's headers too, and only the tourbillon's are mine to commit. A Clocks pack built here also contains whatever else is uncommitted.

## Cost

Unmeasured. The mattes draw only the uncovered pixels, but behind this clock that is most of the screen. The tourbillon's frame rate on cast1 is not recorded anywhere I found, so Phase 0 measures it first. The floor is 30 fps. If the sky breaks it, the order of cuts is: the 512 × 256 texture stays, then fewer faint stars, then 12 twinkle groups.

## Phases

| Phase | Work | Tier |
|---|---|---|
| 0 | Measure today's tourbillon on cast1, three launches. Check in the desktop engine that a turned Mesh matte turns (the shooting star needs it; if not, it becomes a few fixed streaks shown in turn). | T2 |
| 1 | `sky.py`, the base sphere and the faint stars; the **Sky** setting with Stars and Plain. | T3 |
| 2 | Twinkle groups, shooting star, Follow Time of day, the other two settings, tests. | T3 |
| 3 | Rebuild the Clocks pack, install on cast1, measure, look at it on the TV. | T3 |

## Verification

1. `sky.py` tests: 240 bright stars in 24 groups of 10, six groups a band; each band inside its height limits; every twinkle period divides 3,600 s; no star's opacity leaves 0 to 1 at Lively; the same seed gives the same sky.
2. The director in the real zForth VM agrees with `sky.py` for every group's opacity at 00:00:00, 05:59:59, 12:00:00, 17:59:59 and 23:59:59, and after a jump backwards.
3. The existing tests still pass: `tests/test_triple_axis_tourbillon.py`, `tests/test_clocks_settings_forth.py`, `tests/test_clock_time_of_day.py`, and the hand, cage, bead and camera checks in [`capture_pc.py`](../../wflevels/triple_axis_tourbillon/capture_pc.py).
4. Desktop captures at three points of the camera route with Sky on Stars: stars visible all round, above and below the clock; no seam, gap or edge of the sphere.
5. Desktop captures a few seconds apart with Twinkle Real differ in the bright stars only; with Twinkle Off they match.
6. Sky Plain gives the same picture as today, pixel for pixel, at a frozen clock.
7. Follow Time of day captured at Day, Dusk and Night.
8. cast1, three launches of the built pack: frames per second recorded next to the Phase 0 figure, at least 30. Install verified by hash.
9. On the TV: the twinkling can be seen and is not distracting, and the clock still reads at Night. That is your call.

### Checklist

- [ ] **Steps recorded.** Every numbered step above has its raw output and a PASS/FAIL.
- [ ] **Tests.** Added or updated, then run in the project's containers.
- [ ] **Regression guard.** A fixed bug gets a test that fails before the fix and passes after.
- [ ] **Baseline failures.** Any failure that already existed is named.
- [ ] **Generated files fresh.** Level and settings files rebuilt from the sources; drift explained.
- [ ] **Real target.** Ran on cast1; job IDs recorded.
- [ ] **Before and after evidence.** Captures from both sides, with paths.
- [ ] **Shared state restored.** Screensaver selection and settings on cast1 read back.
- [ ] **Docs.** The [tourbillon plan](2026-11-24-triple-axis-tourbillon.md) and any README that describes the background.
- [ ] **TODO.** Moved to Done, or `[verify T3]`, linking this plan.
- [ ] **Commits.** Only my own files staged; commits listed and pushed.
- [ ] **Cleanup.** `build/tourbillon-sky/` removed.

**Not verified:** nothing has been built yet. The mockup's sky is drawn by a web page, so its colours, star sizes and twinkle speed are a proposal, not an engine result.
