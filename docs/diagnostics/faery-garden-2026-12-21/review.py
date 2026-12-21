"""Build a standalone browser review using the same GL post-processing shaders as the engine."""

from pathlib import Path
from base64 import b64encode
import json
import re
import sys

folder = Path(__file__).resolve().parent
backend = folder.parents[2] / "wfsource/source/gfx/glpipeline/scene_lighting.inc"
vertex, fragment = re.findall(r'R"\((.*?)\)"', backend.read_text(), re.S)
html = (
    (folder / "review.template")
    .read_text()
    .replace("SHADERS_HERE", json.dumps([vertex, fragment]))
)
textures = folder.parents[2] / "wflevels/faery_garden/textures"
for name in ("Lit", "Still33", "Journey26", "Still47", "direct", "bounce",
             "DayBake", "DayNoBake", "garden", "irradiance"):
    directory = textures if name in ("garden", "irradiance") else folder
    src = (
        "data:image/png;base64,"
        + b64encode((directory / (name + ".png")).read_bytes()).decode()
    )
    html = html.replace("@" + name + "@", src)
Path(sys.argv[1]).write_text(html)
