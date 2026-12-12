# Cloudgate Gompa's About sheet on cast1

Phase 4 of the [About sheet plan](../../plans/2026-12-12-gompa-about-sheet.md), 2026‑12‑12, `chromecast-test-01` (Chromecast HD) through the coordinator. A look, not a measurement.

**APK:** Clocks release `848e7480cd9bc04864150437c13c7579823570f1ffaebf4431f07c0dffa9b67f` (105 885 784 bytes), built from `6c3c31df1` plus the rotation-timer fix `22ffaab59` in a clean worktree; `scripts/check-screensaver-apk-assets.py clocks` passed. Installed on cast1 (J‑1a34fe4f267c) and on the Pixel 8 Pro (J‑c68dfcbdbd97), both completed.

## The form and the About sheet (J‑2a89e06e5809, PASS)

A pinned `LEVEL` launch takes no remote keys (`dream_host.cc` passes keys to the engine only in menu mode), so the check starts the app's menu, moves to Cloudgate Gompa, starts it, holds OK for 2 s, then Left and Down twice ([`about-menu-check.json`](about-menu-check.json)). Captures are slow on cast1 (about 4.5 s each) and drop the frame rate while they run, so no key is sent during one: an earlier run that held OK during a capture never opened the form (J‑9603ccaef9a6).

| Menu | Gompa chosen | Form open | About sheet |
|---|---|---|---|
| [![](menu-first.png)](menu-first.png) | [![](menu-gompa.png)](menu-gompa.png) | [![](form.png)](form.png) | [![](about.png)](about.png) |

The About sheet shows **Name: Cloudgate Gompa**, **Version: 1.0.0** and the artwork, with no padlock, and the footer reads "Arrows select   Left: sections".

## Load time and level size (changed, not by the About card)

| | Before (documented Gompa, pack stored) | This build, pinned launch (J‑50ae2cc999e6) | This build, menu launch (J‑2a89e06e5809) |
|---|---:|---:|---:|
| assets | 7 | 13 | 13 |
| `assets=0/N` → `assets=N/N` | 0.690 s | 6.179 s | 6.171 s |
| `assets=N/N` → presented | 0.981 s | 1.073 s | 1.020 s |
| `loading: start` → presented | 2.189 s (sum of its rows) | 7.426 s | 7.924 s |

Before: the "Cloudgate Gompa, pack stored" column of the [load-time sub-HOWTO](../../howto/cuckoo-clock-village/loading-and-load-time.md). Per launch: [`load-pinned-launch.json`](load-pinned-launch.json), [`load-menu-launch.json`](load-menu-launch.json) (`load_timeline.py --json`).

The standalone grew from 37 324 800 to 55 906 304 bytes. The About card is 113 904 bytes of that (the `ABUT` chunk with its sector padding). The rest is PERM, from 33 748 564 to 51 858 484 bytes, plus 0.3 MB of room assets. That growth comes from the Gompa inputs changed on 2026‑12‑06 (`5d2c651b9`: `MIPMAP_TEXTURES`, `SEPARATE_TEXTURES` in `textile.flags`; the production mipmapping work). The phase 3 rebuild was the first since 2026‑12‑05, so it carried those changes in. The two slow asset steps (3.5 s and 2.0 s) are the large texture pages. The card is read once, after the assets.

Memory snapshot after the About sheet ([`meminfo.txt`](meminfo.txt)): TOTAL PSS 235 312 KiB, GL mtrack 105 776 KiB, close to the 235 551 and 104 820 KiB another session recorded on the same Gompa earlier the same day (J‑6e86e82668cc). On-screen FPS 26 to 30 at night in the scene (pinned run captures).

## The phone's touch form on the Pixel (J‑3674c173c0d9, PASS)

A coordinator touch session (`record`, `INTERACTIVE=true`, `TOUCH=true`, `RECORD=false`) on `phone-pixel-8-pro`, after Will's heads-up. The installed Clocks APK already was `848e7480…` (`apk-installations.json`: `reuse`, `exact-match`), so nothing was installed. Injected touches: a drag up on the menu, a tap on Cloudgate Gompa, a tap on Settings, a tap on About, then Cancel. The frame is 2244 × 1008, rotation 1, app content x 113 to 2244.

| Form open | About tab |
|---|---|
| [![](pixel-form.png)](pixel-form.png) | [![](pixel-about.png)](pixel-about.png) |

The About tab shows one row, **Cloudgate Gompa  1.0.0** with the picture at its right end, no padlock, and the help line "The name and version of this level and a small picture of its concept art". This is the same layout the desktop draw list gives (`about-touch-real.png` in the plan): section rail on the left, the one About row, Cancel and Apply; only the 113 px inset on the left differs.

Restored and read back with `screensaver-list` before and after: selected Dream `org.worldfoundry.game.clocks/…ClocksDreamService`, enabled 1, activate on sleep 1, idle timeout 1 800 000 ms, sleep timeout −1, stay on while plugged in 0, the Clocks `clock` setting `random`: all unchanged. The session's own settings (stay on 7, screen-off timeout 997 s) were restored by the coordinator (`job-test-session.json`). The form was left with Cancel, so no level setting changed.

## Not checked here

- A second, cached launch. Both launches above were the first after an install.
