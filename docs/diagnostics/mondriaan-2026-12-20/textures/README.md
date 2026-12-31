# Pier Boogie: cost of its textures on cast1

**The solid version already shipping is slightly faster and much lighter.** Without the old paint and sky textures, Pier Boogie gains about 0.7 FPS, needs about half the graphics memory and loads five times faster. Measured on 2026‑12‑31 for the [zero-texture plan](../../../plans/2026-12-20-pier-boogie-zero-textures.md#separate-texture-comparisons-on-cast1).

| Textured | Solid (ships) |
|---|---|
| <img src="textured.png" alt="Textured version" width="460"> | <img src="solid.png" alt="Solid version" width="460"> |

| Median of three launches (range) | Textured | Solid | Difference |
|---|---|---|---|
| Presented FPS | 58.50 (58.44–58.57) | 59.17 (58.68–59.23) | +0.67 |
| Missed refreshes | 2.45 % (2.34–2.57) | 1.31 % (1.20–2.16) | about half |
| GL memory | 59,796 KiB | 30,768 KiB | −29,028 KiB |
| Total memory (PSS) | 155,363 KiB | 110,925 KiB | −44,438 KiB |
| Level load | 564 ms | 101 ms | −463 ms |
| CPU per frame, median | 7.11 ms | 7.23 ms | +0.12 ms |
| Draws per frame | 69 | 72 | +3 |
| Triangles per frame | 8,898 | 8,898 | none |
| Level file | 19,206,144 bytes | 5,623,808 bytes | −71 % |

## Runs

Alternating launches on `chromecast-test-01`, 1920 × 1080, local time (UTC+7):

| Run | Job | Start | FPS | Missed | Slowest 5 s | GL KiB | PSS KiB | Load |
|---|---|---|---|---|---|---|---|---|
| 1 textured | J‑ccf4e462c21e | 13:31:18 | 58.57 | 2.34 % | 57.8 | 58,968 | 155,363 | 599 ms |
| 2 solid | J‑740d1d20c9eb | 13:34:18 | 59.23 | 1.20 % | 58.8 | 30,960 | 111,858 | 101 ms |
| 3 textured | J‑d5d7be292df2 | 13:37:22 | 58.50 | 2.45 % | 56.0 | 59,796 | 156,405 | 564 ms |
| 4 solid | J‑ec06618418f0 | 13:40:25 | 58.68 | 2.16 % | 58.0 | 30,768 | 110,925 | 107 ms |
| 5 textured | J‑24d4650becf0 | 13:43:21 | 58.44 | 2.57 % | 58.2 | 59,800 | 155,346 | 486 ms |
| 6 solid | J‑9c2035ca009b | 13:46:22 | 59.17 | 1.31 % | 58.8 | 29,944 | 110,008 | 98 ms |

The worst frame was 33.4 ms in every run. The installed SHA‑256 matched the intended build each time. [Raw summary](runs.txt).

## Method

- Both versions use the level source and tools of `4efe3db59`. [textured.patch](textured.patch) restores the paint, dial and sky images that `52fbbbd3a` removed. [common.py](common.py) gives both the same defaults: Still, Day, 30 houses, no numerals, hemisphere fill 0. Their exported level text is identical.
- Each test app is a copy of the Clocks app that differs from the other only in `assets/cd.iff`, checked file by file. Textured `ddf89f5a…`, solid `d3eca2a6…`.
- Each launch warmed up for 20 s and was measured for 45 s. No window overlapped a quarter-hour show.
- To repeat: run [build.sh](build.sh), then [pack.sh](pack.sh) with a Clocks APK, alternate `task chromecast:profile` jobs, and summarise their evidence with [compare.py](compare.py).

## Limits

- Paint and sky were not separated (runs B and C of the plan), and dusk and 50 houses were not run. The plan's live A → B → A in one build was replaced by alternating launches.
- Both versions run close to the 60 Hz limit, which can hide part of the difference.
- The temperature column of `runs.txt` repeats one value and is not evidence.
- A first set of six runs is excluded from the FPS result. Its test setting did not hold the camera still, so each run saw different views. It gave 56.82 FPS textured and 58.81 solid on the moving camera.
