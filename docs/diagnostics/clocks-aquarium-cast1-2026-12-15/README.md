# Aquarium About and Clocks Time of day on cast1, 2026‑12‑15

Both apps are installed on cast1 (Chromecast HD, 1080p59.94), each install verified by its SHA-256 and the launcher check.

| App | Built from | APK SHA-256 | Size | Install job |
|---|---|---|---|---|
| Aquarium | `bf794dc37` | `f323aa33e80f…` | 87 904 962 bytes (was 58 089 574) | J‑14523f5890b6 |
| Clocks | `d5eac20ea` | `8234a77650df…` | 230 195 095 bytes | J‑4c43e8278e1e, again J‑54082fa5eda3 |

## Aquarium: About and Mipmapping: PASS

J‑692091840a61, [recipe](about-check.json): from the menu into Clownfish, OK held for 2 s, Display, About, the full artwork, Back. Name, version and picture are right, Mipmapping is listed, and the scene reads 60.4 FPS. Only Clownfish was opened on the device; the other 11 tanks were checked on the PC.

[![Clownfish on cast1: scene, Display, About, artwork](aquarium-about.png)](aquarium-about.png)

## Clocks: Time of day with the remote: PASS

J‑4020863dc332, [recipe](time-of-day-check.json): Corolla Gauge, Local to Night and back to Local. The number and the scale stay readable at Night. Only this clock was switched on the device.

[![Corolla Gauge on cast1: Night chosen, Night scene, Local chosen, Local scene](time-of-day.png)](time-of-day.png)

## Clocks: a saved Time of day: PASS

The phone form saves the choice in the app, and the next start applies it. Tested on 2026‑12‑16 between 00:28 and 00:32 by saving the value through the coordinator, then starting the clock:

- Cloudgate Gompa, Day saved: daylight at 00:30 (J‑76682be7f1f8).
- Corolla Gauge, Night saved: the Night look in the app (J‑51a34bba3243) and as the screensaver.

[![Gompa in daylight at 00:30; Corolla Gauge's Night look as the screensaver](saved-time-of-day.png)](saved-time-of-day.png)

**Runs that do not count.** Before this, cast1 held a one-level Gompa test build (`c4a5f1d6d235…`) and not the Clocks app. Its "menu" start shows Gompa without saved settings, and any other clock ends `target-left-foreground` (J‑27fb3e3a2dcc and six more). Read the installed app's SHA-256 before a test. The Clocks app was put back and verified by J‑0a60c618c034.

## Frame rate: the new lighting costs nothing measurable

Eleven clocks with fixed artwork now light what they used to draw unlit. One on-screen reading each, soon after the start ([sheet](eleven-clocks.png)): Train Loops 59.7, Bamboo 56.9, Moon Lantern 59.7, Lighthouse 56.0, Anamorphic Shards 59.0, Globe 56.0, Lava lamp 59.4. Mirror and Haze read 91.4, above the display's rate, so that reading is only its start. The three lowest were measured with `profile` (12 s warm-up, 20 s window, Local, one run each):

| Clock | New app, lit | Earlier app, unlit (`c65fbd7d58d0…`) |
|---|---|---|
| Corolla Gauge | 29.2 FPS (J‑b0f2bda33164) | 29.6 FPS (J‑d408278d210a) |
| Hour Tree | 37.3 FPS (J‑d348880da39e) | 37.4 FPS (J‑7e3ccf2bdd7f) |
| Metronome Forest | 49.9 FPS (J‑12f47356cb8a) | 50.1 FPS (J‑096cabf5bc25) |

One run each cannot show a difference smaller than the launch-to-launch spread.

**Runs that do not count.** J‑5c39585a83ea, J‑e0d4391ef74d and J‑7a229c07d251 gave 59 FPS for these three clocks, but they measured the app's menu: `LEVEL=` on a `profile` or `check` job is ignored. `WF_CC_INTENT` starts the level.

## Not checked

The phone's form on a phone (only the saved value it writes), the other 11 tanks and 18 clocks with the remote, the looks other than Local for frame rate, memory, and load time.

## Restored

Corolla Gauge is back at Local and Scarlet, Clownfish at Normal speed, and the new Clocks app is the installed one. The screensaver clock stays on Cloudgate Gompa, as its session asked.
