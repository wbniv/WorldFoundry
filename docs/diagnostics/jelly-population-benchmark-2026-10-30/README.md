# Jellyfish companion benchmark, Chromecast HD, 2026-10-30

The Companions setting counts jellyfish other than the player. The shipped
range is **0–26**, with a default of **5**. The first 5 companions retain the
original detailed mesh; additional companions use a smaller mesh. Hidden
companions skip movement and deformation updates.

| Companions | Total jellyfish | Presented fps | 95th percentile frame interval | Result |
|---:|---:|---:|---:|---|
| 5 | 6 | 58.1 | 16.68 ms | Shipped default; 12 s run |
| 6 | 7 | 56.5 | 33.37 ms | 12 s run |
| 23 | 24 | 38.5 | 50.05 ms | 12 s run |
| 25 | 26 | 36.5 | 50.05 ms | 12 s run |
| 26 | 27 | 35.0 | 33.37 ms | Highest tested working count; 12 s run |
| 27 | 28 | — | — | Exited on level entry |

The display refresh interval was 16.68 ms. Five companions are the closest
tested setting to 60 fps. Twenty-six companions averaged 35 fps, with 95% of
observed intervals at or below about 33.37 ms. The level exited before a
stable 30 fps average could be measured at a higher count. These runs used
Chromecast HD only; results vary with device temperature and workload.

The final APK was profiled again at the default setting for 10 s and averaged
57.0 fps. Cast1 completed that run. The Pixel install verified the final APK
hash, but its launcher check did not complete while the phone was locked; a
later coordinator plugin error also prevented a clean install-job completion.
The final APK SHA-256 is
`c1a3d1a272d183d580840ec37eec520fefc2eb857d7f07b223bdbda4a44cdae1`.

Evidence directories: `final-default`, `six-companions`, `count-24-low`,
`count-26-low`, `count-27-low`, `final-cast1-deploy`, and
`deploy-pixel-final`.
