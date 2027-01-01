# Lenovo Tab P11 Pro · Live audio · 1 January 2027

**60.75 rendered FPS during the MP3 loop, compared with 60.83 FPS at rest.** Across 23 complete profiling windows, including startup and quiet passages, Crab Tanks rendered 6,995 frames in 115.22 seconds for 60.71 FPS. The difference from the quiet run was small in this session. One run cannot establish a repeatable decoding cost.

| Approximate seconds after scene start | Workload | Rendered FPS in successive five-second windows |
|---|---|---|
| 0–15 | Startup and quiet lead-in | 59.87, 60.83, 60.66 |
| 15–40 | Active WAV passage | 60.72, 60.95, 60.58, 60.98, 60.39 |
| 40–60 | Decay, silence and format change | 60.79, 60.56, 60.97, 60.74 |
| 60–90 | Repeated MP3 | 60.96, 60.42, 60.65, 60.85, 60.78, 60.90 |
| 90–115 | Repeated MP3 | 60.69, 60.99, 60.71, 60.83, 60.53 |

The slowest post-start window was 60.39 FPS at 35–40 seconds. The largest post-start CPU frame cost was about 1,357 scanlines during playback versus 1,286 at rest, normalized to 1,125 scanlines per refresh at 60 Hz. These are CPU equivalents. Physical scanout and presentation gaps were not measured in this test.

| Lead-in | First passage | Later passage | MP3 |
|---|---|---|---|
| ![Tanks at rest](input-frame-001.png) | ![Fourth tank rises](input-frame-002.png) | ![Third and fifth tanks rise](input-frame-003.png) | ![Fifth tank responds to the MP3](input-frame-005.png) |

## Measurement and limits

The [quiet check](quiet.csv) J‑eff688084d60 and [playback check](playback.csv) J‑fb4102582b0b used the normal moving scene, light meshes, 1763 × 1080 rendering and the same frame profiler. We added only `--render-profile` to the normal Crab Tanks APK. Homeboard decoded muted local audio and sent the live bands through the companion session. The [earlier replay](../README.md) used scripted bands and measured display presentations separately.

For each CSV, divide the sum of frames by the sum of window durations in seconds. Exclude the first window for the quiet baseline. Use the last eleven windows for MP3, allowing a margin after the 55-second WAV. The start of playback and the first profiling window can differ slightly.

The foreground timeline showed Crab Tanks for approximately 120 seconds before [returning to Homeboard](input-frame-006.png). The initial MP3 and FLAC decoder checks passed. Android rejected the log collector’s UID filter and its package filter omitted the per-second player diagnostics. The preliminary checks cannot establish whether audio underruns occurred during the companion session.

## Reproduction

Use a temporary copy of Homeboard TV commit `0506bc3a16ebf2fc5284e914ef0f58a2aab66ebd` with the [debug probe patch](homeboard.patch) and build it with `task build`. The probe starts automatically on a tablet, queues the existing MP3 fixture after the WAV and returns after two minutes. No household audio or network music is needed.

Use the [coordinator procedure](../../reproduce.md) with the normal Crab Tanks bundle and profiling argument only. Run a 35-second standalone check first. Register the temporary Homeboard APK and run the [capture recipe](probe.json) on the tablet. The image labels in the recipe are scheduling cues. The coordinator begins its capture clock after app launch, so the table identifies the actual content by capture order.

The subsequent normal Crab Tanks check J‑6d302144a4bb retrieved the appended engine log. Extract the preceding session’s frame-window and total frame counters. This job and Homeboard install J‑e9e6aca7e87f verified the original APK hashes after restoration.

| APK | SHA-256 |
|---|---|
| Crab Tanks with profiling | `0455c30b43477224f685c78b11675c0ab5ea3384d0ae6f98d4343d622c909c26` |
| Homeboard debug probe | `4020212ae3a44c7c3a93870ea9c6f4f13026a63fd384cd3fc135fee3a1791117` |
| Restored Homeboard 0.1.509 | `e1be80c48ce836d998168259f03d8f5755e056e98e004941e54e9064218946d7` |
