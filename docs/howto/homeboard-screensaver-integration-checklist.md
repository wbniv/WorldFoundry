# Homeboard TV screensaver integration checklist

For levels that react to music, follow the [audio-reactive screensaver HOWTO](audio-reactive-screensavers.md) for the receiver, mailbox map and quiet-state checks.

Use this when adding a level to a World Foundry screensaver pack, and when
creating or changing the pack itself. Homeboard discovers the Android Dream and
uses the app's preview activity for its own Preview and idle screensaver; the
system Dream is a separate launch path. The app owns its saved level choice.
See the [screensaver module README](../../android/screensaver/README.md) for
current declarations and the [companion contract](../../../homeboard-tv/docs/plans/2026-11-26-screensaver-companion-contract.md)
for rationale and device evidence. Older status notes in plans may be superseded.

## Level and pack

- [ ] Add the level to the pack's manifest and Dream bundle in matching order;
      build the APK and confirm the intended level and current assets are present.
      Check its Dream label and saved-choice behavior in the app's roster.
- [ ] Verify that the level starts unattended through the pack's preview and
      Dream paths and that its normal defaults and applicable settings work.
- [ ] For a multi-level pack, verify the app's chooser lists the new level, saves
      a selection, and previews a level without changing the saved choice.

## App integration

- [ ] Confirm the installed APK exposes its Dream service and declares
      `org.worldfoundry.screensaver.PREVIEW_ACTIVITY` on that service. The value
      is the exported preview activity's full class name, without a leading dot
      or a package/component slash; Homeboard joins it to the Dream's package.
- [ ] If this pack needs a preview extra, declare both `PREVIEW_EXTRA` and
      `PREVIEW_VALUE` under the same `org.worldfoundry.screensaver.` prefix;
      verify their values and preview component against the coordinator registry.
- [ ] Where the pack offers a screensaver chooser, declare the exported app
      settings activity in the Dream XML using its full class name. Verify the
      settings authority and shared chooser/provider wiring as described in the
      screensaver README; the app owns the saved selection.
- [ ] Run `task test-screensaver-preview-metadata` and, for a chooser,
      `task test-screensaver-chooser`. Inspect the merged manifest and built APK
      when adding or changing a flavor; record any test coverage gaps.

## Homeboard and device acceptance

- [ ] Freeze the APK and use a coordinated device session. In Homeboard's
      screensaver list, find the correct pack and confirm its Preview plays the
      intended saved level; Back returns to Homeboard.
- [ ] Open the app's settings from Homeboard when offered, choose the level,
      return to Homeboard and verify Preview and a subsequent system Dream use
      the saved selection. Check a one-run preview does not overwrite it.
- [ ] Select the pack for Homeboard, let its idle timer start it, and check that
      input dismisses it. Check that a ringing Homeboard timer interrupts it.
- [ ] Separately test the Android system Dream, including selection, start and
      dismissal; Homeboard Preview or Home idle alone does not prove this path.
- [ ] Record device, app and Homeboard versions, APK digest, coordinator job IDs,
      observations and evidence; restore temporary device settings afterward.
