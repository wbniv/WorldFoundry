"""Build level-settings.html (1440x900, self-contained) for docs/plans/2026-12-04-advent-candles-and-time-of-day.md:

    python3 build_mockup.py && google-chrome --headless=new --screenshot=$PWD/level-settings.png --window-size=1440,900 file://$PWD/level-settings.html

A replica of the Level Settings form with the new rows (Candles, Flicker, Time of day) and three sketches of the times of day.
Drawn from the plan's numbers, not an engine capture.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = [
    ("Snowfall", "chk", True, "Show falling snow", False),
    ("Window lights", "chk", True, "Light windows after a reveal", False),
    ("Building detail", "chk", True, "Relief around the windows and the other modelled extras (costs frames)", False),
    ("Camera motion", "rad", ["Still", "Drift", "Orbit", "Orbit and tour"], "How the wide camera moves", False),
    ("Candles", "chk", True, "Candles on the village trees, lit from dusk to dawn; Off hides them (costs frames)", True),
    ("Flicker", "chk", True, "The candle flames flicker; Off holds them still", True),
    ("Time of day", "rad", ["Dusk", "Follow the clock", "Day", "Night"], "Dusk is the design; the clock follows 05:30 to 06:30 and 17:30 to 18:30 as the cuckoo village does", True),
]
CSS = """
:root{--bg:#14171f;--card:#1d222e;--ink:#e8ebf2;--dim:#9aa3b5;--acc:#f2b45a;--line:#2c3446;--new:#2b3a22}
@media (prefers-color-scheme: light){:root{--bg:#f3f1ec;--card:#fff;--ink:#1d2330;--dim:#5c6678;--acc:#a8620d;--line:#d8d3c8;--new:#e3f0d6}}
*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:var(--bg);color:var(--ink);font:14px/1.4 system-ui,sans-serif;padding:22px}
h1{font-size:20px;margin:0 0 4px}p.sub{margin:0 0 14px;color:var(--dim)}
.grid{display:grid;grid-template-columns:700px 1fr;gap:18px}.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.card h2{font-size:15px;margin:0 0 8px;color:var(--acc)}
.row{display:flex;align-items:center;gap:12px;padding:8px 6px;border-bottom:1px solid var(--line)}.row.new{background:var(--new)}
.row b{width:140px;flex:none}.opt{border:1px solid var(--line);border-radius:6px;padding:2px 9px;white-space:nowrap}.opt.on{background:var(--acc);color:#14171f;border-color:var(--acc)}
.desc{color:var(--dim);font-size:12px}.sw{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.pic{height:150px;border-radius:8px;position:relative;overflow:hidden;border:1px solid var(--line)}
.pic i{position:absolute;bottom:0;left:0;right:0;height:46px;background:#cdd5e6}.pic u{position:absolute;bottom:46px;width:34px;height:46px;background:#6b7391}
.pic em{position:absolute;bottom:50px;width:5px;height:5px;border-radius:50%;background:#ffd87a;box-shadow:0 0 8px 3px #ffc85a}
.pic span{position:absolute;left:8px;top:6px;font-weight:600;font-size:13px}
"""
sky = {"Dusk": ("#6d6bb8,#c58bb3", "#e8ebf2", .9), "Day": ("#8fc3ee,#d7ecfb", "#14171f", .15), "Night": ("#0d1030,#272b5e", "#e8ebf2", 1.0),
       "Clock (17:45)": ("#5a63ad,#e0a38c", "#e8ebf2", .8)}


def pic(name):
    g, ink, glow = sky[name]
    a, b = g.split(",")
    houses = "".join(f'<u style="left:{20 + 56 * k}px;height:{38 + 14 * (k % 3)}px"></u><em style="left:{30 + 56 * k}px;bottom:{62 + 8 * (k % 3)}px;opacity:{glow}"></em>' for k in range(6))
    return f'<div class="pic" style="background:linear-gradient({a},{b});color:{ink}"><span>{name}</span><i></i>{houses}</div>'


rows = ""
for name, kind, val, desc, new in ROWS:
    ctl = (f'<span class="opt {"on" if val else ""}">✓</span>' if kind == "chk" else
           "".join(f'<span class="opt {"on" if o == ("Orbit and tour" if name == "Camera motion" else "Dusk") else ""}">{o}</span>' for o in val))
    rows += f'<div class="row {"new" if new else ""}"><b>{name}</b>{ctl}<span class="desc">{desc}</span></div>'
html = f"""<!doctype html><meta charset=utf-8><title>Level Settings</title><style>{CSS}</style>
<h1>Advent Calendar: Level Settings with candles, flicker and time of day</h1>
<p class=sub>A replica of the form (OK held 1 s). The three green rows are new; defaults shown. Sketches, not engine captures.</p>
<div class=grid><div class=card><h2>Level Settings: Advent Calendar</h2>{rows}</div>
<div class=card><h2>Time of day (sketches of the wide shot's mood)</h2><div class=sw>{pic("Dusk")}{pic("Clock (17:45)")}{pic("Day")}{pic("Night")}</div>
<p class=desc>Dusk is today's look and the default. Follow the clock fades between them with the local time. Window glow and candle flames are brightest at dusk and night and faint by day.</p></div></div>"""
(HERE / "level-settings.html").write_text(html)
