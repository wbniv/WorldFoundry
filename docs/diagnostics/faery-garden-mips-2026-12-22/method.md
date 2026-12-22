# Repeating the cast1 measurement

Use a built Færy Garden with the normal meshes, textures and exported level. From the repository root run [prepare.py](prepare.py) with a fresh scratch path and a frozen, signed Clocks APK. This run used the picker build at `42645fb7b`, SHA-256 `a0362a647075069f5056c7c8ce5a5547e4559896a447ef0f75678a148e18732b`.

```bash
report=docs/diagnostics/faery-garden-mips-2026-12-22
d=$(mktemp -d)
apk="$HOME/tmp/wf-apk-frozen/shared-tv-picker-42645fb7b/screensaver-clocks-release.apk"
python3 "$report/prepare.py" "$d" "$apk"
task chromecast:queue
```

The builder packs three separate entries into one APK. This allows comparison of the original and expanded texture pages, which are fixed at build time. It verifies each texture mapping and checks the actual page bytes in each standalone level. The two expanded entries differ by one byte in the existing live Mipmapping setting. The diagnostic uses its own level IDs and keeps the normal level defaults intact.

For each row, set `label` and `entry` as listed. Use a fresh diagnostic ID if settings were previously saved for that ID. Run the live switch last. Keep the measured APK frozen throughout.

| label | entry | Coordinator job |
|---|---|---|
| base | garden | J‑c66c9137263e |
| expanded | sky | J‑971563d196dc |
| off | linear | J‑02d119bccc3c |
| live | sky | J‑71a7f58b09e2 |

```bash
label=base
entry=garden
duration=45
recipe="$d/$label.json"
printf '{"intent":{"extras":{"org.worldfoundry.screensaver.LEVEL":"fg_%s"}}}\n' "$entry" >"$recipe"
if [ "$label" = live ]; then
    recipe="$report/live.json"
    duration=90
fi
task chromecast:profile DEVICE=chromecast-test-01 APP=clocks APK="$d/profile.apk" \
  LARGE_APK="$(stat -c %s "$d/profile.apk")" RECIPE="$recipe" ASYNC=true \
  RUNS=1 WARMUP=15 DURATION="$duration" TRACE=idle PANEL=require-hidden
```

Use the returned job ID as `job` after each submission.

```bash
task chromecast:watch JOB="$job"
task chromecast:evidence JOB="$job" OUT="$d/run-$label"
```

If the diagnostic APK remains installed after testing, restore the previous APK and verify its hash against the first installation receipt. On this run another Clocks profile (J‑1b613be1b41e) installed its build and reached warm-up first. The queued restore (J‑4491ebf37def) was cancelled to preserve that session.

```bash
task chromecast:submit DEVICE=chromecast-test-01 APP=clocks WORKFLOW=install \
  APK="$apk" LARGE_APK="$(stat -c %s "$apk")" ASYNC=true
task chromecast:watch JOB="$restore_job"
task chromecast:evidence JOB="$restore_job" OUT="$d/run-restore"
python3 "$report/measure.py" "$d"
```

[measure.py](measure.py) counts SurfaceFlinger presents in consecutive five-second windows, excluding the first timestamp and including the right endpoint. It checks the APK, requested level, lighting resolution and sampling continuity. [presents.json](presents.json) preserves timestamps and window counts expressed in FPS. The comparison viewer uses the original coordinator screenshot.png from each idle run.
