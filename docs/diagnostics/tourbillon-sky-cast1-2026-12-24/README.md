# Triple-axis Tourbillon on cast1: the starry sky

Plan: [starry sky](../../plans/2026-12-24-tourbillon-starry-sky.md). Device: cast1 (Chromecast HD), 12 s profiles, level chosen by launch intent.

## Before the sky

Clocks pack built 2026‑12‑24 at 09:10, SHA‑256 `70bdb3e22568…`, install verified by hash.

| Job | fps | p50 frame | Worst frame |
|---|---|---|---|
| J‑cb18383e4536 | 18.5 | 50.1 ms | 83.4 ms |
| J‑dea1106f39eb | 18.9 | 50.1 ms | 83.4 ms |
| J‑3aa986d4354c | 18.4 | 50.1 ms | 66.7 ms |

Engine frame profile in the first run (CPU, ms per frame): render about 23, update 10 to 12, of which the director script 6 to 8, animation 6, total about 35.

Each job folder keeps the summary, install record, receipt, thermal reading and screenshot. The large logs are not committed.

## With the sky: not measured

The pack with the sky (SHA‑256 `ad5814ac…`, 336,015,427 bytes) was refused three times with `INSTALL_FAILED_INSUFFICIENT_STORAGE` (J‑bbdbd0325a93, J‑d4e712eb186c, J‑ed3376a44a75). cast1 kept the earlier pack.
