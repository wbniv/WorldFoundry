"""Scratch-only instrumented copy of the fixed 100-house Beech scene."""

import json
import re
import subprocess
from pathlib import Path

from probe import D, level, save

root = Path.cwd()
schema = D / "oas"
settings = schema / "beechsettings.oas"
choices = [
    "Normal",
    "All",
    "Winter",
    "Woods",
    "Sky",
    "Core",
    "Snow detail",
    "Other",
    "Cycle",
]
field = (
    '    TYPEENTRYINT32(Spill test,,0,8,8,"'
    + "|".join(choices)
    + '",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Bypass local illumination on the chosen surfaces")'
)
settings.write_text(
    re.sub(
        r"    TYPEENTRYINT32\((?:Light comparison|Spill test),.*",
        field,
        settings.read_text(),
    )
)
subprocess.run(
    [
        root / "wftools/oas2oad-rs/target/debug/oas2oad",
        f"--prep={root}/wftools/prep/prep",
        "--types=types3ds.s",
        "--objects-lc=objects.lc",
        "-o",
        "beechsettings.oad",
        "beechsettings.oas",
    ],
    cwd=schema,
    check=True,
)
catalog = json.loads(
    subprocess.check_output(
        ["wftools/wf_attr_edit/target/release/catalog", schema / "beechsettings.oad"]
    )
)
key = next(f["index"] for f in catalog["fields"] if f["key"] == "Spill test")


# Only change the 42 receivers that reached the full shader. Keep the original
# settings on the two clock hands, clock faces and all other nonreceivers.
def group(a):
    if a == 429:
        return 2
    if 430 <= a <= 435:
        return 3
    if a == 11:
        return 4
    if 150 <= a <= 153:
        return 5
    if 165 <= a <= 184 or 421 <= a <= 428:
        return 6
    return 7


draws = json.loads((D / "draws.json").read_text())
actors = sorted({row[1] for row in draws})
assert len(draws) == 43 and len(actors) == 42 and min(actors) > 0
groups = {k: [a for a in actors if group(a) == k] for k in range(2, 8)}
(D / "groups.json").write_text(json.dumps(groups))
# Update only on transitions and mark every frame in the same log as pacing.
changes = []
for k, ids in groups.items():
    changes.append(f"788 bb@ 1 = 788 bb@ {k} = + if 0 else 1 then")
    changes.extend(
        f"dup INDEXOF_RECEIVE_LOCAL_LIGHT {a} write-actor-mailbox" for a in ids
    )
    changes.append("drop")
script = f"""
{key} bb-setting 788 bb!
788 bb@ 8 = if
INDEXOF_WALL_MINUTE read-mailbox floor dup 2 / floor 2 * - 4 * 781 bb@ 15 / floor + 788 bb!
then
788 bb@ 1 + 789 bb@ = if else
{chr(10).join(changes)}
788 bb@ 1 + 789 bb!
then
83 0 sys 80 0 sys 32 0 sys 788 bb@ 1 sys 10 0 sys
"""
s = level(script)
display = next(line for line in s.splitlines() if '"Show framerate"' in line)
save(
    s.replace(
        display,
        display
        + "\n"
        + display.replace("Show framerate", "Spill test")
        .replace("1l", "8l")
        .replace('"1"', '"Cycle"'),
    )
)
(D / "clocks-menu.manifest").write_text(
    "title WF Clocks\nprompt Choose a clock\nlevel beech_spill-standalone.iff | Under the Beech\n"
)
(D / "assets").mkdir(exist_ok=True)
(D / "assets/wf_args.txt").write_text(
    (root / "android/screensaver/src/clocks/assets/wf_args.txt").read_text()
    + "\n--pacing-profile\n"
)
recipe = dict(
    app="clocks",
    workflow="profile",
    apk=str(D.resolve() / "profile.apk"),
    runs=1,
    duration=255,
    warmup=15,
    intent={"extras": {"org.worldfoundry.screensaver.LEVEL": "beech_spill"}},
)
(D / "spill.json").write_text(json.dumps(recipe))
