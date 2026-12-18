<div class="wf-masthead"><img class="wf-logo" src="../../wflogo.png" width="108" alt="World Foundry logo"><span class="wf-wordmark">World Foundry</span></div>

# World Foundry v2: the open game engine from the SourceForge era returns, rebuilt for TVs, phones and the desktop

**DRAFT for review, 2026‑12‑18.** Items in [square brackets] are placeholders to be filled in or confirmed before release; see the checklist at the end.

---

**FOR IMMEDIATE RELEASE**

**[CITY], [RELEASE DATE]**: World Foundry, the open-source 3D game engine first published on SourceForge around 2000 as the World Foundry Game Developer's Kit, returns today as **World Foundry v2**. The engine has been rebuilt from the original source into a modern C++17 engine with a Rust toolchain and Blender as its level editor, and it runs the same level files on Linux, macOS, Android phones and tablets, Google TV devices and the web.

World Foundry v2 ships with a set of finished apps that show what the engine does: a pack of animated 3D clocks, a living aquarium, and a 3D Advent calendar of 24 buildings. They run on hardware as modest as a Chromecast HD, where the release build holds 60 frames per second.

## What is new in v2

- **A modern engine core.** C++17 and CMake, [Jolt Physics](https://github.com/jrouwe/JoltPhysics) for physics, OpenGL on Linux and Android, and Metal on macOS and iOS. A WebGL 2 build runs the engine in the browser: [try it at worldfoundry.org/v2/play](https://worldfoundry.org/v2/play/).
- **Blender is the level editor.** Levels are built in [Blender](https://www.blender.org/) with the World Foundry add-on and exported unchanged to every platform. Author once, ship everywhere.
- **A Rust toolchain.** The level compiler, the asset packer and the texture tools (`levcomp-rs`, `iffcomp-rs`, `textile-rs`) were rewritten in [Rust](https://www.rust-lang.org/). The add-on and command-line tools install as Debian packages from [apt.worldfoundry.org](https://apt.worldfoundry.org/).
- **Forth for game logic.** Actor behaviour is scripted in a compact embedded Forth ([zForth](https://github.com/zevv/zForth)), small enough to run comfortably on a TV stick.
- **Live level settings.** Every level can expose its own settings, such as time of day, how many houses a village has, or how bright the stars are, in a standard settings form. Players change them while the level runs, by remote, touch or keyboard.
- **A collaborative editor.** `wf-edit` lets several people edit the same running level together, natively or in a web browser.
- **Built for the living room.** On Google TV, World Foundry apps work as the device's screensaver. The remote's D-pad drives the game, and a phone on the same Wi-Fi can become a gamepad by scanning a QR code on the TV.

## Ships with

- **World Foundry Clocks**: a pack of 3D clock levels that tell the real time, including Tide Harbour, a triple-axis tourbillon, and cuckoo-clock villages in Dutch, Mexican, Himalayan and Icelandic styles. In Yule Lads' Cove, an Icelandic fishing village, a river winds between turf-roofed houses, smoke rises from the chimneys and the windows light up at night.
- **Aquarium**: a set of tanks with their own species, plants and lighting, from a Thai reef to jellyfish and sea stars, each with its own title card and About page.
- **Advent 24 Buildings**: a 3D Advent calendar of 24 modelled buildings, a door for each day of December, with a night sky of twinkling stars and a moon.

## Quote

"[Quote from the project lead: why bring World Foundry back, and what v2 makes possible.]"
**[Name], [title], World Foundry**

## Availability

World Foundry v2 is [available now / available from DATE] at [worldfoundry.org](https://www.worldfoundry.org/). [Licence: open source under the GNU General Public License, as the original kit was; confirm for v2.] The tools install from [apt.worldfoundry.org](https://apt.worldfoundry.org/). [App availability: Google Play / sideload / other; iOS status.]

## About World Foundry

World Foundry is a 3D game engine and game development kit. It was released as free software on SourceForge around 2000 as the World Foundry Game Developer's Kit (WF-GDK), under the GNU General Public License. Version 2 is a ground-up revival of that code base for today's platforms, with the original level format and actor model carried forward.

## Media contact

[Name]
[Email]
[worldfoundry.org](https://www.worldfoundry.org/)

###

---

## Before release: to fill in or confirm

| Item | Status |
|---|---|
| Release date and city | Placeholder |
| Quote and who gives it | Placeholder; nothing invented |
| Licence for v2 | The original kit was GPL ([docs/LICENSE](../LICENSE)); the repository has no top-level licence file, so confirm |
| How people get the apps (store, sideload) | Placeholder |
| iOS | Builds and runs in the iPhone and iPad simulators only; touch input not done; no real device yet ([porting status](../porting-status.md)). Kept out of the "runs on" list on purpose |
| Web build | Live at [worldfoundry.org/v2/play](https://worldfoundry.org/v2/play/) with the demo levels, linked in the release; its levels are the classic-game demos, so check they suit a press audience |
| Collaborative editor's web version | Confirm it is ready to be named in public |
| Original authors and studio | Not named, because the repository does not record them clearly; add if wanted |
| Classic-game recreations in the repository | Left out: they use other companies' characters and trademarks |
