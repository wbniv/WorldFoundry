# Yukemuri Onsen: a cuckoo clock village in the snow

**Status: plan written 2026‑12‑02, awaiting Will’s review. Nothing is built.** “Yukemuri” (the steam off a hot spring) is a working name.

Idea 19 on the [village ideas list](../investigations/2026-12-01-cuckoo-village-ideas.md): a Japanese mountain hot spring town in winter, with steam, snow, lantern light and a rocking portable shrine. It follows the [cuckoo clock village HOWTO](../howto/cuckoo-clock-village.md). The earlier villages are the [German](2026-11-21-cuckoo-village.md) and the [Dutch](2026-11-24-dutch-cuckoo-village.md).

## Visual target

![Concept art: the whole snowbound onsen village by day](2026-12-02-japanese-onsen-cuckoo-village/village-day.png)

![Concept art: the same village at night, lit by lanterns and windows](2026-12-02-japanese-onsen-cuckoo-village/village-night.png)

![Concept art: the hourly performance, with a snow monkey rising from the bath as the procession circles the hot-water field](2026-12-02-japanese-onsen-cuckoo-village/hourly-parade.png)

![Concept art: low view along the river street at dusk towards the tower](2026-12-02-japanese-onsen-cuckoo-village/street-level.png)

Concept art by Codex (`gpt-6.1-terra`, high) from the layout below and [these prompts](2026-12-02-japanese-onsen-cuckoo-village/concept-prompts.txt). It is a visual target, not an engine capture. The engine will be much simpler. In the parade image the dial reads 10:08 rather than 12:00, and the monkey is smaller and farther off than the level should make it.

## Layout and camera route

![Top-down layout: bathhouse clock tower behind a round hot-water field with the parade loop, open-air bath to its right, river with two red bridges on the left, rows of ryokan inns, a shrine up a stair at the back right and a six-stop camera route](2026-12-02-japanese-onsen-cuckoo-village/layout.png)

