# Haskell as a World Foundry actor scripting language

22 December 2026 · Investigation and implementation plan · Linux x86-64 first

**Recommendation.** Offer Haskell as an opt-in, ahead-of-time compiled language for trusted actor scripts. Authors choose **Haskell** in Blender and select a function such as `Player.tick`. The game build compiles the selected modules together and links one Glasgow Haskell Compiler runtime (GHC RTS). A level can mix Haskell and Forth actors. Changing Haskell logic requires rebuilding the game. Changing which compiled function an actor uses only requires a level rebuild.

**Cost of one small player script.** Compared with the equivalent zForth test program, native Haskell used **910 KiB more executable storage** and **5.01 MiB more proportional resident memory** after a million calls. Reducing GHC's allocation area to 256 KiB brought the memory difference down to **1.20 MiB**, with substantially more garbage collections. These are standalone Linux measurements. The incremental cost of adding Haskell to the full game remains to be measured.

Keep zForth as the default. If the priority is shipping on every current target with the existing memory budget, use Haskell on the build machine to generate Forth from a restricted set of operations. That route adds **zero Haskell runtime bytes** and supports a smaller programming model. It cannot run arbitrary Haskell in a level.

## Storage and memory measured side by side

Each program reads joystick mailbox 1909, writes input mailbox 3024 and returns zero. The C control performs the same operation directly. Each run checks every result against a changing input. The zForth program uses the vendored VM, the World Foundry configuration and the test suite's reconstruction of the engine dictionary. The Haskell program calls back into C twice per tick through GHC's foreign function interface.

| Standalone program | Stripped file, bytes | PSS after init | PSS after 1 tick | PSS after 10,000 | PSS after 1,000,000 | Final RSS |
|---|---:|---:|---:|---:|---:|---:|
| C control | 14,464 | 130 | 134 | 134 | 134 | 1,660 |
| zForth | 34,944 | 164 | 164 | 164 | 164 | 2,008 |
| GHC, default | 966,296 | 988 | 1,068 | 5,288 | 5,299 | 7,912 |
| GHC, `-A256k` | 966,296 | 932 | 1,013 | 1,389 | 1,389 | 4,028 |

All memory columns are **KiB**, medians of five fresh processes. RSS counts all resident pages. PSS divides shared pages among the processes using them, so it is the better comparison here. Samples include the host and mapped libraries. They show memory at checkpoints and can miss transient peaks. The file sizes exclude separately installed shared libraries, debug symbols and the compiler. The GHC executable links its Haskell libraries and RTS into the binary and uses system libraries including GMP, libffi and libnuma.

| Difference from C control | Extra stripped bytes | Extra final PSS |
|---|---:|---:|
| zForth | 20,480 | 30 KiB |
| GHC, default | 951,832 | 5,165 KiB |
| GHC, `-A256k` | 951,832 | 1,255 KiB |

For a **mixed game**, keep the Forth cost in the budget. The GHC rows in the second table are starting estimates for adding Haskell. Subtracting zForth assumes it can be removed, but the current meta script still uses it. Neither comparison measures the final linker, package compression or shared code in `wf_game`.

### Why the memory numbers differ

**zForth reserves a fixed context.** [The configuration](../../engine/stubs/zfconf.h) and [context layout](../../engine/vendor/zforth-41db72d1/src/zforth/zforth.h) give 131,072 bytes of dictionary plus two 64-cell stacks of four-byte floats. Including interpreter state, alignment and the jump buffer, `sizeof(zf_ctx)` was **131,880 bytes** on this host. The dictionary cursor moved from 9,989 to 10,006 bytes when compiling the player, a **17-byte** increase inside that reservation. Most of the zero-initialized dictionary remained untouched, which explains how the PSS increment can be only 30 KiB. Do not add the full reservation to PSS.

[The engine wrapper](../../engine/stubs/scripting_zforth.cc) shares one context and caches compiled words by source address. Distinct addresses can consume additional dictionary and cache space even for identical text. The probe omits the C++ maps, reload state and unrelated gameplay services. The [older language table](../scripting-languages.md) quotes about 7 KB of code. Here GCC at `-O2` produced **7,281 bytes** in the core object's `.text` alone. The development wrapper also has substantial code including filesystem and scene helpers. Its own primary `.text` section measured 60,398 bytes with the desktop development defines and optimization changed to `-O2`. Neither section size is a linked game size delta.

