# One TV picker for 3D Clocks and Aquarium

**Implemented in the shared-tv-picker worktree · 22 December 2026**

Will approved the native changes. The Android TV release trial uses a passive Android view over the engine surface, the native menu for navigation and existing settings schema assets to find entry editors. [Device results and known limitations](../diagnostics/shared-tv-picker/README.md) cover the trial. The browser mockup below records the original design.

Choose a scene by sight. A six-row list on the left controls a large engine screenshot on the right. Hold Down to browse the whole catalog, release to see the preview, then tap OK to start. Both apps use one picker. The roster, artwork, colors and available settings come from data.

## Try the design

Click **3D Clocks** or **Aquarium** in the demo to give it keyboard focus. Hold ↑ or ↓, release halfway through the list, then try ← or → to jump six entries. Enter shows the selected still and Esc returns. Try Aquarium → Asian Arowana → Up to Planted Tank. Hold Enter there for one second to test the proposed settings shortcut.

[Try the shared TV picker](2026-12-22-shared-tv-picker/picker.html)

The demo starts each collection at item 7 so the first screen shows a scrolled list. The two tabs are review controls. Each TV app would open directly into its own collection. The demo reads a per-entry settings flag to simulate the shortcut. It remembers positions while the page is open and simulates launch, settings and exit. It uses a snapshot of both manifests and 39 existing engine captures. Some are development shots with FPS visible. Capture clean, current frames for shipping.

## What the viewer sees

| Element | 3D Clocks | Aquarium |
|---|---|---|
| Heading and prompt | WF Clocks · Choose a clock | WF Aquarium · Choose a tank |
| Theme | Brass on midnight blue | Turquoise on deep ocean blue |
| Position beside heading | 7 / 25 | 7 / 14 |
| Six visible rows | Triple-axis Tourbillon through Anamorphic Shards | Lionfish through Gulf of Thailand Reef - Anime |
| Highlight in slot 3 | Moon Lantern | Asian Arowana |
| Preview | Lanterns around a moon | A golden arowana in blue water |

- **List.** Give the selected row a bright solid fill and bold dark text. Use the same width for normal and bold labels. Fit long names consistently and show the complete selected name under the picture if it was shortened. Preserve the distinguishing suffix on the two Gulf of Thailand Reef entries.
- **Scrollbar.** Show the visible fraction of the catalog beside the list. Hide the track when everything fits. The thumb reaches the bottom as soon as the last row is visible. The counter tracks the selection independently.
- **Preview.** Reserve a 16∶9 area and a line for an optional description. Neither takes focus. Keep the image undistorted. Use the scene name when there is no description.
- **Footer.** Show Up/Down, page controls, OK Start and Back Exit. Add Hold OK Settings only on rows with an entry settings capability. Hide paging for a single page. Keep the footer clear of TV overscan.

## Remote behavior

| Action | Result |
|---|---|
| Tap Up or Down | Move one item, including a short tap between frames. Clamp at the ends. |
| Hold Up or Down | Move immediately, then after 400 ms and every 120 ms thereafter. Android repeat events cannot accelerate the picker. |
| Release or reverse | Stop on release. A fresh opposite press moves immediately and restarts the delay. |
| Left or Right | Move back or forward six items per press and clamp to the first or last entry. Keep focus in the list. |
| Tap OK | Commit the highlighted level once on release, even if its preview is pending. Guard against the press leaking into gameplay. |
| Hold OK for one second | Where offered, open entry settings and consume the release. On ordinary rows OK retains its single launch action. |
| Back | Close a form first. From a level return to its row. From the picker exit. |

**Scrolling.** Keep two entries above the highlight whenever possible. With zero-based indices, set `first = clamp(cursor - 2, 0, max(0, count - 6))` after every navigation action and on restoration. Starting at item 1, the first scroll happens on item 4. The list then shows 2–7. At item 7 it shows 5–10. Near the end the window stops and the highlight moves to the last slot. Apply the same rule moving up. Update highlight, scrollbar and count in the same frame.

**Proposed shortcut change.** [Right is button bit 13](../../wfsource/source/hal/sjoystic.h). The game loop currently uses that bit to open Planted Tank settings. Reserve Right for paging on every row. Reuse the [one-second OK gesture](../../engine/runtime_property_host.cpp) with actual elapsed time in the selector. Today the selector passes zero and Menu arms a launch on OK down. Give one handler ownership of the press until tap or hold is resolved. Cancel pending input on focus loss and consume the release after a form opens. Verify the existing settings Apply and launch behavior separately.

