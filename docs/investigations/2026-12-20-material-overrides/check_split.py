"""Verify the real comparison level against the six unmodified dancer models."""
import re

from audit import LEVELS, fields, masks, models, triangles

level = "monastery_village"
scene = (LEVELS / level / f"{level}.lev").read_text()
packed = {name: data for room, name, data in models(LEVELS / f"{level}-standalone.iff") if room == "RM0"}
originals = {f"dancer{i}.iff": packed[f"dancer{i}.iff"] for i in range(6)}
masks(originals)
bodies = [name for name in packed if name.startswith("dancerbody")]
assert bodies == ["dancerbody0.iff"]
body = packed[bodies[0]]
assert len(body) == 24824
assert fields(body)["LRIG"][8:] == bytes(498 * 20)
assert scene.count('"dancerbody0.iff"') == 6
for i, original in enumerate(originals.values()):
    mask = packed[f"mask{i}.iff"]
    assert len(mask) == 3592 and "LRIG" not in fields(mask)
    assert triangles(body) + triangles(mask) == triangles(original)
    for actor, mesh in ((f"DancerBody{i}", "dancerbody0.iff"), (f"Mask{i}", f"mask{i}.iff")):
        obj = scene.split(f"""{{ 'NAME' "{actor}" }}""")[1].split("{ 'OBJ'")[0]
        assert re.search(r"""'NAME' "Mesh Name" \} \{ 'STR' "([^"]+)" """, obj)[1] == mesh
print("Six packed bodies share one model. Six masks preserve every oriented triangle and material.")