**GHC allocates during calls.** The [GHC 9.10.3 memory manager](https://downloads.haskell.org/ghc/9.10.3/docs/users_guide/runtime_control.html) defaults to a 4 MiB allocation area. In separate statistics runs, both variants allocated 1,088,038,760 bytes cumulatively over a million calls, about **1,088 bytes per call** including amortized startup. Most of this became garbage. The smaller area raised generation-zero collections from **279 to 3,906**. Both had one generation-one collection. Measure frame pacing before choosing a setting. A small live Haskell heap alone tells little about process memory.

**Scaling.** Pay for one shared RTS per process and one copy of each linked implementation. The test actor has no persistent private state. For 100 actors each called once per frame, the measured pattern projects to roughly 106 KiB of allocations per frame, even with no retained game state. Test batching if that matters, preserving actor order and mailbox visibility. Measure retained state separately by varying actor count with one implementation, then varying the number of distinct implementations.

**Level storage.** [levcomp-rs](../../wftools/levcomp-rs/src/oad_loader.rs) terminates script text with a zero byte and pads to four bytes. The 71-byte Forth expression takes 72 bytes. The proposed 11-byte `Player.tick` key takes 12 bytes before deduplication. Its implementation ships in the executable. A new 32-bit language field also costs four bytes per serialized common record before alignment and sharing, including records without scripts. Check actual level deltas after regeneration.

## What has to change

The [router](../../engine/stubs/scripting_stub.cc) already has slots 0–6 for Lua, Fennel, Wren, Forth, JavaScript, WebAssembly and PILOT. [Actor execution](../../wfsource/source/game/actor.cc) currently passes **3** unconditionally. PILOT gets rerouted by its first line. [The common schema](../../wfsource/source/oas/common.inc) carries script text and an input flag, with no language field. A new dispatch entry alone would be unreachable through ordinary actors.

### 1. Prove the build and script contract outside the engine

- Extend the [measured player](2026-12-22-haskell-scripting/Player.hs) into a small `WorldFoundry` Haskell library. Generate typed mailbox and joystick names from [mailbox.inc](../../wfsource/source/mailbox/mailbox.inc) and the router's joystick table. Validate the generated values against the host. Keep level-specific actor references in a per-level lookup.
- Define `tick :: Actor -> IO Float`. Provide current-actor and explicit-actor mailbox reads and writes. Use a scoped host context, fixed-width actor and mailbox indices, and C floats at the boundary. Check indices and access rights before calling the manager. Convert through the engine's `Scalar` API. Keep simulation state in mailboxes initially.
- Generate a registry from an explicit manifest of trusted module and function names. Reject missing or duplicate keys and stale manifests at build time. Compile and link once per target with a pinned GHC and dependency set. Package only linked code and required shared libraries. Test the registry against a mock host with two actors sharing one function.
- Catch Haskell exceptions and force the result inside the exported call. Return status and value separately. Report actor, key and error once, disable the failed binding and return zero. Prevent C++ exceptions crossing the C boundary. Native code can still hang, crash or access the OS. Accept only reviewed build inputs. Exclude downloaded source, runtime compilation and in-process native hot reload.

### 2. Make the language choice survive export

- Revisit the [earlier schema plan](../plans/2026-04-16-script-language-oad-field.md) against today's callers. Inventory rebuildable levels and fixtures first. The earlier field was removed because it shifted binary offsets. Track any level lacking reproducible source before changing the layout.
- Add an explicit `ScriptLanguage` integer dropdown alongside `Script`, preserving slots 0–6 and appending **7 = Haskell**. Default to Forth for current content. Regenerate OADs and headers, check record sizes and offsets, migrate PILOT actors to slot 6 and rebuild affected assets together. Reject stale binaries. Avoid another source-text heuristic.
- Update [Blender's panel](../../wftools/wf_blender/panels.py), [language detection](../../wftools/wf_blender/operators.py), export, import and generated levels. Show the registry picker for Haskell and preserve the selected key. Round-trip a mixed scene through Blender, level text, binary and decompilation. Teach [script validation](../../tests/check_level_scripts.py) to check Haskell keys against the target manifest and compile only Forth as Forth.
- Pass the field through `Actor` to `Level::EvalScript`. Keep [game bootstrap](../../wfsource/source/game/game.cc) and [tool activation](../../wfsource/source/game/tool.cc) separate. They currently pass 3 and 0 respectively and have distinct script sources.

### 3. Add an optional native backend

- Add a proposed `WF_HASKELL_ENGINE=none|ghc` in [CMake](../../CMakeLists.txt), default off. Require GHC only when enabled. Generate build dependencies for modules, stubs, the manifest and constants. Verify the final C++ link against GHC's generated headers, RTS and library dependencies with `-no-hs-main`. Keep [desktop defaults](../../cmake/wf-game-dev.cmake) unchanged.
- Add `scripting_haskell.hp/.cc` and slot 7 in `ScriptRouter`. Validate the slot before indexing, reject unavailable backends at packaging and level load, resolve keys once, and bind each call to the current actor and mailbox manager. Clear level bindings on unload. Prevent stale actor references after respawn or level restart.
- Own the RTS at **process lifetime**. Initialize before the first Haskell call and exit once at final shutdown. GHC warns that reinitialization after shutdown is unreliable. Keep calls on the simulation thread for the first version. See [GHC's C host and lifecycle rules](https://downloads.haskell.org/ghc/9.10.3/docs/users_guide/exts/ffi.html).
- Leave Android including Chromecast, iOS, macOS and Emscripten on their current Forth-only configurations. Require a working target toolchain, package and lifecycle checks, and fresh on-target memory evidence before enabling another platform.

**Approval boundary.** The standalone test and this investigation change no engine files. The schema, actor, router, build and runtime changes above are proposals requiring explicit engine approval before implementation.

## Alternatives when the deployment requirements differ

| Requirement | Route | Storage and runtime implications |
|---|---|---|
| Full Haskell for trusted, bundled gameplay | Native GHC, proposed first | Measured above. New code requires relinking. |
| Haskell authoring on current Forth-only targets | A typed Haskell library emits ordinary Forth at asset-build time | Zero added Haskell runtime or compiler on device. Pay for generated source and dictionary words. Check generated words against the VM and map diagnostics back to source. Arbitrary Haskell effects and lazy data structures cannot run on device. |
| Replaceable compiled level modules | Investigate GHC WebAssembly plus WAMR separately | Budget the interpreter, module bytes, embedded RTS, linear memory and host allocations. One shared module per level avoids a runtime per actor. No measured WF Haskell/Wasm result yet. |
| Edit and execute arbitrary Haskell source in a running game | Separate desktop interpreter investigation | Would add a compiler or interpreter, package environment and isolation work. The native measurements do not cover it. |

The current [WAMR adapter](../../engine/stubs/scripting_wamr.cc) decodes, compiles and instantiates on each call, binds a narrow import set and invokes the first exported function. [GHC's Wasm backend](https://downloads.haskell.org/ghc/9.10.3/docs/users_guide/wasm.html) uses WASI. Repeated ticks would need a reactor with compatible imports and instructions, one `_initialize` call, named exports and a cached instance with a memory limit. Inspect an actual module before quoting a budget. The existing WAMR-only figures omit the Haskell guest.

## Acceptance tests and shipping decision

1. **Correctness.** Replay the same held and released inputs, camera changes, cross-actor writes and time deltas through Forth and Haskell. Compare ordered mailbox traces and return values. Include a failed script, an invalid key, disabled builds, two actors sharing code, destruction, restart and repeated level changes.
2. **Storage.** Build matching stripped Release games with Haskell off, enabled with one actor, then enabled with a second distinct script. Keep zForth and other flags identical. Record binary, extra libraries, packaged download, installed bytes and level size separately. Confirm the off build has no GHC dependency.
3. **Memory.** Collect RSS, PSS, private memory, peak usage and RTS allocation and collection statistics at launch, level load, first tick, steady play, unload and after 20 reloads. Repeat with 1, 100 and 1,000 actors. Investigate growth that survives unload. Include the mixed-level cache and retained actor state.
4. **Gameplay.** Show FPS over time. Use a live level setting to switch equivalent Forth and Haskell behavior in one build, with identical camera, scene, input replay and actor count. Reset script state between windows. Warm up for 10 seconds, record 60 seconds per mode, alternate order and repeat five times. Correlate FPS dips with collections. Keep ordinary scene defaults. Compare RTS startup configurations in separate launches.
5. **Decision.** Offer the Linux option once parity, bounded reload behavior and acceptable frame pacing are demonstrated against an agreed game budget. Keep other targets disabled until tested. If the runtime exceeds budget, evaluate the Forth generator on the same scripts before committing to another VM.

## Reproduce the footprint probe

The [driver](2026-12-22-haskell-scripting/measure.py), [C host](2026-12-22-haskell-scripting/host.c), [Haskell player](2026-12-22-haskell-scripting/Player.hs) and [80 raw samples](2026-12-22-haskell-scripting/measure.csv) accompany this plan. Run from the repository root with Linux procfs, Python 3, GCC, GHC and GNU strip available.

```sh
python3 -B docs/investigations/2026-12-22-haskell-scripting/measure.py > /tmp/wf-haskell.csv
```

Measured on Ubuntu 26.04 x86-64, GCC 15.2 and GHC 9.10.3, checkout based on `dad9ee793` with local work in progress. Both language builds use `-O2`. The GHC build uses the non-threaded RTS. The driver samples `smaps_rollup` while each child waits at the same checkpoints. For the separate collection counts, use a scratch copy of the host and set `config.rts_opts` to `"-s"` or `"-A256k -s"` before `hs_init_ghc`. Keep statistics disabled for the footprint table.
