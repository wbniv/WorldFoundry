| Date | Change |
|------|--------|
| [2026-10-17](https://github.com/wbniv/WorldFoundry/commit/960b69af9) | UI font: Atkinson Hyperlegible Next files and the ui-font.wfga bake |

<!--history-meta v1
960b69af9	author	Will Norris
960b69af9	added	10
960b69af9	deleted	0
960b69af9	files	1
960b69af9	body	Phase 0 of docs/plans/2026-10-17-settings-editor-font.md. The two pinned TTFs\nand the OFL, byte-identical to finding-your-way's, and scripts/bake-ui-font.py,\nwhich rasterizes them (Pillow + raqm, in the Linux test container) into a WFGA v1\natlas that bitmap_text.cc Catalog::Load accepts: 198 code points x 7 variants\n(F3), kerning, 1024x2048 8-bit coverage. The committed bake is the cdpack input.\ntests/test_ui_font_bake.py checks the pins, determinism and the layout.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01T3gB59hNsFhWnCTTKHc1yk
-->
