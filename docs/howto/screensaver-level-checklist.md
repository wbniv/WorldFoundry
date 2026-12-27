# Screensaver level checklist

Use this checklist when designing, building and shipping a World Foundry level
that runs unattended as an Android screensaver (Dream). Mark items only after
checking the actual build; record evidence and exceptions with the level's plan.
For implementation details, see the [level-building guide](../level-building.md),
the [screensaver pack recipe](combine-levels-chooser-and-screensaver-launch.md)
and the [Android screensaver README](../../android/screensaver/README.md).
The general sections apply to both Clocks and Aquarium; use the relevant
type-specific section as well. The Aquarium-specific section is a starting
point, not a completed release audit of the Aquarium roster.

## Design and authoring

- [ ] Check [Blender volume colours](blender-volume-colours.md) with objects
      deselected. Confirm that helpers disappear from renders and that each
      camera trigger fires only for the intended actor and shot.

- [ ] For [distributed groups](area-placement.md), identify the editable
      source, build dependencies and playback mode. Show Include and Exclude
      areas on the map. Move one area, rebuild and verify the intended group
      follows. Check that independent groups keep their homes at a fixed seed.
      Test zero population, overfill and camera fallback.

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
- [ ] When there is a concept picture, list in the plan what must match it
      (shapes, materials, how the parts join) and what will knowingly differ.
      Before calling the level built, put an engine capture beside the picture
      and go down that list.
- [ ] For anything mechanical (wheels, cages, arms, hands, doors), say in the
      plan what each moving part is mounted on and the axis it turns about, and
      build a pin, axle or bearing at every mount. Test it from the model alone:
      each mount stays together through the whole cycle, nothing passes through
      anything else, and each mesh is one piece. See
      [parts that turn inside turning parts](nested-rotations.md).
- [ ] No two different surfaces share a plane, or lie closer than 0.012 units, where
      both can be seen: they flicker as the camera moves. Leave air between stacked
      parts, and test the model for it. Copy `fights()` from
      [test_tourbillon_joints.py](../../tests/test_tourbillon_joints.py), which also
      looks at the holes in cut-out pictures. Wheels that should mesh share one plane.
- [ ] Never let "the engine matches the model" be the only check: it passes when
      the model is wrong. At least one verification step tests what the viewer
      is meant to see. The Triple-axis Tourbillon shipped with no ring mounted
      on another because its plan never said they connect and its checks only
      compared the engine with the model
      ([what was wrong and the fix](../plans/2026-12-24-tourbillon-ring-joints.md)).
- [ ] For clock or calendar content, verify real local time, date, time zone
      and relevant transitions on the intended host.
- [ ] For a dial with hands, read the time off a picture taken at 15:20 or another
      time that looks different in a mirror; 12:00 and 6:00 do not. Test where the
      hand's tip lands, not its angle: the Tourbillon's hands ran backwards for a
      month because the model it was checked against had the same wrong sign.
- [ ] For clock levels, make AM and PM distinguishable in the scene; changes in
      daylight, window lights or lamps are common techniques. Check both periods
      and their transitions against the local time.
- [ ] When a clock shows Arabic hour numbers, use 24-hour numbering, `00`–`23`;
      check midnight, noon and the transitions around them.
- [ ] Use existing actors, scripts and the established level-settings mechanism.
      Discuss and obtain explicit permission before other engine changes.

## Settings: required for every level

The list of standard settings, and how a level gets each one, is in the guide:
[Standard level settings](../level-building.md#standard-level-settings).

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
- [ ] Give each setting a field name no actor field already uses, and put the short
      name in its label. The level compiler fills fields by name: a row called
      Distance opened at 524288000 because every actor has a Distance. Run
      `tests/test_settings_field_names.py`.
- [ ] Accept level settings as command-line parameters where the host supports
      them. Verify valid overrides take effect, invalid values are handled, and
      omitted parameters retain the normal defaults; document the invocation and
      any host limitations.
- [ ] Check opening and navigating the form and changing and restoring values.
      In-level edits do not currently persist across launches; general persistence
      is tracked in [TODO](../../TODO.md). Test any host-specific saved launch
      overrides separately from edits made in the level form.

### WF Clocks shared controls

- [ ] Every Clocks level offers **Time of day**: Local, Dawn, Day, Dusk, Night;
      Local is the default. This previews the scene's sky, lighting, and related
      day/night appearance while the clock hands, digits, chimes, calendar, and
      scheduled shows continue to follow real local time. Check the setting live
      at day and night, and restore Local. Do not add a choice that changes no
      visible scene feature.
- [ ] Every Clocks level offers a moving/still camera choice, **Show framerate**,
      **Mipmapping**, and **About**. The camera label and moving mode may describe
      the scene's actual motion (for example, Drift or Journey). Verify each
      choice in the running level.

### Aquarium-specific checks

- [ ] Check the tank's applicable fish and other inhabitants, plants, water and
      lighting in the running build. Verify their movement and scene-specific
      settings over time, including interaction with tank boundaries and other
      inhabitants where applicable.
- [ ] For interactive Aquarium levels, check the applicable movement and action
      controls, release and settling, and supported input devices against the
      [movement and controls acceptance checks](../plans/2026-10-02-aquarium-movement-and-controls.md#acceptance-checks).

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
- [ ] Check [repeated meshes](../level-building.md#repeated-meshes) within each room and PERM.
      Verify actor bindings and appearance at the same time, camera and random seed.
      Measure the packed standalone and bundle separately, including sector padding.
- [ ] For every Clocks and Aquarium level, verify the cooked textures fit in one
      combined permanent (PERM) texture slot, with no separate room texture
      pages. Record the actual PERM page width and height and its GPU memory
      size in MiB (width × height × 4 bytes for RGBA8; note mipmaps separately),
      together with the build and evidence. Check the target device limits; see
      [texture pages and slots](../level-building.md).
- [ ] Add the level to the appropriate pack manifest and Dream bundle; verify
      level IDs, labels, bundle order and that the APK contains the current assets.
      Follow the pack recipe for any autopilot variant and separate menu bundle.
- [ ] For a change to the engine or the shared settings form, also run a level it was
      not made for, such as [Baseline](../../wflevels/baseline/README.md), and try it
      while that level is still loading. A form that opened during loading worked on
      the Triple-axis Tourbillon and left Baseline on "Drawing first frame…" for good
      (`tests/test_form_over_a_loading_level.py`).
- [ ] For a new or larger shader, run `tests/test_shader_varyings.py`. The desktop
      links programs that a TV may refuse, and a program that does not link stops
      the engine ([the shader contract](shaders.md#keep-the-shader-contract-intact)).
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
