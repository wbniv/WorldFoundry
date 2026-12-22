import json
import re

from probe import D

s = (D / "full.log").read_text()
frames = {
    int(part.split()[0]): [
        tuple(map(int, r)) for r in re.findall(r"^P (\d+) (\d+) (\d+)", part, re.M)
    ]
    for part in s.split("MARK ")[1:]
}
objs = (D / "base.lev").read_text().split("{ 'OBJ'")[1:]
print(
    [
        (k, len(f), sum(active for n, active, v in f))
        for k, f in frames.items()
        if k >= 94
    ]
)
rows = []
for i, (n, active, v) in enumerate(frames[94]):
    if not active:
        continue
    a = sum(1 << j for j in range(9) if not frames[95 + j][i][1])
    name = (
        re.search(r"'NAME' \"([^\"]+)", objs[a - 1])[1] if a and a <= len(objs) else "?"
    )
    rows.append([i, a, name, n // 3, v])
print(*sorted(rows, key=lambda row: -row[-1]), sep="\n")
(D / "draws.json").write_text(json.dumps(rows))
