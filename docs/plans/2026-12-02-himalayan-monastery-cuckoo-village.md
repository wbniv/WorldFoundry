# Cloudgate Gompa: a cuckoo clock monastery above the clouds

**Status: plan written 2026‑12‑02, awaiting Will’s review. Nothing is built.** “Cloudgate Gompa” is a working name for a fictional monastery.

Idea 26 on the [village ideas list](../investigations/2026-12-01-cuckoo-village-ideas.md): masked dancers, long horns and a yak. It follows the [cuckoo clock village HOWTO](../howto/cuckoo-clock-village.md).

## The idea in one paragraph

Every village so far spreads out flat. This one goes **up**. A terraced village sits low on the mountainside, a switchback stair climbs a cliff, and a monastery stands on top, with a sea of cloud below and snow peaks all round. On the hour, two enormous long horns slide out from the roof, the temple doors open, masked dancers whirl into the courtyard as the prayer flags gust, and a yak steps out of its stable to call the count.

## Visual target

![Concept art: the whole cliff village above the cloud sea by day](2026-12-02-himalayan-monastery-cuckoo-village/village-day.png)

![Concept art: the same view at dusk with pink light on the peaks](2026-12-02-himalayan-monastery-cuckoo-village/village-dusk.png)

![Concept art: the hourly performance with long horns, whirling masked dancers and the yak](2026-12-02-himalayan-monastery-cuckoo-village/hourly-parade.png)

![Concept art: looking up from the gorge bridge past a yak caravan to the monastery](2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png)

Concept art by Codex (`gpt-6.1-terra`, high) from the drawings below and [these prompts](2026-12-02-himalayan-monastery-cuckoo-village/concept-prompts.txt). It is a visual target, not an engine capture; the engine will be much simpler.

## Shape and camera

![Side elevation: terraced village low on the left, switchback stair, monastery with courtyard and gate tower dial on a cliff, long horns on the roof, yak stable on the right, gorge bridge with a caravan, prayer flags and a sea of cloud](2026-12-02-himalayan-monastery-cuckoo-village/elevation.png)

![Top-down layout with a six-stop camera route circling the village, cliff, monastery and gorge bridge](2026-12-02-himalayan-monastery-cuckoo-village/layout.png)

- **Footprint** about 52 × 40 units and **about 26 high**, against roughly 4 of rise in the German village.
- **Journey** (about four minutes) is a climb: start low looking up, pass along the terraces, rise beside the stair, swing high behind the roofs, descend past the far cliff and run along the bridge.
- **Still** holds the first view.

| Stop | The moving camera sees |
|---|---|
| 1 | Low: the whole cliff and the dial above; also the performance and Still view |
| 2 | Lamps and doorways along the village terraces |
| 3 | Climbing beside the stair, cloud falling away |
| 4 | High behind the golden roofs, peaks ahead |
| 5 | Down past the far cliff, the bridge coming into view |
| 6 | Along the bridge with the yak caravan |

The performance view frames the gate tower, horns, courtyard and yak stable together. It must be built and checked first: the composition is tall, and the dial still has to be at least 10% of picture height on a 16:9 screen.

## The sky

