| Date | Change |
|------|--------|
| [2026-12-04](https://github.com/wbniv/WorldFoundry/commit/750cb0931) | Plan: cast1 texture limits measured; the budget depends on what PSS counts |

<!--history-meta v1
750cb0931	author	Will Norris
750cb0931	added	10
750cb0931	deleted	0
750cb0931	files	1
750cb0931	body	gl-vram-probe on cast1 (job J-5b7a652fb450): GL_MAX_TEXTURE_SIZE 16383, an 8192x8192\ntexture uploads, memory class 128 MB (large 256), isLowRamDevice false. Four 2048x2048\npages (each with its CPU copy) kept with no GL error before the PSS cap stopped the\nrun. smaps PSS grew only by the CPU copies (16 MiB a page) while MemAvailable fell\n32 MiB a page, so the plan's rule gives a 128 MiB ceiling (64 MiB budget) or, counting\ntexture memory as dumpsys does, 32 MiB (16 MiB budget). Will to choose; defaults\nunchanged until then. Tablet and Pixel offline, not measured. Raw output kept in\ndocs/diagnostics/perm-vram-cast1-2026-12-04/.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqNTUqFTmHmqAtzA9X1
-->
