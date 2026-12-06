# Cast1 graphics memory: measurements and budget

**Finding, 2026-12-06:** cast1 has already run a single **8192 × 8192
RGBA8 texture**, filled and sampled successfully: **256 MiB of texels**.
Thus 64 MiB is not an observed hardware texture-memory ceiling. The maximum
sustainable allocation under real workloads remains unmeasured and varies
with available shared memory and other processes.

## What the device measured

| Measurement | Result | Meaning |
|---|---:|---|
| GPU | ARM Mali-G31, OpenGL ES 3.2 | Reported by cast1's driver |
| `GL_MAX_TEXTURE_SIZE` | 16,383 texels | Per-edge texture dimension limit, not a memory budget |
| Largest tested texture | 8192 × 8192 RGBA8, 256 MiB of texels | Filled in strips, sampled and finished with `GL_NO_ERROR`; the next power of two exceeded the reported dimension limit |
| Four retained 2048² RGBA8 textures, no CPU copies | 64 MiB of texels | All four filled and sampled without GL errors; device `MemAvailable` fell by 61,384 KiB in that run |
| Android `MemTotal` | 1,439,364 KiB (about 1.37 GiB) | OS-visible system RAM, not a dedicated graphics pool or a per-app graphics budget |
| `getMemoryClass` | 128 MB | Java heap class; it is not a GPU-memory limit |

These are existing measurements, not a new test. The two coordinator runs
were J‑5b7a652fb450 and J‑4b4f019c18e8. Their [raw probe output and method](../diagnostics/perm-vram-cast1-2026-12-04/) record the GL checks and the
no-copy experiment. The probe stopped its retained-page test at an imposed
policy cap, not at `GL_OUT_OF_MEMORY`; the 256 MiB texture was tested
separately after earlier allocations were freed. It does not prove that
256 MiB is safe for a level alongside the full Clocks app, or that the maximum
allocation is exactly 256 MiB.

The device has shared system memory: Arm describes Mali GPUs as using memory
shared with the application processor, and the [Chromecast HD teardown](https://institutionofelectronics.ac.uk/googles-chromecast-with-google-tv-dissecting-the-hd-edition/)
identifies its RAM devices and S805X2 SoC. The exact available amount is
affected by the driver, the OS and other activity; it is not established by
dividing system RAM into a fixed, permanently dedicated graphics pool. See
[Arm's description of Mali memory](https://support.arm.com/documentation/100614/0312/opencl-concepts/the-mali-gpu-opencl-memory-model?lang=en).

## Where 64 MiB came from

The earlier [permanent-page plan](../plans/2026-12-04-single-room-levels-use-perm-vram.md#measured-on-cast1-2026-12-04)
derived 64 MiB as **half of a 128 MiB policy ceiling**. That ceiling counted
four tested 16 MiB GPU pages plus four 16 MiB CPU copies and stopped at a
chosen process-PSS threshold. The same plan also records a stricter
interpretation, counting texture memory in Android's total PSS, and Will's
then-selected **16 MiB per-level policy**. Those were budgeting decisions
based on incomplete accounting, not observed hardware failures. The later
request for this Gompa layout uses **64 MB as its working constraint**; keep
that requirement explicit rather than presenting any of those policy figures
as the physical limit. The World Foundry **64,000,000-byte engine arena** is
another, separate limit.

## This level

Textile's current Gompa pages request approximately **49.29 MiB** of texture
texels in compact formats, excluding palette, other textures and driver
overhead. In the matched fixed-view cast1 run, whole-app Android GL mtrack was
**100.75–102.14 MiB** for the packed variants; the original-atlas controls
were **115.35 and 117.70 MiB**. PSS and raw captures are in the
[production plan](../plans/2026-12-06-production-mipmapping.md#texture-page-allocation-and-measured-gpu-memory).
The run confirms this layout worked under those conditions, not a safe maximum
for every workload or a measurement of physical memory dedicated to textures.

For a stronger operational limit, measure real workloads over repeated level
loads and moving camera loops, record available system memory, GL mtrack,
PSS, FPS and low-memory kills, and repeat with competing background activity.
If the driver exposes `VK_EXT_memory_budget`, its Vulkan heap budget can be
recorded as a changing estimate for that Vulkan process; it is not an OpenGL
allocation guarantee. [Khronos explains the extension's limits](https://registry.khronos.org/VulkanSC/specs/1.0-extensions/man/html/VK_EXT_memory_budget.html).
