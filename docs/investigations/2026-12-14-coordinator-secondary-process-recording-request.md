# Coordinator request: driven recordings of secondary-process activities

## Problem

An owned Cast1 recording of Clocks' `ScreensaverPreviewActivity` failed with
`target-process-exited` even though the requested activity was visibly running
in `org.worldfoundry.game.clocks:preview`. Job J‑b21d3b0e2f10 provides another
reproduction of the existing coordinator request
`docs/inbox/2026-12-02-foreground-secondary-process.md` in the coordinator
repository. Its subsequent updates describe support for passive secondary-process
video and sampling; driven input and PID-dependent checks remain open.

This prevents a recording session from driving the actual preview activity and
capturing its response. For this investigation, launching the bundle's main
activity and selecting Yule Lads' Cove through the chooser worked around it.

## Requested behavior

- Resolve the actual foreground activity's process and validate its package,
  user and UID before input or any PID-dependent check. Avoid guessing a process
  suffix or treating the package's main PID as the activity's PID.
- Permit an owned recorded session to drive and capture a verified secondary
  process. Keep foreground and ownership guards in force; stop safely if the
  activity changes, its process dies, or identity is ambiguous.
- Report the observed foreground/process identity and a specific reason for
  refusal, retain recording and input evidence, and perform normal verified
  cleanup. Cover process replacement, ambiguity, genuine exit, foreign
  foreground activity, and both primary and secondary process sessions in tests.

The separate Clocks direct-level launch does not forward the keys needed to
open level settings. That is application behavior and is not a coordinator
feature request.
