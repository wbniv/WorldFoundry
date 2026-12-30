"""A level's Metal and Highlights rows, from the schema to what the METL shader is given (game/metal_settings.hp).

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phases 2 and 7. That each row also changes the picture needs the
engine: wflevels/triple_axis_tourbillon/settings_pc.py, and tests/runtime_lights/run.sh for a level that is not the clock.
"""
import json
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "wfsource/source"
ROWS = [s for s in json.loads((ROOT / "wflevels/triple_axis_tourbillon/settings-capabilities.json").read_text())["objects"][0]["settings"]
        if s.get("group") in ("Metal", "Highlights")]
DEFAULTS = {s["key"]: {"true": "1", "false": "0"}.get(s["value"], s["value"]) for s in ROWS}


@pytest.fixture(scope="module")
def controls(tmp_path_factory):
    folder = tmp_path_factory.mktemp("metal")
    src = folder / "controls.cc"
    src.write_text(r"""
#include <iostream>
#include <string>
#include <vector>
#include <game/metal_settings.hp>
struct Field { int id, width = 4, scale = 0; double minimum = 0, maximum = 200; std::string group, key; bool stored() const { return true; } };
struct Object {
    std::vector<Field> fields; std::vector<std::string> values;
    const std::string* get(int id) const { return &values[id]; }
};
struct Wash { float wash, granulation, edge, paper; };
struct Camera {
    int bands = -1; float wash = -1;
    void SetCel(int n, bool) { bands = n; }
    void SetWatercolor(Wash w) { wash = w.wash; }
};
int main() {                                     // group, key, value lines; prints what the renderer is told
    Object object; Camera camera; std::string group, key, value;
    while (std::getline(std::cin, group) && std::getline(std::cin, key) && std::getline(std::cin, value)) {
        Field f; f.id = int(object.fields.size()); f.group = group; f.key = key;
        object.fields.push_back(f); object.values.push_back(value);
    }
    const bool applied = wfmetal::apply(object, camera);
    const auto& m = wfshader::Metal();
    std::cout << applied << m.active << " map" << int(m.map);
    for (int s : m.shader) std::cout << " " << s;
    std::cout << " | " << m.strength << " " << m.roughness << " " << m.stretch << " " << m.tint << " " << m.crossways << m.steady << " " << m.relief << " " << m.pool
              << " | " << camera.bands << " " << camera.wash << " smooth" << m.Smooth() << "\n";
}
""")
    exe = folder / "controls"
    subprocess.run(["c++", "-std=c++17", "-Wall", "-Werror", "-I", SOURCE, src, "-o", exe], check=True)

    def run(changes=(), drop=None, sheet=None):
        """The clock's rows with some changed or one left out, or another level's: (group, key, value) each."""
        rows = sheet if sheet is not None else [(s["group"], s["key"], dict(changes).get(s["key"], DEFAULTS[s["key"]])) for s in ROWS if s["key"] != drop]
        text = "".join(f"{group}\n{key}\n{value}\n" for group, key, value in rows)
        return subprocess.run([exe], input=text, check=True, capture_output=True, text=True).stdout.strip()
    return run


PLAIN = dict.fromkeys(("Rings", "Wheels", "Base and arms", "Dial"), 0)
NOTHING = "00 map0 0 0 0 0 | 1 0.35 0.7 0.7 01 0 0 | -1 -1 smooth0"


def test_the_clock_opens_brushed_with_reflections(controls):
    assert controls() == "11 map0 6 6 6 6 | 1 0.35 0.7 0.7 01 0 1 | 0 0 smooth15"
    assert controls(PLAIN).startswith("11 map0 0 0 0 0 |")


def test_every_row_reaches_the_renderer(controls):
    assert len(ROWS) == 13
    everything = {"Rings": 2, "Wheels": 3, "Base and arms": 4, "Dial": 6}      # Cel and Watercolor in use, so their rows count
    before = controls(everything)
    for row in ROWS:
        now = everything.get(row["key"], DEFAULTS[row["key"]])
        other = 5 if row["key"] in everything else 4 if row["key"] == "Cel bands" else 0 if now == "1" else 1
        assert controls({**everything, row["key"]: other}) != before, row["key"]


def test_another_level_names_its_own_parts(controls):
    """The Metal sheet's rows drive groups 0 to 3 in order, whatever they are called, and a fifth is nobody's."""
    assert controls(sheet=[("Metal", "Bell", 5)]) == "11 map0 5 0 0 0 | 1 0.35 0.7 0.7 01 0 0 | 0 0 smooth1"
    rows = [("Metal", name, n + 1) for n, name in enumerate(("Lid", "Handle", "Feet", "Lock", "Hinge"))]
    assert controls(sheet=rows).startswith("11 map0 1 2 3 4 |")
    # A row called Metal picks between a material's pictures and is no group.
    assert controls(sheet=[("Metal", "Metal", 2), *rows[:1]]).startswith("11 map2 1 0 0 0 |")


def test_a_level_takes_only_the_rows_it_wants(controls):
    assert controls(sheet=[("Metal", "Bell", 6), ("Highlights", "Reflections", 100)]) == "11 map0 6 0 0 0 | 1 0.35 0.7 0.7 01 0 1 | 0 0 smooth1"
    assert controls(sheet=[("Metal", "Bell", 6), ("Highlights", "Relief", 50)]) == "11 map0 6 0 0 0 | 1 0.35 0.7 0.7 01 0.5 0 | 0 0 smooth1"
    # No shader row, no metal: nothing is touched, the camera's own looks included.
    for sheet in ([], [("Highlights", "Reflections", 100)], [("Metal", "Metal", 1)], [("Clock", "Rings", 6)]):
        assert controls(sheet=sheet) == NOTHING


def test_a_watercolor_sheet_keeps_its_wash(controls):
    assert " | 0 -1 smooth" in controls(sheet=[("Metal", "Bell", 6), ("Watercolor", "Wash", 40)])


def test_shaders_that_want_smooth_normals(controls):
    # Phong, Cel and the three highlights; the ordinary surface and the wash keep the faces' own normals.
    for shader, smooth in enumerate((0, 1, 1, 0, 1, 1, 1)):
        assert controls({**PLAIN, "Rings": shader}).endswith(f"smooth{smooth}")


def test_a_missing_highlights_row_keeps_its_default(controls):
    for row in ROWS:
        if row["group"] == "Highlights" and row["key"] != "Reflections":        # the clock's own default for that one is 100
            assert controls(drop=row["key"]) == controls(), row["key"]


def test_rows_say_what_they_need():
    for row in ROWS:
        if row["group"] == "Highlights":
            assert "(needs " in row["help"], row["key"]
        assert len(row["help"]) < 120
