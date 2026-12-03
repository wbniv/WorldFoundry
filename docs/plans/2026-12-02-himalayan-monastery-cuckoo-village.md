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

**First release** (2026‑12‑02, on Will’s word to “just bundle and deploy”): `wflevels/monastery_village/`, packed into the 3D Clocks package as a roster entry. Original procedural geometry, a Codex panorama for the skydome (cloud sea in its lower half), and one `clockexpr` programme that is both the reference model and the zForth director.

**Second pass** (2026‑12‑02, Will: “finish all level animations, deploy everywhere”): everything in the first release’s open list that the engine can do today.

![The noon show: dancers walking out of the opened doors, the yak out in the courtyard](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-show-doors-1200.png)
![The caravan on the swaying bridge, the camera over it](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-caravan-bridge-1018.png)
![The painted dusk, the dial glowing, a villager on the stair](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-painted-dusk-1755.png)
![Night: lit windows, the dial, butter lamps, chimney smoke](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-night-lit-dial-2140.png)
![Morning: smoke from a chimney, vultures overhead, the waterfall and its wheel](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-morning-smoke-0700.png)
![The :30 drummer from the half-past shot, bunting across the courtyard](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-drummer-1030.png)

**Done:** terraced village (9 houses, lit windows at dusk, three chimneys), switchback stair, cliff and courtyard, hall and gate tower with a 10.7 % dial that glows from dusk, six flag strings, bunting and a washing line (fin-deformed), long horns, **temple doors that swing open before the dancers step out and close behind them**, six masked dancers who file out one by one, split round the ring and file back (one dances alone at `:45`), a drummer (hour and `:30`), the stable yak **stepping out into the courtyard for the count and back in**, five grazing yaks, a **three-yak caravan with a herder that crosses the bridge three times a quarter, timed to the Journey and alternating direction, while the bridge sags and sways**, a **pack yak and two villagers with baskets on the stair**, two vultures, chimney smoke (mornings and evenings), a summit plume, the waterfall with a turning water wheel and spray, butter lamps that flicker, drifting clouds, prayer wheels, falling snow with Winter months / On / Off, a **separately painted (Codex) dusk panorama** over the day and night domes, a camera that flies a metre lower at night and looks up at dawn and dusk, the Journey with quarter-hour event shots, Still, and `MonasterySettings`.

**Cuts and simplifications**

- **Sound is not built.** The engine can play a sound from a script (`EMAILBOX_SOUND` on an actor, `SfxLibrary::Play`), but it loads sounds only from paths hard-coded in `game.cc` (the Q\*bert effects), never from a level or from `cd.iff`. A per-level sound bank is an engine change; no village has audio yet, and a Sound setting that does nothing would be a trap, so there is none. Open item.
- ~~**Walking is a glide with a bob.**~~ Third pass: every walking yak (stable, caravan, pack) has a front and a rear leg pair, and the herder and villagers a leg each, pivoted at the hip and swung by the director from the distance walked.
- ~~**Cymbals, a prayer wheel driven by the water wheel, and a villager spinning the wheels**~~ Third pass: a cymbal player joins the drummer (`:00`, `:30`); a prayer drum sits on the water wheel's own axle; each villager passing a prayer wheel sets it spinning one full turn.
- **The caravan lap shot** is the Journey itself: the camera passes over the bridge when the caravan is on it, and no separate shot is cut.
- **The painted dusk is a different painting from the day panorama** (same horizon and scale, different peaks), so the crossfade is a dissolve between two skies, not a relight.
- **The village is still simple boxes.**

### Open items

1. Sound (engine: a per-level sound bank).
2. ~~Articulated legs; cymbals; the water wheel driving a prayer wheel; a villager setting the wheels spinning.~~ Done in the third pass (below). Legs are paired (front pair against rear pair), not four independent legs.
3. An art review of the box village and of the route; flags are not part of the clearance check.
4. **Cultural review** of the dancers, masks and horns by someone who knows the tradition, before any wider release (still outstanding).
5. A realistic-materials variant (TODO).

### Verification results (second pass, 2026‑12‑02)

Steps are the plan’s own, numbered as in **Verification** above.

