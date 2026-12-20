| Date | Change |
|------|--------|
| [2026-12-18](https://github.com/wbniv/WorldFoundry/commit/22ca51d7b) | Day-night module: five villages call it, and it is the standard for every village |

<!--history-meta v1
22ca51d7b	author	Will Norris
22ca51d7b	added	127
22ca51d7b	deleted	0
22ca51d7b	files	1
22ca51d7b	body	The German and Dutch villages, Yule Lads' Cove, Lantern Bridge and Cloudgate\nGompa now take their day-night envelope, sky layers, light tables and window\nstagger from docs/howto/cuckoo-clock-village/day-night-and-sky/day_night.py.\nEach level was rebuilt before and after the change, and all 15 outputs\n(.lev, .iff, -standalone.iff) are byte-identical. Every timeline frame() and\ndirector's Forth text is also identical, and the builds are deterministic.\n\n- Module: daylight(smooth=) and sky(ite=) for clockexpr (Gompa),\n  LIGHTS_GERMAN; the Dutch sky Forth pinned literally; a clockexpr test.\n- sky_dome.build(flat_nadir=True): nadir flattening is optional. Every\n  village keeps the default, Gompa included, because turning it off changes\n  how the sky looks; GOMPA_FLAT_NADIR=0 builds the variant to compare.\n  check_sky_dome.py checks both settings.\n- German village: envelope, light table and window times from the module;\n  alpine_sky.py stays (moving it changes the look; the plan lists why).\n- HOWTO: the module and builder are standard for every village (Will,\n  2026-12-18), with an acceptance-checklist line; Marigold Plaza's plan\n  specifies its day and night on the module.\n\nPlan: docs/plans/2026-12-18-day-night-module-adoption.md\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01YEenqQVYey3ZE9Gs2g3nNQ
-->
