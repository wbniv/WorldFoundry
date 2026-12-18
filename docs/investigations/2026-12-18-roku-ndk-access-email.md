# Email to Roku: native access for World Foundry

Draft of 2026‑12‑18. Not sent. Paste it into Roku's [Partner Success contact form](https://developer.roku.com/contact), which promises a reply within two business days. Background: [the Roku feasibility report](2026-12-17-roku-port-feasibility.md).

## Subject

Native (NDK) access request: World Foundry 3D engine and screensavers

## Message

Hello,

I'm the developer of World Foundry, a real-time 3D game engine written in C++, and of a set of 3D screensavers built on it: aquarium tanks, animated clocks and an Advent calendar. I'd like to bring them to Roku and am writing to ask for access to native development (the NDK).

Why native: the engine is about 30 years of C++ with its own renderer, physics and scripting. I've studied the public routes. BrightScript and SceneGraph have no 3D drawing API, and the RSG 2.0 SDK runs TypeScript without WebAssembly, so none of them can run the engine. Native code with OpenGL ES is the only way to port it.

What already works: the same engine runs today on Linux, macOS, Android phones and tablets, and Chromecast with Google TV. On a Chromecast HD (four Cortex-A35 cores, 32-bit ARM) the aquarium runs at 60 frames per second, which is hardware in the same class as current Roku players. The engine uses a fixed 64 MB memory arena, and I'm prepared to write an OpenGL ES 2.0 renderer for Roku devices.

Why screensavers: they need no account, no sign-in and no streaming, they run unattended for hours, and viewers have shown they value a good aquarium on Roku. I'd build them to your screensaver and certification requirements.

My questions:

- Is NDK access available to an independent developer for this, and what are the terms and the process?
- Can a native app be published as a screensaver?
- If native access isn't possible, is WebAssembly or a 3D drawing API planned for RSG 2.0?

I'm glad to send builds, video of the screensavers running on a Chromecast, or the source, and to sign an NDA.

My background is in game console and embedded development. My CV: [https://biohack.net/cv/](https://biohack.net/cv/)

Thank you for your time.

Will Norris<br/>
World Foundry<br/>
[https://biohack.net/cv/](https://biohack.net/cv/)

## Before sending

- [ ] **Add** your Roku developer account email or ID, if you have one, and a link to a video or the project page. They are left out because they could not be confirmed.
- [ ] **Check the CV is current.** The link goes to the page on your own site, which the site's colophon calls an older "CV archive" page.
- [ ] **Check** the "about 30 years" figure and the Advent calendar mention. Both come from a reading of the repository.
- [ ] **Expect a no.** Forum reports say NDK access goes only to companies with an existing Roku partnership: see [Access to NDK for Roku](https://forum.developer.roku.com/t/access-to-ndk-for-roku/6698) and [NDK access and general Roku responsiveness](https://community.roku.com/t5/Roku-Developer-Program/NDK-access-and-general-Roku-responsiveness/m-p/305405). The third question is there so that a refusal still returns something useful.

**Email alternative.** Forum posts name `partnersuccess@roku.com` and `partners@roku.com`, but neither could be confirmed as still monitored ([forum thread](https://community.roku.com/t5/Roku-Developer-Program/is-partners-roku-com-still-a-good-address/td-p/363004)). The form is the safer route.

The screensaver rules the email refers to are on Roku's [Screensavers page](https://developer.roku.com/dev/docs/screensavers).
