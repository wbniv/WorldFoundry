"""Supply native harnesses with the actual slices levcomp ships for an actor."""
import subprocess
import sys
from pathlib import Path

import test_editable_objects_export as export


def compile_actor(work, schema):
    actor = export.settings_object("Settings fixture").replace('"plantedtanksettings"', f'"{schema}"')
    result = export.compile_level(export.level_with(actor), work)
    assert result.returncode == 0, result.stderr
    level = export.Level((work / "level.lvl").read_bytes())
    (index,) = level.editable()
    (kind, first, offset, descriptor), = level.types()
    assert kind == export.kinds().index(schema) == level.objects[index][0]
    (work / "descriptor.oad").write_bytes(descriptor)
    (work / "payload").write_bytes(level.objects[index][1])
    (work / "common").write_bytes(level.common)
    (work / "layout").write_text(f"{first} {offset}\n")
    return work


def diagnostics_sources(work):
    engine = export.REPO / "engine"
    subprocess.run([sys.executable, export.REPO / "scripts/gen-runtime-diagnostics.py",
                    work / "runtime_diagnostics_fields.inc"], check=True)
    return ["-I" + str(work), engine / "runtime_diagnostics_form.cpp"]


if __name__ == "__main__":
    compile_actor(Path(sys.argv[1]), sys.argv[2])