1. `bash wflevels/monastery_village/build.sh`: **PASS**: `Journey clearance: 4.51 m minimum eye distance; 20286 near-plane samples clear` (the route also checked a metre lower for the night flight), `Cloudgate Gompa: 101 actors, 14816 town triangles`, standalone 3 180 544 bytes.
2. `python3 tests/verify_monastery_village_forth.py`: **PASS**: `3777 frames; worst position 0.865 mm, rotation 3.60e-05 rev; 0 mismatches`. `scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_village.py`: `8 passed`. The reference model’s self-test also asserts the doors, the stable yak, three caravan crossings per quarter with alternating direction, the pack yak, villagers, vultures, smoke, lamps, the lit dial, the lower night flight and that no actor ever leaves the room.
3. The yak’s twelve lifts at noon, one at 13:00 and none after the show: asserted in `timeline.selftest()` (unchanged); there is no sound to mute.
4. Clock jumps both ways: the VM test’s jump cases (`10:00:00`, `09:59:59.5`, `10:00:12`, `10:00:03`): **PASS**.
5. Desktop captures (container, xvfb): the six frames above. Day, dusk and night, the `:30` drummer and the noon show are seen; the `:45` dancer shot was captured at `10:45:03` after the room-bounds fix. **PASS**, with the dial at 10.7 % of picture height.
6. The caravan meets the camera at the bridge (frame above, `10:18:43`); a full Journey loop clips nothing (clearance). **PASS**.
7. Settings: unchanged from the first release and covered by the VM test’s Still, lights-off and snow modes. Every animation in the list is seen in the frames above except the vultures’ and pack yak’s motion, which the reference model’s tests cover.
8. **cast1 (Chromecast HD)**, one-level probe APK with `--frame-profile`, 75 s runs, the same method as the German village for comparison:

| | fps median (min–max) | CPU ms a frame, median p50 | app memory (PSS) |
|---|--:|--:|--:|
| German village (`cuckoo_village`), `J‑282580a7c60e` | 59.9 (59.9–60.0) | 19.6 | 155.6 MB |
| **Cloudgate Gompa**, Journey, `J‑412f3b39b827` | **59.9** (59.7–60.0) | **8.8** | **83.4 MB** |
| **Cloudgate Gompa across `13:15`** (horns shot, 100 s), `J‑5d70aa6260b8` | **59.9** (59.7–60.0) | 8.8 (worst window p95 53 ms) | 84.7 MB |
| **Cloudgate Gompa across `14:00`** (the hour show, 110 s from 13:59:30), `J‑7431ca35c230` | **59.9** (59.6–60.0) | 10.0–11.2 (worst window p95 15 ms, one 46 ms frame) | 81.6 MB |

**Gate 2: PASS** (at least as good as the German village). Two things cost frames and were fixed first: three stacked full-screen sky layers (now only the layers each moment needs are drawn) and double-sided solids (now single-sided). An earlier build had an engine abort at `10:15:10` and similar times (an actor parked outside the room); found with a desktop capture, fixed by clamping, and now tested.

### Packaged and deployed (2026‑12‑02)

- Roster: unchanged (the village is entry 17 in `wflevels/clocks-menu.manifest`); bundle repacked with the finished level (`wflevels/clocks-cd.iff` sha256 `85b9a54b…`), commit `6e44d16bf`.
- APK built from the clean sparse clone at `6e44d16bf` (`ANDROID_HOME=/home/will/android-sdk-local`): `assets/cd.iff` hash equals the bundle’s; frozen as `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa2-6e44d16bf.apk` (sha256 `0bc951f2…`).
- **cast1** (`chromecast-test-01`): the real APK installed after the probes (`J‑c1b4aabcf65a`, ready); `WF_CC_LEVEL=monastery_village task chromecast:screensaver:show` rendered the village on the Journey at the bridge (`J‑32c149af49d7`).
- **Tablet** (`tablet-lenovo-tab-p11-pro-19a57145`): installed (`J‑7bb6e0213185`, ready). `screensaver:show` with a level is rejected for the tablet, so its frames were not watched.
- **Pixel** (`phone-pixel-8-pro`): the first APK of the day is on it (`J‑7940e8e4aab8`, after it was unlocked), but the phone then left the network (Wireless debugging not advertising; last seen charging at 72 %), so `gompa2` is **not** on it. `task chromecast:readd DEVICE=phone-pixel-8-pro` once it is back, then the install; the queued install job `bsfyxtxpq` was waiting on it.
- **cast2** (`chromecast-test-02`): still offline (`readd` ends `ambiguous-endpoint`: Wireless debugging is not advertising, but the device answers on the network). It needs Wireless debugging turned on at the device, then `task chromecast:readd DEVICE=chromecast-test-02` and the install.

### Third pass: legs, cymbals, mill drum, spinning wheels (2026‑12‑02)

Will: “finish all level animations, deploy everywhere”. Commits `ac4709167` (level) and `3afde1452` (bundle).

