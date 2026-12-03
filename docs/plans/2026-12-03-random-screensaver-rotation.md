# Rotate random Aquarium and 3D Clocks screensavers

Status: planning; not yet implemented. Owner: World Foundry screensaver apps.

## Desired behavior

When the saved screensaver choice is Random, Aquarium and 3D Clocks start a
level from a shuffled list and, after the configured viewing interval, start
the next level from that list. Play every level once before repeating any.
When the list is exhausted, generate a new shuffle whose first entry differs
from the last entry played. Repeat for as long as the Dream remains active. A specifically selected level
continues to play without rotation. With fewer than two eligible levels, keep
the current one. Do not write the selected random level into saved settings.

Persist the shuffled list, the current position and current level separately
for each pack, so an interrupted Dream resumes the same sequence rather than
starting a new shuffle. Commit sequence changes atomically and use stable
manifest ids. On a roster change, reconcile the stored sequence against the
current roster without skipping new entries or replaying an already-played
entry before the remaining entries; document and test the chosen policy.
Persist a transition only once its target has actually started, so interruption
or a failed start cannot silently consume a level. On resumption, give the
resumed level a full interval unless elapsed-time persistence is implemented and
tested.

Add a **Change after** screensaver setting in minutes to both packs, defaulting
to **11 minutes** (660 seconds). Save it separately per app and expose it in
the device's screensaver settings, including the phone/tablet settings flow and
the existing provider used by Homeboard. It applies only to Random; a pinned
choice remains pinned. Propose an integer range of 1–60 minutes, validated on
every write. Read the saved value when the Dream starts; changes take effect
when the next Dream starts unless a safe live-update path is implemented and
tested. Do not expose a setting that has no effect before rotation works.

Each level gets the configured interval of actual running time; cancel scheduled work on
Dream stop or detach and do not start another level after the Dream ends. Apply
the new level's own launch settings on every transition. A missing saved level
already falls back to Random; treat that fallback consistently. Preserve the
existing behavior of explicit level launches, the playable menu and previews.

## Existing lifecycle and constraint

Both `AquariumDreamService` and `ClocksDreamService` call
`LevelLaunch.startChosen`; `LevelCatalog` draws from each package's manifest.
`TankPlayer` runs the native engine on a thread and kills its dedicated process
when the player stops because renderer and engine globals live for the process.
Calling `stop()` followed by `start()` in the same process is therefore not a
safe transition. However, the game already has a level loop: `RunLevel`
unloads the finished level and the shell chooses the next. Investigate that
existing path first; it may let Forth end each level and select its successor
without restarting the process. The current Android host passes a positional
level override, which `WFGame::RunGameScript` reapplies on every loop. Random
rotation must avoid that override and arrange a Dream-specific shell without
changing pinned launches or the playable menu.

Engine code changes require Will's explicit permission. First test the existing
level loop and a Dream-specific shell, using content and app-level changes
where possible. If engine changes prove necessary, document the smallest
change and obtain permission before editing engine code.

## Forth transition sketch

This is the intended code shape, not a claim that the current bundles can run
it unchanged. The build must supply a durable shuffled sequence and a next-id
interface with the contract below. It must
also arrange the first selection, run this shell without the positional override,
and attach the timer to each Dream level's director without disturbing its
existing behavior. Validate the exact words and mailbox access in the actual
Forth VM and on device before treating this sketch as implemented.

In each Dream level's director, called every tick:

```forth
: rotation-tick ( -- )
  INDEXOF_TIME read-mailbox rotation-seconds >= if
    1 INDEXOF_END_OF_LEVEL write-mailbox
  then ;
```

`rotation-seconds` is the saved setting, converted to seconds and delivered to
each level; its default is 660. Its transport into Forth remains to be proven.
The level clock resets on each load. The Dream-only shell can request the next
index from the persisted sequence:

```forth
\ rotation-queue-next returns the next persisted sequence index. It must not
\ advance durable state until the selected level has actually started.
: rotation-next ( -- )
  rot-count 2 < if exit then
  rotation-queue-next
  INDEXOF_LEVEL_TO_RUN write-mailbox ;

rotation-next
```

`rotation-queue-next` is a proposed interface, not an existing Forth word;
prove how the shell can access durable state and acknowledge a successful
level start without unauthorized engine edits. The first shell evaluation must
resume the saved current level rather than consume the next entry. Use an
unbiased Fisher–Yates shuffle with an unbiased bounded random source; on a new
cycle, reject and reshuffle if the first entry equals the last played. This
keeps every permissible shuffle equally likely. Verify the Forth words and the
elapsed-time behavior in the VM and on device.

## Work

1. Prototype the existing level-loop transition and Dream-specific shell,
   including its initial selection and the positional-override constraint.
   Measure the visible gap, memory behavior and reliable Dream shutdown.
   Document the result and any engine permission needed.
2. Add a shared, testable rotation policy: an unbiased persisted shuffle, no
   repeat until all levels have played, and no immediate repeat across shuffle
   boundaries; a monotonic configurable interval; no timer
   for a pinned choice or a one-level roster; and cancellation on stop. Handle
   a missing current entry and settings changes without writing a choice.
3. Implement and expose the shared interval setting in both packs and connect
   it to the proven Dream lifecycle and Forth timer. Keep pack-specific settings and
   the screensaver bundle's existing roster order and ids intact. Guard against
   stale timer callbacks, surface loss, repeated start/stop and engine failure.
4. Update the screensaver README, the combined-pack HOWTO, and any actual
   screensaver creation templates or instructions so new multi-level packs
   inherit or deliberately opt into the same policy. Describe pinned choices,
   Random, timing and the single-level case.
5. Test deterministic draws, no immediate repeats, roster edge cases, saved
   preferences, persistence, interruption, failed start, roster changes and
   timer cancellation using an injected clock/random source.
   Run Android lifecycle and build checks. Freeze the two APKs and use the
   shared coordinator for real Dream sessions on the available devices;
   set Change after to **1 minute** for device testing, and run each pack for
   **num_levels + 1 transitions**. Record the level sequence and confirm one
   complete cycle, rollover to a fresh shuffle and no boundary repeat; interrupt
   and resume partway through to verify persistence. Verify correct settings, continued animation,
   cleanup, and no relaunch after dismissal. Also verify the saved default is
   11 minutes and the timer receives 660 seconds. Respect personal
   reservations and record any untested device.

## Acceptance

- Random Aquarium and Random 3D Clocks each follow a persisted, unbiased
  shuffled roster, transition after the saved interval (11 minutes by default),
  and play every entry before a repeat. A new shuffle avoids an immediate
  repeat across the boundary; interruptions resume the persisted sequence.
- The setting is discoverable and editable on TV, Pixel and tablet, persists
  across restarts, validates its range and supplies the timer in both packs.
- Pinned levels remain pinned; single-entry rosters do not spin or restart.
- The Dream stays visible and responsive to dismissal throughout transitions;
  no native state leak, crash or orphaned process appears across repeated runs.
- Tests, documentation, authoring instructions and applicable templates agree
  with the behavior; device evidence and any remaining limitations are recorded.
