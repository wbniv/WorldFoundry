"""Export a browser-readable snapshot of the 15-object baseline and its OADs."""

import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "build-docker/beech-bench-cycle"
DEST = ROOT / "docs/investigations/2026-12-22-gnome-benchmark"
DIAG = ROOT / "docs/diagnostics/under-the-beech-cast1-2026-12-22"
sys.path.insert(0, str(DIAG))
import bench  # noqa: E402


def field(f, values):
    key = f["key"]
    default = f["default"]
    choices = f["choices"].split("|") if f["choices"] else []
    if f["kind"] == "Float":
        default /= 65536
    elif f["kind"] in ("FileRef", "ObjRef", "Skip") and default == 0:
        default = ""
    if choices and 0 <= default < len(choices):
        default = choices[default]
    value = values.get(key, default)
    if choices and str(value).isdigit() and int(value) < len(choices):
        value = choices[int(value)]
    if isinstance(default, (int, float)):
        try:
            value = float(value)
            if value.is_integer():
                value = int(value)
            if abs(value - default) < 1 / 65536:
                value = default
        except ValueError:
            pass
    return [f["index"], key, f["kind"], default, value, f["group"], key in values]


def read_objects():
    objects = []
    lev = (RUN / "beech_bench/beech_bench.lev").read_text()
    schemas = {}
    for block in lev.rstrip()[:-1].split("{ 'OBJ'")[1:]:
        name = block.split('"')[1]
        cls = re.search(r'"Class Name" } { .DATA. "([^"]+)"', block)[1]
        if cls not in schemas:
            schemas[cls] = json.loads(
                subprocess.check_output(
                    [
                        ROOT / "wftools/wf_attr_edit/target/release/catalog",
                        RUN / "oas" / (cls + ".oad"),
                    ]
                )
            )["fields"]
        values = dict(
            re.findall(
                r"""'NAME' "([^"]+)" } (?:{ 'DATA' [^}]+ } )?{ 'STR' "(.*?)" }""", block
            )
        )
        if "Script" in values:
            values["Script"] = values["Script"].replace("\\n", "\n").strip()
        fields = [
            field(f, values)
            for f in schemas[cls]
            if f["width"] or f["key"] in values or f["kind"] == "FileRef"
        ]
        assert not set(values) - {f[1] for f in fields}
        xyz = re.search(r'"Position" } { .DATA. (.*?) //', block)[1]
        pos = [round(float(k.split("(")[0]), 5) for k in xyz.split()]
        objects.append(
            dict(
                name=name,
                cls=cls,
                pos=pos,
                fields=fields,
                raw="{ 'OBJ'" + block.rstrip(),
            )
        )
    assert len(objects) == 15
    return objects


if __name__ == "__main__":
    results = {}
    for i in (1, 2):
        path = RUN / f"cast{i}/bench"
        if (path / "receipt.json").exists():
            results[f"Cast{i}"] = bench.analyze(path, f"chromecast-test-0{i}")
    assert len({r["apk"] for r in results.values()}) == 1
    idle_path = DIAG / "native/idle.json"
    idle = json.loads(idle_path.read_text()) if idle_path.exists() else {}
    lev = (RUN.parent / "beech-bench/beech_bench/beech_bench.lev").read_text()
    script = re.search(r"""'NAME' "Script" } { 'STR' "([^"]*: limit [^"]+)" }""", lev)[
        1
    ].replace("\\n", "\n")
    crowd = (
        script[: script.index(": setting")]
        + script[script.index("740 read-mailbox 786") :]
    )
    assert len(results) == 2, "Need both verified device runs"
    data = dict(objects=read_objects(), devices=results, crowd=crowd, idle=idle)
    (DEST / "data.js").write_text(
        "window.study = " + json.dumps(data, ensure_ascii=False) + ";\n"
    )
