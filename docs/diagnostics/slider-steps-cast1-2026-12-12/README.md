# Slider steps and hold-to-repeat on cast1

Tested the merged engine on `chromecast-test-01` on 2026-12-12 with temporary one-level Clocks APKs, using the coordinator. The original full Clocks APK was restored after the runs. The diagnostic level used the committed Gompa standalone; no shipped level settings were changed.

- Hold repeat, job J‑f17611c53303: the unmodified Houses slider started at 14. A one-second Right hold moved it to 21. See [before](frame-before.png) and [after](frame-repeat.png). The temporary APK also had step metadata on the unrelated Boolean Prayer wheels field; that field was not edited or used for this check.
- Asymmetric steps, job J‑37bd6e67b3bb: the temporary level's Houses OAD entry was patched to `stepUp=5`, `stepDown=2`. At the default of 14, one Right press gave 19; two Left presses gave 16, consistent with stepping to the next value on the lattice anchored at 14. The form displayed `Left: −2   Right: +5`. See [before](steps-before.png), [Right](steps-right.png), and [Left twice](steps-left.png).

The jobs' receipts, input timelines and captures are in `repeat/` and `stepped/`. These are interaction checks, not performance measurements.
