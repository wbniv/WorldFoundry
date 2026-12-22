from pathlib import Path
import json

p = Path(__file__).parent
data = json.loads((p / "summary.json").read_text())["pacing"]["details"]
svg = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 970 315" width="970" height="315" role="img" aria-labelledby="title description">
<title id="title">Main-thread CPU alone exceeds the 30 FPS budget</title>
<desc id="description">At both resolutions the CPU needs roughly 2730 scanlines, exceeding the 2250 scanline budget before any waits.</desc>
<rect width="970" height="315" fill="#f6f8fb" rx="14"/>
<g font-family="sans-serif" fill="#152b3a">
<text x="28" y="36" font-size="22" font-weight="bold">Still control · CPU budget on cast1</text>
<text x="28" y="62" font-size="15">Normalized scanlines at 60 Hz and 1,125 scanlines per refresh</text>"""
]
colors = ["#15527c", "#007762", "#844482", "#c9d3de"]
for i, size in enumerate(["800x450", "320x240"]):
    r = data[size]
    c = r["cpu"]
    y = 112 + 70 * i
    x = 145
    svg.append(
        f'<text x="25" y="{y + 28}" font-size="18" font-weight="bold">{size.replace("x", " × ")}</text>'
    )
    for j, n in enumerate(
        [
            c["scene"],
            c["update"],
            c["total"] - c["scene"] - c["update"],
            r["wall"]["total"] - c["total"],
        ]
    ):
        width = n * 0.235
        svg.append(
            f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="44" fill="{colors[j]}"/>'
        )
        if j != 2:
            svg.append(
                f'<text x="{x + width / 2:.1f}" y="{y + 28}" text-anchor="middle" font-size="16" fill="{"white" if j != 3 else "#152b3a"}">{n:,.0f}</text>'
            )
        x += width
    svg.append(
        f'<text x="{x + 12:.1f}" y="{y + 28}" font-size="17" font-weight="bold">{r["wall"]["total"]:,.0f}</text>'
    )
limit = 145 + 2250 * 0.235
svg.append(
    f'<path d="M{limit} 99V243" stroke="#d14123" stroke-width="3" stroke-dasharray="6 4"/><text x="{limit}" y="91" text-anchor="middle" font-size="16" font-weight="bold" fill="#a92d11">30 FPS budget · 2,250</text>'
)
for i, label in enumerate(["Scene CPU", "Update CPU", "Other CPU", "Time off CPU"]):
    x = 92 + i * 213
    svg.append(
        f'<rect x="{x}" y="267" width="19" height="19" fill="{colors[i]}"/><text x="{x + 29}" y="282" font-size="16">{label}</text>'
    )
(p / "budget.svg").write_text("\n".join(svg + ["</g></svg>"]))


def walk_chart():
    """Show five-second presentation samples without lining up different camera paths."""
    verification = json.loads(
        (p.parent / "faery-garden-gpu-2026-12-22/auto-verification.json").read_text()
    )
    auto = next(r for r in verification["runs"] if r["device"] == "cast1")
    previous = json.loads(
        (p.parent / "static-mesh-cast1-2026-12-22/motion.json").read_text()
    )
    earlier = [w["fps"] for w in json.loads((p / "motion.json").read_text())["windows"]]
    assert earlier == previous["fps5"]
    panels = [
        (60, "Auto · 800 × 450", auto["fps5"], auto["fps"], 35, "#007762"),
        (
            396,
            "Earlier profile · 640 × 360",
            earlier,
            previous["overall_fps"],
            75,
            "#15527c",
        ),
    ]
    out = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 970 314" width="970" height="314" role="img" aria-labelledby="title desc">
<title id="title">Cottage Walk on cast1, FPS in successive five-second windows</title>
<desc id="desc">Two different sections of the route. Auto ranged from 17.6 to 19.6 FPS. The earlier CPU run ranged from 22.2 to 28.0 FPS. Both were below the 30 FPS goal.</desc>
<rect width="970" height="314" fill="#f6f8fb" rx="14"/>
<g font-family="sans-serif" fill="#152b3a" font-size="15">
<text x="22" y="32" font-size="21" font-weight="bold">Cottage Walk on cast1</text>
<text x="948" y="32" text-anchor="end">FPS per five seconds · separate live-clock runs</text>"""
    ]
    for left, title, samples, avg, seconds, color in panels:
        dx = 39
        right = left + dx * len(samples)
        out.append(
            f'<text x="{left}" y="65" font-size="18" font-weight="bold" fill="{color}">{title}</text>'
        )
        out.append(
            f'<text x="{left}" y="88">{avg:.2f} FPS over {seconds} seconds</text>'
        )
        for tick in [15, 20, 25, 30]:
            y = 249 - (tick - 15) * 9
            guide = (
                'stroke="#ac3921" stroke-dasharray="6 4"'
                if tick == 30
                else 'stroke="#cad2dc"'
            )
            out.append(
                f'<path d="M{left} {y}H{right}" {guide}/><text x="{left - 8}" y="{y + 5}" text-anchor="end">{tick}</text>'
            )
        points = [
            (left + dx * (i + 0.5), 249 - (v - 15) * 9) for i, v in enumerate(samples)
        ]
        coords = " ".join(f"{x},{y:.1f}" for x, y in points)
        out.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"/>'
        )
        for i, (x, y) in enumerate(points):
            out.append(
                f'<circle cx="{x}" cy="{y:.1f}" r="4.5" fill="{color}"><title>{i * 5}–{(i + 1) * 5} s · {samples[i]:.1f} FPS</title></circle>'
            )
            if i in {
                0,
                len(points) - 1,
                samples.index(max(samples)),
            }:
                out.append(
                    f'<text x="{x}" y="{y + (21 if i == 0 else -11):.1f}" text-anchor="middle" fill="{color}" font-weight="bold">{samples[i]:.1f}</text>'
                )
        for i in (0, len(samples)):
            out.append(
                f'<text x="{left + i * dx}" y="270" text-anchor="middle">{i * 5} s</text>'
            )
    out += [
        '<text x="22" y="298">Only complete windows are plotted. The means include the full recordings. Camera positions differ.</text>',
        "</g></svg>",
    ]
    (p / "walk.svg").write_text("\n".join(out) + "\n")


walk_chart()
