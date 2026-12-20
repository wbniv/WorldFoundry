# Wind Orchard and automatic mesh reuse

**Median engine FPS with moving rotors was 23.36 → 27.58 → 23.54.** Switching 256 posts from separate actors to spatial groups and back reduced draws from 525 to 347 and restored them to 525. Submitted triangles stayed at 26,500. The frozen test favored separate posts. Keep separate posts as the default until the result repeats on target hardware.

[Day](day.png) · [Night](night.png) · [Clock comparison](reuse.csv) · [Complete measurement windows](profile.csv)

## Six consecutive windows per leg

Each row reports engine frames divided by elapsed time for six complete five-second profiler windows after at least 20 seconds of warm-up. The desktop Release player ran at 800 × 450 on Linux in Xvfb on an Intel i7-1185G7. The FPS overlay was enabled. These runs measure engine throughput. Physical display presentation, refresh and process resident memory were not measured. Concurrent builds and rendering jobs varied CPU load. The CSV includes static buffer gauges, which exclude other allocations.

| Scene and setting | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Metronome original | 14.97 | 14.18 | 14.65 | 14.10 | 11.06 | 14.55 |
| Metronome reused | 26.55 | 23.49 | 16.59 | 17.78 | 21.16 | 18.46 |
| Metronome original | 18.44 | 16.33 | 17.37 | 13.97 | 15.34 | 15.48 |
| Frozen separate | 19.48 | 22.53 | 21.08 | 20.55 | 16.67 | 19.92 |
| Frozen grouped | 16.10 | 21.53 | 15.18 | 12.32 | 12.65 | 14.43 |
| Frozen separate | 22.51 | 28.30 | 26.93 | 27.26 | 28.71 | 21.79 |
| Moving separate | 19.51 | 22.78 | 24.57 | 23.15 | 24.26 | 23.57 |
| Moving grouped | 24.16 | 25.56 | 28.87 | 26.89 | 31.71 | 28.26 |
| Moving separate | 23.55 | 22.86 | 27.56 | 19.09 | 23.53 | 25.69 |

Metronome used separate clean loads because asset IDs are assigned at pack time. Camera drift was Off, lighting Day and the wall clock frozen at 10:08:30. The original and rebuilt levels both submitted 82 draws, 11,594 triangles and 2,627,016 upload bytes per frame. The player still binds 146 render objects. The smaller package is the established benefit. The FPS variation alone does not establish a rendering speedup.

Wind Orchard used Still, Day, 256 pinwheels and Gusts. The debug bridge opened the live settings form in one process per sequence. Mailboxes 810 and 820 confirmed mutually exclusive post visibility. The first sequence froze 10:08:30 before the hour lights and revised gust phase were added. The second advanced from 10:08:30 at normal speed with those changes. Compare legs within each sequence. The first rotor's rotation changed during each moving leg. Both layouts coexist in the measurement build, so its total memory cannot be assigned to one layout. Small edge differences between the two stationary layouts affected 404 pixels above the overlay at 800 × 450, with mean channel difference 0.0013 on a 0–255 scale.

## Rebuild verification

Against revision `fe3e01d90`, 15 of the 21 clocks shrank. Summed standalone bytes fell from 216,086,528 to 214,177,792. The original 21-entry comparison bundle is 216,954,880 bytes including its shell and font. Wind Orchard is a separate standalone prototype.

[verify_reuse.py](verify_reuse.py) reads the first mesh field per actor, resolves the packed asset map and compares the room slot and complete model payload for each actor in order. All 2,162 mesh actors retained their bindings. Packed models fell from 2,033 to 1,554. All 21 pairs showed zero differing pixels outside the bottom-right FPS rectangle. The Linux developer player captured frame 12 of an 18-step smoke run at 800 × 450 with `-rate20` and `WF_WALL_CLOCK=2026-12-15T10:08:30+07:00@0`. This checks a single view per level. Run the verifier without arguments for the binary checks alone.

Metronome Forest retained 120 pendulum actors and 144 deformation calls per frame. Its model count fell from 146 to 28. Mailbox observations showed exactly eight green and 52 plain pendulums at 10:08, 59 green before 11:00 and zero after rollover. At 22:08 the night lamps were on. Rebuilding Metronome Forest and Wind Orchard a second time reproduced both standalone files and level sources byte for byte.

## Running Wind Orchard

Build the matching desktop engine and run `bash wflevels/wind_orchard/build.sh` from the repository root. Launch the matching player with `-Lwflevels/wind_orchard-standalone.iff`. Journey, 256 pinwheels, Gusts, Separate and Local are the defaults. The count presets retain earlier placements. The 512 rotors reference one model, the 512 separate posts reference another. The generator also builds the alternative grouped posts in six-by-six grid cells per density tier.

## Mainline integration

The 3D Clocks roster now ends with [Shackleton Shift](../../../wflevels/shackleton_shift_cuckoo_village/README.md) at position 22. Wind Orchard runs as a separate standalone. The 21-clock comparison above remains pinned to the original roster so the storage savings exclude the new village.

The combined [object registry](../../../wfsource/source/oas/objects.mac) keeps Midnight Painters at class 66 and Shackleton at 68. Wind Orchard moved from the experimental slot 68 to 69. These class numbers are independent of menu positions. Use the regenerated standalone and matching engine together. The earlier Wind Orchard standalone resolves its settings to Shackleton in the combined player.

The integrated desktop build regenerated all three levels and packed the 22-entry bundle at 234,897,408 bytes. The exporter removed 97 redundant Mesh Name fields and 97 redundant Model Type fields from Shackleton. Both Shackleton binaries remained byte-identical. Running `verify_reuse.py` again against the merged sources reproduced the actor counts, mesh counts and file sizes in [reuse.csv](reuse.csv). The frame comparisons and FPS windows above come from the original experiment.

The rebuilt Linux player rendered Wind Orchard, Midnight Painters and Shackleton Shift at 1280 × 720. Each load reported zero unbound render actors.
