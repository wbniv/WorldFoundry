// Verified against the compiled Three pines director when staging the player.
const pineCode = `: pine! 13 write-actor-mailbox ;
: resize
  dup INDEXOF_X_SCALE pine!
  dup INDEXOF_Y_SCALE pine!
      INDEXOF_Z_SCALE pine! ;`;

// Category, title, copy, media filename, artwork type, description and optional study IDs. See the Dec 18 inventory
// under docs/investigations and the December plans named below.
const features = [
  ['Editor','Real-time collaboration','Build the same level together. Move a platform while a teammate adds a light and see both changes in the scene.', "shared-documents.svg", "Diagram", "A moved block and a new light from two edits appear together."],
  // Scenes illustrate capabilities. Count each upgrade once across levels.
  ['Graphics','Impasto shading','Give painted surfaces raised brushstrokes. A relief map tells the shader where moving light should catch the paint.', "impasto-shading.webp", "Engine capture", "Light catches the ridges of gold and vermilion paint around the sun.", "study_tide"],
  ['Graphics','Particle effects','Send snow drifting across Cloudgate Gompa. Eight groups of 70 flakes fall at different speeds, sway and drift downwind.', "particle-effects.webp", "Engine capture", "Snow falls between the prayer flags and the illuminated clock tower in Cloudgate Gompa.", "study_flurry"],
  ['Settings','Time of day','Preview any hour in Clocks without changing the device clock. Try sunset at Walden Pond.', "time-of-day.webp", "Capture", "Walden’s clock at noon.", "study_ferry"],
  ['Graphics','Light filtering','Skip lamps beyond the reach of each piece of scenery. This optional setting was tested along the paths of Færy Garden.', "light-filtering.webp", "Engine capture", "The path through Færy Garden passes houses with individual porch lights.", "study_avenue"],
  ['Graphics','Translucent materials','See through layers of glass and the bodies of Blue Jelly shrimp with material opacity and compositing.', "aquarium_blue_shrimp.webp", "Engine capture", "The tank floor shows through the blue shrimp.", "study_glasswing"],
  ['Settings','Live level settings','Choose a palette in Kinetic bloom and watch the petals change color while the flower keeps spinning.', "live-level-settings.webp", "Capture", "Six live palette choices beside the spinning flower in Kinetic bloom.", "study_bloom"],
  ['Settings','Phone controller','Scan the QR code on your TV to open the controls in your phone’s browser over Wi-Fi. Adjust level settings and apply them on the TV.', "phone-controller.webp", "Engine capture", "The TV confirms that the phone is connected and hands over the settings controls.", "study_beacon"],
  ['Graphics','Mipmapping','Keep distant textures steady as the camera moves. Try toggling mipmapping while looking across the rooftops of Cloudgate Gompa.', "mipmapping.webp", "Engine capture", "Mipmaps smooth the distant terraces of Cloudgate Gompa at night.", "study_loom"],
  ["Platforms", "Browser player", "Play a level in your browser with the keyboard or the on-screen joystick. Switch to fullscreen or open the camera controls.", "browser_player.webp", "Engine capture", "Moon · Site 01 running in WebGL with the joystick, fullscreen, menu, camera and action controls.", "study_courier"],
  ['Editor','Shared selections','See what teammates have selected and where they’re looking as they edit.', "coedit.webp", "Capture", "A second session in the same Snowgoons world."],
  ['Engine','Jolt Physics','Fire a ball into nine stacked cubes. The browser runs Jolt to calculate each impact and World Foundry draws the results.', "jolt-physics.webp", "Engine capture", "A red ball knocks ivory, jade and brass cubes out of a three-by-three stack.", "study_striker"],
  ['Engine','Ragdolls','Drop up to 160 jointed figures into a yard. Jolt moves every limb, and each figure is a single actor with a bending mesh.', "ragdolls.webp", "Engine capture", "Figures in bright clothes tumble into a heap between long tables in a ruined yard.", "study_ragdoll_pile"],
  ['Tools','Blender round trip','Export a level from Blender and bring it back to continue editing.', "blender_round_trip.webp", "Illustration", "The same lighthouse moves from wireframe to shaded form and back. Editable drawing."],
  ['Scripting','Live script changes','Swap a script through the debug bridge and try the next iteration without restarting the level.', "live-script-changes.svg", "Diagram", "A live script edit changes the next segment of an actor’s path."],
  // December 19–30 material shaders, lighting, batching and deployment plans
  ['Graphics','Cel shading','Give selected materials distinct bands of light and shade while the rest of the scene keeps its own lighting.', "cel-shading.webp", "Engine capture", "The yellow boxfish above the reef has distinct bands of light and shade.", "study_dragon"],
  ['Graphics','Watercolor wash','Adjust the strength of the painted wash in Under the Beech as the scene runs.', "watercolor-wash.webp", "Engine capture", "Watercolour softens the trees and rooftops around the clock in Under the Beech.", "study_rain"],
  ['Graphics','Phong highlights','Use smooth lighting across a curved surface to bring out its shape.', "phong-highlights.webp", "Engine capture", "The Baseline teapots show smooth lighting across curved surfaces.", "study_pearl"],
  ['Graphics','Brushed metal','Choose round or stretched highlights for different groups of parts in the tourbillon.', "brushed-metal.webp", "Engine capture", "Brushed metal catches directional light along the three cages of the tourbillon.", "study_cymbals"],
  ['Graphics','Local lamps','Place a lamp in the scene and set how far its light reaches and how wide the beam spreads.', "local-lamps.webp", "Engine capture", "A narrow spotlight picks out part of the tourbillon.", "study_firefly"],
  ['Graphics','Strip lights','Give a lamp length to draw long reflections on metal and painted surfaces.', "strip-lights.webp", "Engine capture", "The strip lamp stretches the highlight across the tourbillon rings.", "study_garage"],
  ['Graphics','Calculated shadows','Use rings, discs, spheres or capsules to block light between a lamp and a surface.', "calculated-shadows.webp", "Engine capture", "A moving sphere and three hoops cast dark shadows on a citrus soda sign.", "study_saturn"],
  ['Engine','Static mesh culling','Skip hidden groups of static geometry when drawing a scene.', "static-mesh-culling.webp", "Engine capture", "The camera passes a small part of the village along the Færy Garden route.", "study_canyon"],
  ['Engine','Static mesh batching','At runtime, the OpenGL renderer groups visible triangles from compatible meshes into fewer draw calls.', "static-mesh-batching.webp", "Engine capture", "Repeated houses and flower beds line the river in Færy Garden.", "study_scales"],
  ['Platforms','4K support','On Android TV, use a 3840 × 2160 output surface when the display is in 4K mode. The 3D scene can render at a lower resolution.', "4k-support.svg", "Icon", "4K Ultra HD"],
  ['Platforms','Automatic TV resolution','Chromecast scenes on Auto start at 800 × 450 to reduce the work per frame.', "automatic-tv-resolution.svg", "Diagram", "An 800 × 450 scene scales up to fill the TV screen."],
  ['Settings','Level picker','Choose a level without leaving the app. Browse Clocks and Aquarium with the same TV remote controls.', "tv_picker.webp", "Capture", "Clocks navigation beside the selected clock preview."],
  ['Tools','Release checks','Run automated checks on release builds, including every release APK built through Gradle.', "release-checks.svg", "Diagram", "A release package is checked for a signature, alignment and required assets."],
  ['Tools','Containerized Android builds','Build APKs with the Android tools inside a container for a consistent build environment.', "containerized-android-builds.svg", "Diagram", "The Android robot inside an open container with an APK output."],
  ['Engine','Explicit engine limits','Get a named error when a checked engine limit is exceeded, even in a release build.', "explicit-engine-limits.svg", "Diagram", "An extra actor crosses the end of an occupied row of slots."],
  // Engine and scripting sections of the inventory
  ['Graphics','Ambient light from Blender','Set ambient light in Blender to bring out detail on the shaded side of objects. World Foundry carries that fill into the level.', "ambient-light-from-blender.webp", "Engine capture", "Ambient light fills the shadowed side of the clownfish in Idle Aquarium.", "study_hollow"],
  ['Graphics','Key lighting','Bring out the shape of older scenes such as Snowgoons with directional light.', "key-lighting.webp", "Engine capture", "Directional lighting brings out the edges of the blocks and cabin in Snowgoons.", "study_basalt"],
  ['Graphics','Backface culling','Skip back-facing triangles on single-sided meshes. The arrows show which way each face points.', "backface-culling.webp", "Engine capture", "The practice pyramid with backface culling enabled.", "study_fan"],
  // docs/plans/2026-12-21-unified-animation.md and docs/howto/pose-rigging.md
  ['Graphics','Skeletal rigging','Rig a mesh in Blender and animate its weighted joints from zForth. Combine bones, shape keys and procedural waves in one pose.', "skeletal-rigging.webp", "Engine capture", "A spotted ray bends its wings and curls its tail in the desktop player.", "pose_ray"],
  // docs/howto/audio-reactive-screensavers.md
  ['Engine','Audio-reactive screensavers','Drive motion and lighting with frequency bands from the music playing in Homeboard, or on this site. In Crab Tanks, each band lifts a different crab.', "audio-reactive.webp", "Engine capture", "Eight crabs float on illuminated columns of water at different heights during playback.", "study_reeds"],
  ['Graphics','Deformed surfaces','Update face normals as geometry changes so lighting follows the new shape.', "deformed-surfaces.webp", "Engine capture", "Jellyfish bells flex as they swim. The engine updates the face normals with each deformation.", "study_drum"],
  ["Engine", "Per-object scale", "Drag the slider to resize the center pine. All three share one mesh. Only actor 13 receives the scale writes.", "per-object-scale.webp", "Engine capture", "The center pine changes size between two fixed copies of the same mesh.", "scalecard"],
  ['Engine','Frame stepping','Pause the game and step forward one frame at a time to inspect a collision or animation.', "frame-stepping.webp", "Engine capture", "A single frame of the player landing on an enemy above the treetops.", "study_impact"],
  ['Engine','Embedded rendering','Combine a live 3D view with a host interface. Moon pairs the lunar surface with a map. Face to face shows two characters looking at each other.', "embedded-rendering.webp", "Engine capture", "Moon Site 01 with the landing site and overview map visible during the countdown.", "study_pair", "study_depth"],
  ['Engine','Live object changes','Move an actor in wf-edit and see the change in the running level. Add or remove actors without restarting.', "live-object-changes.webp", "Capture", "The live Snowgoons view in wf-edit with the selected platform and its editable position fields."],
  ['Engine','Texture memory','Release the CPU copy once a texture reaches graphics memory.', "texture-memory.svg", "Diagram", "After upload, the CPU slot is empty and the GPU keeps the patterned texture."],
  ['Engine','Resource diagnostics','Track object lifetimes, allocations and resources when investigating leaks.', "resource-diagnostics.svg", "Diagram", "The gnome’s lifetime ends while its texture remains live beyond the dotted line."],
  ['Engine','Memory checks','Catch memory overruns in debug builds.', "memory-checks.svg", "Diagram", "The first overrun crosses a buffer boundary into its guard."],
  ['Engine','Level memory budgets','Set memory allocations per level and override video memory size from the command line.', "level-memory-budgets.svg", "Diagram", "An override changes the video allocation without changing the other pool."],
  ['Engine','Packed audio','Load audio directly from the compiled IFF file so sound travels with the level.', "packed-audio.svg", "Diagram", "A sound waveform and a scene travel together in one level file."],
  ['Engine','Sound banks','Trigger effects from a level’s own sound bank without requiring Lua.', "sound-banks.svg", "Diagram", "Two different triggers select two different sound effects."],
  // Each excerpt copies mailbox 100 to 101. The WAT excerpt uses host imports.
  ['Languages','Forth','Read and write game state with stack operations. Choose zForth, Ficl, Atlast, embed, libforth or pForth.', "forth.svg", "Diagram", "The value is below the destination index on the Forth stack."],
  ['Languages','Lua 5.4','Give each actor its own environment so scripts can use the same variable names without sharing state.', "lua-5-4.svg", "Diagram", "The same local name in two different actor environments."],
  ['Languages','PILOT','Use short, line-oriented commands to wait for input, test a response and branch to the next action.', "pilot.svg", "Diagram", "Matching a response follows the success branch. A miss returns to the prompt."],
  ['Languages','Fennel','Write game logic in a Lisp dialect that compiles to Lua and shares its mailbox functions.', "fennel.svg", "Diagram", "A nested expression compiles into a Lua call."],
  ['Languages','JavaScript','Control actors with JavaScript. QuickJS supports generators for multi-step actions. JerryScript runs compact per-frame scripts.', "javascript.svg", "Diagram", "A QuickJS generator yields and resumes on another update."],
  ['Languages','Wren','Organize behavior into classes and use fibers to pause and resume an action across frames.', "wren.svg", "Diagram", "The active fiber passes control to a second fiber and later resumes."],
  ['Languages','WebAssembly','Compile actor logic to a module. WAMR connects it to the game through imported mailbox functions.', "webassembly.svg", "Diagram", "A module reaches the host through imported read and write functions."],
  ['Scripting','neural-forth','Use fuzzy logic and train neural networks in zForth. One example weighs health and distance to decide how strongly a character should flee.', "neural-forth.svg", "Diagram", "Overlapping fuzzy distance sets feed the low-health flee rule."],
  ['Scripting','Math words','Use trigonometry, powers, logarithms and rounding directly in Forth scripts.', "math-words.svg", "Diagram", "A rotating unit vector projects to the matching sample of a sine wave."],
  ['Scripting','Per-script language','Declare the language alongside each script so the engine can choose the right interpreter.', "per-script-language.svg", "Diagram", "Each script selects its own language handler."],
  ['Scripting','Lua debugger','Step through Lua code remotely while inspecting the running game.', "lua-debugger.svg", "Diagram", "A breakpoint pauses execution while the current value is inspected."],
  ['Scripting','Remote input','Send input through the debug bridge to reproduce a sequence of controls.', "remote-input.svg", "Diagram", "Holding right and pressing up produces a right-angle path."],
  ['Scripting','Mailbox writes','Change a live value from a connected debugging tool.', "mailbox-writes.svg", "Diagram", "A mailbox write changes the state of a door."],
  ['Scripting','Actor mailboxes','Read another actor’s values directly with read-actor-mailbox.', "actor-mailboxes.svg", "Diagram", "An actor requests a mailbox from another actor, which returns a value."],
  ['Scripting','Collision reports','Respond to contacts using collision values recorded for each actor.', "collision-reports.svg", "Diagram", "Two actors touch at a shared contact point."],
  ['Scripting','Spawn templates','Spawn five characters from templates, then reuse one glowing badge template on every plinth.', "spawn-templates.webp", "Engine capture", "A gnome, a dragon, Pepe, a chameleon and a lemur stand on illuminated plinths.", "study_hatchery"],
  ['Scripting','Display dimensions','Read the screen shape from a script and adapt the layout.', "display-dimensions.svg", "Diagram", "One control stays pinned to the bottom right as screen dimensions change."],
  // Platforms, settings, tools and wf-edit
  ["Platforms", "Linux", "Play on the desktop with OpenGL, a keyboard or a gamepad.", "linux.svg", "Icon", "A penguin on a Linux desktop monitor."],
  ["Platforms", "macOS", "Launch the Mac app in a window or play fullscreen with Metal.", "macos.svg", "Icon", "A Mac desktop with the macOS Dock."],
  ["Platforms", "iOS · iPhone and iPad", "Run the Metal player on iPhone and iPad. Tested in the iOS Simulator.", "ios.svg", "Icon", "An iPhone in front of an iPad."],
  ['Platforms','Android','Play with touch or a gamepad on Android phones and tablets. Each game can have its own app, launcher icon and TV banner.', "android-player.svg", "Icon", "The Android robot in a landscape phone."],
  ['Platforms','Chromecast with Google TV','Use the remote’s OK button as button A on the 32-bit ARM build.', "chromecast-with-google-tv.svg", "Icon", "Chromecast with Google TV and a directional remote."],
  ['Platforms','Google TV screensavers','Run a World Foundry scene as the system screensaver in landscape orientation.', "google-tv-screensavers.svg", "Icon", "A television shows a clock over moonlit mountains and a lake."],
  ['Platforms','Individual game apps','Give each Android game its own app, launcher icon and TV banner.', "individual-game-apps.webp", "Capture", "The condo TV banner."],
  ['Platforms','Touch controls','Use on-screen controls on phones and tablets, including touch access to settings.', "touch-controls.webp", "Engine capture", "On-screen controls flank the harbour on an Android phone.", "study_tug"],
  ['Settings','Runtime object picker','Select an object while the level is running to inspect and edit its properties.', "object_picker.webp", "Capture", "The on-device object list with a highlighted selection."],
  ['Settings','Color picker','Preview color changes directly in the running scene.', "color-picker.webp", "Capture", "Phone palette with selectable colour swatches."],
  ["Settings", "Frame rate", "Enable Show framerate in Graphics for a live FPS counter. Scripts can read the frame rate mailbox.", "frame-rate.svg", "Measured data", "One minute of measured FPS on Chromecast 1 with full smoke detail in Walden Pond. Each dip marks a train crossing."],
  ['Settings','About sheets','Read about the scene from inside the app, including individual Aquarium tanks.', "about-sheets.webp", "Capture", "Cloudgate Gompa’s information page with the scene name, artwork and description.", "study_cabinet"],
  ['Settings','Short menu presses','Quick taps on the menu key register between frames.', "short-menu-presses.svg", "Diagram", "A brief tap between two frame boundaries reaches the menu."],
  ['Settings','Atkinson Hyperlegible Next','The menu font makes it easier to tell a capital I, a lowercase l and the number 1 apart.', "readable-menus.svg", "Type study", "Atkinson Hyperlegible Next distinguishes capital I, lowercase l, one, O and zero"],
  ['Settings','Loading progress','Follow measured loading progress as Clocks prepares a scene.', "loading-progress.webp", "Capture", "The loading bar from Yule Lads’ Cove.", "study_circus"],
  ['Settings','Per-object settings','Define a setting once for an object type. Change its value on one object while the others keep their own values.', "property-catalog.svg", "Diagram", "Two tanks share the Hold seconds field. Tank A holds for 600 seconds and Tank B for 120."],
  ['Tools','Rust compilers','Build data with the Rust versions of iffcomp and levcomp.', "rust-compilers.svg", "Diagram", "Two Rust compilers handle text chunks and level data."],
  ['Tools','Room bounds warnings','Find actors outside their room when compiling a level.', "room-bounds-warnings.svg", "Diagram", "A single actor sits beyond the edge of its assigned room."],
  ['Tools','Blender scenes on demand','Run task blend -- hour_tree to build and open the Hour Tree in Blender with its textures packed. If you’ve edited the scene, your copy is kept safe.', "blend-on-demand.webp", "Screenshot", "The Hour Tree in Blender with its branches, leaves and scene hierarchy visible."],
  ['Tools','Blender add-ons','Install the packaged add-ons and follow the authoring manual.', "blender-add-ons.svg", "Icon", "Blender logo with a plus badge for add-ons."],
  ['Tools','Blender in a container','Run Blender exports in a repeatable environment.', "blender-in-a-container.svg", "Diagram", "The Blender icon inside an open container with a level output."],
  ['Tools','Baseline level','Start a new world on a measuring grid with a controllable player.', "baseline.webp", "Capture", "The controllable player and measuring grid.", "baseline"],
  ["Tools", "Asset browser", "Search across providers in Blender. Preview a model and check its source and licence before importing it.", "asset-browser.webp", "Screenshot", "A chair search in the WF Asset Browser with a Poly Haven model selected and its CC0 licence visible."],
  ['Tools','Video capture','Record engine frames directly to MPEG-4 video.', "video-capture.webp", "Engine capture", "A recorded frame from the condo walkthrough.", "study_flipbook"],
  ['Tools','Debian packages','Install authoring tools and the Blender add-on from apt.worldfoundry.org.', "debian-packages.svg", "Diagram", "The Debian swirl beside packages for the command line tools and Blender add-on."],
  ['Tools','Unified CMake build','Development and release builds now share one CMake source list. Add a new engine file once and both builds pick it up.', "desktop-builds.svg", "Diagram", "One CMake source list feeds both development and release builds."],
  ['Tools','Local CI','Run integration checks locally before sharing a build.', "local-ci.svg", "Diagram", "The local workstation runs its build and tests together."],
  ['Tools','Blender test matrix','Check the exporter against multiple Blender versions.', "blender-test-matrix.svg", "Diagram", "Each version is tested against the same set of example shapes."],
  ['Tools','Level recreation','Rebuild level assets from their authoring sources.', "level-recreation.svg", "Diagram", "The mesh, texture and script combine into a scene."],
  ['Tools','Incremental builds','Edit one level and reuse the others. World Foundry skips repacking cd.iff when its inputs are unchanged.', "incremental-builds.svg", "Diagram", "Rebuild Level 2, reuse Levels 1 and 3, then repack cd.iff with all three levels."],
  ['Editor','Browser editing','Open wf-edit in a web browser to work on a shared level.', "browser_editor.webp", "Capture", "The scene tree and inspector frame the web editor’s viewport."],
  ['Editor','Play in the editor','Run the game between the editor panels and inspect the live scene.', "editor.webp", "Capture", "The game running between the editor panels in Snowgoons."],
  ['Editor','Voice and video','Talk through changes with collaborators inside the editor over the internet.', "video_call.webp", "Capture", "Test video overlays in a shared scene."],
  ['Editor','Markdown chat','Use Markdown to share bold text, lists and links while you edit.', "chat.webp", "Capture", "The web editor with a chat panel over Snowgoons."],
  ['Editor','Transform gizmos','Move and rotate actors with handles inside the viewport.', "transform-gizmos.svg", "Diagram", "Three translation axes and a rotation about the upright axis."],
  ['Editor','Undo and redo','Step back through changes and restore edits from the native editor.', "undo-and-redo.svg", "Diagram", "Reverse and replay a change to the orientation of one object."],
  ['Editor','Actor editing','Add and delete actors while preserving schema data through save and reload.', "actor-editing.webp", "Capture", "Ember the dragon selected in wf-edit, with the transform gizmo and actor properties visible."],
  ['Editor','Editor level picker','Choose a level inside wf-edit and open compiled binary IFF data.', "level-picker.webp", "Capture", "The level selection dialog inside wf-edit."],
  ['Editor','Scene debugging','Use the debug bridge to watch an actor’s position, step through frames or write a mailbox value while the scene runs.', "scene-debugging.svg", "Diagram", "A ring-tailed lemur pauses at landing with Z at zero, a dotted bounce path and playback controls."],
  ['Settings','Level menu','Choose a level from a bundle without leaving the app.', "level-menu.webp", "Capture", "The Aquarium bundle menu with a highlighted tank."],
  // Archived rows remain available through sources.json.
  ['Scripting','Frame rate mailbox','Read the current frame rate from level code.', "frame-rate-mailbox.svg", "Diagram", "Frame ticks feed a mailbox that a level script reads."],
  ['Settings','Show framerate','Switch on a live FPS counter from the graphics page in any level.', "show-framerate.webp", "Capture", "The graphics page with the framerate counter switched off."],
  ['Tools','SoundFont subsets','Rebuild the same reduced instrument bank from the source SoundFont.', "soundfont-subsets.svg", "Diagram", "Extract only the instrument rows used in the score."],
  ['Engine','Device performance tiers','Select effects such as smoke by default according to the device’s capabilities.', "device-performance-tiers.webp", "Capture", "A full chimney plume above Walden Pond."],
  ['Settings','Hold to repeat','Keep a direction pressed to step through a slider range.', "hold-to-repeat.svg", "Diagram", "Hold the key through the first delay to repeat the action."],
  ['Settings','Desktop navigation','Use the mouse to select controls and Backspace to go back.', "desktop-navigation.svg", "Diagram", "Select a row with a pointer and return using Backspace."],
  ["Engine", "Smoke detail presets", "Tune Walden Pond’s train smoke to suit the device. Compare Light, Balanced and Full here, or try Soft for a more diffuse plume.", "smoke-detail.svg", "Engine capture", "Three views of the same locomotive with Light, Balanced and Full smoke detail."],
];

