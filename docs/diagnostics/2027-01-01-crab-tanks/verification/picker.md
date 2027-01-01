# Crab Tanks · Homeboard picker walkthrough · 1 January 2027

**Preview preserved the saved screensaver on both TVs.** Cast1 kept WF Crab Choir. Cast2 kept Homeboard’s built-in Clock. Each TV discovered WF Crab Tanks, opened its companion twice and returned to the same picker entry after each session.

## Try it on a TV

1. Start local playback in Homeboard. Open **Home settings → Screensaver** and note the current choice.
2. Browse to **WF Crab Tanks**. Move right to the actions and choose **Preview**. Leave **Use this screensaver** untouched.
3. Watch the crabs ride the waterline. Pause playback and let the tanks settle. Resume and check for different heights across the row.
4. Press Back to return. The picker should still highlight WF Crab Tanks and the saved choice should remain unchanged.
5. With reduced motion enabled, reopen Preview. The levels should still respond. Exit and restore the previous motion setting.

## Recorded walkthrough

The automation opened Homeboard’s real settings picker, focused the installed row and invoked the visible Preview button. It used muted local playback, paused and resumed it, then closed the companion connection while the player was running. It finished the activity, reopened Preview with reduced motion supplied for that session only, and finished again. This exercised the app’s return callback. It did not simulate every physical remote press or change the persistent motion preference.

| Step | Cast1 | Cast2 |
|---|---|---|
| Preview focused | [![Cast1 Preview focused](cast1/picker.png)](cast1/picker.png) | [![Cast2 Preview focused](cast2/picker.png)](cast2/picker.png) |
| Local playback with bass | [![Cast1 Local playback with bass](cast1/playing.png)](cast1/playing.png) | [![Cast2 Local playback with bass](cast2/playing.png)](cast2/playing.png) |
| Paused, water settled | [![Cast1 Paused, water settled](cast1/paused.png)](cast1/paused.png) | [![Cast2 Paused, water settled](cast2/paused.png)](cast2/paused.png) |
| Playback resumed | [![Cast1 Playback resumed](cast1/resumed.png)](cast1/resumed.png) | [![Cast2 Playback resumed](cast2/resumed.png)](cast2/resumed.png) |
| Sender disconnected | [![Cast1 Sender disconnected](cast1/disconnected.png)](cast1/disconnected.png) | [![Cast2 Sender disconnected](cast2/disconnected.png)](cast2/disconnected.png) |
| First return to picker | [![Cast1 First return to picker](cast1/return.png)](cast1/return.png) | [![Cast2 First return to picker](cast2/return.png)](cast2/return.png) |
| Reconnected with reduced motion | [![Cast1 Reconnected with reduced motion](cast1/reduced.png)](cast1/reduced.png) | [![Cast2 Reconnected with reduced motion](cast2/reduced.png)](cast2/reduced.png) |
| Final return to picker | [![Cast1 Final return to picker](cast1/after.png)](cast1/after.png) | [![Cast2 Final return to picker](cast2/after.png)](cast2/after.png) |

The first tank rises on the bass passage and falls on pause. After the sender closes, the player continues but the tanks settle again. Reopening the session restores different water heights. The images show the result of reduced motion at a moment in time. The [native check](../../../../wflevels/crab_tanks/check.py) verifies the steady light multiplier and the crab-to-surface offset.

[![Plain Android Dream with quiet water and no session](../../2026-12-31-crab-tanks/dream-cast1.png)](../../2026-12-31-crab-tanks/README.md#unattended-android-dream-on-cast1)

The earlier Cast1 idle test J‑42deac2479d1 independently verified the Android Dream with no sender. Its saved Android Dream selection was restored after that test.

## Evidence and limitations

| Device | Walkthrough job | Homeboard process | Saved choice before and after | Evidence |
|---|---|---:|---|---|
| Cast1 | J‑cabb16f85561 | 10629 | WF Crab Choir | [Events](cast1/picker.log.txt) · [Foreground and captures](cast1/timeline.json) |
| Cast2 | J‑7b07de0f3f05 | 3028 | Clock | [Events](cast2/picker.log.txt) · [Foreground and captures](cast2/timeline.json) |

Both coordinator jobs ended with `runtime-log-failure`. The latest fatal records in the collected logs predated these walks. Cast1 recorded process 14843 at 11:23 on 1 January and Cast2 recorded process 1131 at 22:51 on 31 December. Neither walkthrough process logged a fatal exception. Each stayed alive across both previews. All eleven saved-choice reads per device agreed. The capture table follows the actual foreground and images because launch time varies between TVs.

The [diagnostic patch](picker.patch) applies to a separate Homeboard TV checkout at `0506bc3a16ebf2fc5284e914ef0f58a2aab66ebd`. It uses the existing local decoder fixture. Build only the temporary debug variant in the Homeboard container. Run the [capture recipe](picker.json) through the coordinator on each TV with that frozen APK. Verify the traces from the World Foundry root with the following command.

```sh
d=docs/diagnostics/2027-01-01-crab-tanks/verification
python3 "$d/check_picker.py" "$d"/cast{1,2}/picker.log.txt
```

## Installed builds

Both temporary installations verified SHA-256 `1c154ed2581aa4877916f019043d42ca79d3725e11342e66c602892041e3ff44`. The walkthrough used the [existing Crab Tanks release](../README.md#verified-android-installations).

The coordinator verified standard Homeboard 0.1.509 on both TVs afterward, in J‑bd5a7455ccc1 on Cast1 and J‑16b853e9370d on Cast2. Its SHA-256 was `e1be80c48ce836d998168259f03d8f5755e056e98e004941e54e9064218946d7`. That matched Cast1’s previous installation. Cast2 started with SHA-256 `22978d98cfccafc1d8c2bb1f320c7455b0cec86f5e29fb51250602bce0c276a1` and ended with the standard build used on Cast1.
