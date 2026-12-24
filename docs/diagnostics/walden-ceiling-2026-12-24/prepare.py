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
for i in range(12):
    quality = i % 4 + 1
    label = ["Low", "Medium", "High", "Ultra"][quality - 1]
    rain = i >= 4
    train = i >= 8
    name = ["calm", "rain", "rail"][i // 4] + label.lower()
    text = original

    def field(key, value, label):
        return f'''"{key}" }} {{ 'DATA' {value}l }} {{ 'STR' "{label}" }}'''

    for k, v, label, n, new in [
        ("Season", 0, "Local", 2, "Summer"),
        ("Time of day", 0, "Local", 3, "Dusk"),
        ("Ducklings", 7, 7, 12, 12),
        ("Reflection quality", 1, "Low", quality, label),
        ("Weather", 0, "Calm", 3 if rain else 0, "Rain" if rain else "Calm"),
        ("Train", 1, 1, int(train), int(train)),
        (
            "Crossing",
            0,
            "On the hour",
            2 if train else 0,
            "Every 20 seconds" if train else "On the hour",
        ),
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
    "--out",
    d / "profile.apk",
)
with zipfile.ZipFile(base) as a, zipfile.ZipFile(d / "profile.apk") as b:
    for f in a.namelist():
        if f.startswith("lib/") or f == "assets/wf_args.txt":
            assert a.read(f) == b.read(f)
print((d / "profile.apk").stat().st_size)
