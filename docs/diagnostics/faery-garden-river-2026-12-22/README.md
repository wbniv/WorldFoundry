# Færy Garden on cast1 · 22 December 2026

**15.44 FPS with the new river bells, compared with 15.56 FPS in the original garden.** The bare bridge alone averaged 15.80 FPS. Each view ran once. The combined difference of −0.11 FPS using unrounded values falls within the observed variation.

[Switch between cast1 screenshots](compare.html) · [SurfaceFlinger timestamps and FPS](presents.json)

## FPS over time

The nine columns cover consecutive five-second windows after a 15-second warm-up. The mean covers exactly 45 seconds from the first present, counting frames after each left endpoint through the right endpoint. All three samples had continuous timestamps and thermal status 0.

| Planting | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Original](before.png) |15.4|15.6|15.2|15.6|15.4|15.8|15.6|15.8|15.6|15.56|
| [Bare bridge](clear.png) |15.6|16.0|15.6|15.6|16.0|15.6|16.0|15.6|16.2|15.80|
| [Bare bridge and 12 river bells](river.png) |15.2|15.2|15.8|15.4|15.8|15.6|15.2|15.4|15.4|15.44|

## Controls and evidence

One Clocks APK held the Still camera at 10:08:33, Third resolution (640 × 360), garden seed 121, Natural spacing, 24 original bellflowers, mipmapping, foliage, bloom and FPS display enabled. The camera and time overrides were confined to the diagnostic entries. All 459 original ground and pond sites retained their exported coordinates.

The original entry used the level source and settings descriptor from `8d299cda7` with 24 bridge roses. The revised level removes the rose actors and controls. Its two entries differ by one byte, the initial value of the live River bellflowers setting. The new stalks use Bluebell colors and 48% of the original height. Each profile started with the specified count.

| Run order | Level | Cast1 job |
|---|---|---|
| 1 | fg_river | J‑648224ecb182 |
| 2 | fg_clear | J‑3b6c4ac56c77 |
| 3 | fg_before | J‑0bf8dea66ab0 |

An earlier diagnostic build lacked the current point light power scale command. Its failed run and cancelled jobs are excluded. The three completed jobs above used the same verified APK with the current lighting commands.
