# Aquarium: a settings object for the seven tanks that have none

**TODO:** "Aquarium: a settings object for the seven tanks that have none" (T4).
**Decision (Will, 2026‑12‑11):** baseline plus species fields. Every tank offers Show framerate (global), Speed (Slow, Normal, Fast) and Caustics (only where the tank has the layer), plus one species field where the tank can use it: Population for Tiger Barbs and Blue Shrimp, Seed for Arowana, Betta and Lionfish where the layout is randomised, Palette for Discus (exists). Seasonal events joins a tank only with a researched, cited event; none is built here, so **no tank gets a Seasonal events field in this change**.
**Recipe:** [docs/level-building.md, "Adding a settings object to a level"](../level-building.md#adding-a-settings-object-to-a-level); pack HOWTO [section 5](../howto/combine-levels-chooser-and-screensaver-launch.md#5-give-every-level-settings-and-a-way-to-open-them). Model commit `53d7c718` (SeaStarsSettings).

## Step 0: which fields can really be wired

Read 2026‑12‑11 from each tank's generator, its exported `.lev` (both scripts) and its Forth sources. A field nothing reads is a dead form, so a field is kept only when a running script changes something the player sees.

| Tank (id) | Speed | Caustics | Species field | Fields shipped |
|---|---|---|---|---|
| Clownfish (`aquarium`) | **wired**: one time word, `fish-dt`, in both scripts (15 uses), and the Player writes `X/Y/ZSPEED` | **dropped**: camera `CausticStrength` 0, no caustic mesh; `wflevels/aquarium/aquarium.md` says "no caustics" | none in the decision | Speed |
| Blue Shrimp | **wired**: `sh-dt@` (15 uses), velocity written to `X/Y/ZSPEED` | **dropped**: strength 0, no layer | **Population wired**: 23 residents in disjoint authored lanes, no all-pairs scan, each posed by the Director, so a resident can be parked (hidden, skipped) | Speed, Population 0–23 |
| Betta | **wired**: `tk-dt@` (20 uses), Player writes `X/Y/ZSPEED` | **dropped** | **Seed dropped**: the layout is fixed at export (`aquarium_tanks/generate.py` imports `random` but never calls it) and nothing at run time is random | Speed |
| Lionfish | **wired**: `tk-dt@` (38 uses), and the goldfish auto-release clock | **dropped** | **Seed dropped**: fixed layout as above. The only random thing at run time is the goldfish auto-release interval (`gf-auto-draw`, a 15‑bit LCG from a constant seed): a feeding schedule, not a layout | Speed |
| Arowana | **wired**: `fish-dt` (16 uses); the Director integrates the body's position itself | **dropped** | **Seed dropped**: `aquarium_arowana/generate.py` imports `random` but never calls it; no run-time randomness | Speed |
| Tiger Barbs | **wired**: `fish-dt` (34 uses) feeds the school's `sch-set-dt` step | **dropped** | **Population wired**: 49 residents in `school.fth`; the follow, neighbour and pose loops are bounded by `sch-n`, so a live count bounds them and the rest are parked | Speed, Population 0–49 |
| Discus | **wired**: same school rig as Tiger Barbs | **dropped** | **Palette** exists and is applied by the C++ holder (`DiscusSettings::update`) | Palette, Speed (new) |

No tank has a caustics layer, so Caustics is dropped everywhere; adding the layer would change how every tank looks, which the decision did not ask for. Every tank keeps at least one wired field (Speed), so nothing here needs a new call from Will. Two possibilities are recorded for him, not built: a **Seed for the Lionfish's feeding schedule** (it would be honest, but it is not a layout), and **Caustics as a new look** for any tank (a visual change, best tried as a level setting on the TV).

Discus already had its type; the audit's `director MISSING` is fixed honestly by Speed, which its director reads with `property@`. Palette stays where it is (the holder's C++), because a director read of it would do nothing.

## Design

### What Speed means

Speed scales the tank's **script time**: Slow, Normal and Fast are 0.5, 1 and 2 times the authored speed, the ratios Sea Stars uses. Every one of these tanks keeps time through a single word (`fish-dt`, `sh-dt@`, `tk-dt@`) that reads `INDEXOF_DELTA_TIME`; its clamp stays as it is and the result is multiplied by the speed factor. Because the engine moves the Player from the velocity the script writes, the velocity is scaled at that one boundary too: multiplied on every write of `X/Y/ZSPEED`, divided on every read back. Together the two make an exact time warp of what the scripts drive (a body at speed *v* for script time *F·dt* covers what *F·v* covers in real time *dt*). Two kinds of `INDEXOF_DELTA_TIME` read are left on real time on purpose: the stall checks (`… .2 >`, a frame gap means the controller was paused), and the Dream drivers' rest pauses. At Normal the factor is exactly 1, so every value is bit-identical to today.

