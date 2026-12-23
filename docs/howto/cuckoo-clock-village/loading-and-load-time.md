# Loading screen and load time

A supplement to [How to build a cuckoo clock village](../cuckoo-clock-village.md). It is the standard for what a village shows while it loads (the art, the title and the progress indicator) and for how long that takes: why bundles are stored, how the engine reads a level, what a new asset costs, and how to measure a launch on cast1. Its attached resources are in [`loading-and-load-time/`](loading-and-load-time/) ([README](loading-and-load-time/README.md)); a plan copies or runs them rather than linking to older plans. The general mechanism is in the level guide's [Load time on Android](../../level-building.md#load-time-on-android-bundle-compression-and-level-position) and the pack HOWTO's [Loading screens](../combine-levels-chooser-and-screensaver-launch.md#loading-screens).

**Use it when** a village gets loading art, joins a pack, or adds permanent assets, and before every deploy of a pack.

## The standard

1. **Every `.iff` bundle in an APK is stored, never deflated.** `androidResources { noCompress += ".iff" }` in both Android projects covers every flavor; `python3 scripts/check-screensaver-apk-assets.py FLAVOR APK` fails on a deflated or misaligned bundle, and `--audit` checks every APK on the machine. Check it on every pack before it is installed.
2. **The engine reads a level forward.** The permanent chunk (PERM) is one seek and one read, parsed in memory; disk reads continue from the current position without a seek; nothing reads a bundle piecewise in a loop. A new engine reader keeps to this.
3. **A village's load cost is its own bytes**, not its place in the roster: about the PERM chunk read once, plus converting and uploading its texture pages, plus its first frame. Measure it on cast1 ([below](#measuring-load-phases-on-cast1)).
4. **One loading image per village**: 1280 × 720 PNG, about 2&nbsp;MB, made from concept art that matches the built scene, with the title panel over a calm part of the picture. The Night halo is the indicator for every level unless the plan asks for another; a screensaver (the Dream service and its preview activity) shows no loading screen.
5. **The indicator is honest**: one fill runs across the engine's six loading stages ([measured progress](#the-loading-screen), since 2026‑12‑14), never moves backwards, keeps its last 1 % for the first frame, and the overlay stays until the first complete frame is swapped.
6. **No test hold in normal builds.** The capture-only hold exists on macOS and iOS for CI captures, off by default; Android has none. The Aquarium and WF Clocks keep the title up for a 2 s minimum since 2026‑12‑17 ("How long it stays", below).

## How a launch is spent

```mermaid
flowchart LR
    A["host start<br/>wf_dream: start level N"] --> B["audio ready"]
    B -->|"UI font: reads the<br/>last chunk of the bundle"| C["UI_FONT"]
    C -->|"shell script,<br/>seek forward to the level"| D["loading: start<br/>(overlay already drawn)"]
    D -->|"RAM, TOC, ASMP, LVL;<br/>IPLT/DLOG locator"| E["leveldata"]
    E -->|"PERM chunk:<br/>one forward read"| F["assets=0/N<br/>(bar can start)"]
    F -->|"AssetSlot: convert<br/>and upload from memory"| G["assets=N/N"]
    G -->|"actors, first frame, swap"| H["presented<br/>(overlay removed)"]
```

Each label is a logcat line from the engine thread (`wf_dream`, `__android_log_print`) or stdio forwarded by the host's pump thread (`audio`, `UI_FONT`, `leveldata`), whose timestamps are an upper bound on when the line was written. `loading: start`, `progress …` and `presented` are written by [dream_host.cc](../../../android/screensaver/src/main/cpp/dream_host.cc); `WFLoading: artwork drawn` and `completed indicator drawn; draws=D draw-fps=F` by the loading view. Since 2026‑12‑14 the progress line reads `stage=S done=D total=T`, and `assets=0/N` and `assets=N/N` here are its stage 1, the permanent assets; [`load_timeline.py`](loading-and-load-time/load_timeline.py) reads both forms.

### Measured on cast1

Seconds between markers, read from `check` job logcats with [`load_timeline.py`](loading-and-load-time/load_timeline.py) (the five launches are its [fixtures](loading-and-load-time/fixtures/)). The pack is the 19-level, 79&nbsp;MB Clocks `cd.iff`; the probe is the same last level alone in a 6.3&nbsp;MB bundle.

| Stage | Last level, pack deflated, old reader | Same level, one-level probe, deflated | Last level, pack stored | Cloudgate Gompa, pack deflated | Cloudgate Gompa, pack stored |
|---|---:|---:|---:|---:|---:|
| audio ready → `UI_FONT` | 0.988 | 0.068 | 0.020 | 1.036 | 0.023 |
| `UI_FONT` → `loading: start` | 0.959 | 0.026 | 0.020 | 0.368 | 0.022 |
| `loading: start` → `leveldata` | 0.002 | 0.004 | 0.009 | 0.960 | 0.016 |
| `leveldata` → `assets=0/7` | 11.417 | 0.161 | 0.007 | 9.671 | 0.502 |
| `assets=0/7` → `assets=7/7` | 0.052 | 0.059 | 0.074 | 0.611 | 0.690 |
| `assets=7/7` → `presented` | 0.305 | 0.361 | 0.343 | 1.413 | 0.981 |
| **host start → `presented`** | **13.815** | **0.865** | **0.544** | **14.123** | **2.284** |

What the columns show:

- **A deflated bundle priced a level by its position, not its content.** Android serves a deflated asset over 64&nbsp;KB through a streaming inflater: a forward seek inflates and discards the gap, and a backward seek, even by one byte, restarts from byte 0 (`StreamingZipInflater::seekAbsolute` in the Android framework). The old PERM reader made 12 backward seeks for 7 assets, each re-inflating about 73&nbsp;MB at about 77.5&nbsp;MB/s: 11.4&nbsp;s. The same level from the front of a small bundle took 0.165&nbsp;s. The UI font (a fresh handle reading the last chunk) cost 1.0&nbsp;s for every level, and the forward seek to a late level 0.9&nbsp;s.
- **Stored, the whole launch of a small village is about half a second.** The terms that grew with the bundle are gone. Gompa's remaining 0.5&nbsp;s before its count is its 33.75&nbsp;MB PERM read once (about 67&nbsp;MB/s on a first launch), and its 0.6 to 0.7&nbsp;s count is its atlas upload.
- **Gompa's 0.96&nbsp;s header while deflated** is the one backward seek left in `Level::Level`: after reading an IPLT or DLOG locator's payload it seeks back to resume. With stored bundles it costs one 2&nbsp;KB sector re-read (0.016&nbsp;s above) and stays, because removing it would reorder palette setup ahead of the texture uploads.

The current reader (A2, [permread.hp](../../../wfsource/source/asset/permread.hp) `ReadPermanentAssets`) was measured on cast1 too: last level 0.044 and 0.013&nbsp;s to `assets=0/7` (first and second launch after install), host to presented 0.59 and 0.49&nbsp;s; Gompa 0.566 and 0.092&nbsp;s, 2.21 and 1.77&nbsp;s. The second launch is faster because the APK's pages are cached; report both.

## What a new asset costs

With stored bundles and the current reader, measured unless marked:

| Cost | How big | Evidence |
|---|---|---|
| Reading PERM before the count | the chunk's bytes at about 60 to 70&nbsp;MB/s on a first launch; much less when cached | Gompa 33.75&nbsp;MB: 0.50 to 0.59&nbsp;s first launch, 0.09 to 0.26&nbsp;s second; Yule Lads' Cove 2.3&nbsp;MB: 0.01 to 0.06&nbsp;s |
| Converting and uploading textures in the count | grows with page size; a large page takes seconds | Gompa's 33.7&nbsp;MB atlas: 0.59 to 0.81&nbsp;s. An older Gompa with two large pages: about 3.5 and 2.0&nbsp;s for those two steps, whatever the storage or reader |
| First frame after the count | 0.3&nbsp;s for a small scene, about 1&nbsp;s for Gompa | table above |
| Its place in the roster | nothing while the bundle is stored | the stored columns; the replay's stored estimate |
| Peak memory | the whole PERM chunk is held while the slots are built | `ReadPermanentAssets` reads it whole (source) |

**Rule of thumb (estimate):** a village's launch is about 0.5&nbsp;s plus its PERM megabytes over 65&nbsp;MB/s plus its texture conversion, which is where a big village should look first. The stored read rate is an estimate from Gompa's one chunk, not a measured device rate.

**If a bundle were ever deflated again** (a store or size limit), the replay prices it: [`load_seek_replay.py`](loading-and-load-time/load_seek_replay.py) walks the engine's seeks against an APK's own bytes. With the current reader there are no rewinds in PERM, so a deflated bundle costs the UI font read (`bundle size / rate`, every level), the seek to the level (`offset / rate`) and, for a level with an IPLT or DLOG locator, one more `offset / rate` in the header. With the old reader each extra asset added about two rewinds, about 1.9&nbsp;s each for the last level. Put heavy levels early in such a roster.

```text
$ load_seek_replay.py --engine 5d2c651b9 screensaver-clocks-release-dfhd1-4ba55744e.apk 0 16 17 18
assets/cd.iff: 79081472 bytes, stored (79081472 in the APK)
UI font read (fresh handle, inflates to the end): 1.02 s; UIFT at 76.31 MB
level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s
L0          5       0.00    0.00      0.00         0.01 (11)          0.00
L16         7      32.36    0.42      0.90         9.39 (12)          0.44
L17         7      69.68    0.90      0.00        11.08 (12)          0.03
L18         7      72.75    0.94      0.00        11.56 (12)          0.03
```

The default `--engine a2` on the same APK gives 0 rewinds and pre-counts of 0.00, 0.44, 0.03 and 0.03&nbsp;s. The replay matched cast1 within about 0.3&nbsp;s on every modelled stage for two levels of different layout (the 11.56 against 11.40 to 11.57&nbsp;s measured, Gompa's 9.39 against 9.67&nbsp;s and its 0.90&nbsp;s header against 0.96&nbsp;s). It does not model GPU uploads.

### The sweep across flavors

`load_seek_replay.py --sweep [LABEL=]PATH[,MANIFEST] ...` prints one row per level of every bundle given. Run over every shipped flavor with the old reader, deflated, it flagged ten levels over 2&nbsp;s, all late in a big bundle: Clocks 11 to 18 (2.2 to 11.6&nbsp;s) and the Aquarium's last two tanks (2.7 and 3.0&nbsp;s). Every other level of Advent, Seahorse, Planted, the spikes and the game apps was under 2&nbsp;s because its bundle is small or the level sits near the front. Every flavor's newest APK, rewritten stored with `swap-apk-assets.py`, passes `check-screensaver-apk-assets.py`. Run the sweep on a new pack with the default reader: every pre-count should be the PERM read and nothing else.

### Re-measured on the committed Clocks levels

Run on 2026‑12‑18 with this module, for the level guide's
[compressed-bundle rule](../../level-building.md#load-time-on-android-bundle-compression-and-level-position).
The input is the 19 committed `wflevels/*-standalone.iff` clocks packed in `clocks-menu.manifest` order into one 186&nbsp;MB
bundle, exactly as `test_loading.py`'s `clocks` fixture builds it (each standalone file carries its own padding, so
offsets are larger than in the 79&nbsp;MB shipped pack; the seek counts are the point). Run in the `linux-test`
container; times are the deflated price at 77.5&nbsp;MB/s.

What it shows: with the current reader, no level has a backward seek in PERM, so its pre-count is its PERM bytes
alone (Gompa 57.36&nbsp;MB, 0.74&nbsp;s deflated) whatever its asset count; the one backward seek left is in the
header of a level with a locator (The Corolla Gauge and Cloudgate Gompa). With the 5d2c651b9 reader the same
levels make 8 to 17 backward seeks each, and 15 of 19 exceed 2&nbsp;s if deflated.

```text
$ load_seek_replay.py --engine a2 clocks-committed.iff 0 16 17 18
UI font read (fresh handle, inflates to the end): 2.40 s; UIFT at 186.36 MB
level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s
L0          5       0.00    0.00      0.00         0.00 ( 0)          0.00
L16        13     108.72    1.40      2.19         0.74 ( 0)          0.00
L17         7     172.02    2.22      0.00         0.03 ( 0)          0.00
L18        10     177.97    2.30      0.00         0.03 ( 0)          0.00

$ load_seek_replay.py --engine 5d2c651b9 clocks-committed.iff 0 16 17 18
UI font read (fresh handle, inflates to the end): 2.40 s; UIFT at 186.36 MB
level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s
L0          5       0.00    0.00      0.00         0.01 (11)          0.00
L16        13     108.72    1.40      2.19        26.50 (14)          4.99
L17         7     172.02    2.22      0.00        26.92 (12)          0.03
L18        10     177.97    2.30      0.00        34.84 (15)          0.03
```

<details><summary>Sweeps, both readers (raw output)</summary>

```text
$ load_seek_replay.py --engine a2 --sweep clocks=clocks-committed.iff,wflevels/clocks-menu.manifest
| Bundle | # | Level | Bundle MB | Level offset MB | PERM MB | Assets | Backward seeks | Deflated: font + seek + header s | Deflated: pre-count s | Stored: pre-count s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| clocks | 0 | Minute Machine | 186.4 | 0.00 | 0.00 | 5 | 0 | 2.41 | 0.00 | 0.00 |
| clocks | 1 | Tide Harbour | 186.4 | 4.22 | 0.00 | 4 | 0 | 2.46 | 0.00 | 0.00 |
| clocks | 2 | Train Loops | 186.4 | 10.83 | 0.00 | 4 | 0 | 2.54 | 0.00 | 0.00 |
| clocks | 3 | Bamboo Tipper and Pond | 186.4 | 15.97 | 0.14 | 4 | 0 | 2.61 | 0.00 | 0.00 |
| clocks | 4 | Triple-axis Tourbillon | 186.4 | 21.36 | 0.04 | 4 | 0 | 2.68 | 0.00 | 0.00 |
| clocks | 5 | Cuckoo Village | 186.4 | 27.42 | 6.48 | 8 | 0 | 2.76 | 0.08 | 0.06 |
| clocks | 6 | Moon Lantern | 186.4 | 41.57 | 0.14 | 4 | 0 | 2.94 | 0.00 | 0.00 |
| clocks | 7 | Metronome Forest | 186.4 | 47.45 | 0.04 | 4 | 0 | 3.02 | 0.00 | 0.00 |
| clocks | 8 | Lighthouse | 186.4 | 53.01 | 0.66 | 4 | 0 | 3.09 | 0.01 | 0.01 |
| clocks | 9 | Anamorphic Shards | 186.4 | 59.47 | 0.00 | 4 | 0 | 3.17 | 0.00 | 0.00 |
| clocks | 10 | Hour Tree | 186.4 | 62.44 | 0.07 | 4 | 0 | 3.21 | 0.00 | 0.00 |
| clocks | 11 | The Corolla Gauge | 186.4 | 69.17 | 4.20 | 4 | 1 | 4.25 | 0.05 | 0.04 |
| clocks | 12 | Dutch Cuckoo Village | 186.4 | 78.93 | 4.39 | 7 | 0 | 3.42 | 0.06 | 0.04 |
| clocks | 13 | Mirror and Haze | 186.4 | 92.03 | 0.00 | 4 | 0 | 3.59 | 0.00 | 0.00 |
| clocks | 14 | Globe in a 24-hour Sun Ring | 186.4 | 97.09 | 1.05 | 4 | 0 | 3.66 | 0.01 | 0.01 |
| clocks | 15 | Lava lamp | 186.4 | 103.27 | 0.00 | 4 | 0 | 3.74 | 0.00 | 0.00 |
| clocks | 16 | Cloudgate Gompa | 186.4 | 108.72 | 57.36 | 13 | 1 | 6.00 | 0.74 | 0.57 |
| clocks | 17 | Lantern Bridge | 186.4 | 172.02 | 2.29 | 7 | 0 | 4.63 | 0.03 | 0.02 |
| clocks | 18 | Yule Lads' Cove | 186.4 | 177.97 | 2.31 | 10 | 0 | 4.70 | 0.03 | 0.02 |

Flagged over 2 s if deflated: 0

$ load_seek_replay.py --engine 5d2c651b9 --sweep clocks=clocks-committed.iff,wflevels/clocks-menu.manifest
| Bundle | # | Level | Bundle MB | Level offset MB | PERM MB | Assets | Backward seeks | Deflated: font + seek + header s | Deflated: pre-count s | Stored: pre-count s |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| clocks | 0 | Minute Machine | 186.4 | 0.00 | 0.00 | 5 | 11 | 2.41 | 0.01 | 0.00 |
| clocks | 1 | Tide Harbour | 186.4 | 4.22 | 0.00 | 4 | 9 | 2.46 | 0.51 | 0.00 |
| clocks | 2 | Train Loops | 186.4 | 10.83 | 0.00 | 4 | 9 | 2.54 | 1.26 | 0.00 |
| clocks | 3 | Bamboo Tipper and Pond | 186.4 | 15.97 | 0.14 | 4 | 8 | 2.61 | 1.67 | 0.00 |
| clocks | 4 | Triple-axis Tourbillon | 186.4 | 21.36 | 0.04 | 4 | 8 | 2.68 | 2.21 **⚠** | 0.00 |
| clocks | 5 | Cuckoo Village | 186.4 | 27.42 | 6.48 | 8 | 14 | 2.76 | 6.04 **⚠** | 0.06 |
| clocks | 6 | Moon Lantern | 186.4 | 41.57 | 0.14 | 4 | 8 | 2.94 | 4.31 **⚠** | 0.00 |
| clocks | 7 | Metronome Forest | 186.4 | 47.45 | 0.04 | 4 | 8 | 3.02 | 4.91 **⚠** | 0.00 |
| clocks | 8 | Lighthouse | 186.4 | 53.01 | 0.66 | 4 | 8 | 3.09 | 5.54 **⚠** | 0.01 |
| clocks | 9 | Anamorphic Shards | 186.4 | 59.47 | 0.00 | 4 | 9 | 3.17 | 6.91 **⚠** | 0.00 |
| clocks | 10 | Hour Tree | 186.4 | 62.44 | 0.07 | 4 | 8 | 3.21 | 6.46 **⚠** | 0.00 |
| clocks | 11 | The Corolla Gauge | 186.4 | 69.17 | 4.20 | 4 | 9 | 4.25 | 7.52 **⚠** | 0.04 |
| clocks | 12 | Dutch Cuckoo Village | 186.4 | 78.93 | 4.39 | 7 | 12 | 3.42 | 12.84 **⚠** | 0.04 |
| clocks | 13 | Mirror and Haze | 186.4 | 92.03 | 0.00 | 4 | 9 | 3.59 | 10.69 **⚠** | 0.00 |
| clocks | 14 | Globe in a 24-hour Sun Ring | 186.4 | 97.09 | 1.05 | 4 | 8 | 3.66 | 10.12 **⚠** | 0.01 |
| clocks | 15 | Lava lamp | 186.4 | 103.27 | 0.00 | 4 | 9 | 3.74 | 12.00 **⚠** | 0.00 |
| clocks | 16 | Cloudgate Gompa | 186.4 | 108.72 | 57.36 | 13 | 17 | 6.00 | 31.49 **⚠** | 0.57 |
| clocks | 17 | Lantern Bridge | 186.4 | 172.02 | 2.29 | 7 | 12 | 4.63 | 26.95 **⚠** | 0.02 |
| clocks | 18 | Yule Lads' Cove | 186.4 | 177.97 | 2.31 | 10 | 15 | 4.70 | 34.87 **⚠** | 0.02 |

Flagged over 2 s if deflated: 15
- clocks #4 Triple-axis Tourbillon: 2.2 s
- clocks #5 Cuckoo Village: 6.0 s
- clocks #6 Moon Lantern: 4.3 s
- clocks #7 Metronome Forest: 4.9 s
- clocks #8 Lighthouse: 5.5 s
- clocks #9 Anamorphic Shards: 6.9 s
- clocks #10 Hour Tree: 6.5 s
- clocks #11 The Corolla Gauge: 7.5 s
- clocks #12 Dutch Cuckoo Village: 12.8 s
- clocks #13 Mirror and Haze: 10.7 s
- clocks #14 Globe in a 24-hour Sun Ring: 10.1 s
- clocks #15 Lava lamp: 12.0 s
- clocks #16 Cloudgate Gompa: 31.5 s
- clocks #17 Lantern Bridge: 27.0 s
- clocks #18 Yule Lads' Cove: 34.9 s
```

</details>

## Measuring load phases on cast1

```mermaid
sequenceDiagram
    participant P as Plan
    participant C as Coordinator
    participant D as cast1
    P->>C: install the pack (WF_CC_LARGE_APK=bytes over 64 MB)
    P->>C: check, APP=clocks, LEVEL=village id
    C->>D: am start with org.worldfoundry.screensaver.LEVEL
    D-->>C: logcat, wf.log, screenshot
    P->>C: check again (second launch, cached)
    P->>P: load_timeline.py on both logcats
```

1. **Check the APK first:** `python3 scripts/check-screensaver-apk-assets.py clocks <apk>` passes (stored, aligned, the current bundle, roster and art).
2. **Launch the level by id** with a `check` job that carries the `org.worldfoundry.screensaver.LEVEL` extra; the engine's own menu does not apply saved settings, and a `check` job ignores `LEVEL=<id>` (it works for `screensaver-show` only), so pass the extra as `WF_CC_INTENT` ([measuring on cast1](measuring-on-cast1.md#the-aba-method); [pack HOWTO, section 6](../combine-levels-chooser-and-screensaver-launch.md#6-test-it-on-a-real-chromecast-through-the-coordinator)). An APK over the coordinator's 64&nbsp;MB upload limit needs `WF_CC_LARGE_APK=<bytes>` on the install.
3. **Run two launches:** the first after install and a second straight after it. Read both logcats with `load_timeline.py`; report both columns.
4. **To separate content from packaging,** compare with a one-level probe: `scripts/swap-apk-assets.py --apk <pack> --file assets/cd.iff=<one-level bundle> --file assets/levels.manifest=<one-line roster> --out <probe>`. The one-line roster matters: with the pack's roster the LEVEL extra asks the one-level bundle for the pack's index and the app leaves (`target-left-foreground`). With stored bundles, `loading: start` → `assets=0/N` should be about the same in both; a large gap means the bundle is deflated again.
5. **Restore the device** (APK and settings, read back with `screensaver-list`) and record it.

`load_timeline.py` prints `—` for a marker an older build does not write; builds before the loading events (the Aquarium's of early December) need their stdio markers read by hand.

## The loading screen

[![An earlier plain-bar mock over Yule Lads' Cove's art at 1920 × 1080](loading-and-load-time/example-panel.png)](loading-and-load-time/example-panel.png)

The worked example: `loading_art.py mock` draws the plain bar over Yule Lads' Cove's art (that level ships the Night halo instead, and since 2026‑12‑19 so does every level without a style: the mock still draws only the bar, so judge the title panel's room from it, not the indicator).

**How long it stays** (Will, 2026‑12‑17). At least 2&nbsp;s from its first draw, however fast the level loads; any key dismisses it once the level has loaded. The level runs underneath meanwhile. This is `loading_title_min_ms` in `android/screensaver/src/clocks/res/values/loading.xml`, the same in the Aquarium ([Loading screens](../combine-levels-chooser-and-screensaver-launch.md#loading-screens)). So judge a village's loading art as a picture the viewer has 2&nbsp;s to look at. A measured load time is still the engine's `loading: presented`, not the moment the title leaves.

**What the Android view draws** ([GompaLoadingView.java](../../../android/screensaver/src/main/java/org/worldfoundry/screensaver/GompaLoadingView.java), read from the source):

- the Clocks artwork from `loading/<level-id>.jpg` (Gompa uses `gompa-loading.jpg`), decoded as RGB_565 and fitted to the screen on a dark backdrop; a level without art gets the same panel on the backdrop;
- `unit` = max(1, fitted width / 800): 2.4&nbsp;px when 16:9 art fills a 1080p screen;
- a 150-unit gradient panel along the bottom, from clear to `0xe6101719`;
- the title from `levels.manifest`, cream, 21 units, bold; the 15-unit label names the current engine stage, such as “Loading assets…” or “Drawing first frame…”;
- the indicator chosen by `LoadingIndicator.STYLES`: `PRAYER_FLAGS` for Cloudgate Gompa and `LAVA_HALO` (the Night halo) for every other level, Yule Lads' Cove's pick (since 2026‑12‑19); `BAR` (5 units, tan) is no level's default any more;
- animation on one 67&nbsp;ms tick, about 15 draws a second (measured 14.9 to 15.3 on cast1; the Night halo costs no more than the bar).

**The art.**

| Check | Standard | How |
|---|---|---|
| Source | concept art that matches the built scene; the version whose layout the level does not follow is not used | plan review |
| Size | 1280 × 720 PNG, 16:9, about 2&nbsp;MB (1.84&nbsp;MB as RGB_565 in memory) | `loading_art.py make`, then `check` |
| Panel | the lowest 150 units (a third of the height) falls on calm ground; no performer, the dial or the mascot under it | `loading_art.py mock` at 1920 × 1080 and 1280 × 720 |
| Title | contrast against what lies under the title: Yule Lads' Cove's accepted art measures a median 7.0:1 and a 5th percentile 4.8:1 at 1920 × 1080 (6.9 and 4.5 at 1280 × 720), minimum 2.5:1 on a few bright flowers | `loading_art.py check --title` |
| Packaging | one `"<source>.png" to "loading/<level-id>.jpg"` pair in `clocksLoadingArt` ([build.gradle.kts](../../../android/screensaver/build.gradle.kts)); the level and size in `EXPECTED_SIZE` in [tests/test_loading_art.py](../../../tests/test_loading_art.py) | `check-screensaver-apk-assets.py clocks` regenerates the JPEG 90 4:4:4 derivative with [Pillow](../../../android/README.md#screensaver-loading-artwork) and compares the packaged bytes |
| Other hosts | macOS and iOS take `<level-id>.png` from `WF_LOADING_ASSETS_DIR` | add the file there |

**Measured progress, updated 2026-12-14.** The engine now emits ordered, generation-scoped stages for level data, permanent assets, actor construction, finalization, prewarm and first-frame work. The Android view keeps one monotonic fill across those stages, with 100% reserved for the first successful swap. Stage weights are initial work-proportion estimates from the [Yule Lads’ Cove traces](../../diagnostics/clocks-loading-progress-2026-12-14/README.md); the label identifies the actual stage, and the view does not print a whole-level percentage. The previous `assets=0/0` reset and unfilled “Preparing scene…” state are gone. A styled indicator is optional: choose it in `LoadingIndicator.STYLES`, keep ambient motion independent of fill, and check legibility on a TV.

**The capture-only hold.** `WF_LOADING_TEST_HOLD_MS` (1 to 5000&nbsp;ms) keeps the loading overlay up after it is shown, for a CI screenshot; it exists only in the macOS and iOS hosts ([window_macos.mm](../../../wfsource/source/hal/macos/window_macos.mm), [native_app_entry.mm](../../../wfsource/source/hal/ios/native_app_entry.mm)) and in [codemagic.yaml](../../../codemagic.yaml)'s capture steps. Android has no such switch and needs none for a picture of the finished title: the 2&nbsp;s minimum above gives a capture 1&nbsp;s after OK the art, the title, a full indicator and “Ready”. A part-filled indicator still lasts too short to capture, and only mocks show it.

## Verification

1. **APK:** `check-screensaver-apk-assets.py <flavor> <apk>` passes.
2. **Replay:** `load_seek_replay.py --sweep <apk>` shows each pre-count as the PERM read alone; the only backward seek is one in the header of a level with an IPLT or DLOG locator.
3. **cast1:** two `check` launches by id, `load_timeline.py` on both; host start → presented within about a second of the rule of thumb above, and the overlay's `draw-fps` near 15.
4. **Art:** `loading_art.py check` prints no problem; the mock frames are in the plan; `tests/test_loading_art.py` passes in the container.
5. **Capture:** a screenshot during the load shows the art, the title and "Loading…" on cast1, and the scene with no overlay after it.

## Pitfalls

- **A successful build can carry an old bundle or a deflated one.** Check the bytes, not the build log.
- **A probe with the pack's roster** leaves the app at launch (`target-left-foreground`); give it a one-line `levels.manifest`.
- **Launching from the engine's menu** does not apply saved settings; use the LEVEL extra.
- **The first launch after install is slower** (cold pages); a single sample cannot tell 50&nbsp;ms apart.
- **A short loading phase is not a broken indicator.** With stored bundles, several stages may finish between display refreshes; inspect event logs as well as a recorded launch.
- **A full asset count is not full-level completion.** The bar continues through scene construction and first-frame work, and reaches 100% only after presentation.

## Open items

- The stored read rate: one chunk's measurement, not a device figure.
- Texture conversion and upload of large pages: seconds for a big page; not yet broken down per page or format.
- No Android capture of a part-filled indicator (the 2&nbsp;s minimum shows only the finished one).
- The Pixel and the tablet: launches not timed (the tablet's `screensaver-show` keeps no logcat).
- The macOS and iOS hosts have no `WF_LOADING_ASSETS_DIR` entry for Yule Lads' Cove yet.
- Every flavor other than Clocks needs a rebuilt native library to get the current reader; until it is rebuilt, its old reader's rewinds cost one sector each on a stored APK, and the next Gradle build of each flavor stores its bundles by the build setting.

---

Provenance: the "Load time on Android" section of `docs/level-building.md`; the "Loading screen", "Loading indicator: Night halo" and "Load time" sections (A1, A2, consecutive disk reads) of `docs/plans/2026-12-02-icelandic-cuckoo-village.md` and its `load_seek_replay.py`, `make_loading_screen.py` and `build_loading_mock.py`; `docs/investigations/2026-12-11-yule-lads-cove-progress-bars.md`; `docs/investigations/2026-12-07-gompa-startup-performance.md`; the cast1 logcats in `build/coordinator-artifacts/loadtime-2026-12-11/`; the code in `android/screensaver` and `scripts/check-screensaver-apk-assets.py`, `scripts/swap-apk-assets.py`.
