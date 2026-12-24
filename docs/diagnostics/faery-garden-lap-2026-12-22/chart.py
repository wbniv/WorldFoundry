"""Regenerate the daylight inspector and the day and night comparison charts."""

from analyze import OUT, LENGTH, read, layout
import json

p = read(OUT / "pacing.json")
r = read(OUT / "render.json")
g = read(OUT / "garden-pacing.json")
gr = read(OUT / "garden-render.json")
assert (
    gr["bench_seconds"]
    == g["bench_seconds"]
    == p["bench_seconds"]
    == r["bench_seconds"]
)
assert (
    gr["lap_seconds"]
    == g["lap_seconds"]
    == p["lap_seconds"]
    == r["lap_seconds"]
    == LENGTH
)

left, width = 75, 866


def x(t):
    return left + width * t / LENGTH


svg = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 982 568" width="982" height="568" role="img" aria-labelledby="ft fd">
<title id="ft">Cottage Walk on cast1 at 800 × 450</title>
<desc id="fd">Presentation rate and main-thread CPU before and after reducing the garden, followed by render CPU detail for the revised garden. All runs cover the same 292 seconds.</desc>
<rect width="982" height="568" rx="14" fill="#f6f8fb"/>
<g font-family="sans-serif" fill="#192f44" font-size="15">
<text x="22" y="33" font-size="21" font-weight="700">Cottage Walk · cast1</text>
<text x="955" y="32" text-anchor="end">800 × 450 scene · 1920 × 1080 output</text>"""
]


def band(y, title, ticks, series, target=None):
    h = 101

    def scale(v):
        return y + h * (ticks[-1] - v) / (ticks[-1] - ticks[0])

    svg.append(
        f'<text x="{left}" y="{y - 18}" font-size="17" font-weight="bold">{title}</text>'
    )
    for i, (label, color, data) in enumerate(series):
        tx = 936 - (len(series) - 1 - i) * 144
        svg.append(
            f'<text x="{tx}" y="{y - 18}" text-anchor="end" font-weight="bold" fill="{color}">{label}</text>'
        )
    for tick in ticks:
        guide = (
            'stroke="#b5492a" stroke-width="1.6" stroke-dasharray="6 4"'
            if tick == target
            else 'stroke="#cad2dc"'
        )
        svg.append(
            f'<path d="M{left} {scale(tick):.1f}h{width}" {guide}/><text x="{left - 10}" y="{scale(tick) + 5:.1f}" text-anchor="end">{tick:,}</text>'
        )
    for label, color, points in series:
        assert (
            min(v for t, v in points) >= ticks[0]
            and max(v for t, v in points) <= ticks[-1]
        ), (title, label, max(v for t, v in points))
        path = " ".join(f"{x(t):.1f},{scale(v):.1f}" for t, v in points)
        svg.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="2.8" stroke-linejoin="round" points="{path}"/>'
        )
        for t, v in points:
            if len(points) > 100 and v != min(v for _, v in points):
                continue
            svg.append(
                f'<circle cx="{x(t):.1f}" cy="{scale(v):.1f}" r="2.3" fill="{color}"><title>{t:.1f} s · {label} {v:g}</title></circle>'
            )


def intervals(run):
    fps = run["fps1"]
    return [(i + 2.5, sum(fps[i : i + 5]) / 5) for i in range(LENGTH - 4)]


def samples(run, group, key):
    return [((w["lo"] + w["hi"]) / 2, w[group][key]) for w in run["windows"]]


for t in [0, 60, 120, 180, 240, 292]:
    svg.append(
        f'<path d="M{x(t):.1f} 78v420" stroke="#d2dde5" stroke-dasharray="2 4"/><text x="{x(t):.1f}" y="519" text-anchor="middle">{t} s</text>'
    )
band(
    78,
    "Presented FPS · rolling five seconds",
    [15, 20, 25, 30, 35],
    [("Original", "#67458f", intervals(p)), ("Revised", "#00735c", intervals(g))],
    30,
)
band(
    237,
    "Main-thread CPU",
    [0, 1125, 2250, 3375, 4500],
    [
        ("Original", "#67458f", samples(p, "thread", "cpu")),
        ("Revised", "#00735c", samples(g, "thread", "cpu")),
        ("Director · orig.", "#974f12", samples(p, "sections", "director")),
        ("Director · new", "#217db2", samples(g, "sections", "director")),
    ],
    2250,
)
band(
    394,
    "Render CPU · revised garden",
    [0, 200, 400, 600, 800],
    [
        ("Draw calls", "#174b79", samples(gr, "stages", "draw")),
        ("Face selection", "#008768", samples(gr, "stages", "faces")),
        ("Build indices", "#974f12", samples(gr, "stages", "indices")),
        ("Upload indices", "#8964a8", samples(gr, "stages", "index_upload")),
    ],
)
svg.append("""<text x="22" y="550" font-size="14">CPU in normalized scanlines at 60 Hz and 1,125 scanlines per refresh · dashed targets at 30 FPS and 2,250 scanlines</text>
</g></svg>""")
chart = "\n".join(svg)
(OUT / "lap.svg").write_text(chart + "\n")


def place(x, y):
    return 230 + 4 * x, 134 - 4 * y


route_segments = []
for i, (_, _, u, v, _) in enumerate(p["camera"]):
    cmd = (
        "M"
        if i == 0 or ((i - 1 in p["bench_seconds"]) != (i in p["bench_seconds"]))
        else "L"
    )
    a, b = place(u, v)
    route_segments.append(f"{cmd}{a:.1f} {b:.1f}")

river = " ".join(
    f"{a:.1f},{b:.1f}" for a, b in (place(x, y) for x, y, w in layout.STREAM)
)
markers = [
    f'<polyline points="{river}" stroke="#c5dfe9" fill="none" stroke-width="16" stroke-linejoin="round"/>'
]
for u, v, d, k in layout.SITES[:12]:
    a, b = place(u, v)
    markers.append(
        f'<circle cx="{a}" cy="{b}" r="{d * 1.35}" fill="#d9966a" stroke="#914321"/>'
    )
oak_x, oak_y = place(*layout.DIAL[:2])
markers.append(
    f'<circle cx="{oak_x}" cy="{oak_y}" r="18" fill="#88b982" stroke="#306343"/>'
)
markers.append(
    f'<path d="{" ".join(route_segments)}" stroke="#174b79" fill="none" stroke-width="2.6" stroke-linecap="round"/>'
)
template = (OUT / "inspector.html.in").read_text()
(OUT / "index.html").write_text(
    template.replace("@CHART@", chart)
    .replace("@MAP@", "".join(markers))
    .replace("@LAP@", json.dumps([p, r, g, gr], separators=(",", ":")))
)


# Compare the normal pacing runs and the independent desktop measurements.
night = read(OUT / "night-pacing.json")
observer = read(OUT / "image-check-22-12.json")
assert night["bench_seconds"] == g["bench_seconds"]
assert observer["seconds"] == LENGTH and not observer["changed_seconds"]
savings = [
    (i, a - b)
    for i, (a, b) in enumerate(
        zip(observer["original_draws"], observer["grouped_draws"], strict=True)
    )
]


def comparison_plot(title, description, scene="800 × 450 scene", highlights=(90, 210), duration=12):
    svg = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 982 568" width="982" height="568" role="img" aria-labelledby="mt md">
    <title id="mt">{title}</title>
    <desc id="md">{description}</desc>
    <rect width="982" height="568" rx="14" fill="#f6f8fb"/>
    <g font-family="sans-serif" fill="#192f44" font-size="15">
    <text x="22" y="33" font-size="21" font-weight="700">{title}</text>
    <text x="955" y="32" text-anchor="end">{scene} · 1920 × 1080 output</text>"""
    ]
    for t in highlights:
        for y in (78, 237, 394):
            svg.append(
                f'<rect x="{x(t):.1f}" y="{y}" width="{(x(t + duration) - x(t)):.1f}" height="101" fill="#dce6ef"/>'
            )
    for t in [0, 60, 120, 180, 240, 292]:
        svg.append(
            f'<path d="M{x(t):.1f} 78v420" stroke="#d2dde5" stroke-dasharray="2 4"/><text x="{x(t):.1f}" y="519" text-anchor="middle">{t} s</text>'
        )
    return svg