1. `bash wflevels/monastery_village/build.sh`: **PASS** (standalone rebuilt; clearance passes inside the generator).
2. `python3 tests/verify_monastery_village_forth.py`: **PASS**, `3777 frames; worst position 0.865 mm, rotation 3.60e-05 rev; 0 mismatches` (the new leg, cymbal, mill and wheel writes are in the compared programme). `python3 -m pytest -q tests/test_monastery_village.py`: `8 passed`. `timeline.selftest()` now also asserts: the stable yak's legs swing while it walks and are still in the stable, front and rear pairs are opposite, the cymbals open wider than 0.7 m and close below 0.3 m, the mill drum turns with the water wheel, and the wheel push is within two turns.
3. Desktop captures (container, xvfb): caravan crossing at `10:18:30` (legs on the three yaks and the herder, attached to the bodies), `10:30:04` (drummer with cymbal player), `12:00:07` (the mill drum on the water wheel, bottom right).
4. **Gate 2 on cast1 (60 fps display)**, one-level probe APK (the real APK with a one-level bundle and `--frame-profile`; same method as before), 100 s runs:

| | fps median (min–max) | CPU ms a frame, p50 | app memory (PSS) |
|---|--:|--:|--:|
| German village | 59.9 | 19.6 | 155.6 MB |
| Cloudgate Gompa, third pass, Journey (`J‑4385e5e9920d`) | **59.9** (59.6–60.0) | **11.3** | **83.7 MB** |
| Cloudgate Gompa across `17:00` (hour show, 110 s from 16:59:25, `J‑03ca92ad2c1c`) | **59.9** (59.7–60.0) | **11.0–11.5** (p95 12.4–13.0, max 17 ms) | not recorded |

**PASS** (no worse than the German village). The new legs, cymbals and drum cost about 2.5 ms of CPU a frame (8.8 ms before this pass).
5. **Deployed** (APK `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa3-3afde1452.apk`, sha256 `01157ef8…`, built from a clean worktree of `3afde1452`; its `assets/cd.iff` equals `wflevels/clocks-cd.iff`, sha256 `cebbae7e…`; `levels.manifest` ends `monastery_village`, `lantern_bridge`; the bundle now has 18 entries because Lantern Bridge was appended by another session): cast1 `J‑bdbb5e1cd737`, tablet `J‑6d28f5cfcf0a`, **Pixel `J‑6a124aefb14b`** (all ready). **cast2** is still offline: `readd` ends `ambiguous-endpoint` (Wireless debugging is not advertising; it needs turning on at the device).

### cast2 deferred (2026‑12‑02)

Will: “skip cast2, we'll pick it up at some later point.” cast2 (`chromecast-test-02`) is on the older build: Wireless debugging is not advertising and the coordinator marks it `needs-administrator`. When it is woken with its remote (or Wireless debugging is turned on), run `task chromecast:readd DEVICE=chromecast-test-02`, then install `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa3-3afde1452.apk` (or a newer pack). Sound and the cultural review also remain open.

### Fourth pass: the yaks, as the stars (2026‑12‑02)

Will: “the yaks need waaaaaay more detail, both in polys and texture” and “i'd argue the yaks are the star of this level”. Commits `4c3d397d9` (level), `1d00ab317` (bundle). The poses and the director are unchanged; only the yak meshes and a new painted texture sheet changed.

**What changed.** `yaks.py` builds each yak from lofted parts with explicit UVs: a torso with a heavy shoulder hump; four layers of drooping fur locks down each flank (so the skirt reaches nearly to the ground) plus mane, brisket and rump locks; a bushy tail; legs that taper to a cannon, feathered fetlocks and cloven hooves; a broad head with a muzzle pad, nostrils, eyes, ears, a forelock, a beard and a neck ruff; ridged curving horns; a brass bell on a woven collar for the hour yak; and for the caravan and pack yaks a woven blanket and two roped packs. `yaktex.py` paints a 1024 × 512 sheet (original procedural art: hanging-strand fur, root-to-tip colour, rust brow and pale muzzle, ringed horn with a dark tip, glossy hoof, striped cloth, brass, rope, eye with a highlight). `detail` 2 is used for the stable yak, the three caravan yaks and the pack yak (about 3 000 to 4 200 triangles each) and `detail` 1 for the five far herd yaks (about 1 100 each). Town triangles went from 15 504 to 34 568. Solids are single-sided; loose fur locks are double-sided (a second material slot).

Close-ups (Cycles, `yak_preview.sh`; the stable yak with its bell, a caravan yak with its load, a herd yak):

