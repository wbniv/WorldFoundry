# Screensaver level checklist

Use this checklist when designing, building and shipping a World Foundry level
that runs unattended as an Android screensaver (Dream). Mark items only after
checking the actual build; record evidence and exceptions with the level's plan.
For implementation details, see the [level-building guide](../level-building.md),
the [screensaver pack recipe](combine-levels-chooser-and-screensaver-launch.md)
and the [Android screensaver README](../../android/screensaver/README.md).

## Design and authoring

- [ ] Define the scene, target devices, aspect ratios, normal defaults and what
      should remain interesting during long unattended viewing.
- [ ] Start from the [editable baseline](../../wflevels/baseline/README.md) or
      a suitable existing level; review the actor reference and troubleshooting
      guide linked from the level-building guide.
- [ ] Provide a deliberate initial camera and composition. Check framing,
      clipping, lighting, legibility and safe margins on the target displays.
- [ ] Make the scene start and animate without input. Avoid gameplay prompts,
      dead ends, intrusive overlays, sudden flashes and unwanted sound.
- [ ] Check animation over time: actors stay in their rooms, loops or transitions
      are acceptable, and the scene does not gradually stall or drift.
- [ ] For clock or calendar content, verify real local time, date, time zone
      and relevant transitions on the intended host.
- [ ] For clock levels, make AM and PM distinguishable in the scene; changes in
      daylight, window lights or lamps are common techniques. Check both periods
      and their transitions against the local time.
- [ ] When a clock shows Arabic hour numbers, use 24-hour numbering, `00`–`23`;
      check midnight, noon and the transitions around them.
- [ ] Use existing actors, scripts and the established level-settings mechanism.
      Discuss and obtain explicit permission before other engine changes.

## Settings: required for every level

- [ ] Add and place a level-specific settings object, register its type and
      generate its schema and headers using the established mechanism. Give it
      live fields, connect them to the scene, and provide the normal way to open
      the settings form. Follow the [settings-object recipe](../level-building.md#adding-a-settings-object-to-a-level)
      and run `python3 scripts/audit-level-settings.py` for applicable pack rosters.
- [ ] Include the shared **Display** tab/page, including **Show framerate**;
      verify that its FPS control works in the running level.
- [ ] Include an **About** tab/page with the level's name, version and a small
      concept-art image. Follow the [village About sheet example](cuckoo-clock-village.md#settings-and-sound):
      read-only fields, version maintained as the level changes, and artwork
      bundled inside the level. Check the page on TV and phone where supported.
- [ ] Inventory every level feature and hook each one up to the settings object
      with an appropriate control. Check that each control changes the intended
      feature live, has a sensible range and normal default, and works without
      disturbing unrelated settings. Record any limitation explicitly.
- [ ] Accept level settings as command-line parameters where the host supports
      them. Verify valid overrides take effect, invalid values are handled, and
      omitted parameters retain the normal defaults; document the invocation and
      any host limitations.
- [ ] Check opening and navigating the form and changing and restoring values.
      In-level edits do not currently persist across launches; general persistence
      is tracked in [TODO](../../TODO.md). Test any host-specific saved launch
      overrides separately from edits made in the level form.

Example feature checklist: choose controls that fit the scene, and add its other
features too. The [village settings guide](cuckoo-clock-village.md#settings-and-sound)
and its Alpine and Cloudgate Gompa examples provide models; these examples are
not a claim that every existing level has already implemented every control.

- [ ] Houses: live count from zero to the number of designed sites, with stable
      placement and a sensible default; check zero, default and maximum.
- [ ] Seasonal events: on/off, default on for a village set in a real place or
      region, including an invented village there; check local dates, entering
      during an event and the plain scene when off.
- [ ] Camera motion: moving or still; window lights and, when present, sound.
- [ ] Scene effects: individual controls for applicable snow, smoke, clouds,
      water, cloth or flags, lighting, animation and other visible features.
      Where useful, expose a meaningful amount or speed as well as on/off.

## Build and integration

- [ ] Document authored inputs, imported assets and their licenses, generators,
      schemas, build options, intermediates, standalone level and final bundle.
- [ ] Wire incremental dependencies; verify an unchanged build does no work,
      changed inputs rebuild their dependants, and unrelated assets do not rebuild.
- [ ] Build and inspect the standalone level; run it on the desktop and fix
      missing assets, export errors and visual or script problems.
- [ ] Add the level to the appropriate pack manifest and Dream bundle; verify
      level IDs, labels, bundle order and that the APK contains the current assets.
      Follow the pack recipe for any autopilot variant and separate menu bundle.
- [ ] Run relevant level checks and record commands and results. Complete the
      [screensaver bundle checklist](screensaver-bundle-checklist.md) for pack
      packaging and integration, including Homeboard.

## Performance and device acceptance

- [ ] Set a target frame rate and test on the intended devices, including the
      slower target where applicable. Show FPS and record FPS over time, the APK
      digest, device, scene settings, camera and measurement windows.
- [ ] Put each independently tested feature on a live level setting. Compare it
      on and off in the same running build with camera and other settings held
      constant; preserve normal defaults. If live switching is unavailable,
      document the limitation and seek permission before changing engine code.
- [ ] Check level startup, sustained animation and loading. Capture frames at
      different times and inspect the actors' motion,
      not just camera movement. Record any FPS gaps or observed failures.
- [ ] Test this level through the launcher, preview and selected system Dream;
      verify its relevant settings on the target device.
- [ ] Use the shared coordinator for the complete Chromecast session: check
      `task chromecast:queue`, submit the frozen APK, watch the job and retrieve
      evidence. Respect reservations; follow [coordinator guidance](../device-coordinator.md).
- [ ] Restore temporary device settings and test APKs as appropriate, and link
      the results, captures, known limitations and remaining work from the plan.
