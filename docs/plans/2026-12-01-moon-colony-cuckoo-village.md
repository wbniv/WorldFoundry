# Moon Colony: a cuckoo clock village

**Status: plan written 2026‑12‑01, awaiting Will’s review. Nothing is built.**

It follows the [cuckoo clock village HOWTO](../howto/cuckoo-clock-village.md). Idea 50 on the [village ideas list](../investigations/2026-12-01-cuckoo-village-ideas.md). It is the next cuckoo clock after the [German](2026-11-21-cuckoo-village.md) and [Dutch](2026-11-24-dutch-cuckoo-village.md) villages: a tabletop moon base around a lander-mast clock tower. Astronauts, a rover and a robot parade on the hour, and a space dog in a bubble helmet barks the count.

## Visual target

[![Lunar day: eight domes, a greenhouse, a landing pad, the lander-mast clock tower showing 10:08, and Earth above](2026-12-01-moon-colony-cuckoo-village/village-day.png)](2026-12-01-moon-colony-cuckoo-village/village-day.html)

[![Night: the same colony with warm dome windows](2026-12-01-moon-colony-cuckoo-village/village-night.png)](2026-12-01-moon-colony-cuckoo-village/village-night.html)

[![The hourly performance: the space dog in its hatch calling the hour while four performers bound round the balcony loop](2026-12-01-moon-colony-cuckoo-village/parade.png)](2026-12-01-moon-colony-cuckoo-village/parade.html)

These are layout drawings, not engine captures.

