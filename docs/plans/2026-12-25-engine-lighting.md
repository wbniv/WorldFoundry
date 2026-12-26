# Engine lighting: lamps for every material, shadows and long highlights

**Status:** steps 1 to 3 approved 2026‑12‑26 as the second half of the clock's Phase 3; under way since 2026‑12‑26, on the desktop first because cast1 is out of reach. Nothing merged yet; steps 4 to 9 are for later. · **Asked:** "i am more than open to extending engine's lighting capabilities […] compare lighting capabilities and try to achieve at least parity"

## Context

The [lighting survey](../investigations/2026-12-25-lighting-capabilities-survey.md) compared us with six engines on the hardware that matters here, a Chromecast HD. **We are behind all six, even on their paths for weak devices.** All of them offer spot lights, highlights, normal maps, real shadow maps and a picture of the surroundings to reflect. Our ordinary materials have none of these.

Two things in our own code get in the way first:

- **Our lights sit in two paths that cannot be combined.** Point lights, glow and exposure live in an optional scene pass. Impasto, metal and mirrors drop out when it is on.
- **A point light cannot light a dark surface.** Its light multiplies colour that is already lit ([`backend_modern.cc`](../../wfsource/source/gfx/glpipeline/backend_modern.cc)), so with the room light at zero the lamp goes out too. It also ignores smooth normals.

**The target:** what those engines offer on weak devices, at 30 fps or better on cast1. Desktop features such as ray tracing and live bounced light are not a target.

## What you would see

[![The rings under a sun, a close lamp, a spot, a strip, and with shadows](2026-12-25-engine-lighting/lamps.png)](2026-12-25-tourbillon-runtime-lighting/light.html?idea=new)

A sketch, not the engine: click it and drag **Distance**, **Spread**, **Lamp shape** and **Ring shadows** on the **New lamps** tab.

## Order of work

| | Work | Size | First used in | Wait for |
|---|---|---|---|---|
| **1** | **Lamps in every material:** a position, reach, cone and size | A week or two | Triple-axis Tourbillon | Its [Phase 2](2026-12-25-tourbillon-runtime-lighting.md#phases), which brings the metal shader |
| **2** | **Calculated shadows** from rings, discs, spheres and capsules | Days to a week | The clock's rings | 1 |
| **3** | **Strip lamp** for long highlights | Days | The clock | 1 |
| **4** | **Highlights and relief** on ordinary materials | A week or two | Minute Machine's marble, Moon Lantern's rail | Phase 2's verdict |
| **5** | **Light patterns,** such as leaf shade | Days to a week | Walden Pond, Under the Beech | 1 |
| **6** | **A shadow map** for one lamp | More | Shackleton Shift | 1 |
| **7** | **Surroundings to reflect,** one blurred picture a level | A week or two | Corolla Gauge, Minute Machine | 4 |
| **8** | **One light list for both paths** | More | The first level that wants metal and glow together | 1 |
| **9** | **Linear light and a choice of tone curve,** per level | More | New levels only | 8 |

Sizes are judgements. **This plan covers 1 to 3.** They are what the clock's [lighting phase](2026-12-25-tourbillon-runtime-lighting.md#phase-3-control-of-the-lighting) can use, and each needs no second drawing of the scene. 4 to 9 get their own plans when a level is ready for them.

## Approach for 1 to 3

```mermaid
flowchart LR
    A["Light actor, new type Lamp<br/>place, colour, reach,<br/>cone, length"] --> S["One of the three<br/>light slots"]
    D["Directional light,<br/>as today"] --> S
    B["Blockers<br/>ring, disc, sphere, capsule"] --> V["Is the lamp<br/>blocked here?"]
    S --> Q{"Any Lamp<br/>in this level?"}
    Q -->|no| O["Today's programs,<br/>unchanged"]
    Q -->|yes| P["Per-pixel programs"]
    P --> V
    V --> M["Ordinary, impasto<br/>and metal materials"]
```

- **A lamp takes one of the three slots** the engine already has. A slot without a lamp stays a sun. The new type goes at the end of the list in [`light.oas`](../../wfsource/source/oas/light.oas), so no built level changes.
- **It is worked out per pixel.** The clock's rings share one centre, so a direction worked out per object would be the same for all three.
- **Its light is added to the bare surface colour,** so a lamp works in a dark room.
- **Levels without a lamp keep the programs they have,** and so their exact pixels and speed.
- **Shadows are arithmetic, not a map.** For each blocker, the shader asks whether the line from the pixel to the lamp passes through it. That gives sharp or soft edges at any size. Pins and gears cast nothing.
- **A strip aims each highlight at the nearest place along a line.** Matte light and shadows stay those of a point.
- **GL first,** then Metal in the same shape before a level that ships there uses it. Until then Metal treats a lamp as a sun and says so once in the log.

### New rows on the clock

| Row | Values | Default |
|---|---|---|
| Distance | Close to far; the far end is a sun | Far |
| Spread | Narrow to all round | All round |
| Lamp shape | Point, Strip | Point |
| Ring shadows | Off, On | Off |

### Details that could go wrong

- **There is no room to spare.** The clock's close-up already runs at 30 to 31 fps on cast1. Each step sits behind a live switch and is measured alone. One that costs too much stays off by default or leaves.
- **Close lamps burn out.** Light stops at white and brass turns yellow first. Until step 9, the lamp's strength has to be held down.
- **A slotted ring still casts a solid shadow.** The blocker is a plain washer.

## Decisions for you

| I plan to | Because | If not |
|---|---|---|
| **Aim for the low-end paths of other engines**, not their desktop ones | That is what a Chromecast can run | Tell me which desktop feature you want most |
| **Build 1 to 3 as the second half of the clock's Phase 3** | The clock can use all three at once, and it is a study | Do them for another level first |
| **Leave Færy Garden's and Under the Beech's point lights as they are** | Correcting them changes how two finished levels look | Correct them and re-tune both levels |

## Out of scope

Steps 4 to 9; more than three lamps; ray tracing, live bounced light, screen-space effects and volumetric fog.

## Verification

1. Tests: the new light type and its fields reach the shader; a level without a lamp selects the same programs as before; each blocker shape blocks and clears the right points.
2. Desktop engine: Baseline, Færy Garden, Midnight Painters and the clock at its defaults match the build before this work pixel for pixel.
3. Desktop engine: with the room light at zero, a lamp still lights the clock, and the three rings show their highlights at different angles.
4. Desktop engine: ring shadows checked against a slow reference render of the same moment, at four moments.
5. cast1: three launches for each step switched on alone and all together, with the 20–40 s close-up reported separately. At least 30 fps, or the step stays off.
6. Metal: a level with a lamp still draws, and the log says once that the lamp is treated as a sun.

### Checklist

- [ ] **Tests.**
- [ ] **Baseline failures.**
- [ ] **Generated files.**
- [ ] **Real target.**
- [ ] **Evidence.**
- [ ] **Shared state restored.**
- [ ] **Docs.**
- [ ] **TODO.**
- [ ] **Commits.**
- [ ] **Cleanup.**

**Not verified:** everything; nothing is built. The survey read our code and did not run it, and no cost of an unbuilt feature has been measured.
