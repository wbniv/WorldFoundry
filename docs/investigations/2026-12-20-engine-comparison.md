# World Foundry and the game engine market

**Competitive analysis · six engines.** World Foundry’s strongest case is a team that wants to build, edit and inspect a running 3D world together. Its engineering practices make changes measurable. The clearest opportunity is to let artists and designers complete more revisions independently.

![The World Foundry editor with a selected object, transform gizmo, scene list and properties](../../tests/screenshots/wfedit_gizmo.png)

*World Foundry · [Viewport editing](../plans/2026-05-22-viewport-gizmo.md). The running scene, object hierarchy and editable properties share one window.*

## 01 · Where World Foundry can compete

**Godot is the closest overall competitor.** It combines source access with a general editor, established 2D and 3D workflows, scripting and a broad export story. **PlayCanvas is the closest competitor for browser collaboration.** Unreal and Unity offer broader integrated tools for artists, designers and other specialists, reducing the need for teams to build their own editors. Bevy poses a different question for programmers who want to own the architecture. How much of a custom engine can they assemble from existing parts?

World Foundry has an unusual combination of reusable object descriptions, a running game inside a shared editor, script and property changes during play, and the ability to package and test a project on several device families. Its best pitch is to show one design change travelling from author to teammate to target device, then demonstrate that the result survives a rebuild. That last step needs proof for each type of change.

**Two questions guide the comparison.** How reliably can a team prove a change works? How much of that change can a specialist make, preview and ship independently? World Foundry has strong evidence for the first question. The second reveals where better tools would save time. The available evidence cannot rank the engineering standards of the six teams.