The Director polls the holder every frame (`property@`, one syscall) and writes the factor to one level-global cell; the Player reads that cell, where 0 (before the first poll) means 1.

```mermaid
flowchart LR
  H["&lt;Tank&gt;Settings holder<br/>(OAD + launch overrides + hold-A edits)"] -->|"property@ owner Speed"| P["Director: speed poll<br/>0,1,2 → 0.5,1,2"]
  P -->|"write-mailbox"| C["speed cell (level-global)"]
  C --> D1["Director time word<br/>dt × factor"]
  C --> D2["Player time word<br/>dt × factor"]
  C --> V["Player velocity boundary<br/>write × factor, read ÷ factor"]
  D1 --> A["fins, schools, residents, poses"]
  D2 --> M["steering, darts, timers"]
  V --> E["engine moves the Player"]
```

### What Population means

Population is the number of residents (the player's own animal always swims). The level still places the maximum, as Sea Stars does; the Director parks the residents beyond the count: it skips them in every loop that moves, follows or poses them, and hides them (scale 0.001). Parking the highest indices keeps the rest of the school unchanged; the Tiger Barbs' sizes are already a permutation of the index, so a smaller school keeps its mix of sizes. At the maximum (the default) every loop runs over exactly the same fish as today.

```mermaid
sequenceDiagram
  participant U as Hold-A form / phone
  participant R as Runtime properties
  participant D as Director (each frame)
  participant E as Engine actors
  U->>R: Population = 30
  D->>R: property@ owner Population
  R-->>D: 30 valid
  D->>E: residents 31..49: scale .001 (once, on the change)
  D->>D: follow / neighbour / pose loops run 1..30
  U->>R: Population = 49
  D->>E: residents 31..49: scale back (once)
```

### Where the code goes

- **Engine (pre-approved routine change):** six types appended to `objects.mac` after `IcelandVillageSettings`, in manifest order: `ClownfishSettings`, `BlueShrimpSettings`, `BettaSettings`, `LionfishSettings`, `ArowanaSettings`, `TigerBarbsSettings`; each a `.oas` (`settings.inc`, one sheet, `global_settings.inc` last), its `.oad` and `.ht`, and a trivial holder (`CanRender`/`CanUpdate` false). `DiscusSettings` gains Speed after Palette.
- **Generators:** one shared helper, `wflevels/aquarium_tanks/tank_settings.py`, places the holder (replacing the generic `LevelSettings`), reads the field indices from the catalog tool, writes the Forth words and applies the time and velocity rewrites. The rewrites are made on each tank's assembled script text, with an exact-count assertion for every pattern, so a changed Forth source stops the build instead of silently missing a site, and the shared Forth files (which Jellyfish, Planted, Sea Stars and the reefs also load) are not edited.
- **Rejected: one shared `TankSettings` type** for the Speed-only tanks. The phone registry and the launch overrides key a level's values by its holder's schema, so two tanks sharing one would carry one tank's values into the next (`tests/test_level_settings_registry.py` forbids two rows on one schema).
- **Rejected: an engine time scale** (the holder scales the level's `deltaTime`, physics included). It is one line and exact for everything, the camera too, but it is an engine change outside the pre-approved settings-holder scope, so it would need Will's permission; the Forth route follows the Sea Stars precedent.

## Mockups

The visible surface is the engine's generic hold-A form, which lists a holder's live fields; nothing about its drawing changes. The [form capture per tank](#verification) in the verification section shows the real form at defaults instead of a mockup.

## Verification

1. `python3 scripts/audit-level-settings.py --roster aquarium`: the `type`, `fields`, `level`, `director` and `test` columns read `yes` for the seven tanks (`phone` is the separate phone-assets item).
2. `scripts/in-linux-container.sh python3 -m pytest -q tests/test_aquarium_tank_settings.py`: fields, ranges, defaults and live flags per type; registry append order; trivial holders; `.oad` equals a fresh `oas2oad`; each level holds one holder whose actor index and field indices match what its director reads.
3. `scripts/in-linux-container.sh python3 tests/verify_aquarium_tank_settings_forth.py`: each tank's exported Director and Player load in the real zForth VM with `: property@ 178 sys ;`; Speed absent, Slow, Normal and Fast give factors 1, 0.5, 1 and 2, the time words return `dt × factor`, a Player tick writes velocities in that ratio, and Population parks exactly the residents beyond the count.
4. Desktop engine, linux-test container, Xvfb: each touched tank before (HEAD) and after, at defaults, the same frame: identical. Then Slow and Fast (and Population 0 and the maximum) visibly change the running tank.
5. `bash scripts/aquarium-levels.sh regenerate` on HEAD first: record which tanks' committed outputs drift without any change of ours; commit rebuilt bytes only for the tanks this change touches.
6. Device check (hold OK one second, expect the form): pending the phone-asset item; no device is used in this change.
