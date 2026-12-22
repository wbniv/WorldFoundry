# Phase 2 · Update levels with Phong

[Study, priorities and per-model evidence](2026-12-22-phong.html#phase2)

[Phase 1](2026-12-22-phong.html#phase1) now has both rows in the rebuilt game. Prioritize rigid objects with confirmed static draws. Defer deforming meshes until their normals follow the deformation. Record the draw path and available CPU and GPU counters alongside FPS. The [Cast1 release measurements](2026-12-22-phong.html#cast1) found negligible static cost at spawn and 5.43% more CPU time for streaming. Repeat at close range for large subjects. The [desktop Debug results](2026-12-22-phong.html#cost) varied substantially. Complete A trials before B. Hold and Control entries stay unchanged. Check off each trial once matched captures and FPS results support an adoption or rejection decision. The appendix is separate from the release queue.

### Clocks

- [ ] **A** [Minute Machine](2026-12-22-phong.html#minute_machine) · Marble and bell. Roll the marble past the frame. Preserve the bell lip and the stair edges.
- [ ] **B** [Tide Harbour](2026-12-22-phong.html#tide_harbour) · Paper lanterns and krathong bowls. Watch the nearest float turn. Keep the temple trim sharp and distant foliage unchanged.
- [ ] **B** [Train Loops](2026-12-22-phong.html#train_loops) · Hour engine, express and station trees. Inspect round boiler and wheel faces on the closest pass. Split wheel rims from caps.
- [ ] **A** [Bamboo Tipper and Pond](2026-12-22-phong.html#bamboo_tipper_pond) · Bamboo grove, supports and koi. Start with the stem walls. Keep nodes, cut ends and the night lamp separate.
- [ ] **A** [Triple-axis Tourbillon](2026-12-22-phong.html#triple_axis_tourbillon) · Balance wheels, outer cage and pedestal. Track moving bands of light around curved rails. Mask teeth and planar ends.
- [ ] **B** [Cuckoo Village](2026-12-22-phong.html#cuckoo_village) · Tower figures and rounded case trim. Use the hourly procession. Preserve the chalet joinery and dial.
- [ ] **A** [Moon Lantern](2026-12-22-phong.html#moon_lantern) · Dial rails and lit lantern parts. Follow the gold rail through a quarter turn. Exclude luminous paper and markings.
- [ ] **B** [Metronome Forest](2026-12-22-phong.html#metronome_forest) · Plain and green pendulum assemblies. Inspect the round weights in motion. Keep flat housings and night lights.
- [ ] **A** [Lighthouse](2026-12-22-phong.html#lighthouse) · Tower shaft and window surrounds. Inspect the taper during an orbit. Retain sharp sills and irregular rocks.
- **Hold** [Anamorphic Shards](2026-12-22-phong.html#anamorphic_shards) · Shard planes and overlays. No qualifying bends. Smoothing would work against the intended planes.
- [ ] **A** [Hour Tree](2026-12-22-phong.html#hour_tree) · Trunk and branch sides. Test the nearest fork. Preserve bark ridges and leaf cards.
- [ ] **A** [The Corolla Gauge](2026-12-22-phong.html#corolla_gauge) · Pistil, stamens and curved petals. Try the centre first. Keep a crease along each folded petal.
- [ ] **B** [Dutch Cuckoo Village](2026-12-22-phong.html#dutch_cuckoo_village) · Queue figures, flower cups and tower figures. Test the closest faces and tulips. Leave gables and quays angular.
- [ ] **B** [Mirror and Haze](2026-12-22-phong.html#mirror_haze) · Instrument and three mirror rims. Treat curved frames independently of the mirror planes and gauze.
- [ ] **A** [Globe in a 24-hour Sun Ring](2026-12-22-phong.html#globe_sun_ring) · Earth. Check the terminator and longitude seam in rotation. The ring and its lettering are prelit.
- **Hold** [Lava lamp](2026-12-22-phong.html#lava_lamp) · Liquid and glass. All prelit. Revisit only with a lighting design for the moving liquid.
- [ ] **A** [Cloudgate Gompa](2026-12-22-phong.html#monastery_village) · Prayer wheels and yak heads. Start on rotating barrels. Protect engraved bands, end caps and horns.
- [ ] **A** [Lantern Bridge](2026-12-22-phong.html#lantern_bridge) · Red lanterns, willow trunks, carp and bridge arch. Compare the three measured surfaces first. Protect collars, fins, arch joints and the prelit night shell.
- [ ] **B** [Yule Lads' Cove](2026-12-22-phong.html#iceland_cuckoo_village) · Lads 8 and 5, rounded props. Inspect caps and faces on the nearest entrance. Preserve the broken ridge.
- [ ] **B** [Pier Boogie](2026-12-22-phong.html#mondriaan_cuckoo_village) · Keepers 0, 1 and 3. Try rounded heads only. Retain the rectangular architecture and painted planes.
- [ ] **B** [The Midnight Painters](2026-12-22-phong.html#midnight_painters) · Harvest groups and painters. Try round produce and heads during close passes. Preserve brush strokes and angular scenery.
- [ ] **A** [Shackleton Shift](2026-12-22-phong.html#shackleton_shift_cuckoo_village) · Suit helmet, habitat shells and tool barrels. Inspect visor and pressure vessels at clock approach. Preserve seals, doors and panel joints.
- [ ] **B** [Winter on the Ice](2026-12-22-phong.html#bruegel_winter) · Tree trunks and shrubs. Assess the nearest winter branches. Retain intentional painted facets in the ice and banks.
- [ ] **B** [Færy Garden](2026-12-22-phong.html#faery_garden) · Wreath, crowns and rounded stems. Separate the curved support from leaves. Check the glow with local lighting enabled.
- [ ] **B** [Under the Beech](2026-12-22-phong.html#gnome_cuckoo_village) · Poles, rods, rounded hats and lantern frames. Inspect close dwellings in Standard first. Preserve the Watercolor look and cut wood ends.

### Aquarium

- [ ] **A** [Clownfish & Sea Anemone](2026-12-22-phong.html#aquarium) · Clownfish body and anemone tentacles. Start on the visible flank. Track tentacle bends through a full cycle. Exclude the hull.
- [ ] **B** [Blue Shrimp](2026-12-22-phong.html#aquarium_blue_shrimp) · Shrimp body and rounded moss patches. Keep shell segments separate. Leave thin plant sheets and hulls alone.
- [ ] **A** [Calm Betta](2026-12-22-phong.html#aquarium_betta) · Body. Follow a turn. Preserve the thin, translucent fin boundaries.
- [ ] **A** [Jellyfish](2026-12-22-phong.html#aquarium_jellyfish) · Bell, full jelly and arms. Inspect the contracting bell against a dark background. Keep opacity and draw order fixed.
- [ ] **B** [Lionfish](2026-12-22-phong.html#aquarium_lionfish) · Lionfish torso. Separate the body from stiff spines and transparent fins.
- [ ] **A** [Planted Tank](2026-12-22-phong.html#aquarium_plants) · Male and female seahorse bodies. Check the neck and curled tail. Share the fix with Seahorse Grid.
- [ ] **A** [Asian Arowana](2026-12-22-phong.html#aquarium_arowana) · Body and barbels. Check the long flank under a moving light. Keep scale texture and fin joins.
- **Hold** [Tiger Barbs](2026-12-22-phong.html#aquarium_tiger_barbs) · Refined barb body. The fish is prelit. Four qualifying tank edges do not justify a fish conversion.
- [ ] **B** [Gulf of Thailand Reef](2026-12-22-phong.html#aquarium_thai_reef) · Nudibranch, humbug and flowerpot coral. Test rounded living surfaces. Exclude prelit reef walls and rock colliders.
- [ ] **B** [Gulf of Thailand Reef - Anime](2026-12-22-phong.html#aquarium_thai_reef_anime) · Humbug, boxfish and coral. Use smooth normals for a cel comparison. Keep final banding under separate review.
- [ ] **B** [Sea Stars](2026-12-22-phong.html#aquarium_sea_stars) · Linckia and Fromia arms. Follow bending arms. Keep rock facets and the sand out of the comparison.
- **Hold** [Discus](2026-12-22-phong.html#aquarium_discus) · Discus flanks. Both packed fish entries are prelit. A lighting conversion needs separate colour review.
- **Hold** [Crabs](2026-12-22-phong.html#crabs) · Blue and spider crab carapaces. All prelit. A later lit shell trial must preserve the painted markings and articulated joints.
- [ ] **A** [Seahorse Grid](2026-12-22-phong.html#seahorse_grid) · Shared seahorse bodies. Reuse the Planted Tank normals. Check near and distant instances and the tail pose.

### Advent

- **Hold** [24 Buildings](2026-12-22-phong.html#advent_24_buildings) · Snow and rounded decorations. Both application and screensaver are prelit. Preserve baked illumination.

### Main disc and SMB

- [ ] **B** [World 1-1](2026-12-22-phong.html#smb_w1_1) · Goomba, green shell and pole. Test rounded enemies in motion. Keep blocks and caps flat.
- [ ] **B** [World 1-2](2026-12-22-phong.html#smb_w1_2) · Goomba, shells and piranha. Reuse the first world treatment. Check the plant head separately.
- [ ] **B** [World 1-3](2026-12-22-phong.html#smb_w1_3) · Paratroopa, Goomba and green shell. Preserve wing roots and platform edges.
- [ ] **B** [World 1-4](2026-12-22-phong.html#smb_w1_4) · Green shell and player. Reuse shared curved parts only. Protect castle planes.
- [ ] **B** [Snowgoons](2026-12-22-phong.html#snowgoons) · Snowgoon and trees 02 and 03. Try snowballs before foliage. Maintain the angular house.
- [ ] **B** [Q*bert practice](2026-12-22-phong.html#qbert_practice) · Coily, Ugg, Slick and Sam. Test round bodies in motion. Preserve the stepped playfield.
- [ ] **A** [Marble Madness 3D (Astra)](2026-12-22-phong.html#marble-madness-3d-astra) · Marble. Check the rolling sphere against a fixed ramp. Keep all playfield edges.
- **Control** [World Foundry baseline](2026-12-22-phong.html#baseline) · Eight matched pairs of Utah teapots after Phase 1. Repeat after every change to shared lighting.

### Additional standalone builds and test fixtures

- [ ] **B** [aquarium idle](2026-12-22-phong.html#aquarium_idle) · Clownfish body. Reuse visible body normals only.
- **Hold** [balcony window](2026-12-22-phong.html#balcony_window) · Wall context. Exclude the player proxy. No clear curved focal surface.
- [ ] **B** [condo 639 640](2026-12-22-phong.html#condo_639_640) · Air conditioner drain and line sets. Try cylindrical pipe sides. Preserve fittings and walls.
- [ ] **B** [condo 639 640 touch](2026-12-22-phong.html#condo_639_640_touch) · Shared drain and line sets. Reuse the condo pipe treatment.
- [ ] **B** [condo 639 640 tour](2026-12-22-phong.html#condo_639_640_tour) · Shared drain and line sets. Check close camera passes.
- [ ] **B** [dome](2026-12-22-phong.html#dome) · Curved band templates. Keep diagram boundaries sharp.
- [ ] **B** [filelight](2026-12-22-phong.html#filelight) · Ring and disk templates. Limit smoothing to curved sidewalls.
- **Hold** [filesys](2026-12-22-phong.html#filesys) · File and directory templates. Keep boxes flat. Exclude the player proxy.
- [ ] **A** [marble-madness](2026-12-22-phong.html#marble-madness) · Sphere. Use the same rolling sphere test.
- [ ] **A** [marble-madness-2](2026-12-22-phong.html#marble-madness-2) · Sphere. Check against the second ramp set.
- [ ] **B** [mexican cuckoo village](2026-12-22-phong.html#mexican_cuckoo_village) · Fountain. Try the circular bowl. Keep the lookout angular.
- **Hold** [mm practice](2026-12-22-phong.html#mm_practice) · Ramp. Flat control.
- **Hold** [mm practice blender](2026-12-22-phong.html#mm_practice_blender) · Ramp. Flat control.
- **Hold** [mm practice blender rt](2026-12-22-phong.html#mm_practice_blender_rt) · Ramp. Flat control.
- [ ] **B** [moon site01](2026-12-22-phong.html#moon_site01) · Earth, lander and lunar cruiser. Start with Earth. Keep the terrain faceted.
- **Hold** [pilot demo](2026-12-22-phong.html#pilot_demo) · Floor. No qualifying bends.
- **Hold** [planted tank screensaver](2026-12-22-phong.html#planted_tank_screensaver) · Tank shell. Separate older asset with no qualifying bends.
- [ ] **B** [snowgoons-blender](2026-12-22-phong.html#snowgoons-blender) · Trees 02 and 03. Compare against Snowgoons.
- **Hold** [style flat anime](2026-12-22-phong.html#style_flat_anime) · Flat reef. Keep the flat control.
- **Hold** [style flat realistic](2026-12-22-phong.html#style_flat_realistic) · Flat reef. Keep the flat control.
- [ ] **B** [style geom anime](2026-12-22-phong.html#style_geom_anime) · Reef shell. Compare normals before cel banding.
- [ ] **B** [style geom realistic](2026-12-22-phong.html#style_geom_realistic) · Reef shell. Check the shell under diffuse lighting.
- **Hold** [teleport regression](2026-12-22-phong.html#teleport_regression) · Red balls. Preserve the regression fixture.
- **Hold** [treemap](2026-12-22-phong.html#treemap) · Box templates. Preserve planar walls.
- **Hold** [unloaded actor regression](2026-12-22-phong.html#unloaded_actor_regression) · Red balls. Preserve the regression fixture.
- [ ] **B** [wind orchard](2026-12-22-phong.html#wind_orchard) · Dial and plinth. Test curved sides without changing shared actor geometry.
- [ ] **B** [yak gait study](2026-12-22-phong.html#yak_gait_study) · Caravan yak torso and legs. Validate deforming normals before Gompa adoption.
