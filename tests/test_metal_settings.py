"""A level's Metal and Highlights rows, from the schema to what the METL shader is given (game/metal_settings.hp).

Plan docs/plans/2026-12-25-tourbillon-runtime-lighting.md, Phase 2. That each row also changes the picture needs the
engine: wflevels/triple_axis_tourbillon/settings_pc.py.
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

    def run(changes=(), drop=None):
        text = "".join(f"{s['group']}\n{s['key']}\n{dict(changes).get(s['key'], DEFAULTS[s['key']])}\n" for s in ROWS if s["key"] != drop)
        return subprocess.run([exe], input=text, check=True, capture_output=True, text=True).stdout.strip()
    return run


def test_defaults_ask_for_nothing(controls):
    assert controls() == "11 map0 0 0 0 0 | 1 0.35 0.7 0.7 01 0 0 | 0 0 smooth0"


def test_every_row_reaches_the_renderer(controls):
    assert len(ROWS) == 15
    everything = {"Rings": 2, "Wheels": 3, "Base and arms": 4, "Dial": 6}      # Cel and Watercolor in use, so their rows count
    before = controls(everything)
    for row in ROWS:
        now = everything.get(row["key"], DEFAULTS[row["key"]])
        other = 5 if row["key"] in everything else 4 if row["key"] == "Cel bands" else 0 if now == "1" else 1
        assert controls({**everything, row["key"]: other}) != before, row["key"]


def test_shaders_that_want_smooth_normals(controls):
    # Phong, Cel and the three highlights; the ordinary surface and the wash keep the faces' own normals.
    for shader, smooth in enumerate((0, 1, 1, 0, 1, 1, 1)):
        assert controls({"Rings": shader}).endswith(f"smooth{smooth}")


def test_a_sheet_with_a_row_missing_changes_nothing(controls):
    for row in ROWS:
        if row["key"] in ("Relief", "Reflections"):   # younger than the rest: a level without it keeps its other rows
            assert controls({"Rings": 6}, drop=row["key"]) == controls({"Rings": 6}) != controls()
            continue
        assert controls({"Rings": 6}, drop=row["key"]) == "00 map0 0 0 0 0 | 1 0.35 0.7 0.7 01 0 0 | -1 -1 smooth0"


def test_rows_say_what_they_need():
    for row in ROWS:
        if row["group"] == "Highlights":
            assert "(needs " in row["help"], row["key"]
        assert len(row["help"]) < 120
