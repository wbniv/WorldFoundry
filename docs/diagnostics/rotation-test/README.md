# Aquarium rotation and movement sweep, 2026‑12‑04

Cast1 ran the corrected Aquarium Dream in Random mode with a one-minute
interval, using APK SHA‑256 `e3af19812ae79903edbd0448b89ac1a8400c095bb5b225a6a89aa64e095bca46`.
Remote session J‑1ba21f8c06a3 captured frames from 09:57:35 to
10:20:09 local time. All 12 roster entries appeared before the first repeat;
the sweep continued into the next shuffle. The paired stills below are about
20 seconds apart and show changes in the scene outside the FPS overlay.
The Lionfish pair is from the second shuffle. Camera motion can also contribute
to a changed image; the captures show that the affected scene is no longer
the identical frozen frame observed before the fix.

FPS values are individual readings from the on-screen engine counter, not
averages or worst-case measurements. The overlay was enabled by the Sea Stars
setting during the run and became visible after that tank loaded.

| Tank | Compared frames | Sample FPS |
| --- | --- | ---: |
| Tiger Barbs | `aquarium-fixed-01.png`, `aquarium-fixed-02.png` | 32.0 |
| Thai Reef Anime | `aquarium-fixed-05.png`, `aquarium-fixed-06.png` | 19.8 |
| Betta | `aquarium-fixed-07.png`, `aquarium-fixed-08.png` | 57.5 |
| Planted Urchin | `aquarium-fixed-10.png`, `aquarium-fixed-11.png` | 19.0 |
| Clownfish | `aquarium-fixed-13.png`, `aquarium-fixed-14.png` | 58.1 |
| Sea Stars | `aquarium-fixed-17.png`, `aquarium-fixed-18.png` | 21.2 |
| Discus | `aquarium-fixed-20.png`, `aquarium-fixed-21.png` | 29.6 |
| Jellyfish | `aquarium-fixed-23.png`, `aquarium-fixed-24.png` | 46.3 |
| Arowana | `aquarium-fixed-26.png`, `aquarium-fixed-27.png` | 60.9 |
| Blue Shrimp | `aquarium-fixed-29.png`, `aquarium-fixed-30.png` | 35.3 |
| Thai Reef | `aquarium-fixed-32.png`, `aquarium-fixed-33.png` | 22.0 |
| Lionfish | `aquarium-fixed-50.png`, `aquarium-fixed-51.png` | 51.8 |

The observation session ended before its planned final frame, after the full
roster and rollover were captured. It did not test interruption/resumption of
the corrected build. Restore jobs J‑32e51501b2fe, J‑bfef08a2e157 and
J‑d49e3d70bcf7 completed and returned the Sea Stars FPS setting, selected
screensaver and idle timeout to their previous values.