A full [skydome](../howto/cuckoo-clock-village.md#building-a-skydome) of snow peaks, with a **sea of cloud painted in its lower half**. This turns a problem into the scenery: the Dutch village’s high view looks down into the plain lower half of its dome, while here that is the point.

Two changes to the shared [sky builder](../../wflevels/clock_common/sky_dome.py):

- make the flattening of the lower rows optional, so the clouds keep their texture;
- accept a separately painted dusk panorama, because **alpenglow** (pink peaks under a darkening sky) cannot be made by tinting the daylight one.

Near cloud: a few translucent sheets drifting below the cliff, moved by the clock.

## Between performances

| What | Motion |
|---|---|
| Prayer flags | Each string ripples; colours in the order blue, white, red, green, yellow ([Prayer flag](https://en.wikipedia.org/wiki/Prayer_flag)) |
| Yak caravan | Crosses the bridge during the hourly show: one way on even hours, back on odd |
| Clouds | Slow drift below |
| Prayer wheels | A row beside the stair turns steadily |
| Lamps and windows | Light from dusk with a fixed stagger |

## The cast

| Slot | Performer | Solo | Reads by |
|--:|---|---|---|
| 1 | Pair of long-horn players on the roof | `:15` | The horns slide out and lift |
| 2 | Drummer and cymbal player | `:30` | Broad strikes |
| 3 | One masked dancer | `:45` | A full spin, robe flaring |
| 4 | Six masked dancers, with everyone | `:00` | Whirl round the courtyard |

**Whirling robes** are the visual trick: each robe is a simple cone that widens with spin speed, so six dancers read from across the room for very few triangles.

**The yak** is the hour animal. Big, shaggy and slow, it steps out of the stable, lifts its head and calls once per hour counted, with a puff of breath and a swing of its bell.

![Timeline of the 24 second hourly performance: horns, doors, dancers, drum, prayer flags and yak against a held camera](2026-12-02-himalayan-monastery-cuckoo-village/timeline.png)

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: before a quarter or the hour
    Hold --> Solo: 15, 30, 45 past
    Hold --> Performance: on the hour
    Solo --> Journey: 8 s
    Performance --> Journey: settled by 24 s
```

```mermaid
sequenceDiagram
    participant T as Local wall time
    participant C as Camera
    participant H as Horns and doors
    participant D as Dancers and drum
    participant Y as Yak
    T->>C: glide to the front view
    T->>H: 00:00 horns slide out
    T->>Y: 00:01 first call
    T->>H: 00:01 doors open
    T->>D: 00:02 enter and whirl
    T->>D: 00:18 leave
    T->>H: 00:20 horns return
    T->>C: 00:24 rejoin the journey
```

Everything is a function of the local clock sample, so a start mid-performance is right at once and missed calls are never replayed.

## Respect

Cham is a masked ritual dance of Tibetan Buddhism, usually performed by monks, held to drive away harmful spirits ([Cham dance](https://en.wikipedia.org/wiki/Cham_dance), [Tricycle](https://tricycle.org/article/embodying-enlightenment-what-is-cham/)). Long horns, *dungchen*, are ceremonial instruments played in pairs ([Dungchen](https://en.wikipedia.com/wiki/Dungchen)). These are living religious practice, so:

- The monastery, masks and costumes are **original**. No real monastery, deity, lineage or specific dance is copied.
- No skull or wrathful-deity masks, and no comic business: nobody trips, and the yak never bumps a dancer.
- No sacred paintings, deity figures or mandalas as decoration, and the dial is an ordinary clock face.
- Horn sound, if any, is original or licensed, short and mutable; no chanting.
- Before release, someone who knows the tradition looks at a capture. The research here is general and secondhand.

If that is not comfortable, the fallback is a **non-religious festival**: the same horns replaced by village drums, and dancers as a harvest troupe in animal costumes.

## Settings

One `MonasterySettings` object, opened by holding the remote’s OK button for one second.

[![Level Settings form for the monastery](2026-12-02-himalayan-monastery-cuckoo-village/settings.png)](2026-12-02-himalayan-monastery-cuckoo-village/settings.html)

| Setting | Values | Default |
|---|---|---|
| Sound | On / Off | On |
| Window lights | On / Off | On |
| Camera motion | Journey / Still | Journey |
| Show framerate | On / Off | Off (the global sheet) |

## Build, with gates

```mermaid
flowchart TD
    A["Grey-box cliff, tower, courtyard and camera"] --> G1{"Gate 1: dial readable,<br/>climb looks good on PC"}
    G1 -->|no| A
    G1 -->|yes| B["Sky and cloud sea"]
    B --> G2{"Gate 2: Chromecast frame rate<br/>no worse than the German village"}
    G2 -->|no| S[Simplify far geometry and cloud] --> G2
    G2 -->|yes| C["Clock: timeline.py, director, VM test"]
    C --> D["Cast, yak, flags, caravan"]
    D --> E["Village detail, lamps, settings, sound"]
    E --> F["PC review, then devices and 3D Clocks"]
```

1. **Grey-box** the cliff, tower, courtyard and full camera route; check the performance view and the climb before modelling anything.
2. **Sky:** Codex paints day and dusk panoramas with the cloud sea; extend the sky builder.
3. **Device check** of the grey-box with sky and cloud, so cost is known early.
4. **Clock:** `timeline.py`, then the director and its VM test.
5. **Cast:** horns, dancers with flaring robes, drummer, yak, caravan, flags.
6. **Detail:** terraces, houses, stair, prayer wheels, lamps, settings, sound.
7. **Verify**, then pack and devices as in the [HOWTO](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package).

No engine changes beyond the pre-approved settings holder. The level lives in `wflevels/monastery_village/`.

| Risk | What limits it |
|---|---|
| Tall composition makes the dial small | Gate 1, before any art |
| Camera clips the cliff or flags | The build checks the whole route, as the Dutch village does |
| Translucent cloud and many flags cost frame time | Gate 2; flags share one mesh per string |
| A cliff looks like a grey lump | Layered ledges, snow lines, flags and lamps; review at gate 1 |

## Verification

1. `bash wflevels/monastery_village/build.sh` regenerates the level from a clean checkout.
2. The director in the real zForth VM matches `timeline.py` for the dial, horns, doors, dancers, yak, flags, caravan, lights and camera at each quarter, the hour, 10:08, 12:00, midnight, dusk and dawn.
3. At 12:00 the yak calls 12 times and at 13:00 once; muted, it lifts its head the same number of times. A start at `00:10` past plays only the remaining calls.
4. Clock jumps forward and back give the correct pose with no burst of sound.
5. Desktop captures show day, dusk and night, each solo and the full performance, with the dial at least 10% of picture height and uncovered.
6. A full camera loop clips nothing, and no view shows a seam or hole in the sky or cloud.
7. Every setting visibly changes the running level.
8. On the Chromecasts: record a quarter and an hour, with frame rate and memory over a sustained run.

## Open questions

1. **Dancers:** the masked dance with the rules above (recommended), or the non-religious festival fallback?
2. **Look:** handcrafted model, like the German and Dutch villages (recommended), or realistic?
3. **Weather:** clear skies (recommended), or add falling snow as a setting?
4. **Name:** “Cloudgate Gompa”, or something else?