| Before | After |
|---|---|
| ![Before: the three yaks side by side](2026-12-02-himalayan-monastery-cuckoo-village/yaks/before-line.png) | ![After: the same three yaks](2026-12-02-himalayan-monastery-cuckoo-village/yaks/after-line.png) |
| ![Before: the stable yak up close](2026-12-02-himalayan-monastery-cuckoo-village/yaks/before-stable.png) | ![After: the stable yak up close](2026-12-02-himalayan-monastery-cuckoo-village/yaks/after-stable.png) |
| ![Before: a caravan yak with its load](2026-12-02-himalayan-monastery-cuckoo-village/yaks/before-caravan.png) | ![After: a caravan yak with its blanket and packs](2026-12-02-himalayan-monastery-cuckoo-village/yaks/after-caravan.png) |

In the engine (container, xvfb), the caravan on the bridge at `10:18:43`, before ([pc2-caravan-bridge-1018.png](2026-12-02-himalayan-monastery-cuckoo-village/pc/pc2-caravan-bridge-1018.png)) and after:

![After: the caravan on the bridge, in the engine](2026-12-02-himalayan-monastery-cuckoo-village/yaks/engine-caravan-1018.png)

**Verification**

1. `bash wflevels/monastery_village/build.sh`: **PASS**: `Journey clearance: 4.51 m minimum eye distance; 20286 near-plane samples clear`, `Cloudgate Gompa: 121 actors, 34568 town triangles`, standalone 5 306 368 bytes. The yak sheet had to be 1024 × 512: a 1024 × 1024 sheet does not fit the 1024 room page beside the 512 × 512 atlas (`TEXTILE error: couldn't fit texture "gompa.tga"`).
2. `python3 tests/verify_monastery_village_forth.py`: **PASS**: `3777 frames; worst position 0.865 mm, rotation 3.60e-05 rev; 0 mismatches`. `python3 -m pytest -q tests/test_monastery_village.py`: `9 passed`.
3. **cast1 (Chromecast HD), one-level probe APK with `--frame-profile`, 100 s Journey run** (`J‑0c6c1fb7ab41`; the same method and window as the third pass, `gompa-ev7`):

| | frames a second from the profile windows | CPU ms a frame, p50 (p95) | triangles drawn a frame | app memory (PSS) |
|---|--:|--:|--:|--:|
| German village | (see above) | 19.6 | | 155.6 MB |
| Third pass (`gompa-ev7`) | 42.2 (29.9–44.1) | 11.1–11.5 (12.4–13.5) | 10 250 | 83.7 MB |
| **Fourth pass, detailed yaks** | **41.6** (36.6–43.6) | **11.8–12.3** (13.1–14.4; max 17 ms) | 14 100 | **93.5 MB** |

The frame rate from the profile windows is unchanged within the run-to-run spread (the earlier “59.9” figures came from a different counter; this table uses one counter for both rows). The yaks cost about 0.6 ms of CPU a frame, about 4 000 drawn triangles on the Journey view and 10 MB of memory (the 1024 × 512 sheet and the meshes), well inside the German village’s 19.6 ms and 156 MB. **Gate 2: PASS.** GPU time is not measured by this profile; the frame rate held.
4. **Deployed.** Probe APK `~/tmp/wf-apk-frozen/probe-monastery-yaks.apk` (measurement only). Real APK `~/tmp/wf-apk-frozen/screensaver-clocks-release-gompa5-1d00ab317.apk`, built from a clean worktree of `1d00ab317` (sha256 `ce883e4d…`); its `assets/cd.iff` sha256 `d576e882…` equals `wflevels/clocks-cd.iff`. Installed on **cast1** (`J‑040e0493613f`, ready). **Not installed:** the **tablet** (`J‑478d6140b077`, `J‑301a40315268`: `install-resolver-visible`, a system dialog is visible on it) and the **Pixel** (`J‑764693a79217` `device-locked`; `J‑66c5c92171a4` `install-foreground-changed`, the phone was in use). Both need the screen clear and the phone unlocked and left alone, then `task chromecast:screensaver:install DEVICE=… APK=` the file above. cast2 is deferred.

**Open.** At the hour the front camera is far from the stable yak, so it is small while it calls; a yak-call camera shot (a push-in at `:01` to `:17`) would give the star its moment. The herd yaks on the far terraces are detail 1 and only seen from the Journey’s farthest legs. Legs are still paired (not four independent legs), and the fur locks are flat double-sided strips, so seen edge-on from above they thin out.

### Hour-call push-in (2026‑12‑02)

Will: the yak call needs a push-in on the stable yak. During the hour show the camera now dollies from the front view to a raised shot over the courtyard (`layout.YAK_SHOT`, 10, −4.5, 25.4 looking at the yak at 12.8, 5.5, 19.3), holds there while the yak calls, and eases back before the show ends at 24 s (in 11 s, out 11 s, so the camera never exceeds 4.5 m/s). It keeps the dancers in frame on the left. The shot stays above the courtyard bunting string (z 21). Short hours (1, 2, … calls) start the ease-out when their last call ends.

