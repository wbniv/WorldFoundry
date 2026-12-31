"""Measure UI example coverage through levcomp and the production OAD adapter."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import test_editable_objects_export as export  # noqa: E402


def main():
    cases = json.loads((ROOT / "docs/plans/2026-10-29-touch-settings-examples.json").read_text())
    keys = {case["id"] for case in cases}
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        # Use the export test's minimal actor and the actual FieldTypes class.
        actor = export.settings_object("Probe").replace('"plantedtanksettings"', '"fieldtypes"')
        result = export.compile_level(export.level_with(actor), work)
        if result.returncode:
            raise RuntimeError(result.stderr)
        level = export.Level((work / "level.lvl").read_bytes())
        (index,) = level.editable()
        (kind, first, offset, descriptor), = level.types()
        assert kind == export.kinds().index("fieldtypes") == level.objects[index][0]
        for name, data in [("descriptor", descriptor), ("payload", level.objects[index][1]),
                           ("common", level.common)]:
            (work / name).write_bytes(data)

        exe = work / "probe"
        engine = ROOT / "engine"
        subprocess.run(["c++", "-std=c++17", "-I", engine, HERE / "probe.cc",
                        engine / "runtime_oad_adapter.cpp", engine / "runtime_properties.cpp",
                        ROOT / "wftools/wf_attr_edit/target/release/libwf_attr_edit.a",
                        "-ldl", "-lpthread", "-lm", "-o", exe], check=True, cwd=work)
        output = subprocess.check_output([exe, str(index), str(first), str(offset)], cwd=work, text=True)
        stored = set(output.splitlines())
        print(f"Stored example keys: {len(keys & stored)} of {len(keys)}")
        print("Absent:", sorted(keys - stored))
        print("Additional stored keys:", sorted(stored - keys))


if __name__ == "__main__":
    main()
