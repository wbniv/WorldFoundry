# Common settings across the 19 Clocks levels

**Status, 2026‑12‑15:** all 19 levels have the five common settings. The other 16 levels got Time of day on [2026‑12‑15](../plans/2026-12-15-clocks-time-of-day-all-levels.md), checked on the PC; the device check is open. Minute Machine and Triple-axis Tourbillon had it on 2026‑12‑14. Will specified that the setting previews the scene while clock readings remain real time.

The audit reads the 19 `android/screensaver/src/clocks/assets/*settings.json` schemas against `wflevels/clocks-menu.manifest`.

| Control | Current coverage | Required action |
|---|---:|---|
| Camera movement | 19/19 | Keep the live moving/still choice. Fourteen forms call it **Camera drift**; five call it **Camera motion** to describe their guided journey. Test each mode. |
| Show framerate | 19/19 | Keep and verify its live effect. |
| Mipmapping | 19/19 | Keep and verify its live effect. |
| About | 19/19 | Keep the level-specific name, version and artwork; review the pages. |
| Time of day | 19/19 | Keep the same Local / Dawn / Day / Dusk / Night choice, default Local. It changes the scene's lighting, sky, or another visible day/night feature, and never changes the clock reading, calendar, chimes, or scheduled show. |

Yule Lads’ Cove had Time of day first, then Minute Machine and Triple-axis Tourbillon. The last 16 were Tide Harbour, Train Loops, Bamboo Tipper and Pond, Cuckoo Village, Moon Lantern, Metronome Forest, Lighthouse, Anamorphic Shards, Hour Tree, The Corolla Gauge, Dutch Cuckoo Village, Mirror and Haze, Globe in a 24-hour Sun Ring, Lava lamp, Cloudgate Gompa, and Lantern Bridge.

Other controls describe individual scene features, so they should stay level-specific. Examples include Tide Harbour's paper lantern count and rate, Cloudgate Gompa's prayer flags and waterfall, and Yule Lads’ Cove's seasonal events. There is no evidence for another common control that every Clocks scene can use meaningfully. A Time of day field must not be inert on levels with otherwise static artwork; each level needs a visible response and a live-settings check. `scripts/audit-level-settings.py --roster clocks --strict` checks the coverage.

The first two visual targets are [Minute Machine and Tourbillon lighting](../plans/2026-12-14-clocks-time-of-day-look.md). Both have [actual PC render captures](../diagnostics/clocks-time-preview-2026-12-14/README.md); Tourbillon Day rendered at 59.0 FPS in one tablet frame, with a sustained comparison still open. Tourbillon keeps its current black background; Will rejected the proposed workshop artwork.