- **The model.** A slab of grey regolith with shallow craters, 8 to 12 pressure domes, a glass greenhouse, a landing pad with a small rocket, connecting tracks and the tower. Domes face different directions in irregular clusters.
- **The tower.** An open lattice mast carries a white capsule with the dial. A hatch for the dog sits below the dial, above a balcony with four visible bays.
- **Skydome.** A full dome around the whole camera route, as the [village HOWTO](../howto/cuckoo-clock-village.md#world-and-light) requires: a lunar horizon of grey ridges and crater rims, a black star field and one Earth. No other buildings. It has day and night versions: ridges are sunlit by day and dim, Earth-lit at night.
- **Dial.** As in the German village: at least 10% of picture height in the performance view, high contrast, both hands continuous.

## Layout and camera route

![Top-down layout: tower and balcony loop in the middle, eight domes joined by tracks, greenhouse front left, landing pad and solar array front right, radio dish and rover garage behind, and a six-stop camera journey around the slab](2026-12-01-moon-colony-cuckoo-village/layout.png)

World units have the tower at the origin with its front facing the viewer. The slab is about 16.4 × 13.4 units. Positions are a starting point for the grey-box, drawn by [build_layout.py](2026-12-01-moon-colony-cuckoo-village/build_layout.py).

| Stop | The moving camera sees |
|---|---|
| 1 · Landing track | The tower ahead; also the performance and Still view |
| 2 · Greenhouse | Low and close past the glass, the west domes behind |
| 3 · Radio dish | The colony from behind the domes |
| 4 · Rover garage | Rovers parked, the back of the tower, ridges beyond |
| 5 · East domes | Windows close up |
| 6 · Landing pad | The rocket and solar array, easing back to 1 |

## The performers

| Slot | Performer | Solo | Silhouette |
|--:|---|---|---|
| 1 | Commander (orange stripe) | `:15` | Bounds forward, salutes, bounds back |
| 2 | Six-wheel rover | `:30` | Rolls out, spins its dish, reverses home |
| 3 | Robot | `:45` | Steps out, head turns a full circle |
| 4 | Cadet (blue stripe) | `:00` | Bounds forward, then leads all four round the loop |

The animal is the **space dog**. On the hour the hatch opens, the dog pushes out and barks once per hour (1 to 12; noon and midnight give 12). It bobs with each bark even when muted.

**Low gravity** is what sets this parade apart: walkers travel in long, slow bounds, with height `h = H · 4p(1−p)` for each bound’s progress `p`. The rover stays on the ground. Every pose is a function of the wall-clock sample; nothing is simulated and no physics runs.

## Timeline

The schedule is the German village’s, so the director and its tests can be adapted from `wflevels/cuckoo_village/timeline.py`.

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: quarter or hour approaching
    Hold --> Solo: 15, 30, 45 past
    Hold --> Parade: on the hour
    Solo --> Journey: after 8 s
    Parade --> Journey: settled by 24 s
```

```mermaid
sequenceDiagram
    participant T as Local wall time
    participant D as Dial
    participant P as Four performers
    participant S as Space dog
    participant C as Camera
    T->>D: continuous hand angles
    T->>C: move to the tower front before the event
    T->>P: 15, 30, 45 solos, then the hourly parade
    T->>S: hatch opens, 1 to 12 barks at 1.4 s spacing from 00:01
    T->>C: release at 00:24 and rejoin the journey
```

Starting mid-event, resuming, or a clock correction shows the correct pose at once and **never replays missed barks**.

## Lighting

A fixed local-time schedule, as in the German village: day until 17:30, dusk to 18:30, night until 05:30, dawn to 06:30. At night the dome windows turn warm amber with a fixed per-window stagger, and the fill cools. Earth stays fixed and the stars do not twinkle.

## Settings

One `MoonColonySettings` object, opened by holding A (the remote’s OK button) for one second.

[![Level Settings form for the moon colony](2026-12-01-moon-colony-cuckoo-village/settings.png)](2026-12-01-moon-colony-cuckoo-village/settings.html)

| Setting | Values | Default |
|---|---|---|
| Sound | On / Off | On |
| Window lights | On / Off | On |
| Camera motion | Journey / Still | Journey |
| Domes | 0–12 slider | 8 |

All fields are live. The Orientation setting follows the pack’s shared implementation.

## Build

```mermaid
flowchart LR
    G["Blender generator<br/>wflevels/moon_colony"] --> L[".lev"]
    L --> I["build_level_binary.sh<br/>standalone .iff"]
    M["timeline.py<br/>reference model"] --> F["zForth director"]
    F --> L
    M --> V["VM test: director vs model"]
    F --> V
    I --> C["Desktop engine captures"]
    C --> Q["3D Clocks pack and devices"]
```

No engine changes. If one turns out to be needed, it gets a written proposal and Will’s permission first.

1. **Layout.** Block out slab, domes, tower and camera route; render review stills.
2. **Models.** Tower, four performers, dog, hatch, domes, props and the skydome. Record triangle and texture counts, compared with the German village’s 21,206-triangle tower.
3. **Director.** `timeline.py` first, then the Forth director, with the bound curve and the barks.
4. **Camera.** A closed journey of about four minutes with performance holds. Check the route against the geometry as the Dutch village did.
5. **Settings and sound.** Settings object, capabilities file, an original or licensed bark.
6. **Pack and devices.** With the clock batch, following the [pack HOWTO](../howto/combine-levels-chooser-and-screensaver-launch.md).

## Verification

1. `bash wflevels/moon_colony/build.sh` regenerates the level from a clean checkout.
2. The director run in the real zForth VM matches `timeline.py` for dial, performers, dog, windows and camera at each quarter, the hour, 10:08, 12:00, midnight, dusk and dawn.
3. At 12:00 the dog gives 12 barks and at 13:00 one; muted, it bobs the same number of times. A start at `:00:10` plays only the remaining barks.
4. Clock jumps forward and back produce the correct pose with no burst of sound.
5. Desktop captures show the wide view by day and night, a solo, the parade and the dog, with the dial readable and nothing covering it.
6. The camera route keeps its near plane clear of all geometry through a full loop, and the skydome shows no seam, gap or clipping from any point on it, by day or night.
7. Each setting visibly changes the running level.
8. On the Chromecasts: record a quarter and an hour with audio, and FPS over a sustained run.

## Open questions

1. **Parade:** two astronauts, rover and robot (recommended), or four astronauts?
2. **Dog:** barks only (recommended), or a howl at noon and midnight?
3. **Name:** “Moon Colony” (recommended) or something else for the level and pack entry?
