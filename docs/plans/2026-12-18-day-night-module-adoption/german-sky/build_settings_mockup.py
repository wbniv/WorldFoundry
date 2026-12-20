"""The German village's Level Settings form replica with the Sky field focused: a self-contained 1440 x 900 page
(docs/howto/cuckoo-clock-village.md, "Plan mockups"). The rows, their order, ranges and defaults are read from the
level's settings type (wfsource/source/oas/cuckoovillagesettings.oas), so the replica cannot drift from the form.

    python3 build_settings_mockup.py && ../../../howto/cuckoo-clock-village/render_pngs.sh .
"""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
W, H = 1440, 900
OAS = ROOT / 'wfsource/source/oas/cuckoovillagesettings.oas'


def fields():
    """(label, low, high, default, choices, kind) for each field of the village's own sheet, in the form's order."""
    out = []
    for m in re.finditer(r'TYPEENTRYINT32\(([^,]+),,(\d+),(\d+),(\d+),"([^"]*)",(\w+)', OAS.read_text()):
        label, low, high, default, choices, show = m.groups()
        kind = 'check' if 'CHECKBOX' in show else 'radio' if 'RADIO' in show else 'slider'
        out.append((label, int(low), int(high), int(default), choices.split('|') if choices else [], kind))
    return out


def form(focus='Sky'):
    rows = fields()
    s = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#202a31"/>'
    s += '<rect x="120" y="40" width="1200" height="820" fill="#152d27"/><text x="160" y="95" font-size="34" font-weight="600" fill="#efeee4">Level Settings</text>'
    s += ('<rect x="150" y="130" width="270" height="52" fill="#203b33"/><text x="170" y="165" font-size="24" fill="#efeee4">Cuckoo Village</text>'
          '<text x="170" y="230" font-size="24" fill="#efeee4">Time</text><text x="170" y="290" font-size="24" fill="#efeee4">Display</text>'
          '<text x="170" y="350" font-size="24" fill="#efeee4">About</text><text x="170" y="420" font-size="24" fill="#6f7d74">↺  Defaults</text>')
    for i, (label, low, high, default, choices, kind) in enumerate(rows):
        y = 130 + i * 56
        if label == focus:
            s += f'<rect x="450" y="{y}" width="840" height="50" fill="#4a7f52"/>'
        ty = y + 34
        if kind == 'check':
            s += f'<rect x="475" y="{y + 13}" width="24" height="24" fill="none" stroke="#efeee4" stroke-width="2"/>'
            if default:
                s += f'<path d="M480 {y + 25} l6 7 l12 -14" fill="none" stroke="#efeee4" stroke-width="3"/>'
            s += f'<text x="515" y="{ty}" font-size="24" fill="#efeee4">{label}</text>'
        elif kind == 'slider':
            s += f'<text x="475" y="{ty}" font-size="24" fill="#efeee4">{label}: ◀ {default} ▶</text>'
            s += (f'<rect x="900" y="{y + 20}" width="360" height="10" fill="#2b4a3f"/>'
                  f'<rect x="900" y="{y + 20}" width="{360 * (default - low) / (high - low):.0f}" height="10" fill="#d9e9d0"/>')
        else:
            s += f'<text x="475" y="{ty}" font-size="24" fill="#efeee4">{label}:</text>'
            for j, opt in enumerate(choices):
                x = 700 + j * 200
                s += f'<circle cx="{x}" cy="{y + 25}" r="10" fill="none" stroke="#efeee4" stroke-width="2"/>'
                if j == default:
                    s += f'<circle cx="{x}" cy="{y + 25}" r="5" fill="#efeee4"/>'
                s += f'<text x="{x + 18}" y="{ty}" font-size="22" fill="#efeee4">{opt}</text>'
    help_ = ['Sky: which sky the village draws, shown live. Original (the default) is',
             'the first Alpine sky, unchanged. Shared is the sky the other villages use,',
             'from the same panorama: seamless, a deeper blue night, a warmer dusk.']
    for k, line in enumerate(help_):
        s += f'<text x="475" y="{715 + k * 30}" font-size="19" fill="#a9b3aa">{line}</text>'
    s += ('<text x="160" y="828" font-size="16" fill="#8aa097">Replica of the level’s own Level Settings form, its rows read from cuckoovillagesettings.oas;</text>'
          '<text x="160" y="850" font-size="16" fill="#8aa097">the TV (hold OK for one second) and the phone open the same form. Mockup, not an engine capture.</text></svg>')
    return s


def page(title, svg):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>*{{box-sizing:border-box}}'
            f'body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#202a31;font:16px/1.4 system-ui,sans-serif}}svg{{display:block}}'
            f'</style></head><body>{svg}</body></html>')


if __name__ == '__main__':
    (OUT / 'settings-sky.html').write_text(page('Cuckoo Village: Level Settings, Sky', form()))
    print('settings-sky')