[Six specialist workflows](#what-specialists-can-do-independently) · [Engineering evidence](#engineering-quality-and-development-practices) · [First production trial](#a-first-production-trial)

### Which engine would I shortlist?

| Project and constraint | First comparison | Decision test for World Foundry |
|---|---|---|
| Small-team 3D puzzle, arcade or exploration game | World Foundry and Godot | Can a second designer create a moving obstacle, tune collisions and publish a level without touching the engine? |
| Sprite platformer or strategy game with extensive UI | Godot and Unity | Price the missing tile, animation, layout and localization tools before committing to a custom pipeline. |
| Character action game with a large animation library | Unreal and Unity | Import and retarget locomotion, blend actions and debug a foot sliding on a slope. Include the animator’s time. |
| Large streaming world or high-end virtual production | Unreal | Demonstrate streaming, lighting, terrain, cinematics and multi-artist revision control on a representative set. |
| Mobile product with store services and frequent updates | Unity and Godot | Test account recovery, purchases, localization, save migration and a content-only patch on a low-memory phone. |
| Browser configurator, educational scene or shared review | PlayCanvas and World Foundry | Measure cold start, time to first edit, reconnection and independent hosting. Include an external collaborator. |
| Simulation with many interacting entities and custom rendering | Bevy and World Foundry | Compare deterministic test inputs, iteration cost, CPU scaling, replay and observability. Verify determinism separately. |
| Authoritative online game | Unreal, Unity or Godot | Require a headless match, late join, loss recovery and server-side validation. Shared editor state alone proves none of these. |
| Embedded 3D viewer, exhibition or offline installation | World Foundry and Godot | Test host control, startup, clean shutdown, device loss and unattended recovery for a full operating shift. |

### Market evidence and its limits

In [GDC’s November 2026 survey preview](https://gdconf.com/state-of-the-game-industry-november-2026/), 35% of responding developers reported using Unreal and 28% Unity. Another 23% used proprietary engines. The [earlier 2026 release](https://gdconf.com/article/gdc-2026-state-of-the-game-industry-reveals-impact-of-layoffs-generative-ai-and-more/) described different adoption patterns at large studios and established independent teams. These are survey responses. They do not measure shipped titles, revenue, hiring cost or the share held by any one custom engine.

The practical consequence is a procurement question. For a mainstream engine, ask which available plugins and experienced contractors cover the difficult parts of the game. For World Foundry, identify the maintainer responsible for each part, the example that teaches it and the test that prevents a regression. The survey cannot tell us how quickly a new hire becomes productive.

### Scope and evidence

20 December 2026 · World Foundry branch `2026-new-level`, baseline `c12e24bcc` · Unreal Engine 5 family · Unity 6.0 · Godot 4 stable · PlayCanvas Engine 2.25.0 for the local capture · Bevy’s public documentation and examples. These are product families with different release cycles. Screenshot captions identify older visual material.

21 December 2026 update · The specialist workflows and engineering assessment include World Foundry evidence through commit 18163bd12. The original comparison retains its December 20 baseline.

I reviewed World Foundry implementation files, build configuration, test captures and project reports. I used vendor manuals, examples and terms for the other engines. **Implemented** means there is a relevant code path. **Demonstrated** means there is a concrete example or test. **Gap** means I found no comparable supported workflow in the audited paths. Library features, community plugins and proposals receive separate treatment. No matched performance or usability trial was conducted.

## 02 · Six different production models

### World Foundry — a shared running world

![World Foundry editor with shared cursors, selection and peer views](../../tests/screenshots/wfedit_shared_cursors_b2_live_three_C.png)

*World Foundry · [Three-peer editing test](../../tests/screenshot_three_peer_b2.sh). The other participants’ viewpoints and selections are visible inside the editor.*

**What a team buys into.** A C++ runtime with actor types and named properties, a Blender pipeline, compiled level assets and an editor that can [step the running game](../plans/2026-05-18-engine-frame-step-api.md) and [mutate it](../plans/2026-05-19-engine-mutation-api.md). A designer can edit values using a generated form while a colleague sees the scene. A supporting engineer can inspect a target via the [diagnostics bridge](../reference/runtime-diagnostics-bridge.md).

**Competitive advantage.** A team building a family of related 3D applications can invest once in object schemas, tooling and deployment. The same field can carry a name, type and presentation through several tools. The [asset browser](../plans/2026-04-28-blender-asset-browser-plugin.md) also brings provenance into content acquisition.

**Exposure.** The Blender source, generated level, shared document and running instance can represent different moments in time. Make ownership explicit. A change visible to another participant still needs a save, rebuild and reload check. General scene import, character tools and a self-service path from project creation to release are less developed.

### Unreal Engine — coordinating a large 3D production

![Epic Valley of the Ancient editor view with the instanced rock assembly highlighted](2026-12-20-engine-comparison/unreal.png)

*Epic Games · [Valley of the Ancient in the Unreal editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-static-mesh-component-in-unreal-engine). The highlighted assembly shows how a few reusable rocks become one irregular cliff.*

**Why a studio picks it.** Actors and components give designers and C++ programmers shared concepts. [Blueprints](https://dev.epicgames.com/documentation/unreal-engine/blueprint-foundations), material graphs, Animation Blueprints and Niagara give specialists control of behaviour and presentation. [World Partition](https://dev.epicgames.com/documentation/unreal-engine/world-partition-in-unreal-engine) addresses the production problem of working on and streaming a large map. [Multi-User Editing](https://dev.epicgames.com/documentation/unreal-engine/multiuser-editing-overview-for-unreal-engine) provides another collaboration model.

**Where World Foundry has room.** A team with a constrained content vocabulary may prefer a small set of controlled asset types and generated forms. Benchmark build iteration, dependency management and low-end rendering before accepting the cost of a general high-end production pipeline. An Unreal desktop feature demonstration cannot establish mobile feasibility.

**Lesson.** Give each specialist a way to author and debug a feature without asking a runtime programmer to translate every change.

### Unity — component reuse and production integration

![Unity editor showing hierarchy, scene, game view, inspector and project assets](2026-12-20-engine-comparison/unity-editor.png)

*Unity Technologies · [Editor interface, 2022.3 manual](https://docs.unity3d.com/2022.3/Documentation/Manual/UsingTheEditor.html). The scene and game views distinguish editing from the player’s view. The feature assessment uses Unity 6.*

**Why a studio picks it.** A C# team can package an object hierarchy, scripts and inspector values as a [prefab](https://docs.unity3d.com/6000.0/Documentation/Manual/CreatingPrefabs.html), reuse it in multiple scenes and review overrides. Production tools extend through packages for testing, content delivery, input, navigation, localization and multiplayer. Profiling and the frame debugger connect high-level scenes to runtime work.

**Where World Foundry has room.** A vertically integrated pipeline can keep project-specific validation, device defaults and asset generation together. Unity users must choose a render pipeline, validate package compatibility and manage upgrades. World Foundry users must build and maintain more of the missing integrations themselves. Compare the costs on a real release branch.

**Lesson.** Make reuse visible. A designer should see which values come from the original object, which were overridden and what would happen on reimport.

### Godot — an open engine with an integrated editor

![Godot's 2D workspace showing a tile-based level, the scene tree and inspector](2026-12-20-engine-comparison/godot-editor.webp)

*Godot contributors · [Editor tour](https://docs.godotengine.org/en/stable/getting_started/introduction/first_look_at_the_editor.html). The dedicated 2D workspace is an important difference for a sprite or tile-based game.*

**Why a studio picks it.** [Scenes and nodes](https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html) scale from individual UI elements to complete levels. A designer can combine them in the same editor used to animate, script and debug. [Godot’s feature set](https://godotengine.org/features/) spans both 2D and 3D, with GDScript, C# and native extension options. Renderer and language support vary by export target.

**Where World Foundry has room.** The tighter connection between its shared level document, schema-driven controls and runtime inspection has value when authors and QA work on the same live scene. To compete with Godot on a new game, prove that this saves more effort than Godot’s existing scene, animation, UI and import tools save over a full project.

**Lesson.** A reusable scene should carry its children, behaviour and editable properties into a new context, with a clear boundary for local changes.

### PlayCanvas — browser-native production and review

![PlayCanvas browser editor with hierarchy, viewport, assets and inspector](2026-12-20-engine-comparison/playcanvas-editor.webp)

*PlayCanvas · [Editor interface](https://developer.playcanvas.com/user-manual/editor/interface/). A browser session combines asset management, spatial editing and property inspection.*

**Why a team picks it.** The [collaborative editor](https://playcanvas.com/products/editor) and [engine](https://developer.playcanvas.com/user-manual/engine/) target web delivery directly. An interactive product catalogue or training scene benefits when a reviewer can open a URL and inspect the result. The JavaScript runtime can also be used outside the hosted editor.

**Where World Foundry has room.** It combines a [browser editor](../plans/2026-06-12-wf-edit-in-the-browser.md) and [WebAssembly player](../plans/2026-06-11-web-canvas-port.md) with native builds and a local content toolchain. Test cold load, reconnect, offline deployment and the ability to keep assets on infrastructure the customer controls. Real-time collaboration alone cannot distinguish these two products.

**Lesson.** Treat opening a project, inviting a reviewer and publishing a preview as part of the authoring experience.

### Bevy — a programmable engine assembled from systems

![Bevy Many Foxes animated stress scene with concentric rings of foxes](2026-12-20-engine-comparison/many_foxes.png)

*Bevy contributors · [Many Foxes](https://bevy.org/examples/stress-tests/many-foxes/) · [published screenshot](https://github.com/bevyengine/bevy-website/blob/main/static/screenshots/Stress%20Tests/many_foxes.png). The stress scene exposes animation and character count as separate concerns from drawing a single model.*

**Why a team picks it.** Bevy’s [Rust entity component system](https://bevy.org/learn/quick-start/getting-started/ecs/) organizes data and behaviour separately. A system queries matching components. [Plugins](https://bevy.org/learn/quick-start/getting-started/plugins/) package related systems and resources. Its [render graph and asset model](https://bevy.org/) support projects that need custom rendering, simulation and control over the application.

**Where World Foundry has room.** An existing visual pipeline, device controls and collaborative editing reduce the number of tools an engineering team must assemble. A Bevy team should evaluate its chosen editor, physics and networking integrations against the [migration guides](https://bevy.org/learn/migration-guides/). A World Foundry team should similarly price maintenance of its private engine changes.

**Lesson.** Give optional systems explicit data dependencies and small, executable examples. A team should be able to test a feature without loading the entire game.

## 03 · How teams build and change a game

An engine’s architecture determines the unit of work that can be reused, reviewed and tested. Consider a locked door with an animated handle, spatial sound, an access rule and a multiplayer state. A mesh solves only the shape. The production question is whether the entire door can travel between levels and remain updatable.

![Six rows showing how the six engines connect an authored unit to behaviour and a running result](2026-12-20-engine-comparison/composition.svg)

### Reuse and changes

| Engine | How the door gets built | Where changes can go wrong |
|---|---|---|
| World Foundry | Author geometry in Blender. Use an actor, activation volume, mailbox values and a script. A generator can emit a family of doors. | A script may refer to a particular object or index. A regenerated level can overwrite edits outside its source. Test reference stability and the save path. |
| Unreal | Compose an Actor Blueprint from components and expose properties. Use a child or instance override for a particular lock. | A change to the base graph can propagate widely. Check construction logic, dependency chains and replication authority. |
| Unity | Put the components on a prefab with a C# behaviour. Nest a shared handle and make variants for access rules. | Check which overrides belong to the scene, variant or original prefab. Test script and asset changes after a merge. |
| Godot | Save the node subtree as a scene. Expose properties and connect signals. Instantiate the scene in several rooms. | Test resource sharing versus local state. Changing a shared material or data resource can affect multiple copies. |
| PlayCanvas | Use an entity hierarchy with script components and a template. Assign model and audio assets in the editor. | Reimport the model and check template overrides, asset IDs and asynchronous loading order. |
| Bevy | Spawn entities with components and put access decisions in a system. Encapsulate the reusable behaviour in a plugin. | Asset handles, event order and system scheduling are part of the design. Supply authoring tools for non-programmers. |

### The World Foundry workflow under a microscope

![Blender and the shared editor feed a compiled level and a running game, with separate routes for persistence and live inspection](2026-12-20-engine-comparison/workflow.svg)

[Object attribute schemas](../reference/2026-04-13-oas-oad-format.md) describe object fields. The compiled descriptors feed tools and [runtime forms](../plans/2026-10-16-runtime-object-editing.md). An actor’s mailboxes are named or numbered values that scripts and engine systems read or write. Sharing these contracts reduces UI duplication. It also couples the authoring tools, compiler, scripts and runtime whenever a field changes meaning.

| Production step | World Foundry evidence | Competitive reference and practical gap |
|---|---|---|
| Start a project | [Baseline scene](../../wflevels/baseline/README.md), [Blender add-on](../plans/2026-04-28-blender-addon-packaging.md) and repository tasks. | Compare the time for a new user to build a first interactive project in Godot or Unity. Document the exact prerequisites and provide a known-good project template outside the main source tree. |
| Bring in art | [Blender round trip](../plans/2026-04-16-blender-level-roundtrip.md) and [export code](../../wftools/wf_blender/export_level.py). | Blender can read formats that the engine editor cannot. Compare [Godot’s scene importer](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/index.html) and [PlayCanvas model import](https://developer.playcanvas.com/user-manual/editor/assets/import-pipeline/). Direct [glTF editor interchange](../plans/2026-07-05-gltf-import-export.md) is a proposal in the evidence reviewed. |
| Find and revise assets | Licensed-asset browser, project files and generated outputs. | Unreal’s [Asset Registry](https://dev.epicgames.com/documentation/unreal-engine/asset-registry-in-unreal-engine) makes assets discoverable without loading all of them. Expose ownership, references, source hash and the impact of a rename before changing a file. |
| Edit together | [Shared document](../../engine/crdt/wfcrdt.hpp), [session layer](../../engine/wf_edit/collab_session.cc), presence, undo, chat and [voice/video](../plans/2026-05-21-voice-video-collab.md). | Compare against PlayCanvas collaboration and Unreal sessions. Test conflicting edits, delete versus move, stale assets, host exit and reconnect. Converging on the same values does not guarantee a valid level. |
| Save and rebuild | [Native save round trip](../plans/2026-05-21-editor-save-roundtrip.md) and [browser synchronization](../plans/2026-06-12-wf-edit-in-the-browser.md) have different evidence. | Verify browser save and mixed native/web sessions independently. Make preview-only overrides obvious. Reject a release if a clean build loses accepted edits. |
| Script and extend | [Build options](../../CMakeLists.txt) and [runtime bindings](../../engine/stubs/scripting_zforth.cc) support a specialist scripting workflow. Multiple interpreters exist in source. | A compiled option alone does not establish identical bindings, debugger coverage or support on every platform. Pick a documented primary language, publish examples and test the contract across targets. |
| Diagnose a broken action | [Live debugging](../plans/2026-05-03-debug-bridge-gap-features.md), [script debugger proposal](../plans/2026-05-03-script-debugger-dap.md) and [lifetime diagnostics](../plans/2026-11-13-engine-lifetime-diagnostics.md). | Compare [Blueprint breakpoints](https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprint-debugging-example-in-unreal-engine), [Unity managed debugging](https://docs.unity3d.com/6000.0/Documentation/Manual/ManagedCodeDebugging.html) and [Godot’s debugger](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/debugger_panel.html). The missing link is a trace from an object value to the writer, source line and previous value. |

**Why this matters.** Changing the door’s tint is cheap in most engines. Replacing its model after another designer has edited its lock and a programmer has changed the script is the expensive operation. A reliable, comprehensible reimport will benefit almost every 3D project. The test should include an interrupted save and a clean checkout by someone else.

### What specialists can do independently

The locked door above gives six people a common task. A technical artist changes the finish, an animator adjusts the handle, a designer places the doors, a cinematographer stages the reveal, a sound designer mixes the latch and a producer checks the dependency. An engineer can already implement many of these effects. The practical test is who can revise them next week.

| Specialist and competitive reference | World Foundry today | First improvement and acceptance test |
|---|---|---|
| **Technical artist** · Unreal [Material Editor](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-material-editor-user-guide) and Unity [Shader Graph](https://docs.unity3d.com/Packages/com.unity.shadergraph@17.0/manual/index.html) | [Registered materials](../howto/shaders.md) expose effects through Blender. A new effect still requires a shader implementation. | Start with live parameter previews and named material instances. Change the finish of one door, show its inherited values and fallback, then reopen the level and verify the other nine doors are unchanged. |
| **Animator** · Unreal [Animation Blueprints](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprints-in-unreal-engine) and [retargeting](https://dev.epicgames.com/documentation/unreal-engine/animation-retargeting-in-unreal-engine), Unity [blend trees](https://docs.unity3d.com/6000.0/Documentation/Manual/class-BlendTree.html) | [Animation channels](../../wfsource/source/anim/) and a [unified CPU pose](../plans/2026-12-21-unified-animation.md) support scripted motion with Blender armatures, morphs and procedural deformation. A general blend and retargeting editor remains open. | Expose a clip scrubber, event markers and a two-clip blend. Align a hand with the handle, interrupt the reach and resume without a jump. Then test reuse on a second character rig and report unmapped bones. |
| **Level designer** · Unity [prefabs](https://docs.unity3d.com/6000.0/Documentation/Manual/CreatingPrefabs.html) and [tree painting](https://docs.unity3d.com/6000.0/Documentation/Manual/terrain-Trees.html), Unreal [World Partition](https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine) | Shared meshes preserve separate actors. Generators often assemble the hierarchy, interaction and collision. | Add linked object groups with visible overrides. Replace a handle on ten doors across two levels while preserving one local lock rule. For outdoor work, paint a seeded foliage patch, undo it and compare the placement list after reimport. |
| **Cinematographer** · Unreal [Sequencer](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematics-and-movie-making-in-unreal-engine) and Unity [Timeline](https://docs.unity3d.com/Packages/com.unity.timeline@1.8/manual/index.html) | Camera paths and scripted events can coordinate a shot. A shared visual timeline for editing shots and cues was missing from the workflows reviewed. | Expose camera cuts, animation and audio cues on one time ruler. Move the reveal by two seconds, scrub backward and replay. Verify the exported camera pose and a single latch cue at the revised time. |
| **Sound designer** · Unreal [audio tools](https://dev.epicgames.com/documentation/unreal-engine/audio-in-unreal-engine-5) and Unity [Audio Mixer](https://docs.unity3d.com/6000.0/Documentation/Manual/AudioMixer.html) | The [indexed sound effect call](../../wfsource/source/audio/sfx_library.hp) plays WAV effects without a position. Music and audio-device code also exist. | Let the designer attach a source to the handle, audition distance falloff and route it to a group. Walk past two doors, mute the effects group and verify music continues unchanged. |
| **Producer or technical lead** · [Fab](https://www.fab.com/) and the [Unity Asset Store](https://assetstore.unity.com/) | World Foundry has an asset browser and project manifests. An external package can still require a maintainer to establish provenance and target compatibility. | Show source, licence, version, owner, supported targets and dependants together. Import a door kit, identify every affected level before upgrading, then roll back and reproduce the previous build. |

These are proposed tests. Run each with a specialist who did not build the tool. Record elapsed time, requests for engineering help, manual file edits and any lost changes after reopening. Compare the same task on each shortlisted engine and list any required plugins. A successful preview is only the first checkpoint. The packaged level must retain the edit.

## 04 · Gameplay, simulation and player experience

The matrix focuses on what a team can actually author. A library can provide the underlying maths or transport while leaving collision setup, debugging, replication rules and content tools to a developer.

### Gameplay systems across all six engines

| Capability | World Foundry today | Unreal Engine | Unity | Godot | PlayCanvas | Bevy |
|---|---|---|---|---|---|---|
| Scene composition | Blender, Python generators, actors and object schemas. Reuse often lives in source code. | Actors, components, Blueprints, foliage and PCG graphs. | GameObjects, components, [prefabs](https://docs.unity3d.com/6000.0/Documentation/Manual/CreatingPrefabs.html) and terrain painting. | [Nodes and reusable scenes](https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html), resources and editor tools. | Entities, components and linked templates in the web editor. | Entity hierarchies, components and reuse through spawn functions or plugins. |
| Logic and iteration | C++ runtime, zForth directors, mailboxes, [debug bridge](../plans/2026-05-03-debug-bridge-gap-features.md). Fast parameter edits, specialist scripting knowledge. | C++ and [Blueprint visual scripting](https://dev.epicgames.com/documentation/unreal-engine/blueprint-foundations). Strong designer ownership. | C# component scripts, inspector fields and a broad package workflow. | GDScript, C# and native extensions. Check [web export limitations](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html) before choosing a language. | JavaScript, script components and a browser development loop. | Rust systems, resources and plugins. Check build turnaround on the team’s machines. |
| 2D games | Images, text, overlays and camera-constrained 3D can produce 2D gameplay. No comparable tile, sprite and 2D physics workspace identified. | [Paper 2D sprites](https://dev.epicgames.com/documentation/unreal-engine/how-to-import-and-use-paper-2d-sprites-in-unreal-engine) inside a predominantly 3D workflow. | [2D tools](https://docs.unity3d.com/6000.0/Documentation/Manual/Unity2D.html), sprites, tilemaps and separate 2D physics. | [Dedicated 2D](https://docs.godotengine.org/en/stable/tutorials/2d/index.html) renderer, editor, canvas nodes and physics. | Sprites and screen or world elements within the engine. | Dedicated 2D rendering, [sprite sheets](https://bevy.org/examples/2d-rendering/sprite-sheet/) and texture atlases. |
| Collision and simulation | [Jolt backend](../../wfsource/source/physics/jolt/jolt_backend.cc), virtual characters, contacts and wheeled vehicle code. | [Chaos](https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-in-unreal-engine) for rigid bodies, destruction and related physics systems. | [Physics modules](https://docs.unity3d.com/6000.0/Documentation/Manual/PhysicsSection.html) expose bodies, colliders, joints and queries. | Body nodes and collision shapes. [Jolt](https://docs.godotengine.org/en/stable/tutorials/physics/using_jolt_physics.html) is available for 3D. | Ammo.js integration for collision, bodies and constraints. | Choose a physics integration and test its update schedule. |
| AI and navigation | [Path following](../../wfsource/source/movement/movepath.cc), triggers, scripts and [neural Forth work](../plans/2026-05-22-neural-forth.md). No demonstrated general navigation bake and agent workflow. | [Behaviour Trees and Blackboards](https://dev.epicgames.com/documentation/unreal-engine/behavior-tree-in-unreal-engine---overview) plus navigation tools. | [AI Navigation package](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.ai.navigation.html) provides NavMesh surfaces, links and obstacles. Decision logic is separate. | [Navigation maps, regions and agents](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_introduction_3d.html). Game code chooses behaviour. | Choose navigation data and agent code for the project. | Choose a navigation plugin or integrate a solver with ECS. |
| Animation | [Channels and paths](../../wfsource/source/anim/) and a [unified CPU pose](../plans/2026-12-21-unified-animation.md) that combines morph targets, weighted joint rotations and a travelling wave. General rig retargeting and a designer blend editor remain gaps. | [Animation Blueprints](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprints-in-unreal-engine) and [retargeting](https://dev.epicgames.com/documentation/unreal-engine/animation-retargeting-in-unreal-engine). | Animator controllers, [humanoid retargeting](https://docs.unity3d.com/6000.0/Documentation/Manual/Retargeting.html) and Timeline. | [AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) and [skeleton retargeting](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html). | Animation state system and imported clips. | Skeletal animation, blend shapes and animation blending. |
| Input | [Digital inputs](../../wfsource/source/input/inputdig.cc), touch, gamepad, remote and [phone controls](../../wfsource/source/hal/phonepad/). | [Enhanced Input](https://dev.epicgames.com/documentation/unreal-engine/unreal-engines-systems-and-workflows-overview-for-unity-developers) actions, contexts and mappings. | [Input System](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.inputsystem.html) devices, actions and control schemes. | [Input events and action mapping](https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html). | Browser pointer, touch, keyboard and gamepad APIs through the engine. | Input resources and systems. Evaluate action mapping plugins if required. |
| Runtime UI | Generated forms, HUD, menus, text and selection controls. General reusable layout authoring remains weaker. | [UMG and Slate](https://dev.epicgames.com/documentation/unreal-engine/unreal-engines-systems-and-workflows-overview-for-unity-developers) for widgets and tools. | [UI Toolkit and Unity UI](https://docs.unity3d.com/6000.0/Documentation/Manual/UIToolkits.html) offer alternative runtime workflows. | [Controls, containers and themes](https://docs.godotengine.org/en/stable/tutorials/ui/index.html) inside scenes. | Screen, element and layout components. | UI entities, layout and text. Verify tools for designer iteration. |
| Audio | [Audio device](../../wfsource/source/audio/linux/device.cc), [music](../../wfsource/source/audio/linux/music.cc) and [indexed WAV effects](../../wfsource/source/audio/sfx_library.hp). The indexed call is non-positional. | [Audio engine](https://dev.epicgames.com/documentation/unreal-engine/audio-in-unreal-engine-5), spatialization, mixing and MetaSounds. | [Sources, clips and mixers](https://docs.unity3d.com/6000.0/Documentation/Manual/Audio.html). | Playback nodes and [bus effects](https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html). | Sound components and browser playback constraints. | Audio playback entities and assets. Test platform-specific behaviour. |
| Networked play | Collaboration and device communication are real. No equivalent general replication framework verified in the runtime. | [Authority and actor replication](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-overview-for-unreal-engine) are integrated with the gameplay model. | [Netcode for GameObjects](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.netcode.gameobjects.html) is a package choice. Verify its version and transport separately. | [High-level multiplayer](https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html), RPCs and scene replication. | Client scripts with an external server integration such as Colyseus. | Select networking plugins or integrate server and transport code. |
| Save and restore | Editor persistence and app preferences exist. [General settings persistence](../plans/2026-11-27-persist-level-settings.md) is documented as a draft. Verify each product’s actual storage. | [SaveGame](https://dev.epicgames.com/documentation/unreal-engine/saving-and-loading-your-game-in-unreal-engine) objects and slots. | Project-defined serialized game data and preferences. | [File and serialization APIs](https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html) with game-defined persistence. | Choose browser storage or a backend and define versioning. | Define serializable game data and platform storage. |

### PlayCanvas and Bevy in the same assessment

| Area | PlayCanvas | Bevy | What to verify |
|---|---|---|---|
| Game objects and UI | [Entities, components, scripts, screens and world-space interfaces](https://developer.playcanvas.com/user-manual/engine/). | [ECS, sprite sheets, UI and asset handles](https://bevy.org/), with executable [examples](https://bevy.org/examples/). | Give a designer a controller-driven inventory and ask them to add a localized item. |
| Simulation | Rigid-body integration via [Ammo.js](https://github.com/playcanvas/engine). Navigation and decisions require an explicit solution. | Evaluate physics, AI and navigation plugins as project dependencies through the [ecosystem directory](https://bevy.org/assets/). | Verify contacts, fast projectiles, path rebuilding, fixed updates and debug drawing in the actual build. |
| Animation and sound | Animation state systems and audio components with browser delivery constraints. | Skeletal animation, blending, morphs and audio entities. | Test retargeting, foot placement, streaming, mixer controls and recovery after suspend. |
| Multiplayer | The [Colyseus tutorial](https://developer.playcanvas.com/en/tutorials/real-time-multiplayer-colyseus/) illustrates adding a separate game server. | Select networking plugins or design a protocol. Test schedule and authority choices together. | Ask who owns matchmaking, reconnects and save conflicts, and what remains operational if a service shuts down. |

### Three distinctions that change a buying decision

1. **Physics and gameplay tools.** The earlier [April survey](2026-04-28-engine-capabilities-survey.md) predates World Foundry’s [vehicle movement](../../wfsource/source/movement/movevehicle.cc). The [lunar cruiser implementation](../plans/2026-06-03-moon-ground-clamping-extra-cruisers-entry-exit.md) includes entering, driving and leaving vehicles. A racing team still needs suspension editing, telemetry, surface tuning, replay and a vehicle authoring workflow. Ask for a working car and a designer-led change.
2. **Editing and online authority.** A shared document merges edits from collaborators. A competitive multiplayer server decides which moves are legal, owns time and resolves conflicting inputs. The [online multiplayer proposal](../plans/2026-10-04-bomberman-online-multiplayer.md) defines a game-specific problem. It does not demonstrate engine-wide replication, prediction or rollback. Those need separate tests.
3. **A usable menu and an accessible product.** Runtime fields solve a large part of settings work. Test mixed scripts, text expansion, text direction, focus, remapping, contrast, captions and non-audio cues across the whole game. Compare [Unity Localization](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.localization.html) and [Godot internationalization](https://docs.godotengine.org/en/stable/tutorials/i18n/internationalizing_games.html). None of the six earns accessibility approval solely from a feature list.

## 05 · Rendering, animation and world scale

**World Foundry already has a working multi-backend renderer.** Its limits show up when an artist wants to add an unfamiliar material, change how an entire environment is lit or scale a scene beyond its authored rooms. Separate what the engine draws from what artists can create and what a target device sustains.

| Capability | World Foundry today | Unreal Engine | Unity | Godot | PlayCanvas | Bevy |
|---|---|---|---|---|---|---|
| Surface design | Registered shader families, texture atlases, prelit or lit surfaces, cutout, palette and opacity controls. | [Material Editor](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-material-editor-user-guide) and parameterized instances. | Shader Graph, authored shaders and pipeline-specific materials. | [VisualShaders](https://docs.godotengine.org/en/stable/tutorials/shaders/visual_shaders.html), shader code and standard materials. | Standard materials, physically based shading and custom shader code. | Standard material and custom shaders with an extensible render graph. |
| Lighting and depth | Ambient, directional, hemisphere and [point lights](../howto/lighting.md), one box shadow, emission with bloom, lightmaps in one level, fog and [mesh mattes](../plans/2026-12-16-mesh-mattes.md). Since 2026‑12‑26, [spot and strip lamps](../howto/lighting.md#lamps-in-a-place) with shadows calculated from simple shapes, on GL only and not together with point lights or bloom. No shadow maps. See the [lighting survey](2026-12-25-lighting-capabilities-survey.md). | Mobile light maps, shadows and standard bloom within feature limits. High-end renderer has more options. | URP offers lights, baking, shadows and post effects with a [performance budget](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/understand-performance.html). | LightmapGI, probes, real-time lights and environment effects vary by renderer. | Clustered lighting, shadows and environment lighting. | 3D lights, shadows and configurable render passes. |
| Motion and effects | Scripted poses, existing [emitters](../../wfsource/source/particle/emitter.hp), [mesh deformers](../../wfsource/source/renderassets/mesh_deformer.cc) and composited translucency. | [Niagara](https://dev.epicgames.com/documentation/unreal-engine/overview-of-niagara-effects-for-unreal-engine) and [Animation Blueprints](https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-blueprints-in-unreal-engine). | Particle System, Animator controllers, Timeline and [VFX Graph](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.visualeffectgraph.html) on supported targets. | Particle nodes, AnimationPlayer, [AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) and vertex animation. | Particles, animation and custom shader effects. | Animation systems, custom passes and optional VFX plugins. |
| Many copies | Mesh file sharing, merged scenery and cached vertices. No general instanced submission found. | ISM, HISM, foliage, custom instance data. | Terrain details and explicit instancing. Automatic choices depend on the pipeline. | MultiMesh with a direct script API. Forward+ can also batch suitable nodes. | Explicit instancing buffers with a chosen data layout. | Automatic instancing for compatible shared assets. |
| Visibility and detail | Rooms, back-face tests, [level-scripted model swaps](../plans/2026-12-03-advent-building-detail.md). | Hierarchical visibility and LOD for suitable static populations. | LOD Groups and bounds-based explicit batches. | Mesh LOD, visibility ranges, occlusion options and MultiMesh groups. | Test culling bounds per mesh and per instance group. | Visibility systems, bounds and project-specific detail policies. |
| Large environments | [Room activation](../../wfsource/source/room/actrooms.cc) and compiled assets. No comparable end-to-end terrain and world-partition editor identified. | World Partition and [procedural generation](https://dev.epicgames.com/documentation/unreal-engine/procedural-content-generation-overview-for-unreal-engine) support large environment workflows. | Terrain tools, multiple scenes and [Addressables](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.addressables.html) can support a project-defined streaming design. | Scene composition, [visibility ranges and LOD](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html). Choose an additional terrain or streaming solution if required. | Design a streaming strategy around downloadable assets and browser memory. | Select scene partitioning, asset loading and streaming systems. |
| Profiling | Live A/B controls, FPS, [render counters](../../wfsource/source/game/runtime_profile.hp), captures and device automation. Weak attribution to individual objects. | [Unreal Insights and profiling tools](https://dev.epicgames.com/documentation/unreal-engine/introduction-to-performance-profiling-and-configuration-in-unreal-engine). | CPU and GPU profiler modules plus frame event inspection. | [Built-in profiler](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html), monitors and rendering diagnostics. | [Web profiler](https://developer.playcanvas.com/user-manual/optimization/profiler/) and browser developer tools. | [Diagnostic plugins](https://bevy.org/examples/diagnostics/log-diagnostics/) and instrumented app systems. |

![World Foundry Thai Reef with fish, coral and the textured seabed](../diagnostics/2026-12-07-thai-reef-level/frames/on-scene.jpg)

*World Foundry · [Thai Reef device capture](../diagnostics/2026-12-07-thai-reef-level/README.md). The audit tracks texture sampling, memory and presentation separately. The counter in this frame is a snapshot. Use the recorded windows for performance analysis.*

### Lighting changes the art pipeline

![Godot interior without global illumination](2026-12-20-engine-comparison/gi_none.webp)

![The same Godot interior with direct and indirect light baked into a lightmap](2026-12-20-engine-comparison/gi_lightmap_gi_direct_and_indirect.webp)

*Godot contributors · [Global illumination comparison](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/introduction_to_global_illumination.html). First, no GI. Second, [baked direct and indirect light](https://docs.godotengine.org/en/stable/_images/gi_lightmap_gi_direct_and_indirect.webp) using [LightmapGI](https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html). Notice the warmer wall beside the opening and the difference in perceived depth behind the sphere.*

What looks like a rendering feature is also an asset requirement. A baked lighting workflow needs UVs, a bake step, budgets and a way to preview stale lighting after a scene edit. A dynamic solution needs shadow quality controls and an answer for lower-end devices. World Foundry has a [lightmap path](../howto/lighting.md) with a baker for one level, a single moving box shadow for point lights, and calculated shadows from up to four simple shapes for lamps. Next, compare contact shading, a lightmap and a moving shadow cast by the object itself on the same character, staircase and interior. Keep camera, geometry and exposure constant.

World Foundry’s [material shader implementation](../plans/2026-12-20-material-shaders.md) verifies standard surfaces, painted relief, skies and fallback. It has [translucency](../plans/2026-10-02-condo-translucency.md) and [mip generation](../plans/2026-12-06-production-mipmapping.md). Bloom and exposure have [live settings](../howto/lighting.md). I found no comparable general PBR material authoring suite, dynamic shadow production workflow, probe baker or wider chain of screen effects in the [backend interface](../../wfsource/source/gfx/renderer_backend.hp), [GL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) and [Metal backend](../../wfsource/source/gfx/metal/backend_metal.mm). A custom effect on one surface shows that extension is possible. Repeatable artist control takes more work. The [lighting survey](2026-12-25-lighting-capabilities-survey.md) compares the low-end paths feature by feature and ranks the gaps.

![Bevy bloom example with luminous coloured spheres and parameter readout](2026-12-20-engine-comparison/bloom.png)

*Bevy contributors · [3D Bloom](https://bevy.org/examples/3d-rendering/bloom-3d/) · [published screenshot](https://github.com/bevyengine/bevy-website/blob/main/static/screenshots/3D%20Rendering/bloom_3d.png). Interactive controls let an artist judge light spread and exposure against a dark background.*

[Bevy’s render graph](https://bevy.org/) is useful for engineering teams that want to compose passes in code. [PlayCanvas](https://github.com/playcanvas/engine) provides physically based materials, clustered lighting, shadows and WebGL 2 or WebGPU rendering. Those two engines expose different ways to customize the pipeline. A team building a browser-based product viewer should test material fidelity after import, shader compilation delay, image-based reflections and colour management before optimizing geometry.

### From an object to a world

![Unity terrain covered in grasses among rocks and hills](2026-12-20-engine-comparison/grass.png)

*Unity Technologies · [Terrain with grass, Unity 2022.3 manual](https://docs.unity3d.com/2022.3/Documentation/Manual/terrain-Grass.html). The terrain tools are the authoring example. The image alone does not establish which rendering mode was used.*

A grass field, a crowded street and an animated crowd stress different systems. Terrain grass needs cheap distant detail and controlled overdraw. Buildings need visibility and streaming. Characters add skinning, animation evaluation and AI. Test them separately.

- **Drawing many rigid objects.** Unreal’s [instanced components](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-static-mesh-component-in-unreal-engine), [Unity instancing](https://docs.unity3d.com/6000.0/Documentation/Manual/GPUInstancing.html), [Godot MultiMesh](https://docs.godotengine.org/en/stable/classes/class_multimesh.html), [PlayCanvas buffers](https://developer.playcanvas.com/user-manual/graphics/advanced-rendering/hardware-instancing/) and [Bevy automatic batching](https://bevy.org/examples/shaders/automatic-instancing/) solve related submission problems. World Foundry’s [static meshes](../../wfsource/source/gfx/glpipeline/static_mesh.cc) cache geometry but can select a different set of faces per view. The [compiler](../../wftools/levcomp-rs/src/asset_registry.rs) already shares a mesh filename within an asset slot. The [loader](../../wfsource/source/gfx/rendobj3.cc) allocates per-object geometry and [GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) flushes batches at transform changes. Evaluate [offline reuse and static merging](../plans/2026-12-20-offline-mesh-reuse.md) before adding runtime machinery. Independent motion rules out a simple static merge.
- **Animating characters.** The [spotted ray](../plans/2026-12-21-unified-animation/ray.mp4) combines a shape key, five weighted joints and procedural motion on one mesh. The [unified CPU pose](../plans/2026-12-21-unified-animation.md) accepts script-driven rotations. A character animator still needs to import and blend clips, retarget them to a second rig, inspect a pose, align foot contact and place events along a motion with root translation.
- **Scaling down.** Unreal’s [standard mobile paths](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) exclude desktop features such as Nanite and Lumen. Unity 6.0’s [URP GPU Resident Drawer](https://docs.unity3d.com/6000.0/Documentation/Manual/urp/gpu-resident-drawer.html) excludes OpenGL ES. Godot’s [Compatibility renderer](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) is the web path. Choose the minimum target before commissioning materials.

![Chrome WebGL 2 capture of the PlayCanvas instancing example with many metallic cylinders](2026-12-20-engine-comparison/playcanvas.png)

*Local screenshot · Chrome with SwiftShader, PlayCanvas Engine 2.25.0 · [official Instancing Basic example](https://github.com/playcanvas/engine/blob/main/examples/src/examples/graphics/instancing-basic/example.mjs). I ran the sample locally with its environment atlas, a local import map and WebGL 2 selected. The 1,000 cylinders share a material and a static matrix buffer. This is a software-rendered appearance check.*

### What a defensible performance comparison requires

Use the same assets, transforms, resolution, camera path, simulation inputs and target hardware. Run two comparisons. First match output using features the candidates share. Then let each team tune to the same art brief and record how much work that took. This distinguishes a renderer comparison from a production comparison.

| Workload | Control or sweep | Publish |
|---|---|---|
| Sprite arena and menu | Sprite count, UI text and atlas changes | Presented FPS over time, worst scrolling sections, draw events and input response. |
| Interior and outdoor scene | Same lights, shadow targets, camera and materials | FPS by camera segment, shader compilation stalls, texture residency and images of the same views. |
| Characters and vehicles | Same number of active bodies, bones, contacts and AI updates | FPS over time, simulation work per update, memory and behavioural differences. |
| Streaming and recovery | Repeat an area transition, background/resume, context recreation and repeated reload | Peak memory, steady-state drift, missing assets, recovery failures and time to useful interaction. |
| Online match | Same network conditions, update frequency and participant count | Client FPS, server capacity, correction frequency, bandwidth and recovery under packet loss. |

Record engine version, build flags, hardware, renderer, refresh, quality settings and exact windows. Separate presented and engine FPS. Use warm-up, complete windows and repeated baselines. Change independently tested features live where supported. Record packaging or restart boundaries where they prevent that. If timing is expressed in scanlines, state the reference refresh and scanline count and distinguish normalized equivalents from physical scanout.

## 06 · Platforms, collaboration and release engineering

### Platform reach

“Supported” means a documented path exists for the named target. It does not guarantee store approval, sustained performance, identical shaders or a working third-party plugin. The World Foundry column of evidence reflects this checkout.

| Engine | Desktop and mobile | Browser | Console, XR and special cases |
|---|---|---|---|
| World Foundry | [Linux, Android, macOS and iOS build paths](../../CMakeLists.txt). [Metal evidence](../plans/2026-12-20-impasto-all-platforms.md) distinguishes macOS from iOS Simulator. No contemporary Windows release verified here. | Emscripten and WebGL 2 player plus a collaborative editor. | [Embedding](../plans/2026-05-18-engine-external-gl-context.md) and [Android TV](../../android/screensaver/README.md) are concrete uses. No current console certification or production XR path verified. |
| Unreal Engine | [Packaging](https://dev.epicgames.com/documentation/unreal-engine/packaging-your-project) for desktop, mobile and authorized consoles. Verify target toolchains. | [Pixel Streaming](https://dev.epicgames.com/documentation/unreal-engine/pixel-streaming-in-unreal-engine) sends a remote render to a browser. It requires a host, bandwidth and an input round trip. | [OpenXR workflows](https://dev.epicgames.com/documentation/unreal-engine/developing-for-xr-experiences-in-unreal-engine) and established platform integrations. Check the specific headset and SDK. |
| Unity | [Unity 6 player requirements](https://docs.unity3d.com/6000.0/Documentation/Manual/system-requirements.html) cover major desktop and mobile systems. | Local web player with platform restrictions. Check plug-ins, threading and browser memory. | [Console eligibility](https://unity.com/solutions/console) and [OpenXR package](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.xr.openxr.html) must be validated for the release. |
| Godot | Native desktop and mobile exports. | [Local web export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html) uses Compatibility. Check C# and web hosting requirements before choosing the stack. | [Console ports and providers](https://godotengine.org/consoles/) and [XR documentation](https://docs.godotengine.org/en/stable/tutorials/xr/index.html). Plan the console route explicitly. |
| PlayCanvas | Desktop and mobile browsers. Native distribution needs a host or packaging strategy. | Web-native delivery and integration with page UI. Test real mobile browser limits. | [WebXR](https://developer.playcanvas.com/user-manual/engine/) where supported. Confirm device, browser and permission behaviour. |
| Bevy | [Windows, macOS, Linux, iOS and Android](https://bevy.org/). Test plugins on every selected target. | [WebGL 2 examples](https://bevy.org/examples/) demonstrate a local web path. | Treat console or XR as a separate port and support assessment. No production support assumed from desktop compatibility. |

### What happens after a developer presses Play?

| Stage | World Foundry | Comparison and acceptance test |
|---|---|---|
| Collaboration | [CRDT synchronization tests](../../engine/crdt/wfcrdt_sync_test.cpp), [presence and calls](../plans/2026-05-21-voice-video-collab.md). | Compare a concurrent editor session with a Git-based prefab or subscene workflow. Record lost edits, conflict resolution effort and restoration from history. Include binary art changes. |
| Build and test | CMake, [local CI](../plans/2026-11-14-local-ci.md), [Blender compatibility tests](../plans/2026-05-21-blender-version-test-matrix.md) and device jobs. | Compare [Unreal Gauntlet](https://dev.epicgames.com/documentation/unreal-engine/gauntlet-automation-framework-overview-in-unreal-engine) and [Unity Test Framework](https://docs.unity3d.com/6000.0/Documentation/Manual/com.unity.test-framework.html). Require a clean checkout to build, launch a level and report a content failure. |
| Inspect a frame | [Runtime counters](../../wfsource/source/game/runtime_profile.hp), image capture and object diagnostics. | Match [Unity Frame Debugger](https://docs.unity3d.com/6000.0/Documentation/Manual/FrameDebugger.html) or [PlayCanvas profiler](https://developer.playcanvas.com/user-manual/optimization/profiler/) on a concrete question. Identify the object, material or script responsible for a regression. |
| Ship content | Compiled level packages and manifests, platform-specific hosts. | Compare full replacement with a small asset patch. Record download size, atomic activation, cache cleanup, recovery after interruption and rollback to a known version. |
| Run a service | The [device coordinator](../device-coordinator.md) manages shared test hardware. | Production identities, entitlement checks, matchmaking, telemetry, consent, crash symbolication and player support need separate owners. Test loss of connectivity and a backend outage. |
| Sustain a product | Source is available to the team. Maintainers own ports, regressions and documentation. | Assign who upgrades an OS SDK, fixes a driver regression and migrates saved games. Test an engine upgrade on a release branch before planning a wider migration. |

**Two release risks stand out for World Foundry.** First, prove a supported Windows build and distribution path before targeting mainstream PC games. A Linux executable and an earlier [Steam plan](../plans/2026-04-17-steam.md) do not settle Windows compatibility, Steamworks integration or controller certification. Second, build an external adoption test. A developer unfamiliar with the repository should be able to install the tools, open an example, change a mechanic, diagnose an error and export a working build using published instructions.

### Engineering quality and development practices

**World Foundry’s strongest engineering evidence is the ability to trace a change from source through a packed level to a measured result on a device.** The December 21 mesh sweep is a useful example. The team checked 1,217 actor bindings and compared fixed frames across 18 levels. A bad packing step surfaced during a load test. Tests for the clownfish fins and Pier Boogie also caught assumptions about a one-to-one relationship between actors and packed models. Those are different failure modes, and a file-size comparison alone would have missed them.

| Practice | Evidence in World Foundry | What to verify next |
|---|---|---|
| **Reproducible builds and regression testing** | The [clock build check](../../scripts/clocks-levels.sh) detects stale generated files. [Build-node tests](../../tests/test_build_node.py) and [dependency tests](../../tests/test_clock_dependencies.py) exercise incremental rebuild decisions. | Build on two clean machines with recorded tool versions. Compare output hashes, explain any nondeterministic fields and verify that editing one shared input rebuilds exactly its dependants. |
| **Cross-platform renderer verification** | The [Impasto results](../plans/2026-12-20-impasto-all-platforms.md) distinguish desktop and Android runs, Chrome WebGL context recovery, macOS and iOS Simulator. | Publish one matrix per shader with reference frames, tolerated differences and fallback results. Separate physical iOS from simulation and hardware WebGL from software rendering. |
| **Live A/B tests on physical hardware** | [Gompa on Cast1](2026-12-20-material-overrides.md#live-comparison-in-gompa) measured **29.45 → 29.40 → 29.46 FPS** for original, shared and original dancers in one process. Six extra draws produced no clear FPS change in that view. | Preserve the camera, pose, settings and complete windows. Repeat on another device class and expose which actors account for the extra draws. |
| **Offline optimization and binary validation** | The [mesh sweep](2026-12-21-level-mesh-sweep.md) saved **950 KiB net** across 69 top-level files. The [verifier](2026-12-21-level-mesh-sweep/verify.py) checked asset slots, references and effective materials. | Turn the checks into a reusable build report that names affected actors and distinguishes raw model bytes, aligned file size and bundle size. Measure runtime memory separately. |
| **Concurrent editing** | A [CRDT shared document](../../engine/crdt/wfcrdt.hpp) and [synchronization tests](../../engine/crdt/wfcrdt_sync_test.cpp) cover how edits converge. A merged document can still reference a deleted asset. | Disconnect one author, delete the shared handle and edit its placement offline. Reconnect, resolve the conflict, save and rebuild. Both clients must agree on a valid result or show the same recoverable error. |
| **Schema-driven authoring** | [Settings generation](../../scripts/gen-settings-capabilities.py) produces controls from object definitions. [Catalog tests](../../tests/test_settings_capabilities_catalog.py) check the generated interface. | Change a field’s range and default once. Verify the editor, packaged form and remote control agree on the label, accepted values, persisted value and reset behaviour. |
| **Investigations with measured evidence** | The [renderer investigation](../plans/2026-12-20-material-shaders.md) and [level inventory](2026-12-21-level-mesh-sweep/levels.csv) preserve decisions and measurements that another developer can inspect. | Have a second developer reproduce one reported result from a clean checkout using only the recorded revision, inputs, commands and pass criteria. Publish deviations alongside the result. |

The project records expose more internal detail for World Foundry than vendor manuals provide for the other engines. To compare engineering outcomes fairly, give each team the same broken asset reference, shader fallback and interrupted release. Measure detection, diagnosis, recovery and whether the next build catches a recurrence. Keep those results separate from the time a specialist needs to make an edit.

## 07 · Licensing, ecosystem and total cost

### Who owns which obligations?

| Engine | Source and commercial model | Budget for |
|---|---|---|
| World Foundry | The [core source notice](../../wfsource/source/game/level.cc) specifies [GPL version 2](../../wfsource/COPYING). Check other modules, linked dependencies and content separately. | Distribution review, dependency inventory, platform maintenance, documentation and support. Assess intended distribution before choosing closed SDKs or middleware. |
| Unreal Engine | [Source access](https://www.unrealengine.com/ue-on-github) under Epic’s terms. [Licensing](https://www.unrealengine.com/license) distinguishes royalty-bearing products and seat arrangements. | Determine the applicable product category, reporting duties, seats and console access. Include source-fork merges and build infrastructure. |
| Unity | Proprietary [plans and eligibility](https://unity.com/products). Public C# reference material differs from [engine source access](https://unity.com/products/source-code). | Eligible seats, source support if required, platform entitlements, commercial plugins and upgrade testing. |
| Godot | [MIT-licensed engine](https://godotengine.org/license/). Third-party packages and artwork may differ. | Porting providers, specialist support and ownership of local engine modifications. |
| PlayCanvas | [MIT runtime](https://github.com/playcanvas/engine) with separately priced [editor and hosting plans](https://playcanvas.com/pricing). | Private projects, team permissions, storage, bandwidth and a self-hosting or data export plan. |
| Bevy | [MIT or Apache 2.0](https://bevy.org/) for the engine. Review each Rust crate and asset. | Tooling integration, plugin maintenance, release migration and training in Rust and ECS design. |

Treat this as a procurement checklist. Obtain current terms for the product, organization, distribution channel and jurisdiction before release. An engine licence cannot grant rights to all imported models, sounds, fonts or marketplace packages.

### Ecosystem depth is an engineering cost

[Fab](https://www.fab.com/) and the [Unity Asset Store](https://assetstore.unity.com/) give teams commercial sourcing options. Godot’s [Asset Library](https://docs.godotengine.org/en/stable/community/asset_library/what_is_assetlib.html) and the [Bevy ecosystem](https://bevy.org/assets/) provide different discovery and support models. PlayCanvas teams can use the web ecosystem along with engine-specific components. World Foundry can benefit from Blender’s ecosystem, but an imported mesh does not bring along a working inventory, vehicle controller or quest editor.

For any plugin, check licence, source availability, supported engine versions, test coverage, target compatibility, release history, maintainer response and the cost of removing it. For internal World Foundry tools apply the same test. One experienced maintainer can unblock work rapidly and also become the only person able to fix a release.

### Compare the cost of the same deliverable

Estimate **total cost over the planned support period** as labour for development, tools, onboarding, migration and maintenance, plus seats or royalties, plugins, infrastructure, service operation, external ports and QA. Separate one-time work from recurring work. Calculate low, likely and high cases with the team’s own rates and release forecasts.

| Cost driver | Evidence to collect | What can reverse a decision |
|---|---|---|
| Existing investment | Reusable art, scripts, build recipes, tests and work needed to port them. | Ignore sunk effort that cannot be reused. Include the future cost of replacing working tools. |
| Iteration | Hours for a new user and an experienced user to make the same change. | A small bypassed handoff repeated hundreds of times may outweigh a licence charge. |
| Support | Release branches, upgrade rehearsals, average time to resolve an issue and number of qualified maintainers. | A support contract or maintained package may be cheaper than carrying a custom fork. |
| Infrastructure | Build machines, hosting, storage, egress and concurrent streamed sessions. | Local browser execution and remotely rendered sessions have fundamentally different cost curves. |
| Exit | Export source art, materials, logic, assets, saved games, test evidence and build documentation. | An engine can expose source while its project data still makes a migration expensive. |

**Illustrative break-even.** Suppose a reusable import tool costs 20 engineer-days and two days per release to maintain. If it saves six days of manual work per release, it breaks even at five releases. If it saves only three days, break-even moves to twenty releases. These are hypothetical inputs. Measure saved labour and maintenance on a small project before funding a tool used across the portfolio.

## 08 · A general strategy for World Foundry

**Compete on the distance between an idea, a shared edit and a verified build.** The highest-return investments are the ones that help unrelated projects, make existing capability easier to discover and reduce dependence on a specialist.

![World Foundry priorities arranged as common foundations, genre-specific investments and release evidence](2026-12-20-engine-comparison/strategy.svg)

### Invest once across projects

| Priority | Capability | What would count as progress |
|---|---|---|
| 1 | **A reliable project and asset workflow.** Stable references, reusable object hierarchies, inspectable overrides, dependency tracking and predictable reimport. | Replace an asset used by ten objects across two levels. Preserve intentional local changes and produce an actionable report for broken references. |
| 2 | **Debugging from scene to source.** Link a selected object to its owner, live state, active script, last writes and draw events. | An unfamiliar developer diagnoses a wrong collision flag and a rendering regression using tools and documentation alone. |
| 3 | **Portable project creation and release.** A documented starter project, reproducible tool versions, automated export and platform support matrix. | A second machine produces working builds from a fresh checkout. Publish results by OS, architecture, renderer and real-device coverage. |
| 4 | **Reusable player-facing systems.** Input actions and rebinding, focus navigation, localization, save schemas, migrations and audio groups. | A second game reuses a controller menu, language switch and save upgrade without duplicating game-specific code. |
| 5 | **Collaborative editing that survives production failures.** Track source ownership, asset versions, offline changes, conflicts and rebuilds. | Disconnect one author, change a shared asset, reconnect, save and rebuild. Both users see the same valid scene or a clear recoverable conflict. |

### A first production trial

1. **Make changes traceable.** Give each reusable object a stable identity. Show the source asset, instances, overrides and build dependencies from a selected actor. Start with the ten-door change and include one deliberately broken reference.
2. **Give specialists a complete edit cycle.** Use the existing schema and live controls for material instances first. Follow with clip and camera scrubbing, then audio routing. Require each edit to survive save, reopen and a clean build before adding more controls.
3. **Prove the handoff.** Have a second author modify the shared object during a disconnect. Once the team resolves the change, rebuild on another machine and run a fixed capture on the target. A producer should be able to identify the changed dependency and roll it back.

Prioritize the task that repeatedly needs an engineer or loses work. If specialists can complete the task through Blender and the current editor, keep that workflow and invest in the next demonstrated gap.

### Select deeper capabilities by product

| If the product needs… | Invest or integrate | Evidence before making it a general engine commitment |
|---|---|---|
| Illustrated 3D and product visualization | A material model with predictable colour, authorable lighting, shadows, animation and scalable post effects. | Two visually distinct scenes survive interchange and meet quality targets on the weakest renderer. |
| Platformers and adventure games | Character animation, camera tools, collision visualization, navigation and AI inspection. | Two body types share motion clips and a designer can debug an unreachable destination. |
| Large scenes and simulation | Linked assets, offline batching, spatial visibility, streaming, LOD and scheduling. Consider GPU instancing for measured submission bottlenecks. | A measured workload establishes which resource limits scale. Demonstrate recovery after unloading and revisiting an area. |
| Multiplayer | Choose authority, transport, prediction, persistence and service boundaries together. | Replay a recorded match under latency, packet loss, reconnect and incompatible client versions. |
| 2D-first production | Evaluate importing a focused toolkit, adding a dedicated 2D path or using an existing 2D engine for that product. | Compare a tile editor, animated sprites, collision layers and UI on a complete playable level. |
| Console, XR or regulated deployment | Establish rights, target hardware access, input constraints and certification obligations first. | A partner-supported build passes the relevant lifecycle and distribution requirements. |

### How to make the comparison falsifiable

Run a small selection trial with World Foundry and the strongest alternative for the proposed product. Use the same art and behaviour brief, an experienced user and a newcomer, matching target devices and a clean starting environment. Disclose prior knowledge and allow onboarding. Separate setup time from repeated edits.

1. **Create.** Build a small room with a locked door, moving character, four sound cues and a controller-driven menu. Save, exit and reload.
2. **Change.** Replace the door asset, move an activation volume, add a second language and fix an injected script error. Record handoffs and lost overrides.
3. **Collaborate.** Have two authors edit related objects, go offline, reconcile and rebuild from version control.
4. **Deliver.** Package two targets, capture the same gameplay, patch one asset and restore an older save. Record failures and recovery work.
5. **Decide.** Eliminate candidates that fail a non-negotiable platform, licence or workflow requirement. Compare the remaining options on delivered quality, iteration, operating cost, release risk and ability to exit. Publish raw results with assumptions.

**Conclusion.** For a new general-purpose engine evaluation, start with Godot as the broad open-source reference, Unity for integration and production tooling, and Unreal for complex 3D production. Include PlayCanvas where the browser is the product and Bevy where architecture ownership drives the choice. Keep World Foundry on the shortlist wherever its live collaboration, controlled content pipeline and native deployment can be shown to save a team time across multiple releases.

*Evidence record · The editor and game images come from this repository or the credited engine publishers. The PlayCanvas cylinder scene was captured locally. The diagrams are original interpretations. The [April technical comparison](2026-04-29-world-foundry-vs-godot.md) and [July collaborative-editor study](2026-07-07-competitive-landscape.md) provide historical context. Feature claims above use the newer code and linked documentation. No new cross-engine benchmark, platform certification or licensing opinion is implied.*
