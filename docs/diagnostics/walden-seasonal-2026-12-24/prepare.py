from pathlib import Path
import os
import subprocess
import shutil
import json
import sys
import zipfile

d = Path(sys.argv[1]).resolve()
base = Path(sys.argv[2]).resolve()
src = d / "walden_pond"
shutil.copytree("wflevels/walden_pond", src, dirs_exist_ok=True)
lev = src / "walden_pond.lev"
original = lev.read_text()


def run(*a, **kwargs):
    subprocess.run(a, check=True, **kwargs)


entries = ["title WF Clocks", "prompt Choose a clock"]
for name, season, label_name in [
    ("bare", 3, "Autumn"),
    ("fall", 3, "Autumn"),
    ("summer", 2, "Summer"),
    ("winter", 4, "Winter"),
]:
    ice = int(season == 4)
    enabled = int(name != "bare")
    text = original

    def field(key, value, label):
        return f'''"{key}" }} {{ 'DATA' {value}l }} {{ 'STR' "{label}" }}'''

    for k, v, label, n, new in [
        ("Season", 0, "Local", season, label_name),
        ("Seasonal ice", 0, 0, ice, ice),
        (
            "Wildlife timing",
            0,
            "Quarter hours",
            ice,
            "Review" if ice else "Quarter hours",
        ),
        *(
            (key, 1, 1, enabled, enabled)
            for key in ("Migrating geese", "Fish rises", "Floating leaves")
        ),
        ("Time of day", 0, "Local", 3, "Dusk"),
        ("Ducklings", 7, 7, 12, 12),
        ("Reflection quality", 1, "Low", 1, "Low"),
        ("Weather", 0, "Calm", 3, "Rain"),
        ("Train", 1, 1, 1, 1),
        ("Train reflection", 1, 1, 1, 1),
        ("Smoke", 1, 1, 1, 1),
        ("Draw smoke", 1, 1, 1, 1),
        ("Smoke detail", 1, "Balanced", 1, "Balanced"),
        ("Steam", 1, 1, 1, 1),
        ("Crossing", 0, "On the hour", 2, "Every 20 seconds"),
    ]:
        before = field(k, v, label)
        assert text.count(before) == 1, before
        text = text.replace(before, field(k, n, new))
    lev.write_text(text)
    run(
        "bash",
        "wftools/wf_blender/build_level_binary.sh",
        "walden_pond",
        env=dict(
            os.environ,
            WF_LEVEL_DIR=str(src),
            WF_LEVEL_OUT_DIR=str(d),
            WF_ROTATION_TIMER="1",
        ),
    )
    fn = d / ("pond_" + name + "-standalone.iff")
    (d / "walden_pond-standalone.iff").replace(fn)
    run("python3", "scripts/clock_about.py", "walden_pond", fn, fn)
    entries.append(f"level {fn.name} | Pond {name}")
    (d / (name + ".json")).write_text(
        json.dumps(
            dict(
                intent=dict(
                    extras={"org.worldfoundry.screensaver.LEVEL": "pond_" + name}
                )
            )
        )
    )


manifest = d / "levels.manifest"
manifest.write_text("\n".join(entries) + "\n")
run(
    "python3",
    "scripts/pack-clocks-bundle.py",
    "--manifest",
    manifest,
    "--output",
    d / "cd.iff",
    "--no-link",
)
run(
    "python3",
    "scripts/swap-apk-assets.py",
    "--apk",
    base,
    "--file",
    f"assets/cd.iff={d}/cd.iff",
    "--file",
    f"assets/levels.manifest={manifest}",
    "--file",
    "assets/walden-pond-settings.json=android/screensaver/src/clocks/assets/walden-pond-settings.json",
    "--out",
    d / "profile.apk",
)
with zipfile.ZipFile(base) as a, zipfile.ZipFile(d / "profile.apk") as b:
    for f in a.namelist():
        if f.startswith("lib/") or f == "assets/wf_args.txt":
            assert a.read(f) == b.read(f)
print((d / "profile.apk").stat().st_size)
