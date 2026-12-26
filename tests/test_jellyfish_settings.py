"""JellyfishSettings: the Jellyfish tank's settings type, the level's holder, the director's reads and the phone asset.

The settings test the Jellyfish tank lacked (TODO "Phone settings assets for the levels that have a type"); the model is
tests/test_aquarium_tank_settings.py. That the fields change the running tank is the jellyfish plan's own evidence.

    scripts/in-linux-container.sh python3 -m pytest -q tests/test_jellyfish_settings.py
"""
import json
from pathlib import Path
import re
import struct
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
OAS = ROOT / "wfsource/source/oas"
LEVEL = ROOT / "wflevels/aquarium_jellyfish"
ASSET = ROOT / "android/screensaver/src/aquarium/assets/jellyfish-settings.json"
CATALOG = ROOT / "wftools/wf_attr_edit/target/release/catalog"
TYPE = "JellyfishSettings"
# label: (min, max, default, the director's field word)
FIELDS = {"Pulse tempo": (0, 4, 2, "j-tempo-field"), "Stroke strength": (0, 2, 1, "j-strength-field"),
          "Companions": (0, 12, 5, "j-companions-field"), "Jellyfish size": (0, 2, 1, "j-size-field")}


# CompositingBackend::MAX_TRIANGLES (wfsource/source/gfx/glpipeline/backend_factory.cc): see-through faces a frame.
QUEUE = ROOT / "wfsource/source/gfx/glpipeline/backend_factory.cc"


def catalog():
    if not CATALOG.exists():
        pytest.skip("build the catalog tool first: cargo build --release --manifest-path "
                    "wftools/wf_attr_edit/Cargo.toml --bin catalog")
    out = subprocess.run([str(CATALOG), str(OAS / "jellyfishsettings.oad")], check=True, capture_output=True,
                         text=True).stdout
    return {f["key"]: f for f in json.loads(out)["fields"]}


def test_the_fields_have_their_ranges_and_defaults_and_are_live():
    fields = catalog()
    for label, (low, high, default, _) in FIELDS.items():
        f = fields[label]
        assert (f["min"], f["max"], f["default"]) == (low, high, default), label
        assert f["live"], label
    assert "Show framerate" in fields, "the holder ends with @include global_settings.inc"


def test_the_level_holds_one_holder_and_the_director_reads_every_field():
    text = (LEVEL / "aquarium_jellyfish.lev").read_text()
    classes = re.findall(r"""\{ 'NAME' "Class Name" \} \{ 'DATA' "(\w+)" \}""", text)
    assert classes.count(TYPE.lower()) == 1
    owner = json.loads((LEVEL / "actor-map.json").read_text())["indices"][TYPE]
    assert f": j-settings-owner {owner} ;" in text
    assert ": j-setting ( field fallback -- value ) swap j-settings-owner swap property@ if nip else drop then ;" in text
    fields = catalog()
    for label, (_, _, _, word) in FIELDS.items():
        assert f": {word} {fields[label]['index']} ;" in text, label
        assert re.search(rf"{word} \S+ j-setting", text), f"the director never reads {label}"


def test_the_phone_asset_describes_the_holder():
    doc = json.loads(ASSET.read_text())
    owner = doc["objects"][0]
    assert doc["schema"] == 2 and owner["type"] == TYPE
    assert owner["owner"] == json.loads((LEVEL / "actor-map.json").read_text())["indices"][TYPE]
    settings = {s["key"]: s for s in owner["settings"]}
    assert set(FIELDS) <= set(settings)
    for label, (low, high, default, _) in FIELDS.items():
        s = settings[label]
        span = (int(s["options"][0]["id"]), int(s["options"][-1]["id"])) if s["type"] == "choice" else \
            (int(s["minimum"]), int(s["maximum"]))
        assert span == (low, high) and s["value"] == str(default), label
    assert ('new Entry("aquarium_jellyfish", "jellyfish", "Jellyfish")' in
            (ROOT / "android/screensaver/src/main/java/org/worldfoundry/screensaver/LevelSettingsRegistry.java").read_text())


def mesh_faces(name):
    """Faces of one of the level's meshes: a FACE entry is three vertex indices and a material, 16 bits each."""
    data = (LEVEL / f"{name}.iff").read_bytes()
    assert data[:4] == b"MODL"
    at = 8
    while at + 8 <= len(data):
        size = struct.unpack_from("<I", data, at + 4)[0]
        if data[at:at + 4] == b"FACE":
            return size // 8
        at += 8 + (size + 3 & ~3)
    raise AssertionError(f"{name}.iff has no FACE chunk")


def test_the_most_companions_fit_the_engines_see_through_queue():
    """Every jellyfish face is see-through and the engine queues a fixed number a frame. 0 to 50 overflowed it from 13
    companions up: a debug build stopped, a release build wrote past the end (found 2026-12-26)."""
    limit = int(re.search(r"MAX_TRIANGLES = (\d+)", QUEUE.read_text()).group(1))
    original = mesh_faces("bell") + mesh_faces("arms")
    combined = mesh_faces("jelly_full")
    assert original == combined
    most = catalog()["Companions"]["max"]
    assert (1 + most) * combined <= limit, f"{most} companions draw {(1 + most) * combined} faces, over {limit}"
