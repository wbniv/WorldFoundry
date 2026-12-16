# Loading screen and load time: attached resources

The files a village plan or a pack check copies or runs for the loading screen and the load time. The standard they implement is [loading-and-load-time.md](../loading-and-load-time.md); the main guide is [How to build a cuckoo clock village](../../cuckoo-clock-village.md).

| File | What it gives a plan |
|---|---|
| [load_timeline.py](load_timeline.py) | Reads a coordinator `check` job's logcat and gives the time between each load marker (host start, audio, `UI_FONT`, `loading: start`, `leveldata`, `assets=0/N`, `assets=N/N`, `presented`; both the staged progress lines since 2026‑12‑14 and the older ones) and the overlay's draw rate, as a markdown table with one column per logcat, or JSON. Plain Python. |
| [load_seek_replay.py](load_seek_replay.py) | Replays the engine's bundle reads for a level against an APK's or a bundle's bytes and prices them as a deflated asset would cost on Android: per stage for chosen levels, or `--sweep` for a table over every level of every bundle. `--engine a2` (default) is the current single forward read of the permanent chunk; `--engine 5d2c651b9` the older per-asset reader. `price()` returns one level's numbers for a script. Plain Python. |
| [loading_art.py](loading_art.py) | Loading art: `make` (Lanczos resize to 1280 × 720), `check` (complete PNG, size, 16:9, bytes, RGB_565 memory, the title's contrast at 1920 × 1080 and 1280 × 720) and `mock` (the plain-bar panel over the art at both sizes, unknown phase and 50 %). The geometry is `GompaLoadingView.onDraw`'s. Needs Pillow and numpy, and DejaVu fonts for text. |
| [fixtures/](fixtures/) | Six cast1 launch logcats, trimmed to the marker lines: the 19-level Clocks pack deflated and stored, for the last level and for Cloudgate Gompa, a one-level probe, and a launch of a build that reports six loading stages. The tests read them. |
| [test_loading.py](test_loading.py) | The tests: the timeline reproduces the recorded launches; the replay on a made-up bundle (the current reader never seeks back, the old one rewinds at least once per asset, and its cost grows with the level's offset times the rewinds); the copy replays the committed clocks, packed by the test into one bundle in the menu's order, exactly as the original script does; the art checks and the panel geometry, pixel for pixel against the original mock; and the host, build and engine facts the sub-HOWTO states, read from the source. |

**Using them.** From the repository root:

```
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/load_timeline.py <evidence>/logcat.txt [more ...]
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/load_seek_replay.py <pack.apk> <level index> [...]
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/load_seek_replay.py --sweep <pack.apk>
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/loading_art.py make <concept.png> <plan dir>/loading-1280x720.png
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/loading_art.py check <plan dir>/loading-1280x720.png --title "<Village>"
python3 docs/howto/cuckoo-clock-village/loading-and-load-time/loading_art.py mock <plan dir>/loading-1280x720.png --title "<Village>" <plan dir>/loading-mock
```

These read files only; run them where the inputs are (the APKs in `~/tmp/wf-apk-frozen` are outside the container's `/src`, so mount them with `WF_CONTAINER_MOUNTS="$HOME/tmp/wf-apk-frozen:/apks:ro"`).

**Running the tests** (in the container, never on the host):

```
scripts/in-linux-container.sh python3 -m pytest -q -p no:cacheprovider docs/howto/cuckoo-clock-village/loading-and-load-time/test_loading.py
```

**Not extracted** (gaps):

- The Night halo and prayer-flag indicators' mock (`build_loading_mock.py` in the Yule Lads' Cove plan folder) draws one level's styled indicator and reads its constants from `LoadingIndicator.java`; it stays with that level. `loading_art.py mock` draws the plain bar, which is what a new level gets.
- The fifty indicator options and the 180 variations are a gallery for one level's choice (the progress-bar investigation), not a standard; a village that wants its own indicator style adds a line to `LoadingIndicator.STYLES` and a drawing branch in `GompaLoadingView`, which is Android work outside this tree.
- The replay prices inflate on a deflated bundle only. With stored bundles it gives the bytes read, not a time: the stored read rate (100 MB/s) is an assumption, and GPU uploads are not modelled.
- No reader for the Aquarium-era builds whose logcat has no `loading:` lines; their markers are stdio lines (`UI_FONT`, `Level::Level: leveldata`, `PixelMap::Load`, `ROOM-RENDER`) and need reading by hand.

The measured load times live in one place, the sub-HOWTO's tables, not in code.
