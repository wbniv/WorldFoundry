# Can World Foundry run on Roku?

2026‑12‑17 · Desk research: Roku's current developer documentation and forums, plus World Foundry's own measurements on the Chromecast HD. Nothing was built for, or run on, a Roku. Updated 2026‑12‑18 with our own measurement of the Hermes interpreter on the PC.

## The answer

**The engine cannot be ported to any Roku model today. The hardware could run it; Roku's software rules do not let it in.** World Foundry needs to run compiled code and to draw triangles with the GPU. Roku gives ordinary developers neither.

- **Native C++ is for selected partners only.** The public kit that allowed it, the IDK, is gone.
- **WebAssembly is refused** by Roku's new TypeScript runtime, so the existing web build cannot run there either.
- **There is no public 3D drawing API** on any model. Apps get rectangles, lines, text and images.
- **Rewriting the engine in Roku's languages would be far too slow:** roughly 7 to 10 FPS of processor time alone for the simplest fish tank, and 1 to 2 FPS for a full level (estimate from a measured slowdown, [explained below](#rewriting-it-in-typescript-estimated)).

**What can work is shipping the pictures, not the engine:** render a tank on the PC, and have a small Roku app play the results as sprites. Another developer already does this with an aquarium at about 60 FPS on a current Roku stick.

**Recommendation: do not port the engine.** If Roku matters as a market, make one sprite-based aquarium screensaver. The timing is unusually good: Roku announced that its own popular aquarium screensaver would end on 2026‑12‑01.

## Which models?

Roku's [hardware table](https://developer.roku.com/dev/docs/hardware) (updated 2026‑12‑08) lists 58 rows that still receive the current Roku OS: 21 in production and 37 older. Another 20 are discontinued and frozen on old versions.

| Group | Rows | Examples | If Roku granted native access | Sprite app |
|---|---:|---|---|---|
| **OpenGL ES 3.2**, 1.5 GB | 1 | 4K Roku TV "Thompsons" T120000X (2026) | **Best fit.** The only row that meets the engine's OpenGL ES 3.0 requirement as it stands | Yes |
| **OpenGL ES 2.0, 2 GB** | 6 | Ultra 4850X (2024), 4800X, 4670X; TVs J000X, M000X | Good, after an OpenGL ES 2.0 renderer is written | Yes |
| **OpenGL ES 2.0, 1 to 1.5 GB** | 30 | Streaming Stick Plus 3830X (2025), Streaming Stick 4K 3820X and 3820X2, Express 4K 3940X | Plausible, same renderer work; nearest to the Chromecast HD | Yes; proven on the Stick Plus |
| **OpenGL ES 2.0, 512 MB** | 18 | Streaming Stick 3840X (2025), Express 3960X, many 720p TVs | Simplest levels only; memory is the risk | Yes, at 720p |
| **No GPU API, MIPS processor, 512 MB** | 3 | Express 3700X, Express+ 3710X, Roku TV 5000X | No | Yes, if it uses no free rotation |
| **Discontinued** | 20 | Roku 4, Roku 1, 8K TV E000X | No | Not worth supporting |

Two rules affect the choice of model:

