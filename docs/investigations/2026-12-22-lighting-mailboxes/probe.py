"""Report the garden director's lighting writes as CSV, using the clock test VM."""
import csv
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
import level_modules
import verify_cuckoo_village_forth as village

sys.modules.pop("layout_data", None)
layout, _, _, director = level_modules.load("faery_garden", "layout", "timeline", "forth", "director")
settings = ROOT / "android/screensaver/src/clocks/assets/faery-garden-settings.json"
owner = json.loads(settings.read_text())["objects"][0]
fields = {s["key"]: int(s["id"]) for s in owner["settings"]}


class Garden:
    @staticmethod
    def default_indices():
        return json.loads((ROOT / "wflevels/faery_garden/actor-map.json").read_text())["indices"]

    @staticmethod
    def definitions(indices):
        return director.script(indices, fields).rsplit("mc-tick", 1)[0]


def sample(tmp):
    # Same property@ and clock inputs as tests/test_faery_garden.py. The VM host
    # only needs to acknowledge deformation commands to observe lighting writes.
    source = village.HOST.replace('eval("cv-tick")', 'eval("mc-tick")').replace(
        "  else if ((int)id == 178)",
        """  else if ((int)id == 182) {
    for (int i = 0; i < 4; ++i) zf_pop(c);
    zf_push(c, 0);
  }
  else if ((int)id == 178)""",
    )
    constants = village.CONSTANTS + ["POINT_POWER", "POINT_SHADOW", "SCENE_EMISSION"]
    ids, ix = village.mm.build_with(tmp, source, constants, Garden)
    with (tmp / "bootstrap.fth").open("a") as bootstrap:
        bootstrap.write("\n: deform-block 182 sys ;\n")
    host = village.mm.Host(tmp, ids)

    def setting(key, value):
        host.proc.stdin.write(f"P {owner['owner']} {fields[key]} {value}\n")

    def read(index):
        host.proc.stdin.write(f"R {index}\n")
        host.proc.stdin.flush()
        return float(host.proc.stdout.readline().split()[-1])

    try:
        # The test host has no level loader. Seed the positions used by the live reads.
        for i in range(16):
            for axis, coord in zip("XYZ", layout.porch_position(i)):
                host.proc.stdin.write(f"A {ix[f'PorchLight{i}']} {ids[axis + '_POS']} {coord}\n")
        setting("Houses", 16)
        setting("Residents", 6)
        for key in ("Lantern light", "Cottage spill", "Window lights"):
            setting(key, 1)
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["time", "emission_pct", "scene_multiplier", "cell_593",
                      "wick_power", "active_porches", "max_porch_power"])
        for pct in (100, 50, 0, 100):
            setting("Emission", pct)
            for h, m, s in ((17, 58, 26), (23, 0, 4)):
                error, data, ret, writes = host.frame(h * 3600 + m * 60 + s)
                if (error, data, ret) != (0, 0, 0):
                    raise RuntimeError((error, data, ret))
                wick = writes[ix["WickLight"], ids["POINT_POWER"]]
                porches = [writes[ix[f"PorchLight{i}"], ids["POINT_POWER"]] for i in range(16)]
                out.writerow([f"{h:02}:{m:02}:{s:02}", pct, f"{read(ids['SCENE_EMISSION']):.4f}",
                              f"{read(593):.4f}", f"{wick:.4f}", sum(p > 0 for p in porches),
                              f"{max(porches):.4f}"])
    finally:
        host.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        sample(Path(temp))
