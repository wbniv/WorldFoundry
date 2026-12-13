# Clocks AM/PM cue remediation

> **Superseded, 2026-12-13.** Will decided that sky color and time of day already provide the needed clue in these levels: “we don't need any of these remediations cuz color of sky / time of day.” Do not implement the five-level aperture work below. This document preserves the earlier proposal for context only. Tide Harbour's already built dial aperture may remain as an optional live setting; no further cue work is requested. The separate [nighttime paper sky lantern work](../diagnostics/tide-paper-lantern-2026-12-13.md) is the only new level effect from this discussion.

**Date:** 2026-12-13  
**Scope:** the five Clocks levels identified in the [AM/PM audit](../investigations/2026-12-13-am-pm-cue-audit.md).  
**Goal:** at the default settings, a viewer can distinguish a time from the same dial reading twelve hours later at a glance.

## Current state and decision

The audit recorded five gaps. Since it was written, Tide Harbour gained a default-on sun/moon dial aperture. Its [implementation and desktop evidence](../diagnostics/2026-12-13-tide-dial-cue/README.md) cover the hour boundaries, but TV legibility and a same-build performance comparison remain. The other four levels still need a cue.

Use a small, high-contrast sun/moon aperture on each affected dial. Show the sun from **06:00:00 through 17:59:59**, and the moon from **18:00:00 through 05:59:59**, using the level's local wall hour. Keep the symbol visible at default settings and independent of sky, window lights, and numeral choice. A self-lit clock face can help visibility but does not itself identify AM versus PM. Readable 24-hour Arabic numerals do count as a cue under Will's 2026-12-13 decision; runes do not.

Use existing level geometry, visibility mailboxes, and director/timeline logic. This plan requires no engine change. For any new mailbox, first check that it is free in that level's namespace and that the generated level uses the same number.

| Level | Work | Main files | Completion evidence |
|---|---|---|---|
| **Tide Harbour** `tide_harbour` | Finish verification of the already built default-on `dial_day`/`dial_night` aperture. Check visibility at TV viewing distance, including both Roman and Thai numerals and the live Day night indicator setting. Preserve the astronomical sky and avoid a whole-scene night veil. | `wflevels/tide_harbour/parts.py`, `timeline.py`, `forth.py`; [existing plan](2026-11-21-tide-harbour-clock.md) | Default-on 10:08/22:08 and boundary captures on one target device; same-build On/Off FPS windows with fixed camera and other settings. |
| **Dutch Cuckoo Village** `dutch_cuckoo_village` | Place day/night symbols inside the cobalt Stadhuis dial, clear of the hands and 60 ticks. Add independent day/night visibility control using the wall hour already read by the director. Improve night face contrast if the moon or hands cannot be read. | `wflevels/dutch_cuckoo_village/town.py`, `director.py` | Symbols alternate at 06:00/18:00; default 10:08/22:08 captures show which half of day it is. |
| **Cloudgate Gompa** `monastery_village` | Place the aperture on the gate-tower dial and give it visibility cells separate from `DialLit`. Drive those cells from wall time without conditioning them on Window lights. Keep `DialLit` as a legibility aid. | `wflevels/monastery_village/town.py`, `layout.py`, `timeline.py`, `director.py` | Boundary and paired-time captures with Window lights both On and Off; the symbol is legible in each. |
| **Lantern Bridge** `lantern_bridge` | Add the aperture to the gable dial without covering the disc marks or hands. Drive day/night visibility from wall time, independent of the symmetric sky and staggered lamps. Add face lighting only if necessary for night legibility. | `wflevels/lantern_bridge/town.py`, `timeline.py`, `director.py` | Paired-time and boundary captures at the default moving camera position and a held dial view. |
| **Yule Lads’ Cove** `iceland_cuckoo_village` | Add the aperture to the dial for **all** Numerals styles, including default Runes. Keep Arabic `00`–`23`. Replace the current 24-hour Roman rings with one I–XII ring, following the [dial standard](../howto/cuckoo-clock-village/numerals-and-dial.md), and ensure that the aperture remains visible for Roman. | `wflevels/iceland_cuckoo_village/scene.py`, `layout.py`, `timeline.py`, `director.py`, `numerals.py` | Default Runes, Roman, and Arabic each show the correct symbol at the paired times and boundaries; Roman reads I–XII at 720p. |

## Implementation sequence

1. Confirm Tide Harbour's existing evidence and run its remaining device and performance checks. Mark its row complete only when the default cue is readable on the target display.
2. Implement the Dutch and Lantern Bridge apertures with their own sun/moon meshes and two mutually exclusive visibility cells. Keep both symbols in the same dial location so the hand reading and camera framing stay constant across the change.
3. Implement Gompa with cells independent of `DIALLIT_CELL` and the Window lights setting. Verify the Off setting before considering the design complete.
4. Implement Yule with an aperture independent of the Numerals selection. Migrate Roman to I–XII in the same dial pass; size the labels against the existing enlarged dial and check 720p legibility.
5. Rebuild each standalone level, then the Clocks bundle and frozen APK. Check the bundled launch path and defaults rather than relying only on standalone captures. Update the [cue audit](../investigations/2026-12-13-am-pm-cue-audit.md), [Clocks checklist sweep](../investigations/2026-12-13-clocks-checklist-sweep.md), and any affected level plan with the observed evidence.

## Verification matrix

Run the level-side time tests and one real target-device presentation pass per affected level. Use the shared coordinator for Chromecast sessions. Captures and profiles should name the level, local time, Numerals style if applicable, relevant settings, display resolution, APK hash, and device.

| Check | Required observation |
|---|---|
| 05:59:59 → 06:00:00 | Moon changes to sun once; hands continue normally. |
| 17:59:59 → 18:00:00 | Sun changes to moon once; hands continue normally. |
| 10:08 versus 22:08, and 00:00 versus 12:00 | Each pair is distinguishable at a glance at default settings. Test `unambiguous(cue)` across all twelve-hour pairs in the level-side check. |
| Settings and launch | Cue survives the bundled launch path and the normal moving camera. Test applicable Numerals choices, Gompa Window lights Off, and Tide's Day night indicator live toggle. The explicit Tide Off choice hides its cue by design; its default must be On. |
| Image quality | Inspect full-frame 720p and 1080p captures and dial crops. Check at viewing distance that symbols remain distinct at night, do not collide with hands or labels, and do not flicker or depth-fight. |
| Performance | Record FPS over time for each affected level. Compare the new cue On/Off in the same running build when a live setting exists, with camera and other settings fixed and measurement windows recorded. For a cue without a setting, compare matched before/after builds and state that limitation; seek engine permission only if a live switch would require engine work. Preserve normal defaults. |

The [Clocks sweep](../investigations/2026-12-13-clocks-checklist-sweep.md) contains the pre-change cast1 FPS windows (Tide Harbour 57.47, Dutch 47.62, Gompa 29.72, Lantern Bridge 51.14, Yule 48.08 FPS). These are context, not a controlled cue cost comparison. Pay particular attention to Gompa's limited frame-rate headroom. Use [the screensaver checklist](../howto/screensaver-level-checklist.md) for final time, settings, launch, and long-running checks.

## Exit criteria

- All five levels have a recognizable default cue in the Clocks bundle, including Yule's default Runes and Gompa with Window lights Off.
- Level-side checks prove the 06:00 and 18:00 transitions and distinguish every twelve-hour pair; target-device captures confirm practical legibility.
- Each affected level has a recorded FPS window and a documented performance comparison method; no material regression remains unexplained.
- The bundle and APK are rebuilt, launch successfully, and the investigation/checklist statuses and evidence links reflect the finished work.
