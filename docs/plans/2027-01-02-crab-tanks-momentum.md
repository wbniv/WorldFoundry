# Crab Tanks · Riding the beat

**Implemented and deployed · 2 January 2027** · [Level and controls](../../wflevels/crab_tanks/README.md) · [Eight-band design](2026-12-31-crab-tanks.md)

**A sharp rise throws the crab upward.** When the water slows, the crab keeps going. On a short beat the water can fall away while the crab is still climbing. A gentle swell carries it along without a jump.

![Predicted crab and water heights on a sustained note and on a short beat](2027-01-02-crab-tanks-momentum/flight.svg)

The dashed line follows the point where the crab normally floats. Each species keeps its own leg depth. At 30 Hz a full sustained note should give about 19 cm of clearance. After a 100 ms beat the water falls quickly enough to leave about 2 m of daylight. Both start with the same push. The different gaps come from the water movement.

## Model

The [Director](../../wflevels/crab_tanks/director.fth) already smooths each band and converts it to a waterline between 1.20 and 3.90 m. Keep those readings and the light, bubble and pulse timing unchanged. Track a gap above the water and an upward velocity for each of the eight residents.

1. **On the water**, measure the rise Δz since the previous band sample. Only motion faster than 1.5 m/s builds speed. Use the existing clamped simulation step Δt. For a supported crab, update speed to `min(3.1, (v + 3.8 × max(0, Δz − 1.5 × Δt)) / (1 + 2.6 × Δt))`. This limits the push from a one-frame spike.
2. **At takeoff**, compare free travel `s = v × Δt − 6 × Δt^2` with the upward water travel. Leave the surface when speed is at least 0.4 m/s and free travel wins. A falling surface alone cannot launch a resting crab.
3. **In the air**, update the gap by `s − Δz` and subtract `12 × Δt` from speed. These are animation settings in scene units. The velocity cap limits free rise to 40.1 cm, leaving the float point below the 4.50 m rim. Ignore further impulses until contact.
4. **On landing**, clamp the gap and velocity to zero, even if another wave catches the crab early. Apply the gap only to the active rig. Both mesh detail levels share the same flight.

## Controls and verification

- Add **Tanks → Crab momentum**, on by default. Turning it off, disabling **Crab motion** or enabling reduced motion immediately clears all eight flights. Re-enabling on still water must leave the crabs at rest.
- Compare a two-second ramp, a held high note, a short hit, repeated hits and a single active column. Check the actual Director at several frame rates, including 30 and 60 Hz. Verify dry landings, no sink-through and no rejected poses. Capture the fast rise, upward coast and landing in World Foundry.
- Rebuild the standalone and Android screensaver. Freeze one verified release APK. Submit it through the coordinator to Cast1 and Cast2 and verify installation and launch separately. Use a live audio session or the silent Sweep pattern to check motion. Leave the regular build listening to Homeboard and keep the saved screensaver choice.

## Desktop verification · PASS

The three frames below come from the desktop engine. Watch Red on the far left. The second frame catches the crab above the first frame’s waterline while the water is already falling. The other seven bands hold steady.

| Water pushes up | Red coasts upward | Red lands |
|---|---|---|
| ![First tank rising](2027-01-02-crab-tanks-momentum/flight-push.png) | ![Red above the falling surface](2027-01-02-crab-tanks-momentum/flight-coast.png) | ![Red back on the surface](2027-01-02-crab-tanks-momentum/flight-landed.png) |

The [desktop check](../../wflevels/crab_tanks/check.py) sampled Red still climbing at 0.70 m/s with 1.73 m of clearance. All eight pose results succeeded. Landing cleared both height above the water and velocity. Full detail with lighting effects and the comparison with momentum disabled both passed the settled-height checks on every band.

All eight [Director tests](../../tests/test_crab_tanks.py) passed. They cover 20, 30, 60 and 120 Hz, three response settings, a two-second swell, release after a sustained note, a short hit, an early catch and disabling motion in midair. The timing plot above models an exact 100 ms input. The desktop bridge captures verify direction and landing independently of the plot.

## Cast1 and Cast2 · PASS

Look at the yellow tank, third from the left. In both captures the fiddler has lifted clear of the surface. The temporary test used **Sweep**, **Camera drift** and the FPS counter. Only the level bundle differed from the release. The test used silent input so the saved screensaver and Homeboard playback settings could stay untouched.

| Cast1 · J‑294fa1fbd54a | Cast2 · J‑766aa3177cc6 |
|---|---|
| [![Fiddler airborne on Cast1](2027-01-02-crab-tanks-momentum/cast1-sweep.png)](2027-01-02-crab-tanks-momentum/cast1-sweep.png) | [![Fiddler airborne on Cast2](2027-01-02-crab-tanks-momentum/cast2-sweep.png)](2027-01-02-crab-tanks-momentum/cast2-sweep.png) |

After the sweep, the coordinator registered the regular release, installed it on both devices and verified the installed bytes against SHA-256 `1fe323126ea7b599a1aed06604a6cb602720728cd8e3bede802564224616ee55`. Cast1 job J‑f20b0302b076 and Cast2 job J‑26dd9412da25 both launched the release with all eight crabs floating at rest. The final build expects Homeboard audio. These runs did not test a live decoder session.

### Release reinstall · 2 January 2027

The coordinator reinstalled the regular Homeboard release on both TVs and verified the installed APKs against the checksum above. Both launch captures showed all eight tanks at rest.

| Device | Reinstall | Launch check |
|---|---|---|
| Cast1 | J‑e7c6af7923eb | Passed the 12-second check. |
| Cast2 | J‑7f4e8ace87f5 | Homeboard’s music screen took focus during the 12-second check. A separate 3-second check (J‑03dad1e3fbb6) passed with the same APK. |

The shorter check confirms startup on Cast2. Sustained foreground playback with live Homeboard audio remains unverified. To see the jump after a direct launch, select **Test pattern → Sweep**, then restore **Homeboard** for playback.
