# Spawn templates

Run `wflevels/spawn_study/run.sh` to see the four robots. Rebuild with `wflevels/spawn_study/build.sh` from the project root.

The [original Blender composition](../../docs/plans/2026-12-31-world-foundry-2-card-artwork/spawn-templates.webp) supplies the dimensions and finishes. The director runs eight `spawn-template` calls on the first update. Each plinth gets one instance of Chassis (feet, hands, visor, eyes and antenna) and one shell. The turquoise cage uses open geometry. The other three shells use the same bevels with porcelain, vermilion and brass finishes.

The five template definitions sit outside the room. The compiler warns about their positions because only the runtime instances belong on the stage. The permanent pool holds the shared meshes. The four plinths share a single mesh.

World Foundry uses perspective. The camera, pedestal axes and robot headings compensate for the wider view compared with the orthographic reference. Highlights, floor reflections and the luminous rings use baked vertex colours for this fixed view. The Blender export scene contains the unspawned definitions. Inspect the assembled lineup in the engine.