- A store app cannot target only the fast ones. [Certification rule 3.1](https://developer.roku.com/dev/docs/certification) requires it to be available, and reasonably fast, on every Roku that receives the current OS. That includes the three without a GPU.
- Roku checks the performance rules on the Streaming Stick+ 3810X or the Premiere+ 3921X, so one of those is the reference device.

The OpenGL column describes the chip, not what an app may use. Roku does not publish GPU models, and gives no clock speed for most players.

## Every route in

| Route | Can it run World Foundry? | Status |
|---|---|---|
| **NDK** (native C/C++) | Yes, with a new renderer | Closed. [A developer's account](https://fzco.wackymango.net/roku-idk/) says only a few publishers, such as Netflix and Google, get it |
| **IDK** (public native kit, 2021) | Yes, for personal sideloading | Withdrawn. It offered OpenGL ES 2.0, remote input, audio and video. The same account says it "is no more", and its documentation pages now return 404 |
| **WebAssembly** | No | A developer testing the new SDK got [`WebAssembly not supported`](https://forum.developer.roku.com/t/rsg-2-0-hermes-optimisation-access-and-real-time-emulation-feasibility/12115) |
| **TypeScript** (RSG 2.0 SDK, beta) | Only as a rewrite, and far too slowly | Sideload only; [publishing is targeted for about September 2027](https://forum.developer.roku.com/t/dev-summit-2026-q-a-recap/11740) |
| **BrightScript 2D** | No; sprites only | Open, publishable now |
| **Mirroring** from a phone or computer | Yes, running on the other device | Needs no Roku app, on models that support it; good for a demo, not a product |
| **Video** of a level | The picture, not the engine | Open for apps, but [not allowed in screensavers](https://developer.roku.com/dev/docs/screensavers) |

```mermaid
flowchart TD
    A["World Foundry on Roku"] --> B{"Native code<br/>allowed?"}
    B -->|"Partners only"| C["NDK port:<br/>new GLES 2.0 renderer"]
    B -->|"Everyone else: no"| D{"What must<br/>reach the TV?"}
    D -->|"The live engine"| E["Mirror from a phone<br/>or computer"]
    D -->|"The look of a level"| F["Pre-rendered sprites<br/>in a small Roku app"]
```

**The new SDK does not open the door.** Its shader feature, the [Effect node](https://developer.roku.com/dev/docs/rsg-sdk-effect), applies only Roku's predefined corners, borders and gradients. Developers also cannot load their own compiled JavaScript: [Roku staff said on 2026‑12‑01](https://forum.developer.roku.com/t/rsg-2-0-sideloaded-compile-ts-build-fails-with-compiled-hbc-not-permitted/11913) that only bytecode compiled by Roku's cloud or on the device is accepted.

## Performance

### With native access: probably fine

These are World Foundry's processor times on the Chromecast HD, which has four Cortex-A35 cores. Most Rokus with a named processor use the Cortex-A53 or A55, generally faster designs, so a native port should land in the same range or better. That is inference, not measurement.

| Level, on the Chromecast HD | Processor time per frame | Triangles | Result |
|---|---:|---:|---|
| [One-fish aquarium](../plans/2026-10-02-aquarium-tiger-barbs.md#comparison-tables-and-required-deltas) (B1) | 4.9 ms | 1,443 | 59.8 FPS |
| [Aquarium with 29 tiger barbs](../plans/2026-10-02-aquarium-tiger-barbs.md#comparison-tables-and-required-deltas) (P2 animated, an early version) | 21.5 ms | 3,286 | 38.7 FPS |
| [Cloudgate Gompa](2026-12-12-gompa-30-fps-and-snow-summary.md#where-the-frame-time-goes) (original waterfall, before mipmaps) | 31.9 ms | about 35,000 | 18.9 FPS |

Gompa's triangle count comes from [a later run of the same view](2026-12-05-gompa-path-to-30-fps.md). Its slowest part was texture sampling, so a Roku's unknown GPU matters as much as its processor.

### Rewriting it in TypeScript (estimated)

Roku's SDK runs TypeScript on Hermes, an interpreter. **We measured it: Hermes is 20 to 30 times slower than compiled C on engine-like work.**

The test is a small benchmark of the three jobs a software-drawn engine does, written twice with the same arithmetic: in C ([hermes-bench.c](2026-12-17-roku-port-feasibility/hermes-bench.c)) and in JavaScript ([hermes-bench.js](2026-12-17-roku-port-feasibility/hermes-bench.js)). The C was compiled with `gcc -O2`. The JavaScript ran in the Hermes command-line tool from the [v0.13.0 release](https://github.com/facebook/hermes/releases/tag/v0.13.0), which reports itself as release 0.12.0.

| Job | Compiled C | Hermes | Slowdown |
|---|---:|---:|---:|
| Transform and light 3,286 triangles | 0.66 ms | 19.1 ms | 22 to 29 times |
| Transform and light 25,000 triangles | 5.7 ms | 166 ms | 25 to 29 times |
| Sort 1,658 triangles and split them into sprites | 0.15 ms | 3.9 ms | 24 to 25 times |
| Fill textured, depth-tested pixels | 34 ns each | 945 ns each | 22 to 28 times |

Times are the best of seven runs. Each slowdown range runs from the ratio of the median times to the ratio of the best times. An earlier set of seven runs gave 20 to 30 times. Node.js, which compiles JavaScript as it runs, was 4 to 15 times faster than Hermes on the same file across both sets. To repeat the measurement, run [run.sh](2026-12-17-roku-port-feasibility/run.sh); both sets are in [results-2026-12-18.txt](2026-12-17-roku-port-feasibility/results-2026-12-18.txt).

Applying 20 to 30 times to the table above:

| Level | Native | Estimated in TypeScript | Best possible rate |
|---|---:|---:|---:|
| One-fish aquarium | 4.9 ms | 100 to 150 ms | 7 to 10 FPS |
| 29 tiger barbs | 21.5 ms | 430 to 650 ms | about 2 FPS |
| Cloudgate Gompa | 31.9 ms | 640 to 960 ms | 1 to 2 FPS |

This is still an order of magnitude, not a prediction:

- **It ran on the PC, not a Roku.** The processor was an Intel Core i7-1185G7, and the machine was busy with other work throughout, so the absolute times are inflated. The runs were interleaved, so the ratios should hold. An ARM processor may give a different ratio.
- **Roku's Hermes version is unknown,** and may be newer than the one tested.
- **The benchmark is not the engine.** It is about 30 lines of arithmetic on typed arrays, which is the kind of code an interpreter handles best.
- **Drawing is left out,** because Roku has no usable API for it.

A [public benchmark](https://github.com/KusStar/benchmark-static-hermes) by someone else gives a similar figure. Its numeric test took interpreted Hermes 841 ms, against 53 ms when compiled ahead of time and 35 ms in Chrome's engine: 16 to 24 times slower.

**A real Roku result agrees.** The developer who tried WebAssembly also ran a Game Boy emulator in the new SDK. It took [about 468 ms per frame](https://forum.developer.roku.com/t/rsg-2-0-hermes-optimisation-access-and-real-time-emulation-feasibility/12115), some 28 times too slow for a 1989 handheld.

Roku says a faster, ahead-of-time Hermes is [on the Hermes roadmap, with no date](https://forum.developer.roku.com/t/dev-summit-2026-q-a-recap/11740). It would fix the calculation, but not the missing 3D drawing.

### Faking triangles with sprites

There is one trick. A flat-coloured triangle can be split into two right triangles, each drawn as a tinted, stretched and rotated image. Models that report [`full_rotation`](https://developer.roku.com/dev/docs/ifscreen) allow the free rotation this needs.

It is not worth pursuing for existing levels. The best public figure is 399 tiles at 60 FPS, or about 200 triangles at two tiles each, against 1,443 for the one-fish aquarium. That test may not have reached the limit, but textures, depth testing and per-pixel fog would still be missing, and whole-pixel positions would leave visible cracks.

### Pre-rendered sprites: proven

[Melly's Aquarium](https://github.com/jbhicks/mellys-aquarium) renders 3D fish on a PC and plays them as sprites in BrightScript. Its author reports an 18.3-hour run on a Streaming Stick Plus (3830R) at about 59 to 60 FPS in daytime scenes, with no errors. It is also a direct competitor for the same gap.

Its limits would be ours too:

- **Image memory:** allocation starts to fail at about 51 to 52 MiB of uncompressed images on that stick, so few fish, angles and frames fit at once.
- **Package size:** [4 MB at most](https://forum.developer.roku.com/t/is-there-a-pkg-file-size-limit-of-4mb/11675). Our November aquarium's level data alone is 25 MB uncompressed, so most images would have to be downloaded.
- **Screensaver rules:** no video and no interaction, though a [settings screen is allowed](https://developer.roku.com/dev/docs/screensavers).

## What a native port would take

Only relevant if Roku granted NDK access. Its terms and contents are not public, so this covers our side only.

| Part | Work |
|---|---|
| **Renderer** | The largest job. The [OpenGL backend](../../wfsource/source/gfx/glpipeline/backend_modern.cc) needs ES 3.0: version 300 shaders, vertex array objects, `texelFetch` palettes, single-channel textures and mip-level limits. All need ES 2.0 replacements, except on the Thompsons TV |
| **Platform layer** | New window, remote, audio, file and suspend/resume code beside the [existing ones](../../wfsource/source/hal/) |
| **Processor** | Little. The engine already ships a 32-bit ARM build for the Chromecast HD |
| **Memory** | The engine reserves 64 MB before textures. Comfortable at 1 GB, uncertain at 512 MB |
| **Package** | The 32-bit engine library is 3.2 MB uncompressed, close to the 4 MB cap, so level data would be downloaded |

## Why an aquarium, and why now

Roku's built-in Aquatic Life screensaver was [due to end on 2026‑12‑01](https://cordcuttersnews.com/roku-ends-popular-aquatic-life-screensaver-after-creator-withdraws-license-over-fox-acquisition/), after its creator withdrew the licence over Fox's agreement to buy Roku. Roku reports [more than 100 million streaming households](https://www.businesswire.com/news/home/20260416460644/en/). World Foundry already has finished tanks, modelled in Blender.

The drawbacks are real. A Roku version would be a separate BrightScript app sharing only artwork; live settings, camera moves and unscripted fish behaviour would shrink or go; and others are already filling the gap.

Clocks suit the method less well. A dial with moving hands works as sprites, but the villages and journeys depend on a moving camera and changing light.

## If you want to go further

1. **Try one tank.** Render one fish and one background from an existing level, and build a sideloaded screensaver. Success is 60 FPS on a Streaming Stick Plus and an acceptable look on a 512 MB model at 720p.
2. **Get test devices first.** At minimum a 3830X, a 512 MB model such as the 3840X, and the 3810X that Roku certifies against. Roku's cloud emulator [draws in software](https://forum.developer.roku.com/t/dev-summit-2026-q-a-recap/11740), so it cannot answer speed questions.
3. **Ask Roku about the NDK** only if there is a commercial case to put to them. It costs one email, but the public evidence suggests a no. A draft is ready: [the email to Roku](2026-12-18-roku-ndk-access-email.md).

**Revisit the engine port if** Roku reopens native code, or adds WebAssembly together with a 3D drawing API. Either one alone of the last two is not enough.

## What is not certain

- **The IDK's end.** I found no official Roku announcement. The evidence is the developer's account, the missing pages, and a 2023‑06‑16 [community post](https://community.roku.com/t5/Independent-Developer-Kit/bd-p/independent-developer-kit) titled "Roku IDK has been deprecated", seen only in search results. Roku's hardware page still mentions IDK apps.
- **WebAssembly and the Game Boy figure** come from one developer's post of 2026‑12‑14. Roku had not replied when I read it.
- **The Hermes slowdown was measured on a PC, with a small benchmark.** Neither the engine's own code nor a Roku was involved, so the TypeScript frame rates are estimates.
- **Aquatic Life's removal** was announced for 2026‑12‑01; I did not confirm that it happened.
- **Mirroring support by model** was not checked against an official list.
