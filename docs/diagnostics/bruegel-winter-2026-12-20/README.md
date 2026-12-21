# Winter on the Ice · desktop review

These are 1280 × 720 frames from the Linux development engine under Xvfb. [Capture instructions](../../../wflevels/bruegel_winter/README.md) and [Bruegel’s painting](../../plans/2026-12-20-bruegel-winter-village/bruegel-1565-rmfab-8724.jpg) are available for comparison.

## Still · 10:08:05.500

The dragon banks above the mill. A pair plays on the near ice. The crows, raised plank and feeding birds occupy the opposite bank. The church dial stays clear of the foreground tree.

![Winged dragon banking above a frozen river and a village clock](banking.png)

## Ice · 10:05

The low inspection view shows the skating pairs, sticks, boat, bridge and clock hands.

![Skaters close to the camera below the bridge and church](Ice.png)

## Journey · 10:02

The moving camera approaches the bridge on its way to the tower.

![View from the camera tour](journey.png)

## Still · 22:08

The optional Arabic ring shows the afternoon and evening hours. The dragon has less contrast against the night sky.

![Night lighting with Arabic hour labels and cottage windows](NightArabic.png)

## Verification

The desktop capture tool fixes the wall clock for each shot and compares the actual camera position to the independent Python timeline. The director test samples a full 80-second flight every quarter second in zForth, checks the offscreen reset and verifies that the flock, walkers and skaters keep animating. It also checks the game on the near ice, the bird’s landing, clock jumps, the hourly count and the live switches.

The export contains 121 actors and 38,426 model triangles. The standalone file occupies 23,398,400 bytes in the 23-clock bundle. The scene uses the existing morph deformer and the shared clock settings mechanism. Physical TV playback, performance and remote interaction remain unverified.

All nine [capture poses](summary.json) matched the expected camera position to within 0.002 mm, including the hour, zero cottages and twelve cottages. At 10:08:00 the Still captures with the dragon enabled and disabled differ in 2,141 pixels. Every changed pixel falls within the dragon silhouette’s bounding rectangle from (598, 174) to (704, 243).

The clock, art, bundle and rotation suites passed 113 tests. The schema generation checks passed for all 84 objects. The broader global settings suite passed 157 tests and failed one existing check for Off/On radio buttons in `balconysettings.oas`. That file is unchanged in this worktree.
