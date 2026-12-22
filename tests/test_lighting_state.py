"""Provider registration and exported startup values for animated lights."""
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("level,expected", [
    ("gnome_cuckoo_village", dict(WickLight=1.5, TrailLight=1.5, FireLight=2.76,
                                  RoomLight=3, PorchLight=4, PerchLight=.66)),
    ("faery_garden", {"WickLight": 14, **{f"PorchLight{i}": 3.8 for i in range(16)}}),
])
def test_authored_lamps_start_gated(level, expected):
    text = (ROOT / "wflevels" / level / (level + ".lev")).read_text()
    seen = {}
    for obj in text.split("{ 'OBJ'")[1:]:
        name = re.search(r"""\{ 'NAME' "([^"]+)" """, obj)[1]
        if name in expected:
            def number(key):
                return float(re.search(rf"""'NAME' "{key}" \}} \{{ 'DATA' ([0-9.]+)""", obj)[1])
            seen[name] = number("Point power")
            assert number("Point power scale") == 0
    assert seen == pytest.approx(expected)
    assert "INDEXOF_POINT_POWER_SCALE" in text
    assert "INDEXOF_POINT_POWER " not in text


def test_registration(tmp_path):
    # Use an interleaved payload and unrelated names to exercise offset-to-ID
    # resolution independently of the villages' actual compiled descriptors.
    source = tmp_path / "registration.cc"
    source.write_text(r"""
#include "scene_lighting_settings.hpp"
#include <cassert>
#include <cmath>
using namespace wfprops;
const std::string* Object::get(uint32_t id) const {
    auto it = values.find(id);
    return it == values.end() ? nullptr : &it->second;
}
struct Layout {
    int Decoy, Bloom, unrelated, Bloomintensity, Bloomradius, Bloomthreshold,
        Bloomsoftness, Bloomquality, Exposure, Scenebloom, Conserveenergy,
        Bakedlight, Reflection, Emission, Sceneresolution, Lightingview,
        Compactcomposite, Culldistantlights;
};
int main() {
    Object o;
    o.actor = 7;
    o.title = "Lantern";
    auto add = [&](int value, int high=1, int low=0, int kind=4) {
        Field f;
        f.id = 80 + 3*o.fields.size();
        f.label = f.key = o.fields.empty() ? "Bloom intensity" : "Renamed";
        f.oadOffset = 4*o.fields.size();
        f.width=4; f.kind=kind; f.minimum=low; f.maximum=high;
        o.fields.push_back(f);
        o.values[f.id] = std::to_string(value);
    };
    add(0); add(1); add(1); add(65,200,0,0); add(34,100,0,0);
    add(15,200,0,0); add(50,100,0,0); add(3,4,1,0); add(100,200,0,0);
    add(0); add(0); add(1); add(1); add(80,200,0,0); add(1,3,0,2);
    add(0,3,0,0); add(1); add(1);
    using wflighting::Settings;
    Settings s;
    std::string error;
    s.refresh(o);
    assert(!s.requestsPass() && s.defaults.intensity==.35f);
    o.fields[3].kind = 1;
    assert(!s.bind<Layout>(o,error));
    o.fields[3].kind = 0;
    auto diagnostic = o;
    auto& view = diagnostic.fields[15];
    view.maximum = 5;
    diagnostic.values[view.id] = "5";
    Settings probe;
    assert(!probe.bind<Layout>(diagnostic,error));
    assert(probe.bind<Layout>(diagnostic,error,true));
    assert(probe.defaults.debug == 5);
    diagnostic.values[view.id] = "4";
    probe.refresh(diagnostic,{view.id});
    assert(probe.defaults.debug == 4);
    view.maximum = 6;
    assert(!Settings{}.bind<Layout>(diagnostic,error,true));
    assert(Settings{}.bind<Layout>(o,error,true));
    assert(s.bind<Layout>(o,error));
    assert(!s.requestsPass() && s.defaults.baked && s.defaults.reflection==1);
    assert(std::abs(s.defaults.intensity-.65f)<1e-6f);
    auto id=s.ids[Settings::Exposure];
    o.values[id]="150";
    s.refresh(o,{80});
    assert(!s.requestsPass());
    s.refresh(o,{id});
    assert(s.requestsPass() && s.defaults.exposure==1.5f);
    o.values[id]="100";
    s.refresh(o,{id});
    assert(!s.requestsPass());
    o.actor=8; o.title="Garden";
    assert(!s.bind<Layout>(o,error));
    assert(error.find("Lantern")!=std::string::npos && error.find("Garden")!=std::string::npos);
}
""")
    binary = tmp_path / "registration"
    subprocess.run(["c++", "-std=c++17", "-I", ROOT / "engine", "-I", ROOT / "wfsource/source",
                    source, "-o", binary], check=True)
    subprocess.run([binary], check=True)
