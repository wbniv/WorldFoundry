# Cloudgate Gompa: a cuckoo clock monastery above the clouds

**Status: first release built 2026‑12‑02 (grey-box plus; see [Built](#built)). Unfinished items are listed there.** “Cloudgate Gompa” is a working name for a fictional monastery.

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
- **Journey** (the [floating lap](#camera)) is a climb: start low looking up, pass along the terraces, rise beside the stair, swing high behind the roofs, descend past the far cliff and run along the bridge.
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

## Camera

Two behaviours, both pure functions of the local clock: **floating** between events, and **planned shots** for events. The horizon stays level and there are no hard cuts.

### Floating (between events)

The camera circles the six-stop route above, with a slow rise, fall and sway on top, like riding the updraught. It slows near each stop to look, and never stops dead. There are **three laps in every quarter hour**, a little under five minutes each, so that it reaches the bridge (stop 6) just as the caravan crosses.

### Event shots

| Local time | Shot | The camera sees |
|---|---|---|
| `:00`, 26 s | **The show** | Front view: dial, long horns, courtyard and stable together |
| `:15`, 10 s | **Horns** | Closer on the roof, a horn pair crossing the frame under the dial |
| `:30`, 10 s | **Drum** | Down into the courtyard, drummer in front, dial above |
| `:45`, 10 s | **Dancer** | Low and near the spinning robe, tower rising behind |
| Every 5 minutes | **Caravan** | Part of the lap: along the bridge beside the yaks |
| Dawn and dusk (05:30–06:30, 17:30–18:30) | **Alpenglow** | One stop in each lap turns out to the pink peaks for a few seconds |
| Night | **Lamps** | The same route, flown a little lower past the lit windows |

The camera starts gliding toward a quarter or hour shot about 20 s early, so it has arrived before anything moves, and eases back to the route afterwards. In every quarter and hour shot the dial stays in frame.

```mermaid
flowchart LR
    H["10:00<br/>show, 26 s"] --> L1["3 laps<br/>caravan passes"]
    L1 --> Q1["10:15<br/>horns"] --> L2[3 laps] --> Q2["10:30<br/>drum"] --> L3[3 laps] --> Q3["10:45<br/>dancer"] --> L4[3 laps] --> H2["11:00<br/>show"]
```

Starting the screensaver at any moment, or correcting the clock, puts the camera where it belongs for that second. **Still** holds the front view throughout, and everything else keeps moving.

This differs from the [HOWTO](../howto/cuckoo-clock-village.md#dial-and-camera) in one way: each solo gets its own shot instead of the single front view. The German and Dutch villages use one performance view.

## The sky

A full [skydome](../howto/cuckoo-clock-village.md#building-a-skydome) of snow peaks, with a **sea of cloud painted in its lower half**. This turns a problem into the scenery: the Dutch village’s high view looks down into the plain lower half of its dome, while here that is the point.

Two changes to the shared [sky builder](../../wflevels/clock_common/sky_dome.py):

- make the flattening of the lower rows optional, so the clouds keep their texture;
- accept a separately painted dusk panorama, because **alpenglow** (pink peaks under a darkening sky) cannot be made by tinting the daylight one.

Near cloud: a few translucent sheets drifting below the cliff, moved by the clock.

## Animation

Everything below is a function of the local clock, like the performance. Counts are starting points; the grey-box device check sets the real budget.

### Yaks

Will, 2026‑12‑02: yaks in the level. They are part of the village all the time, not only on the hour.

| Yaks | What they do | When |
|---|---|---|
| Grazing herd, 5 on the terraces, 2 of them calves | Head dips to graze and lifts, tail swishes, ears flick, a few slow steps; each on its own phase | Always |
| Caravan, 3 with loads | Walks the gorge bridge with swinging legs and bobbing heads; a herder follows | Every five minutes, alternating direction |
| Stable yak, the big one | Dozes and chews in the stable; on the hour steps out and calls the count, with breath puffs and a swinging bell | Always; performs on the hour |
| Pack yak on the stair | Climbs slowly with a load, rests on a landing | Now and then |

### Everything else

| Thing | Motion | When |
|---|---|---|
| **Prayer flags** | Every string ripples, with gusts running along it; colours in the order blue, white, red, green, yellow ([Prayer flag](https://en.wikipedia.org/wiki/Prayer_flag)) | Always; stronger on the hour |
| Clouds | The sea of cloud drifts below; wisps pass the cliff | Always |
| Snow plume | Wind tears snow off the highest summit | Always |
| Falling snow | Batched flakes drifting past the cliff (the Dutch rain technique, slower) | Winter months (Dec–Feb) by default; the setting can force On or Off |
| Waterfall | Falls from a ledge into the cloud, with spray | Always |
| Water wheel | Turns under the waterfall and drives a prayer wheel | Always |
| Prayer wheels | A row beside the stair turns steadily; a passing villager sets one spinning faster | Always |
| Birds | Two large vultures circle on the updraught, tilting as they turn | Daytime |
| Chimney smoke and incense | Puffs rise and bend with the wind | Mornings and evenings |
| Villagers | Climb the stair with baskets; one hangs washing that flaps | Daytime |
| Bridge | Sags and sways under the caravan | With the caravan |
| Lamps and windows | Light from dusk with a fixed stagger, then flicker | Dusk to dawn |
| Long horns, temple doors | Slide out, lift and open | Quarter and hour |
| Dancers, drummer, cymbals | Whirl with flaring robes; strike | Quarter and hour |

**Flag shapes: a mix** (Will, 2026‑12‑02). Prayer strings are square or rectangular cloths, as real ones are. Triangular pennants are separate decoration: bunting across the lanes and courtyard, and long tapering pennants on poles at the bridge ends and roof corners, which show the wind direction.

**How.** Legs, heads, tails, wheels and horns are separate pivoted pieces moved by the director, which the other villages already do. Falling water and snow use the Dutch rain technique; smoke and cloud use fading translucent puffs. **Flags: settled by a [spike on cast1](../investigations/2026-12-02-prayer-flag-spike.md).** One coarse mesh per string, moved by the existing fin deformer: about 0.3 ms of CPU a frame for 240 flags, no engine change. One actor per flag cost about 10 ms and is ruled out. The bridge sway and the walking yak are still untested.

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
| Snowfall | Winter months / On / Off | Winter months |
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

1. **Grey-box** the cliff, tower, courtyard and full camera route, plus a few flag strings (as the [spike](../investigations/2026-12-02-prayer-flag-spike.md) did) and one walking yak; check the performance view and the climb before modelling anything.
2. **Sky:** Codex paints day and dusk panoramas with the cloud sea; extend the sky builder.
3. **Device check** of the grey-box with sky and cloud, so cost is known early.
4. **Clock:** `timeline.py`, then the director and its VM test.
5. **Cast and life:** horns, dancers with flaring robes, drummer, all the yaks, flags, then the rest of the [animation list](#animation).
6. **Detail:** terraces, houses, stair, prayer wheels, lamps, settings, sound.
7. **Verify**, then pack and devices as in the [HOWTO](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package).

No engine changes beyond the pre-approved settings holder. The level lives in `wflevels/monastery_village/`.

| Risk | What limits it |
|---|---|
| Tall composition makes the dial small | Gate 1, before any art |
| Camera clips the cliff or flags | The build checks the whole route, as the Dutch village does |
| Translucent cloud costs frame time | Gate 2; the flag cost is already measured |
| A cliff looks like a grey lump | Layered ledges, snow lines, flags and lamps; review at gate 1 |

## Verification

1. `bash wflevels/monastery_village/build.sh` regenerates the level from a clean checkout.
2. The director in the real zForth VM matches `timeline.py` for the dial, horns, doors, dancers, yak, flags, caravan, lights and camera at each quarter, the hour, 10:08, 12:00, midnight, dusk and dawn.
3. At 12:00 the yak calls 12 times and at 13:00 once; muted, it lifts its head the same number of times. A start at `00:10` past plays only the remaining calls.
4. Clock jumps forward and back give the correct pose with no burst of sound.
5. Desktop captures show day, dusk and night, each solo and the full performance, with the dial at least 10% of picture height and uncovered.
6. Each event shot arrives before its action, keeps the dial in frame and returns smoothly, including after entering mid-shot; the lap meets the caravan at the bridge. A full camera loop clips nothing, and no view shows a seam or hole in the sky or cloud.
7. Every setting visibly changes the running level, and every item in the animation list is seen moving in a recorded loop.
8. On the Chromecasts: record a quarter and an hour, with frame rate and memory over a sustained run.

## Decisions

Will, 2026‑12‑02:

1. **Dancers:** masked dancers, with the care rules above.
2. **Look:** handcrafted model village like the others. A realistic version is a separate TODO item.
3. **Weather:** falling snow in the winter months (Dec–Feb, by the local date), with a Level Settings option: Winter months / On / Off.
4. **Name:** “Cloudgate Gompa” stays.

## Built

First release, built on Will’s word to “just bundle and deploy” (2026‑12‑02): `wflevels/monastery_village/`, packed into the 3D Clocks package as the last roster entry. Original procedural geometry, a Codex panorama for the skydome (cloud sea in its lower half), and one `clockexpr` programme that is both the reference model and the zForth director (3629 frames in the real VM, worst 0.64 mm).

![Front view at 10:08](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc-front-1008.png)
![The noon show: dancers in the courtyard, the yak in its stable](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc-noon-show.png)
![The quarter-past shot, with the long horns out](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc-horns-1015.png)
![The Journey at the bridge](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc-journey.png)
![Night, windows lit](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc-night.png)

**Done:** terraced village (9 houses, lit windows at dusk), switchback stair, cliff and courtyard, hall and gate tower with a 10.7 % dial and moving hands, six flag strings (fin-deformed), long horns that slide out and lift (hour and `:15`), six masked dancers whirling round the courtyard (hour) and one alone (`:45`), a drummer (hour and `:30`), the stable yak that lifts its head once per hour counted, five grazing yaks, prayer wheels, drifting clouds, a rope bridge, falling snow with the Winter months / On / Off setting, day, dusk and night skydome, the Journey with a quarter-hour event shot at `:00` (front), `:15` (horns), `:30` (drum) and `:45` (dancer), Still, and `MonasterySettings`.

### Open items (not built)

1. Sound (no audio, and so no Sound setting).
2. The yak does not step out of the stable, and the caravan, the pack yak on the stair, villagers, the walking-yak animation and the bridge sway are not built.
3. Temple doors do not open: dancers and the drummer appear at the door position rather than walking out of it.
4. Vultures, chimney smoke, the waterfall and water wheel, washing, snow plume are not built.
5. The village is simple boxes: no prayer-flag bunting across lanes, no butter-lamp flicker, the dial is not self-lit at night.
6. Camera: no caravan-timed lap, no alpenglow or lamps variants, and the route has had no art review. Flags are not part of the clearance check.
7. Skydome: the dusk is a tint of the day panorama (no separate alpenglow painting); the panorama’s seam is crossfaded.
8. **Gate 2 (Chromecast frame rate against the German village) is not yet measured**, nor memory over a sustained run; cast2 was offline.
9. Cultural review of the dancers, masks and horns before any wider release.
10. A realistic-materials variant (TODO).

### Packaged and deployed (2026‑12‑02)

- Roster: appended to `wflevels/clocks-menu.manifest` as the 17th entry (“Cloudgate Gompa”); bundle repacked (`wflevels/clocks-cd.iff` sha256 `b4e26ca7…`, 17 entries); `scripts/clocks-levels.sh` INPUTS now name the village. Commits a4caad986 and b8bde7129.
- APK built from a clean sparse worktree of `b8bde7129` (`ANDROID_HOME=/home/will/android-sdk-local`, 10 min 57 s); its `assets/cd.iff` hash equals the bundle’s and `levels.manifest` ends with the village. Frozen as `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa-b8bde7129.apk` (sha256 `c83fb4f9…`).
- cast1 (`chromecast-test-01`): installed and launch verified (J‑15a6b16920f9); the chooser shows “1 / 17”; `screensaver:show` with `WF_CC_LEVEL=monastery_village` runs the level (J‑91587e5ec67d, Journey at the bridge). Frame rate and memory are **not** measured (gate 2 open).
- Tablet (`tablet-lenovo-tab-p11-pro-19a57145`): installed and launch verified (J‑cb75ac1f3873); `screensaver:show` with a level is rejected by the coordinator for the tablet (`invalid-request`), so the level was not watched there.
- Pixel (`phone-pixel-8-pro`): two install attempts (J‑ab5ef4ada7e8, J‑6f98dc6d98b4) stopped at `device-locked` in verify-launch; whether the new APK is on the phone is **unconfirmed**. Retry with the phone unlocked.
- cast2 (`chromecast-test-02`): offline (`recovery-required`, `ambiguous-endpoint`; one `readd` failed): **not deployed**.
