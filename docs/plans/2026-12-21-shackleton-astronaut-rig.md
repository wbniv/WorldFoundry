# Shackleton Shift · A second POSE rig

**Implemented on desktop · 21 December 2026** · [50E · Terminator](../investigations/2026-12-21-shackleton-clock.html#50E) · [Village design](2026-12-20-shackleton-shift-cuckoo-village.md) · [Rigging guide](../howto/pose-rigging.md) · [Animation system](2026-12-21-unified-animation.md)

![50E in the desktop player](../diagnostics/shackleton-50e-2026-12-21/Dial.png)

![West astronaut at foot contact](../diagnostics/shackleton-50e-2026-12-21/Stride.png)

[Mid-swing](../diagnostics/shackleton-50e-2026-12-21/Profile.png) · [Helmet view](../diagnostics/shackleton-50e-2026-12-21/Helmet.png) · [Overhead](../diagnostics/shackleton-50e-2026-12-21/Overhead.png) · [Full approach](../diagnostics/shackleton-50e-2026-12-21/FullFront.png)

The [level](../../wflevels/shackleton_shift_cuckoo_village/README.md) now defaults to Terminator. Both walkers share one 15-joint mesh. [eva.py](../../wflevels/shackleton_shift_cuckoo_village/eva.py) generates 53 weight transfers along each crossing followed by nine pivot steps. Each suit rewrites all 45 pose values at mailboxes 700–744 before submission. Mailboxes 800 and 801 report suit status, and 802 reports the disk morph at 750–759.

At 30 Hz over the full 360-second repeat, the interpreter test sampled 10,801 timestamps including both endpoints. Reconstructing the soles from the submitted rotations gave 3.84 mm maximum planted drift, under 0.001 mm penetration and 101 mm minimum mid-swing clearance. These are calculated joint positions. Physical-device playback and the timed performance comparisons below remain open.

## Original design brief

Replace the rigid walk directly. From the clock, viewers should see the visor lead each crossing, a planted boot take the weight and the other knee swing forward. At each end the astronaut slows, turns in short steps and pushes off again.

![Current clock approach before the rig change](../diagnostics/shackleton-shift-2026-12-20/FullFront.png)

## 1 · Establish the frame

[crew()](../../wflevels/shackleton_shift_cuckoo_village/scene.py) originally built two suits with fixed arms and four independent legs. The [director](../../wflevels/shackleton_shift_cuckoo_village/director.py) originally reconstructed hip locations and drove leg B rotation about Y. The visor and toes point −Y, the backpack +Y and up is +Z. A Y hinge would swing a hanging boot across X. This is a likely explanation for the reported walk. Retire that path with the replacement.

Before keying a gait, pulse each aligned hip by −0.05 turns about X. Measure the exported ankle moving forward along −Y with no lateral travel. At headings 0, +0.25, 0.5 and −0.25 verify −Y, +X, +Y and −X respectively. Check toes, pack and visor from three views. Save the signed tests even if the model is later reoriented.

![Current mesh wireframes with proposed hip, knee and ankle pivots](2026-12-21-shackleton-astronaut-rig/bind.svg)

Grey edges come from the current suit and legs in crew(). Coloured lines propose pivots. The profile shows the −X hinge pulse in amber. Only the near leg is traced in profile.

## 2 · Author one suit and instance it twice

Use the current proportions and colours. Keep the hip pivots near X = ±0.20 and Z = 0.82. Split the current solid limbs at visible suit cuffs. Align bind frames to model axes. Give the helmet shell and visor to the helmet bone and the pack to the chest. Weight rigid panels to one bone and blend cloth around elbows and knees. Move the ground shadow out of the bobbing suit.

```text
pelvis
├── chest
│   ├── helmet
│   ├── upper arm L → forearm L → glove L
│   └── upper arm R → forearm R → glove R
├── thigh L → shin L → boot L
└── thigh R → shin R → boot R
```

15 bones × 3 turns = 45 cells. Export one shared bind mesh. Generate indices from joint_order, audit free mailboxes and submit independent skin-only kind 8 blocks for Suit0 and Suit1. Assert zero status for each. Remove Leg00, Leg01, Leg10 and Leg11 and their transform writes. Regenerate actor references and bounds. Use the existing POSE runtime.

## 3 · Choreograph the crossing

![Side view of four proposed poses from contact to the next step](2026-12-21-shackleton-astronaut-rig/stride.svg)

The walker travels right in this schematic. Each panel follows the same turquoise ground mark. Amber advances while the opposite arm comes forward. Reverse the colours for the next half-cycle. These are design poses, pending runtime verification.

| Moment | Body | Boots |
|---|---|---|
| Contact | Chest settles over the leading foot | Cache or derive the contact point from the route |
| Support | Shoulder opposite the advancing leg swings forward | Solve thigh and shin to the planted ankle, knee forward |
| Pass | Actor Z rises slightly, helmet stays level | Lift the trailing toe, clear the ground and level the sole before landing |
| Return | Ease heading through short pivot steps | Alternate support and replant before accelerating |

Keep Y = 3 and X ranges −40 to −14 and +14 to +40. Preserve 72 and 90 second periods and the second walker’s quarter-cycle offset. Derive step phase from distance since the last reversal, using the route tangent for facing. Derive contact targets from absolute time so seeks and midnight reconstruct the pose. Limit reach before solving the two-link knee. Counter-rotate the ankle in stance. Keep the actor heading out of the joint data.

Keep EVA crew on by default. Off parks both walkers at their home marks with a neutral pose. Preserve the airlock, machinery and clock cues. Leave the former walk out of the settings.

## 4 · Acceptance and evidence

- Extend [the host tests](../../tests/test_shackleton_shift.py) with captured deform-block submissions, correct counts, independent actors, empty stack, neutral reset and deterministic repeated timestamps. Verify parent motion, unrelated parts and exported weight ownership.
- Sample both routes every 1/30 second for 360 seconds, their common repeat. Proposed limits are 2 cm horizontal drift per planted interval, 1 cm maximum ground penetration and 3 cm toe clearance at mid-swing. Test clock wrap, reversal and pause separately.
- Capture front, profile and overhead clips, then the tour on desktop and each Cast through the coordinator. Watch at least 100 seconds per run, including both turnarounds and an hourly opening. Record FPS over time. For isolated cost, add a live pose switch with identical travel, camera and settings. Measure neutral, animated and neutral again for 90 seconds each after warmup.
- Track the reported bottom-edge corruption on both Cast devices and front-door flicker separately. Recheck the opening view beyond the first few seconds. A passing gait test cannot close either rendering issue.