- **Size:** about 64 × 44 units, larger than the German village’s 38 × 24, so the camera has places to go.
- **Districts:** the river with two arched red bridges, streets of three and four storey wooden ryokan, the central hot-water field, and a shrine up a stone stair on the hillside.
- **Clock:** a timber bathhouse tower with a round dial, 1 to 12.
- **Skydome:** snowy forested mountains and a winter sky, with day, dusk and night versions from the [shared sky builder](../howto/cuckoo-clock-village.md#building-a-skydome).
- **Look:** handcrafted model village, like the German and Dutch ones.

| Stop | The moving camera sees |
|---|---|
| 1 · Valley mouth | The tower ahead; also the performance and Still view |
| 2 · River | Lamps and ryokan windows along the water |
| 3 · Red bridge | Over the arch, with the town opening up |
| 4 · Hot-water field | Low past the wooden channels, through the steam |
| 5 · Shrine stair | Up the hill, looking back over the roofs |
| 6 · Ryokan street | Down between the inns, easing back to 1 |

Journey takes about four minutes and is the default; Still holds the front view.

## The cast

| Slot | Performer | When | Reads by |
|--:|---|---|---|
| 1 | Lantern bearer | `:15` solo | A tall paper lantern, raised and bowed |
| 2 | Flute player | `:30` solo | Sideways flute, small sway |
| 3 | Taiko drummer on a hand cart | `:45` solo | Big drum, two strikes |
| 4 | Mikoshi and four bearers | `:00` | Gold shrine on two poles, rising and swaying |

On the hour, all of them process once round the hot-water field: the lantern bearer leads, then the flute, the drum cart and the mikoshi, about ten figures in all. They start from the troupe house and are back in it by `:24`.

**The hour animal is a snow monkey.** It rises out of the steaming open-air bath beside the tower and calls the hour, 1 to 12, bobbing on each call. Japanese macaques do bathe in hot springs in winter: some of the troop at [Jigokudani](https://www.japan.travel/en/spot/1344/) soak, and a [government publication](https://www.gov-online.go.jp/eng/publicity/book/hlj/html/202201/202201_05_en.html) puts it at about 50 of 160.

### Treating the mikoshi with care

A mikoshi is a portable Shinto shrine that carries a deity, not a toy or a prop for jokes. Shaking is a real part of some festivals but not all: see [Mikoshi](https://en.wikipedia.org/wiki/Mikoshi) and the [Encyclopedia of Shinto on tamafuri](https://d-museum.kokugakuin.ac.jp/eos/detail/?id=8752). The sources found are mostly general and tourist-facing.

Rules for the level:

- Bearers in plain happi carry it on their shoulders, and it stays level apart from a gentle, rhythmic sway.
- It never falls, tips over or does anything comic, and the monkey never touches or approaches it.
- No real shrine’s crest, name or design.
- Before release, have someone who knows the custom look at the capture.

## Timeline

The German village’s schedule: solos at `:15`, `:30` and `:45` for 8 s; on the hour a 24 s procession, with calls from `:01` every 1.4 s.

```mermaid
stateDiagram-v2
    [*] --> Journey
    Journey --> Hold: before a quarter or the hour
    Hold --> Solo: 15, 30, 45 past
    Hold --> Procession: on the hour
    Solo --> Journey: 8 s
    Procession --> Journey: settled by 24 s
```

```mermaid
sequenceDiagram
    participant T as Local wall time
    participant C as Camera
    participant P as Procession
    participant M as Snow monkey
    T->>C: move to the front view
    T->>P: 00:00 leave the troupe house
    T->>M: 00:00 rise from the bath
    T->>M: 00:01 onwards, 1 to 12 calls
    P->>P: one lap of the hot-water field
    T->>P: 00:24 home
    T->>C: rejoin the journey
```

Every pose is a function of the local clock sample, so a start mid-procession is right at once and missed calls are never replayed.

## Winter life and light

| Element | How |
|---|---|
| Snowfall | Batched falling flakes, the Dutch rain technique with slower, drifting motion |
| Steam | A few translucent puffs rising over the field and bath, fading by opacity |
| Lanterns and windows | Self-lit materials, on from dusk with a fixed stagger; a slow flicker |
| River | Sliding highlights |
| Day and night | Dawn 05:30–06:30, dusk 17:30–18:30 |

It is always winter here, whatever the date.

## Settings

One `OnsenVillageSettings` object, opened by holding the remote’s OK button for one second.

[![Level Settings form for the onsen village](2026-12-02-japanese-onsen-cuckoo-village/settings.png)](2026-12-02-japanese-onsen-cuckoo-village/settings.html)

| Setting | Values | Default |
|---|---|---|
| Sound | On / Off | On |
| Window lights | On / Off | On |
| Camera motion | Journey / Still | Journey |
| Snowfall | On / Off | On |
| Show framerate | On / Off | Off (the global sheet) |

## Build

```mermaid
flowchart LR
    T["timeline.py<br/>reference"] --> F["zForth director"]
    G["Blender generator<br/>wflevels/onsen_village"] --> I["standalone .iff"]
    K["Codex panorama"] --> S["sky_dome.py"] --> G
    F --> G
    I --> C[Desktop captures]
    C --> P["3D Clocks package"]
```

No engine changes beyond the pre-approved settings holder.

1. **Grey-box** the valley, tower, procession loop and camera route.
2. **Clock first:** `timeline.py`, the director and the VM test.
3. **Cast:** performers, mikoshi, monkey.
4. **Village and sky:** ryokan kit with shared pieces, bridges, field, shrine, panorama.
5. **Winter life:** snow, steam, lanterns.
6. **Settings and sound:** an original or licensed monkey call and drum beats; no looped music.
7. **Verify on the PC**, then pack and devices as in the [HOWTO](../howto/cuckoo-clock-village.md#adding-a-village-to-the-3d-clocks-package).

**Risks.** Translucent steam, hundreds of flakes and a large village all cost frame time on the Chromecast. Count triangles from the grey-box on, and measure on a device before dressing the far districts.

## Verification

1. `bash wflevels/onsen_village/build.sh` regenerates the level from a clean checkout.
2. The director in the real zForth VM matches `timeline.py` for the dial, performers, mikoshi, monkey, windows and camera at each quarter, the hour, 10:08, 12:00, midnight, dusk and dawn.
3. At 12:00 the monkey calls 12 times and at 13:00 once; muted, it bobs the same number of times. A start at `00:10` past plays only the remaining calls.
4. Clock jumps forward and back give the correct pose with no burst of sound.
5. Desktop captures show day, dusk and night, a solo, the procession and the monkey, with the dial readable and uncovered.
6. A full camera loop shows no clipping, and the skydome no seam or gap.
7. Throughout a procession the mikoshi stays supported by its bearers and nothing touches it.
8. Each setting visibly changes the running level.
9. On the Chromecasts: record a quarter and an hour, and frame rate and memory over a sustained run.

## Open questions

1. **Tower:** timber bathhouse with a Western 1 to 12 dial (recommended, for reading from the sofa), or a drum tower with Japanese numerals?
2. **Mikoshi:** included with the rules above (recommended), or a non-religious float instead?
3. **Season:** always winter (recommended), or snow only in winter months?
4. **Name:** “Yukemuri Onsen”, or something else?