svg = comparison_plot(
    "Cottage Walk · twelve cottages",
    "Five-second FPS on the unmodified route by day and night. The second panel compares the time spent off CPU inside EGL swap. The last panel shows the reduction in indexed triangle draw calls at matched camera positions on desktop.",
)
band(
    78,
    "cast1 · rolling five-second FPS",
    [15, 20, 25, 30, 35],
    [("Day", "#a15309", intervals(g)), ("Night", "#174b79", intervals(night))],
    30,
)
band(
    237,
    "cast1 · off CPU in EGL swap · normalized scanlines",
    [0, 250, 500, 750, 1000],
    [
        ("Day", "#a15309", samples(g, "thread", "swap_off_cpu")),
        ("Night", "#174b79", samples(night, "thread", "swap_off_cpu")),
    ],
)
band(
    394,
    "Desktop · fewer indexed triangle draws per view",
    [0, 6, 12, 18, 24],
    [("Draws saved", "#174b79", savings)],
)
svg.append("""<text x="22" y="550" font-size="14">Shading marks bench shots · dashed target at 30 FPS · normalized at 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
(OUT / "materials.svg").write_text("\n".join(svg) + "\n")

# The same wall-clock schedule and separate elapsed-query captures.
night_render = read(OUT / "night-render.json")
assert night_render["bench_seconds"] == gr["bench_seconds"]
svg = comparison_plot(
    "Cottage Walk · GPU timings on cast1",
    "Median elapsed queries for scene rendering, bloom and final composite. Shading marks both bench cutaways. These intervals cannot be added to predict frame time.",
)
for y, key, label in [
    (78, "scene", "Scene rendering"),
    (237, "bloom", "Bloom"),
    (394, "composite", "Final composite"),
]:
    series = []
    for run, name, color in [
        (gr, "Day", "#a15309"),
        (night_render, "Night", "#174b79"),
    ]:
        windows = run["gpu_median_scanlines"]["windows"]
        assert all(w["queries"] for w in windows)
        series.append(
            (name, color, [((w["lo"] + w["hi"]) / 2, w[key]) for w in windows])
        )
    ticks = (
        [0, 100, 200, 300, 400] if key == "composite" else [0, 900, 1800, 2700, 3600]
    )
    band(y, label + " · median scanlines", ticks, series)

svg.append("""<text x="22" y="550" font-size="14">Bench shots shaded · normalized at 60 Hz and 1,125 scanlines per refresh · compare each timer separately</text>
</g></svg>""")
(OUT / "night-gpu.svg").write_text("\n".join(svg) + "\n")

off, on = (read(OUT / f"visibility-{mode}.json") for mode in ("off", "on"))
assert off["bench_seconds"] == on["bench_seconds"] == night["bench_seconds"]
assert off["apk"] == on["apk"]
images = read(OUT / "visibility-images.json")["on"]
share = [
    (i + 0.5, round(100 * simple / total, 2))
    for i, (simple, total) in enumerate(
        zip(images["skip_indices"], images["indices"], strict=True)
    )
]
svg = comparison_plot(
    "Cottage Walk · Skip unreachable lights",
    "Nighttime FPS and time off CPU in EGL swap on cast1. Desktop GL counts show the share of triangle indices drawn with simpler shading.",
)
runs = [(off, "Off", "#a15309"), (on, "On", "#174b79")]
band(
    78,
    "cast1 · rolling five-second FPS",
    [10, 15, 20, 25, 30, 35],
    [(label, color, intervals(run)) for run, label, color in runs],
    30,
)
band(
    237,
    "cast1 · off CPU in EGL swap · normalized scanlines",
    [0, 500, 1000, 1500, 2000],
    [
        (label, color, samples(run, "thread", "swap_off_cpu"))
        for run, label, color in runs
    ],
)
band(
    394,
    "Desktop · triangle indices using simpler shading (%)",
    [0, 10, 20, 30, 40, 50],
    [("On", "#174b79", share)],
)
svg.append("""<text x="22" y="550" font-size="14">Bench shots shaded · dashed target at 30 FPS · normalized at 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
(OUT / "visibility.svg").write_text("\n".join(svg) + "\n")


# Keep each transparency trial visible so an outlier cannot hide in an average.
def repeat_series(name, label, color):
    return label, color, intervals(read(OUT / f"repeat-{name}.json"))


svg = comparison_plot(
    "Night walk · cast1 · rolling five-second FPS",
    "Same old garden with two native libraries, then two tests of the textured wing material in opposite orders. Bench scenes shaded.",
)
ticks = [10, 15, 20, 25, 30, 35]
band(
    78,
    "Original level · native library",
    ticks,
    [
        repeat_series("old", "Earlier", "#a15309"),
        repeat_series("cross", "Later", "#174b79"),
    ],
    30,
)
for y, label, suffix in [(237, "Translucent first", ""), (394, "Opaque first", "2")]:
    band(
        y,
        label + " · light skipping off",
        ticks,
        [
            repeat_series("solid" + suffix, "Opaque", "#a15309"),
            repeat_series("glass" + suffix, "Translucent", "#174b79"),
        ],
        30,
    )
svg.append("""<text x="22" y="550" font-size="14">Bench shots shaded · dashed target at 30 FPS · paired runs follow the same 292-second route</text>
</g></svg>""")
(OUT / "repeat.svg").write_text("\n".join(svg) + "\n")

svg = comparison_plot(
    "Night walk · cast1 · interpolated lighting",
    "The first panel compares historical libraries. The last two compare shader programs in the same APK with textured fairies.",
)
band(
    78,
    "Older assets · rolling five-second FPS",
    ticks,
    [
        repeat_series("pre", "Before merge", "#a15309"),
        repeat_series("cross", "After merge", "#174b79"),
    ],
    30,
)
shaders = [
    (read(OUT / f"repeat-shader-{mode}.json"), label, color)
    for mode, label, color in [
        ("off", "General", "#a15309"),
        ("on", "Specialized", "#174b79"),
    ]
]
band(
    237,
    "Textured fairies · rolling five-second FPS",
    ticks,
    [(label, color, intervals(run)) for run, label, color in shaders],
    30,
)
band(
    394,
    "Textured fairies · off CPU in EGL swap · normalized scanlines",
    [0, 500, 1000, 1500, 2000],
    [(label, color, samples(run, "thread", "swap_off_cpu")) for run, label, color in shaders],
)
svg.append("""<text x="22" y="550" font-size="14">Bench shots shaded · dashed target at 30 FPS · normalized at 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
(OUT / "interpolated.svg").write_text("\n".join(svg) + "\n")

# CPU scopes are exclusive. The director runs during update on a separate pass.
normal = read(OUT / "repeat-shader-on.json")
quarter = read(OUT / "repeat-quarter-pacing.json")
detail = read(OUT / "repeat-shader-render.json")
assert normal["bench_seconds"] == quarter["bench_seconds"] == detail["bench_seconds"]
svg = comparison_plot(
    "Night walk · cast1 · CPU and GPU",
    "Two moving laps with the same output and different scene resolutions. Shading marks seconds 120–125, 170–175 and 255–260.",
    "Two scene sizes", (120, 170, 255), 5,
)
sizes = [(normal, "800 × 450", "#174b79"), (quarter, "400 × 225", "#a15309")]
band(
    78,
    "Rolling five-second FPS",
    ticks,
    [(label, color, intervals(run)) for run, label, color in sizes],
    30,
)
band(
    237,
    "Whole-frame GPU · scanlines",
    [0, 750, 1500, 2250, 3000, 3750],
    [(label, color, samples(run, "gpu", "mean_scanlines")) for run, label, color in sizes],
    2250,
)
band(
    394,
    "CPU · 800 × 450 · scanlines",
    [0, 200, 400, 600, 800],
    [
        ("Draw calls", "#174b79", samples(detail, "stages", "draw")),
        ("Faces", "#a15309", samples(detail, "stages", "faces")),
        ("Indices", "#18754d", samples(detail, "stages", "indices")),
        ("Director", "#803f85", samples(normal, "sections", "director")),
    ],
)
svg.append("""<text x="22" y="550" font-size="14">Shaded intervals under test · dashed target at 30 FPS · normalized to 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
(OUT / "bottlenecks.svg").write_text("\n".join(svg) + "\n")

# Compare the live setting with the same lighting and the same build.
def setting_pair(trial, off_label, on_label):
    return [
        (read(OUT / f"repeat-{trial}-{mode}.json"), label, color)
        for mode, label, color in [
            ("off", off_label, "#a15309"),
            ("on", on_label, "#174b79"),
        ]
    ]


fixtures = setting_pair("fixtures", "Filter off", "Filter on")
banks = setting_pair("banks", "Whole", "Split")
six = setting_pair("six", "Whole", "Six")
for pair, filename, title, description in [
    (fixtures, "fixtures.svg", "Night walk · cast1 · per-draw light selection",
     "The same moving night lap with light filtering off and on. Shading marks the five matched stretches."),
    (setting_pair("oak", "Whole", "Split"), "oak.svg", "Night walk · cast1 · old oak",
     "One oak mesh versus separate trunk, roots and branches. Shading marks the five matched stretches."),
    (six, "six.svg", "Night walk · cast1 · six bank sections",
     "Whole and six-section banks with per-draw filtering on. Shading marks the five matched stretches."),
    (banks, "banks.svg", "Night walk · cast1 · riverbanks",
     "Whole and split banks with per-draw filtering on. Shading marks the five matched stretches."),
]:
    assert pair[0][0]["apk"] == pair[1][0]["apk"]
    assert all(run["bench_seconds"] == normal["bench_seconds"] for run, _, _ in pair)
    svg = comparison_plot(title, description, highlights=(120, 170, 215, 225, 255), duration=5)
    band(
        78,
        "Presented FPS · rolling five seconds",
        [10, 15, 20, 25, 30, 35],
        [(label, color, intervals(run)) for run, label, color in pair],
        30,
    )
    for y, title, group, key in [
        (237, "Whole-frame GPU", "gpu", "mean_scanlines"),
        (394, "Main-thread CPU", "thread", "cpu"),
    ]:
        band(
            y,
            f"{title} · normalized scanlines",
            [0, 750, 1500, 2250, 3000, 3750],
            [(label, color, samples(run, group, key)) for run, label, color in pair],
            2250,
        )
    svg.append("""<text x="22" y="550" font-size="14">Shaded intervals under test · dashed target at 30 FPS · normalized to 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
    (OUT / filename).write_text("\n".join(svg) + "\n")

# Compare run orders separately. Preserve setting colours across both panels.
reverse = [
    (read(OUT / f"repeat-fixtures-back-{mode}.json"), label, color)
    for mode, label, color in [
        ("on", "Filter on", "#174b79"),
        ("off", "Filter off", "#a15309"),
    ]
]
runs = [r for r, _, _ in fixtures + reverse]
assert len({r["apk"] for r in runs}) == 1
assert all(r["bench_seconds"] == normal["bench_seconds"] for r in runs)
assert all(a["lap_start_ns"] < b["lap_start_ns"] for a, b in zip(runs, runs[1:]))
svg = comparison_plot(
    "Light filtering · cast1 · both run orders",
    "Presented FPS over the same 292 seconds in both orders. The 170-second shot stays at 20 FPS. "
    "The reverse pair shows the whole-frame GPU cost falling with the filter.",
    highlights=(120, 170, 215, 225, 255),
    duration=5,
)
for y, order, pair in [(78, "Off then on", fixtures), (237, "On then off", reverse)]:
    band(
        y, f"{order} · rolling five-second FPS", [10, 15, 20, 25, 30, 35],
        [(label, color, intervals(run)) for run, label, color in pair], 30,
    )
band(
    394, "On then off · whole-frame GPU · normalized scanlines",
    [0, 750, 1500, 2250, 3000, 3750],
    [(label, color, samples(run, "gpu", "mean_scanlines")) for run, label, color in reverse],
    2250,
)
svg.append("""<text x="22" y="550" font-size="14">Five comparison windows shaded · dashed target at 30 FPS · normalized to 60 Hz and 1,125 scanlines per refresh</text>
</g></svg>""")
(OUT / "fixture-orders.svg").write_text("\n".join(svg) + "\n")
