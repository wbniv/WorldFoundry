# Jolt asset converter

Convert a Jolt ObjectStream rig, animation or physics scene to Jolt binary state on the build host. The tool checks that Jolt can restore the result and consume the entire stream before writing the output. It accepts trusted build inputs. Keep the Jolt version and serialization settings aligned with the target reader.

From the repository root with the vendored Jolt 5.5.0 archive extracted, run

```sh
cmake -S wftools/jolt_assets -B build/jolt-pile/tools -DCMAKE_BUILD_TYPE=Release
cmake --build build/jolt-pile/tools --parallel 4
ctest --test-dir build/jolt-pile/tools --output-on-failure
```

The seven tests use the bundled rig, four poses and two terrain scenes. The tool takes a kind, source and destination. For another rig, use the same command with its own source and output paths.

```sh
assets=engine/vendor/jolt-physics-5.5.0/Assets
tool=build/jolt-pile/tools/wf_jolt_assets
"$tool" rig "$assets/Human.tof" build/jolt-pile/figure.bin
"$tool" animation "$assets/Human/dead_pose1.tof" build/jolt-pile/pose.bin
"$tool" scene "$assets/terrain2.bof" build/jolt-pile/scene.bin
```

Rig preparation follows Jolt's sample loader for parent indices, stabilization and constraint priorities. Placement, collision layers, instance groups and playback belong to the consuming level and runtime. These outputs are intermediate assets. Cross-target loading and IFF integration still need verification. Preserve the vendored LICENSE and Assets/LICENSE when distributing the sample data.

## Make a ragdoll for a level

`figure` writes the JSON rig that a Blender level gives to a [Ragdoll actor](../../docs/level-building.md#ragdolls-2027-01-02): shapes, masses, joint limits, motors and poses. It turns Jolt's Y-up data to World Foundry's Z-up and puts the origin at the root bone. It fails if a pose stretches a bone by more than 1 cm. This made [human.json](../../wflevels/feature_studies/human.json):

```sh
"$tool" figure "$assets/Human.tof" wflevels/feature_studies/human.json "$assets"/Human/dead_pose{1,2,3,4}.tof
```

The file also lists the turn that each pose gives the root, in `roots`. A level applies it by turning the actor.

## Make a ground mesh

`ground scene destination.json reach` writes every collision triangle within `reach` metres of the origin, Z-up, with shared corners merged and the first triangle of each body listed in `bodies`. Simplify it before use; [pile_ground.py](../../wflevels/feature_studies/pile_ground.py) does that for the ragdoll pile.

## Time Jolt on a Chromecast

[device_bench/build.sh](device_bench/build.sh) packs the rig, one pose and Terrain2 into a small app that times boxes and figures on one and three cores. Run it through the device coordinator and capture a frame once it says DONE. It is temporary: uninstall it afterwards. [Results from cast1](../../docs/plans/2027-01-02-jolt-interface.md#what-cast1-can-carry).
