# Screensaver bundle checklist

Use this checklist for the app and bundle that hosts one or more screensaver
levels. Apply the [level checklist](screensaver-level-checklist.md) separately
to each level and the [Homeboard integration checklist](homeboard-screensaver-integration-checklist.md)
to the pack. Implementation details are in the [pack recipe](combine-levels-chooser-and-screensaver-launch.md).

- [ ] Build the pack manifest and bundle with matching level IDs, labels and
      order. Verify the APK contains current level assets and any separate menu
      and Dream bundles are consistent.
- [ ] For a rotating pack, integrate the shared timer and roster; test pinned
      selection, a complete shuffled cycle plus one transition, shuffle boundary,
      interruption and resume. Record the sequence and FPS samples.
- [ ] Test sustained unattended pack playback, dismissal and restart. Check
      launcher, chooser, preview, saved selection and the actual system Dream;
      a preview alone does not establish that the system Dream works.
- [ ] Check the Dream metadata, settings and chooser where applicable. Complete
      the Homeboard checklist, including Preview, idle playback and interruption.
- [ ] Run applicable catalog, packaging and metadata checks; record commands and
      results. Build the release APK, freeze a copy and record its digest.
- [ ] Use the shared coordinator for complete Chromecast sessions, respecting
      reservations. Record device, settings, job IDs and evidence; restore any
      temporary device settings and test APKs as appropriate.
