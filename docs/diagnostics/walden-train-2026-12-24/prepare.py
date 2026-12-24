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
# Bit order is reflection, stack smoke, cylinder steam.
cases = {
    "all": (1, 1, 1),
    "nomirror": (0, 1, 1),
    "nosmoke": (1, 0, 1),
    "nosteam": (1, 1, 0),
    "mirror": (1, 0, 0),
    "smoke": (0, 1, 0),
    "steam": (0, 0, 1),
    "bare": (0, 0, 0),
    "off": (0, 0, 0),
}
for name, (mirror, smoke, steam) in cases.items():
    train = int(name != "off")
    text = original

    def field(key, value, label):
        return f'''"{key}" }} {{ 'DATA' {value}l }} {{ 'STR' "{label}" }}'''

    for k, v, label, n, new in [
        ("Season", 0, "Local", 2, "Summer"),
        ("Time of day", 0, "Local", 3, "Dusk"),
        ("Ducklings", 7, 7, 12, 12),
        ("Reflection quality", 1, "Low", 1, "Low"),
        ("Weather", 0, "Calm", 3, "Rain"),
        ("Train", 1, 1, train, train),
        ("Train reflection", 1, 1, mirror, mirror),
        ("Smoke", 1, 1, smoke, smoke),
        ("Steam", 1, 1, steam, steam),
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


# The four single-toggle controls identify bytes in the cooked settings.
# Reconstruct each case from those offsets to catch any other changes.
def cooked(name):
    return (d / f"pond_{name}-standalone.iff").read_bytes()


full = cooked("all")
offsets = []
for on, off in [
    ("bare", "off"),
    ("all", "nomirror"),
    ("all", "nosmoke"),
    ("all", "nosteam"),
]:
    left, right = cooked(on), cooked(off)
    offset = next(i for i, (x, y) in enumerate(zip(left, right)) if x != y)
    assert (left[offset], right[offset]) == (1, 0)
    offsets.append(offset)
assert len(set(offsets)) == 4
for name, bits in cases.items():
    expected = bytearray(full)
    for offset, bit in zip(offsets, (int(name != "off"), *bits)):
        expected[offset] = bit
    assert expected == cooked(name), name
print("Train, reflection, smoke and steam byte offsets", offsets)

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