**Remember my place.** On first launch highlight the first item. Save the last focused stable ID per app on exit or launch. Restore by ID even after reordering. Fall back to the first item if removed. The Android screensaver settings picker retains its own Save, Preview and Undo actions. Browsing never writes the Dream choice. Direct launches and Dream playback bypass this picker and leave its position alone.

## Remove scene-specific behavior from the game loop

**A label is display text.** Changing a name, translating it or giving two scenes the same title must never change what a button does. The picker and game loop must have no branches on pack, title, scene ID, row number or settings class. Stable IDs are for joining data and restoring focus.

[The existing selector loop](../../wfsource/source/game/game.cc#L1061) compares the label to `"Planted Tank"`, registers plant callbacks, binds plant preview properties and handles Right. It also turns a plant-specific pending flag into synthetic OK events and clears plant state on exit. Replace that whole interaction. Swapping the string comparison for an ID comparison would leave the coupling in place.

| Owner | Responsibility |
|---|---|
| Level export and packaging | Include optional entry settings metadata with the level. Derive it from the authored settings owner and its available pre-launch actions. |
| Shared picker | Read the focused entry’s capabilities. Offer Settings only when available. Emit one of Browse, Open settings, Start or Exit. |
| Settings host | Open the selected owner through the existing registry. Keep the draft tied to that entry. Return cancel, apply or apply-and-start to the caller. |
| Game loop | Dispatch the result, launch the selected level once when requested, and release the session on exit. |
| Level settings consumer | Interpret fields and custom actions such as Regenerate or New random seed. Keep plant simulation logic here. |

Reuse the [settings catalog generator](../../scripts/gen-settings-capabilities.py) and [property host](../../engine/runtime_property_host.hpp). Check which defaults and actions can run before the level exists. Having in-level settings alone does not qualify a row. [The current preview](../../engine/planted_preview.cpp) constructs a plant-specific descriptor and actions. Keep specialized actions behind the registered consumer while moving generic form construction to the shared settings path. Bind only on a settings request. Scrolling past a row must never install a consumer, open a form or divert a direction key.

**Regression test.** Move the capability to an unrelated synthetic entry, reorder the list, give two rows the same name and change the IDs. Only the supplied capability should offer Settings. Remove it from the original row and verify the original name and ID confer no behavior. Exercise Apply, cancel and apply-and-start, including a focus change after closing. No pending action or draft may affect another row.

## What already runs

[LauncherActivity](../../android/screensaver/src/main/java/org/worldfoundry/screensaver/LauncherActivity.java) starts the same TankPlayer for both apps. [The native host](../../android/screensaver/src/main/cpp/dream_host.cc) passes remote input through [MenuKeyLatch](../../android/screensaver/src/main/cpp/menu_key_latch.h) to the joystick. [The game loop](../../wfsource/source/game/game.cc) samples the buttons and accumulates time from PageFlip. [Menu::Update and Menu::Build](../../wfsource/source/game/level_menu.cc) already implement held repeat and a scrolling window.

Two differences deserve inspection. Aquarium can load a separate `menu-cd.iff` while Clocks uses `cd.iff`. The settings exception above is on **row 6** in Aquarium, the last visible slot before the current menu first scrolls. Check input ownership here, especially the modal and waiting-for-release checks. Neither difference establishes the cause of the reported TV failures.

## Data supplied to the picker

Keep [clocks-menu.manifest](../../wflevels/clocks-menu.manifest) and [aquarium-menu.manifest](../../wflevels/aquarium-menu.manifest) as the sources of truth. These are excerpts.

```text
title WF Clocks
prompt Choose a clock
level minute_machine-standalone.iff | Minute Machine | Minute Machine
```

```text
title WF Aquarium
prompt Choose a tank
level aquarium_plants-standalone.iff | Planted Tank | Planted Urchin
```

| Input | Meaning and owner |
|---|---|
| Title and prompt | The pack supplies both strings verbatim. |
| Ordered level file | The packer assigns the zero-based level index in manifest order. The filename stem before `-standalone.iff` gives the stable ID used by Android for saved choices and direct launches. |
| First label | The picker displays this name. Renaming it must leave navigation, settings and launch identity intact. |
| Optional second label | Android's LevelCatalog uses this Dream label, defaulting to the first label. It does not change the play menu. |

The existing [native types](../../wfsource/source/game/level_menu.h) are sufficient for navigation. The packer emits the menu data and the loader validates the level references. The picker receives this in memory.

```cpp
struct Entry {
    int level;
    std::string name;
};
struct Bundle {
    std::string title, prompt;
    std::vector<Entry> entries;
};
```

For example, Aquarium's sixth entry is `{5, "Planted Tank"}`. OK returns its **level** to the shell. Never use the visible slot or the fitted display string to decide what to launch.

### Proposed presentation data

Join a small per-pack presentation file to the existing roster at build time. Here is a partial Aquarium example. Its keys are the stable IDs derived from filenames. The order of this object has no effect on the menu.

```json
{
  "theme": { "background": "#041D29", "accent": "#66F0D5", "icon": "waves" },
  "entries": {
    "aquarium_arowana": {
      "preview": "previews/aquarium_arowana.webp",
      "description": "A golden arowana glides through deep blue water."
    }
  }
}
```

Use the same schema for Clocks with background `#10192C`, accent `#FFCE77` and icon `clock`. Default the preview path to `previews/<id>.webp`. A new level with a conventionally named screenshot needs only a roster entry. Descriptions are optional. Entry settings come from the level’s exported capabilities, separate from the artwork and theme.

1. Verify unique IDs, valid text, valid settings owner references and agreement between the manifest and playable bundle. Reject unknown metadata IDs and report missing or unreadable screenshots at build time. Validate both Aquarium bundles against their intended rosters.
2. Generate one ordered lookup of stable ID, preview asset, optional description and optional entry settings handle by **level index**. Supply it alongside the native Bundle. Resolve the handle through the settings registry. Keep the manifest authoritative for names, order and level identity.
3. Pass the shared picker its roster, presentation lookup, restored ID, surface size, button state and monotonic time. The catalog never specifies repeat speed, scroll policy or button bindings. Scope the new layout to menus supplied with this presentation data. Verify other level menus and phone touch hit testing remain usable.

### Preview loading

Show the initial selection immediately. On movement, update focus synchronously and wait **200 ms** after the last change before requesting the new still. Keep the prior image and its caption together during rapid browsing. Never start a level to generate a preview. OK always acts on the highlighted ID.

Decode local images away from the input loop. Keep only the displayed image and one pending replacement. Tag requests with the selection and session, discard late results and invalidate the draw cache when the matching image arrives. Release resources on exit. A decode failure shows the current title against the theme background and leaves navigation usable. Verify texture upload and memory use on both TV devices before choosing final asset resolution.

## Implementation and verification

1. **Reproduce on matched builds.** Freeze both release APKs from one revision. Record their hashes, menu asset names, parsed counts and order. Use the Chromecast coordinator on cast2 and cast1. Capture each launcher with no level extra. Compare six individual Down taps with a single sustained Down, then release, wait and hold Up. Record the last successful row for each case. The original report leaves the exact stopping point open.
2. **Locate the first divergence.** Compare key down/up events, latched and sampled button masks, elapsed menu time, settings ownership, cursor, first visible index and screenshots. A lost held bit points to input delivery. A steady bit with no updates calls for checking time and modal gating. A moving cursor with stale pixels calls for checking the draw cache and presentation. Repeat with the same synthetic roster in both builds to separate data from package effects.
3. **Review engine scope before editing.** Present the trace and request explicit approval for changes to `level_menu.h/.cc` (shared navigation, layout and preview state), `game.cc` (input ownership, settings and presentation data), the settings host and preview registration (generic form results), and any required drawing integration for asset loading, texture lifetime and saved focus. Approval received on 22 December 2026.
4. **Implement in two passes after approval.** First fix the reproduced input failure in its shared owner and verify the whole roster with previews disabled. Then wire in the presentation data, new layout and asynchronous screenshots. Compare identical input sequences with previews enabled. Keep the two apps on the same code path.
5. **Automate the boundaries.** Extend [menu tests](../../tests/test_level_menu.py), [latch tests](../../tests/menu_key_latch_test.cpp) and [launcher parity tests](../../tests/test_launcher_parity.py). Exercise both rosters and lists of 1, 6 and 7 entries. Cover sparse frames, duplicate downs, precise repeat deadlines, reversal, resume, page clamping and restoration after reorder or removal. Rename Planted Tank and verify settings still work. Simulate slow, failed and out-of-order previews. Press OK during the delay and verify the focused level starts once.
6. **Accept on TV.** On each device, hold through item 7 to Under the Beech or Seahorse Grid and back. Release mid-list and capture again after a second. Check that Right pages on Planted Tank, holding OK opens settings, and closing the form causes no extra movement or launch. Check the two reef names, correct artwork and footer legibility at TV distance. Return from a level, reopen the app and check the saved position and unchanged Dream choice. Save coordinator evidence with APK hashes.

**Completion criterion.** With the same starting index and input sequence, both apps select the same indices until a catalog boundary matters. Every entry is reachable by tap and hold. Paging, previews and settings never steal movement or launch the wrong scene. Adding another collection requires data and assets only.
