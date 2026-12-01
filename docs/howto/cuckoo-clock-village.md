# How to build a cuckoo clock village

**Draft, 2026‑12‑01, for Will’s review.** A cuckoo clock village is a model village around a clock, where a troupe parades on the interval and an animal calls the count. Two exist: [German](../plans/2026-11-21-cuckoo-village.md) and [Dutch](../plans/2026-11-24-dutch-cuckoo-village.md).

**Standards** are required; a plan that departs from one says so and why. **Guidelines** are defaults to change freely. Rows marked **new** are proposals that neither existing village established.

Packaging, settings plumbing and device testing are not repeated here: follow the [pack and settings HOWTO](combine-levels-chooser-and-screensaver-launch.md), including its 3D Clocks batch workflow.

## The cast

Will, 2026‑12‑01: one of the most important things is a collection of people or things that can parade on the interval, usually hourly, as well as a cuckoo or other animal.

| # | Standard |
|--:|---|
| C1 | A **troupe** of at least four performers that belong to the place, each with a prop or shape that reads in silhouette. |
| C2 | One **hour animal** with a door, hatch or hiding place it emerges from. |
| C3 | The troupe stays visible between performances, each in its own bay. |
| C4 (new) | The troupe and animal are chosen and mocked up before the scenery. A village idea without a good parade is dropped. |

Guidelines: give the performers different kinds of movement, not four copies of one walk; give the parade one thing only this place could do (low-gravity bounds on the Moon, a lifting bridge on the Dutch canal).

## The show

| Local time | Standard |
|---|---|
| `:15`, `:30`, `:45` | Performers 1, 2 and 3 take an 8 s solo and return. |
| `:00` | Performer 4 steps out, all parade, everything settles by `:24`. |
| `:00` | The animal calls the hour, 1 to 12 (noon and midnight give 12): first at `:01`, then every 1.4 s. It visibly bobs on each call, muted or not. |

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: before a quarter or the hour
    Hold --> Solo: 15, 30, 45 past
    Hold --> Parade: on the hour
    Solo --> Journey: 8 s
    Parade --> Journey: 24 s
```

## Time

| # | Standard |
|--:|---|
| T1 | Everything comes from the device’s local wall clock, never the level’s elapsed time. |
| T2 | Every pose is a pure function of the clock sample. No accumulated state and no physics. A start mid-parade, a resume or a clock correction is right at once. |
| T3 | Missed calls are never replayed. |
| T4 | A `timeline.py` reference model is written first; the zForth director is tested against it in the real VM. |

```mermaid
flowchart LR
    W[Local wall clock] --> M[timeline.py reference]
    W --> F[zForth director]
    M -.->|VM test compares| F
    F --> D[Dial]
    F --> P[Troupe and animal]
    F --> C[Camera]
    F --> L[Lights]
```

## Dial and camera

| # | Standard |
|--:|---|
| D1 | The dial is at least 10% of picture height in the performance view, with high contrast and both hands moving continuously. |
| D2 | The camera is in the front view **before** each event and holds until it ends. |
| D3 | Nothing covers the dial, the troupe or the animal’s door in that view, including moving scenery. |
| D4 | **Journey** (a closed, level tour of about four minutes) and **Still** (one wide view) are both offered; Journey is the default. |
| D5 | The camera and its near plane clear all geometry along the whole route, checked by the build. |

Guideline: let the tour reveal several districts with something happening in each, and let the tower go out of sight once.

## World and light

- **Standard:** day, dusk, night and dawn on local time, with dusk 17:30–18:30 and dawn 05:30–06:30. Windows come on with a fixed stagger.
- **Standard:** the dial and performers stay readable at night.
- **Standard:** every village has a **skydome** that says where it is, as the German village’s [Alpine dome](../plans/2026-11-24-german-cuckoo-village-alpine-hills.md) does (Will, 2026‑12‑01).
    - It surrounds every camera position along the whole route, inside the far clip, without touching village geometry.
    - It changes with day, dusk, night and dawn in step with the village.
    - It has no other buildings or villages, no obvious mirroring or seams and no black gaps, and it never competes with the dial.
    - Its texture pages and memory are counted in the village’s budget.
- **Guideline:** add continuous life between performances (mills, water, smoke, weather), as a function of the clock.

## Settings and sound

| Setting | Values | Default | Status |
|---|---|---|---|
| Sound | On / Off | On | Standard once a village has audio |
| Window lights | On / Off | On | Standard |
| Camera motion | Journey / Still | Journey | Standard |
| Show framerate | On / Off | Off | Standard: the global sheet |

Village-specific settings are welcome. Counts use sliders. Cues are short, original or licensed; no looped music or speech; system volume and audio focus are respected.

## Assets and care

- **Standard:** original or licensed assets with the licence recorded; no brands, logos or protected designs.
- **Standard:** no engine changes without Will’s permission, apart from the pre-approved settings holder.
- **Guideline (new):** for a real culture, research the customs and cite them, and avoid caricature and sacred objects used as toys.
- **Guideline:** share meshes and the texture atlas, record triangle and texture counts, and set the budget from device measurements.

## Process

1. **Plan** with mockups (day, night, performance, settings form) and diagrams.
2. **Grey-box** the sightlines and camera route.
3. **Clock first:** `timeline.py`, director and VM test.
4. **Dress** the troupe and animal, then the village.
5. **Verify on the PC**, then batch to devices and the pack.

Each village lives in `wflevels/<name>/` with `build.sh`, `timeline.py`, `forth.py`, the Blender generator and a `README.md`.

## Acceptance checklist

- [ ] 10:08 reads correctly by day and at dusk.
- [ ] Each quarter solo, a one-call hour and a twelve-call hour are captured.
- [ ] Entry at `09:59:59`, `10:00:10`, `10:30:04` and `23:59:59`, and clock jumps both ways, give correct poses and no call burst.
- [ ] A full camera loop shows no clipping or blocked performance.
- [ ] Every setting visibly changes the running level.
- [ ] Chromecast: readability, frame rate and a sustained run are recorded.

## Known gaps

- `wflevels/cuckoo_village/timeline.py` embeds the German tower’s coordinates and figure names. Supplying them per village would give one implementation of the clock maths.
- Neither existing village has finished audio.
- The Dutch village has no skydome yet, only a flat overcast background colour.

## To decide

1. Should the troupe minimum stay at four?
2. Should every village have the German dial’s 24-hour labels (`00`–`11` / `12`–`23`)?
3. Should seasonal events be expected of each village, or stay optional?