![Hour call at 12:00:09, 12:00:12, 12:00:15 and 12:00:19 with the push-in](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-push-in.png)

Before (same times, no push-in): ![The same times without the push-in](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-before-push-in.png)

Checks: `timeline.selftest()` OK (camera moves at most 4.44 m/s, the push-in at the hour and back at the front view by `:25`); `verify_monastery_village_forth.py` 3777 frames, 0 mismatches; clearance 4.51 m. Still to try: a second, closer shot that the first call lands on.

### Close second yak shot and fur volume (2026‑12‑02)

Will asked for “a closer second shot on the stable yak, and the flat fur locks seen edge-on.” Commits `899c95395` (level) and `b6632fc12` (bundle).

**Closer shot.** The hour call now starts easing the camera in 20 s before the hour, to the raised shot over the courtyard (`YAK_SHOT`) and on to a low three-quarter view of the stable yak’s head, horns, ruff and bell, 3.7 m away (`YAK_CLOSE`, 11.9, 9.2, 20.4 looking at 12.6, 5.5, 19.4). It is reached by 5 s, so the first calls are seen close, with the dancers turning behind the yak. From 10 s (earlier for short hours) it eases back over 13.5 s, arching over the courtyard’s front wheel row, and is at the front view again by 23.5 s. The camera never exceeds 5 m/s (`timeline.selftest()`: 4.96 m/s), and the hour paths for 12, 1, 3 and 6 calls are now part of the clearance check, from 12 s before the hour to the end of the show (`Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear`). The dial is readable at both ends of the hold (front view). The earlier tries are why the shot sits where it does: from the left the drummer and dancers filled the frame, and from the front the bunting string and stable roof hid the yak.

![The hour call: 12:00:03, 12:00:08, 12:00:16, 12:00:22, 11:59:55 and 13:00:06](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-close-shot.png)

**Fur volume.** From above the flank locks were edge-on strips that read as spikes. Each close yak now has a continuous apron of hair under its locks (it flares from the flank to near the ground), crossed locks (two strips at right angles) on the stable, caravan and pack yaks, and a flared lower skirt. Blender previews from above (`yak_preview.sh`, new `top` and `close` cameras):

![From above, before](2026-12-02-himalayan-monastery-cuckoo-village/yaks/fur-top-before.png)
![From above, after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/fur-top-after.png)

**A texture bug found on the way.** In the engine the yak sheet was sampled with V flipped: horns dark, locks striped with the blanket and brass tiles, the face the wrong tile (the Blender previews were right, which is why it went unseen). `generate.py` now writes the yaks’ UVs as the engine expects (V unchanged, not `1 − v`); the previews keep their own flip. Before (engine, 12:00:06) and after:

![Engine, before the V fix](2026-12-02-himalayan-monastery-cuckoo-village/yaks/engine-close-texture-flipped.png)
![Engine, after the V fix](2026-12-02-himalayan-monastery-cuckoo-village/yaks/engine-close-after.png)

**Cost on cast1** (one-level probe APK `probe-monastery-fur.apk` with `--frame-profile`, 100 s Journey run, last 22 windows, the same method as before; this build also contains the prayer-wheel row and sightline changes of `c603504e4`):

| | CPU ms a frame, median of p50 (p95) | frames a window | triangles drawn | app memory (PSS) |
|---|--:|--:|--:|--:|
| German village | 19.6 | | | 155.6 MB |
| Third pass | 11.4 (13.5) | 150–221 | 10 250 | 83.7 MB |
| Fourth pass, detailed yaks | 11.8–12.3 | | 14 100 | 93.5 MB |
| **Now: close shot, fur volume, wheel row** | **13.7** (15.1; one 92 ms hitch window) | 187–232 | **16 500** | **106.4 MB** |

About 2 ms more CPU a frame, 2 400 more drawn triangles and 13 MB more memory than the fourth pass, part of it the other session’s 25 prayer wheels. Still well inside the German village’s 19.6 ms and 156 MB, and the frame rate per window is unchanged. GPU time is not measured. Town triangles 41 634, 147 actors.

**Checks.** `verify_monastery_village_forth.py`: 3777 frames, worst 0.865 mm, 0 mismatches. `timeline.selftest()` OK. The pytest file skips in the clean sparse worktree (it needs the built Rust tools); the earlier run in the full tree passed except the actor-map check, which was the other session’s in-progress state.

**Still open on the yaks:** the legs swing in pairs; the far herd is seen only from the Journey’s farthest legs.

### Independent yak legs (2026‑12‑02)

