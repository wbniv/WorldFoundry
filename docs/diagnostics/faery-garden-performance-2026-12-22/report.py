"""Refresh the offline report's inline chart samples from the measured JSON."""

import json
from pathlib import Path
import re

out = Path(__file__).parent
series = {}
for name in ("batch", "groups", "beds", "walk"):
    path = out / (name + ".json")
    run = json.loads(path.read_text())
    if name == "walk":
        series[name] = [
            dict(label="walk", start=0, values=run["fps5"], fps=run["overall_fps"])
        ]
    else:
        series[name] = [
            dict(
                label=v["label"],
                start=round((v["start_ns"] - run["presents_ns"][0]) / 1e9, 1),
                values=v["fps_by_second"],
                scene=v["cpu"]["scene"],
                cpu=v["cpu"]["total"],
                wall=v["wall"]["total"],
            )
            for v in run["visits"]
        ]

page = out / "index.html"
html, count = re.subn(
    '(<script id="samples" type="application/json">).*?(</script>)',
    lambda m: m[1] + json.dumps(series, separators=(",", ":")) + m[2],
    page.read_text(),
    flags=re.S,
)
assert count == 1
page.write_text(html)
