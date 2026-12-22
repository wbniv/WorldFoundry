# Færy Garden mipmaps on cast1 · 22 December 2026

**15.60 FPS with mipmapping and 15.62 FPS with it off.** The existing garden-only version delivered 15.49 FPS. The differences fall within the variation observed over time. Keep mipmapping enabled for smoother surface detail. Adding sky coverage saves 2 MiB in the standalone level.

[Compare the three captures](compare.html) · [Method and job IDs](method.md) · [Frame timestamps](presents.json)

## FPS over time

Each column spans five seconds, starting after a 15-second warm-up. The mean covers exactly 45 seconds. Each configuration ran once. All three had continuous SurfaceFlinger samples and a reported thermal status of 0.

| Texture filtering | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 | Mean FPS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Off](off.png) | 15.6 | 15.6 | 15.6 | 15.8 | 15.6 | 15.4 | 15.6 | 15.6 | 15.8 | 15.62 |
| [Garden only](base.png) | 15.8 | 15.4 | 15.4 | 15.6 | 15.6 | 15.4 | 14.8 | 15.6 | 15.8 | 15.49 |
| [Garden and sky](expanded.png) | 15.4 | 15.6 | 15.8 | 15.8 | 15.6 | 15.6 | 15.4 | 15.8 | 15.4 | 15.60 |

One Clocks APK held the scene at 10:08:33 with Camera motion set to Still and Scene resolution set to Third. Logs confirm 640 × 360 scene lighting and three bloom levels. Cast1 captured 1920 × 1080 output with the FPS counter enabled. All other settings retained their authored values, including seed 121, 24 bridge roses and 24 bellflowers. The test covers this view only.

## Switching in the same session

**15.80 FPS on and 15.75 FPS off.** The [remote sequence](live.json) opened Display, toggled Mipmapping and closed settings during one 90-second launch of the expanded level. Each window excludes input, the settings overlay and screenshot captures. The moss patch in the live captures matched the corresponding independent run pixel for pixel.

| State | Seconds from first present | Consecutive five-second FPS | Mean FPS |
|---|---|---|---:|
| On | 15–35 | 15.6, 15.8, 16.0, 15.8 | 15.80 |
| Off | 70–90 | 15.8, 15.8, 15.6, 15.8 | 15.75 |

## What changed on screen

The garden atlas already had mipmaps. Comparing the two enabled captures shows almost identical sky and identical sampled patches of moss, river and bark. Turning filtering off makes those surfaces grainier.

| Sample | Off | Garden only | Garden and sky |
|---|---:|---:|---:|
| Moss | 5.23 | 2.69 | 2.69 |
| River | 4.79 | 3.30 | 3.30 |
| Oak | 2.70 | 0.68 | 0.68 |
| Sky | 0.18 | 0.18 | 0.18 |

Each value is the mean absolute difference between vertically adjacent pixels in the same patch, averaging the RGB channels first on a 0–255 scale. [The analysis script](measure.py) gives the coordinates. Lower values indicate smoother vertical transitions and can include loss of fine detail. Still images cannot establish the amount of shimmer during a camera move.

## Texture storage

The three sky textures for day, night and twilight now share the garden's 2048 × 2048 mipmap page. The tool generates additional 1024, 512 and 256 square pages. The irradiance lightmap stays on the regular page, which shrank from 2048 × 768 to 1024 × 512. The normal standalone level shrank from 20,576,256 to 18,479,104 bytes. No layout, model or engine changes were needed.