Will: "Yak legs: they swing in pairs rather than independently." Each walking yak (the stable yak, three caravan yaks and the pack yak) now has **four** leg models, each pivoting about its own hip (`<name>LegsFL`, `FR`, `RL`, `RR`), in a **lateral-sequence walk**: a quarter cycle from each leg to the next (LF, RH, RF, LH), and a swinging foot lifts about 6 cm (`timeline.LIFT`) while it moves forward. Before, the front and rear pairs swung against each other and nothing lifted. Villagers and the herder keep their one-leg-each walk. Still deterministic from the clock: the director VM matches the reference model (3777 frames, 0 mismatches) and `timeline.selftest()` now also asserts that all four legs swing, that no two swing in step, and that a swinging foot lifts.

Before (the old pair gait, rendered on the new meshes) and after, the caravan yak seen from the side at four quarter-cycle phases (Blender Cycles, `yak_preview.sh pairs-before` / `gait-after`; the fur skirt hides the legs down to the hooves):

![The caravan yak at four phases with the old pair gait: front legs together, rear legs together](2026-12-02-himalayan-monastery-cuckoo-village/yaks/legs-before-pairs.png)

![The same yak with four independent legs: the hooves are at four different positions at each phase](2026-12-02-himalayan-monastery-cuckoo-village/yaks/legs-after-independent.png)

**Cost on cast1** (one-level probe APK `probe-monastery-legs.apk` with `--frame-profile`, 100 s Journey run `J‑e00a6fce9093`, last 22 windows, the same method as before):

| | CPU ms a frame, median of p50 (p95) | triangles drawn | app memory (PSS) | level objects |
|---|--:|--:|--:|--:|
| German village | 19.6 | | 155.6 MB | |
| Before (close shot, fur volume, wheel row) | 13.7 (15.1) | 16 500 | 106.4 MB | 147 |
| **Four independent legs** | **13.8** (16.1) | **15 900** | **96.6 MB** | **157** |

