"""Generate the planning overlays with the same placement code used by Crabs."""

import json, sys, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "wflevels"))
from scatter import scatter

data = json.loads(Path("survey.js").read_text().split("=", 1)[1].strip()[:-1])
areas = {
    "West lane": [(-49, -26), (-16, -24), (-17, 0), (-25, 7), (-46, 8)],
    "West grove": [(-48, 9), (-24, 7), (-17, 10), (-17, 26), (-47, 27)],
    "East lane": [(19, -24), (48, -26), (47, 6), (24, 5), (17, 1)],
    "East grove": [(19, 6), (47, 7), (48, 26), (19, 26)],
}
water = [(0, -17), (11, -17), (11, -6), (3, -6)]
exclusions = [(x, y, w * 0.60 + 0.45) for x, y, w, k in data["sites"]]
exclusions += [(x, y - w * 0.43 - 1.8, 1.7) for x, y, w, k in data["sites"]]
exclusions += [(-10, 11, 8), (-2, -5, 3), (7, 19, 10)]
exclusions += [(x, y, 0.9) for x, y in data["beds"]]
exclusions += [(p[0], p[1], 0.86) for p in data["paths"][1][::4]]
exclusions += [
    (data["origins"]["Bell" + str(i)][0], data["origins"]["Bell" + str(i)][1], 1)
    for i in range(8)
]


# The reference patch dimensions are based on scaled instances. Reserve the
# maximum footprint, so lower counts and mixed densities cannot displace sites.
def pack(seed, gap):
    slots = {"Bell": [], "Hour": [], "Flowers": [], "Lilies": []}
    rejected = []
    for key, poly in [*areas.items(), ("Pool", water)]:
        used = exclusions.copy()
        for species, per_area, radius in (
            [("Lilies", 18, 0.48)]
            if key == "Pool"
            else [
                ("Bell", 10, 0.84),
                ("Flowers", 74 if "lane" in key else 34, 0.80),
                ("Hour", 36 if "lane" in key else 12, 0.54),
            ]
        ):
            x0, y0 = map(min, zip(*poly))
            x1, y1 = map(max, zip(*poly))
            holes = [
                (x, y, r + gap)
                for x, y, r in used
                if x0 - r - 2 < x < x1 + r + 2 and y0 - r - 2 < y < y1 + r + 2
            ]
            # Keep tall bells away from the principal lines of sight to doors.
            if species == "Bell":
                for i, (_, step) in enumerate(data["views"][1]):
                    x, y, w, _ = data["sites"][i]
                    u, v = data["paths"][1][step][:2]
                    holes.extend(
                        (u + (x - u) * j / 20, v + (y - w * 0.43 - v) * j / 20, 0.75)
                        for j in range(21)
                    )
            sites, no = scatter(
                key + "-" + species, seed, poly, per_area, radius, gap, holes
            )
            slots[species].append(
                [[round(s.x, 3), round(s.y, 3), round(s.heading, 4)] for s in sites]
            )
            used.extend((s.x, s.y, radius) for s in sites)
            rejected.extend([[round(x, 2), round(y, 2)] for x, y in no[:5]])

    def interleave(lanes):
        return [
            s
            for j in range(max(map(len, lanes)))
            for lane in lanes
            for s in lane[j : j + 1]
        ]

    content = {k: interleave(v) for k, v in slots.items()}
    print(seed, gap, [len(v) for v in content.values()])
    return dict(content, rejected=rejected)


out = {
    "areas": dict(areas, Pool=water),
    "layouts": [
        [pack(seed, gap) for gap in (0.10, 0.25, 0.55)] for seed in range(1, 4)
    ],
}
Path("planting.js").write_text(
    "const distribution=" + json.dumps(out, separators=(",", ":")) + ";\n"
)