// Each study gets a playable card. Count its feature once on the release page.
const studyCards = features.flatMap(row => row.slice(6).map(id => [...row.slice(0,6), id]));

// Small equivalent examples, displayed beneath the artwork.
const examples = {
  'Forth': '100 read-mailbox\n101 write-mailbox',
  'Lua 5.4': 'local v = read_mailbox(100)\nwrite_mailbox(101, v)',
  'PILOT': 'C:#v = mb(100)\nC:mb(101) = #v',
  'Fennel': '(write_mailbox 101\n  (read_mailbox 100))',
  'JavaScript': 'var v = read_mailbox(100);\nwrite_mailbox(101, v);',
  'Wren': 'var v = Env.read_mailbox(100)\nEnv.write_mailbox(101, v)',
  'WebAssembly': 'i32.const 101   i32.const 100\ncall $read      call $write'
};

const diagrams = {
  'chat.webp': ['chat-diagram.svg', 'Type **bridge** in chat to show the word in bold.'],
  'touch-controls.webp': ['touch-controls-diagram.svg', 'A virtual stick controls movement on the left. Four action buttons sit on the right.'],
  'video-capture.webp': ['video-capture-diagram.svg', 'A golden ball traces an arc across a tilted filmstrip as the engine records MPEG-4 video.'],
  'frame-stepping.webp': ['frame-stepping-diagram.svg', 'The debugger is paused at frame 42. Step advances the game by one frame.'],
  'key-lighting.webp': ['key-lighting-diagram.svg', 'Parallel rays brighten the faces turned toward the key light.'],
  'phone-controller.webp': ['phone-choices.webp', 'Three phone screens show the settings list, a choice of power-ups and a choice of placements.'],
  'ambient-light-from-blender.webp': ['ambient-light-from-blender-diagram.svg', 'The same sphere under one key light, first without ambient light and then with blue ambient fill.'],
  'calculated-shadows.webp': ['calculated-shadows-diagram.svg', 'A sphere blocks light from a point lamp, casting a shadow on the floor.'],
  'live-object-changes.webp': ['live-object-changes-diagram.svg', 'Changing the X position moves the chameleon to the right.'],
  'static-mesh-batching.webp': ['static-mesh-batching-diagram.svg', 'Three compatible meshes share a draw call. A fourth uses a separate call.'],
  'static-mesh-culling.webp': ['static-mesh-culling-diagram.svg', 'Only mesh groups inside the camera’s field of view are drawn.'],
  'backface-culling.webp': ['backface-culling-diagram.svg', 'The normal points towards the camera on the drawn triangle and away on the culled triangle.'],
  'deformed-surfaces.webp': ['deformed-surfaces-diagram.svg', 'A face normal turns as the surface tilts.']
};