The ten extra leg actors (five yaks, two more models each) cost about 0.1 ms of CPU a frame; the triangle count is the same (the same leg meshes, four models instead of two). The memory figure is lower than last time, which is run-to-run spread, not a saving. One window in the run held only 122 frames (the earlier runs' lowest was 187), and GPU time is not measured, so the gate is judged on the CPU profile: **Gate 2: PASS**, well inside the German village's 19.6 ms and 156 MB.

Open: the yak legs are rigid columns pivoting at the hip (no knee), and the villagers and herder keep their simpler walk.

### Yak gait study (2026‑12‑03)

Will: "make a new 'study' by placing the camera and recording". [`wflevels/yak_gait_study/`](../../wflevels/yak_gait_study/README.md) is a standalone study level ([plan](2026-12-03-yak-gait-study.md)): the lead caravan yak (`CaravanYak0`, the village's own meshes and yak sheet) walks on a striped ground in a seamless 14.4 s loop, posed by the village's own `timeline.yak_legs` through a one-programme zForth director (VM-checked against the reference). A tracking camera films it side-on, then three-quarter front, low enough to see the hooves under the fur skirt. Each frame is its own engine run with the clock frozen at that instant (the wall clock cannot be stepped), so the video is the director's exact pose at 20 fps.

[Video, both shots, 28.8 s](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4) · [GIF, one side-on cycle, looping](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-side.gif)

![The yak side-on at eight eighths of a gait cycle (engine frames, after the planted-hoof fix; before: gait-study-strip-before-slide.png)](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-strip.png)

![The hoof band below the skirt at each eighth of a cycle, stacked top to bottom (after the fix; before: gait-study-hooves-before-slide.png)](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-hooves.png)

![Three-quarter front shot (engine frame)](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-three-quarter.png)

**Found:** a planted hoof slides forward about **24 cm** over the ground each step (`python3 wflevels/yak_gait_study/gait.py` reports 23.9 cm for every leg). In a half cycle of stance the body walks half a stride (75 cm) but the hip swing carries the hoof back only 2 × 0.6 m × sin(0.07 rev) = 51 cm. Two ways to plant the feet, for Will to choose: a wider swing (`GAIT` about 0.107 rev, 38° each way) or a shorter stride (`STRIDE` about 1.02 m, so the legs move faster for the same walking speed).

**Fixed the same day** ([study plan, "Planted hooves"](2026-12-03-yak-gait-study.md)): neither of those two, since a sinusoid slides at any width. From measured cattle (duty factor 0.66, a 0.45 s swing, 25° protraction; footfalls LH, LF, RH, RF) the yaks now walk with **duty factor 0.75** and a **0.70 m stride** at size 1. In stance a hoof's offset ahead of the hip falls linearly with the distance walked, so the leg's pitch is an arcsine and the hip rides at L√(1 − r²): the sole neither slides nor lifts (0.0000 mm/s in the reference, for the study's yak, the stable yak and the lead caravan yak). The swing is a cubic that meets the ground at zero speed, lifting 6 cm. The phase is distance over stride, so no yak's ground speed changed; the cycle is now 1.45 to 1.82 s for the caravan and the pack yak. The stable yak and the pack yak stop on a quarter phase (a stride chosen per walk), where all four hooves are down, instead of fading their legs while still moving. Open: ~~the stable yak's walk‑out reaches 1.85 m/s (a 0.12 s swing at its peak)~~ (resolved below, "Hour‑call walk‑out, stretched"), and the pack yak turns in place on fixed legs. Rebuilt (`monastery_village.lev`: only the director changed; the Journey clearance gate passed, 1.66 m minimum eye distance) and the WF Clocks bundle repacked (`wflevels/clocks-cd.iff`: Gompa 5 629 952 → 5 634 048 bytes, every level before it byte‑identical). Not built into an APK or installed anywhere; cast1 cost not re‑measured (director +6 % tokens).

[Video after the fix](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study.mp4) · [GIF after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-side.gif) · [video before](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-before-slide.mp4) · [GIF before](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-side-before-slide.gif)

![Each hoof along the ground against time, before and after: the planted hoof moved up to 23.9 cm before, 0.0000 cm after](2026-12-02-himalayan-monastery-cuckoo-village/yaks/gait-study-hoof-slide.png)

### Hour‑call walk‑out, stretched (2026‑12‑03)

Will: "Hour‑call walk‑out: stretch, yes ... perhaps even longer?" The length was left to us. The open item from the [gait study](2026-12-03-yak-gait-study.md) was that the stable yak walked its 3.2 m out in a 2.6 s smoothstep. That is 1.85 m/s at its peak, a 0.12 s swing in the hour‑call close‑up: a hurried shuffle.

**Chosen: 8 s, ending as the hour strikes.** The yak leaves its stable at `:59:52`, stands at its mark from `:00:00` and lifts its head for the first call a second later. This keeps the story: it walks out, stands, calls the hour, walks back. It also leaves every other part of the show where it was: the calls, the horns, the doors, the dancers and the camera ramps all keep their times. The camera is already pushing in from `:59:42`, and the yak walks towards the point the shot looks at, so it stays in the picture all the way (the self‑test now checks this every 0.25 s). It backs into the stable after the last of twelve calls, from 17.5 s to 24 s (6.5 s, was 3.5 s), so the whole call still fits in the 24 s show.

| | Before | After |
|---|---|---|
| Walk‑out | 0.4 to 3.0 s (2.6 s) | −8.0 to 0.0 s (8.0 s) |
| Average, peak speed | 1.23, 1.85 m/s | **0.40, 0.60 m/s** (caravan: 0.35 to 0.44 m/s) |
| Swing at the average, at the peak | 0.19, 0.12 s | **0.57, 0.38 s** (cattle: 0.45 s) |
| Froude number at the peak | 0.45 (near a trot) | 0.05 |
| Walk back | 19.0 to 22.5 s (3.5 s): 1.37 m/s peak, 0.17 s swing | 17.5 to 24.0 s (6.5 s): 0.74 m/s peak, 0.31 s swing |
| First call (1.0 s) | while it was still walking | standing at its mark |
| Body bob | 9 cm, 0.55 s period (the clock) | 6.5 cm, twice a gait cycle (the distance walked) |

The stride is unchanged: `rest_stride` depends on the distance, not the time. 3.2 m is 3.5 cycles of 0.914 m, 14 quarter cycles, so the walk still ends with all four hooves down. The bob had to move to the gait: at the new pace a cycle takes 1.5 s or more, and a bob on a fixed 0.55 s period would jiggle three times per step. Its height is now the caravan yaks' 5 cm at size 1, scaled to the stable yak's 1.3.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> InStable
    InStable --> WalkingOut: −8 s (:59:52)
    WalkingOut --> AtMark: 0 s, four hooves down
    AtMark --> Calling: 1.0 s + 1.4 s × k, one lift per hour counted
    Calling --> AtMark: 0.8 s lift
    AtMark --> BackingIn: 17.5 s (after the 12th call ends at 17.2 s)
    BackingIn --> InStable: 24 s, four hooves down
```

**Rejected.** (1) Walking out during the calls, from 0 to 7 s: the yak would lift its head mid‑stride, and when the close shot is reached at 4 s it would not yet be at the spot the shot looks at. (2) Moving the calls later to make room: the count's end, the camera's ease‑out (`tout`) and the dancers' timings would all move, a wider change than the problem needs. (3) 7 s, the starting suggestion: 0.46 m/s on average is just above the caravan's range, and its shortest swing is 0.33 s. 9 s would bring that swing to 0.43 s, but at an average pace of 0.36 m/s, the bottom of the caravan's range, and the walk would start further out in the push‑in. 8 s sits in the middle of the caravan's pace, and its shortest swing is within 15 % of a cow's.

**Changed:** `wflevels/monastery_village/timeline.py`: `YAK_LEAVE`, `YAK_OUT_SECONDS`, `YAK_RETURN`, `YAK_BACK_SECONDS` and `YAK_BOB`. The walk now runs on `th` (seconds from the nearest hour, now set before the yak and shared with the camera). New self‑test checks: when it leaves, arrives and is home again (for 12, 1 and 0 o'clock); the average and peak pace and the shortest swing out and back; the quarter‑cycle stop; hooves planted and still just before it leaves and as it arrives; no planted slide over the whole walk out and back; every head lift made standing at the mark; body and head inside the picture while it walks. `tests/verify_monastery_village_forth.py` adds the walk‑out frame by frame before noon and midnight. Level rebuilt; WF Clocks repacked.

#### Verification (walk‑out)

1. `python3 wflevels/monastery_village/timeline.py`

    ```
    timeline selftest: OK (closest dancers 2.40 m; dial 10.7 % of picture height; camera moves at most 4.96 m/s; planted hooves slide at most 0.0000 mm/s (stable yak), 0.0000 mm/s (caravan); the stable yak walks out in 8.0 s at 0.40 m/s, peak 0.60 m/s, shortest swing 0.38 s, and back in 6.5 s, shortest swing 0.31 s)
    ```
    PASS
2. Mutation: the same self‑test with the old timing (out at 0.4 s over 2.6 s, back at 19 s over 3.5 s), then with a 3 s walk‑out that still arrives before the first call.

    ```
    AssertionError: (12, 21)                                   # a head lift at 12:00:01.05 while it was still walking
    AssertionError: (1.5999051851837365, 0.14286560896743325)  # peak 1.60 m/s, shortest swing 0.14 s
    ```
    PASS (both caught)
3. `scripts/in-linux-container.sh python3 tests/verify_monastery_village_forth.py`

    ```
    4335 frames; worst position 1.023 mm, rotation 7.01e-05 rev; 0 mismatches
    ```
    PASS (was 3777 frames: the 450 walk‑out frames are new)
4. `scripts/in-linux-container.sh python3 -m pytest -q tests/test_monastery_village.py` (catalog, oas2oad and prep mounted from sibling worktrees)

    ```
    11 passed in 174.27s (0:02:54)
    ```
    PASS
5. Build (Blender container: `generate.py`, `build_level_binary.sh`, `gen-settings-capabilities.py`): only the director's script changed in `monastery_village.lev`.

    ```
    Yak head clearance: 1.60 m from the camera at its closest (hour 12, 12.0 s); near plane 1.0 m
    Journey clearance: 1.66 m minimum eye distance; 33282 near-plane samples clear
    Cloudgate Gompa: 157 actors, 46168 town triangles
    ✓ built /src/wflevels/monastery_village-standalone.iff (5724160 bytes)
    ```
    PASS
6. Head clearance with the head grown 1.1 times about its pivot (as `yaks.HEAD_SCALE = 1.1` would build it; the env override was not yet on the branch, so the probe scaled the built head mesh):

    ```
    Yak head clearance: 1.52 m from the camera at its closest (hour 12, 12.0 s); near plane 1.0 m
    head scale 1.1: clear
    ```
    PASS. The closest moment is the camera's sweep at 12 s, not the walk.
7. Engine frames (container, xvfb, `capture.py`), 11:59:50 to 12:00:24 every 2 s:

    [![The walk‑out: in the stable at 11:59:50, setting off at :52, emerging under the stable roof, at its mark at 12:00:00, calling at :04, backing in from :18](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-walkout.png)](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-walkout.png)

    Before and after at the same moments. Before, at 12:00:01 the hurrying yak is mid‑walk and has left the top of the picture as the camera sweeps over it. After, it is standing in frame and calling:

    [![Before and after at 11:59:58, 12:00:00 and 12:00:02, then before at 12:00:01 against after at 12:00:04](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-walkout-before-after.png)](2026-12-02-himalayan-monastery-cuckoo-village/yaks/hour-call-walkout-before-after.png)
    PASS

**Not done.** No film of the walk. The gait‑study approach is one engine run per frame, about 13 s each, so 8 s at 10 fps is about 80 runs, and the disk was at 3.1 GB free. The walk back is barely seen: the camera is at or near the wide front view by then. Not built into an APK or installed anywhere.
