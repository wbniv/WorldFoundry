"""About sheet mockups: replicas of the level's own Level Settings form, TV and phone.

Self-contained 1440 x 900 pages (docs/howto/cuckoo-clock-village.md, "Plan mockups"). Run, then
docs/howto/cuckoo-clock-village/render_pngs.sh docs/plans/2026-12-12-gompa-about-sheet
The thumbnail is cut from the concept art by about_art.py, the same function the exporter will use.
"""
import base64, io, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
import about_art

HERE = Path(__file__).resolve().parent
ART = HERE.parent / '2026-12-02-himalayan-monastery-cuckoo-village' / 'bridge-view.png'
NAME, VERSION = 'Cloudgate Gompa', '1.0.0'


def thumb_uri():
    im = about_art.thumbnail_image(ART)
    buf = io.BytesIO(); im.save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


def lock(x, y, c='#9eb1a7'):
    return (f'<rect x="{x}" y="{y+9}" width="22" height="16" rx="2" fill="{c}"/>'
            f'<path d="M{x+4} {y+9}v-4a7 7 0 0 1 14 0v4" fill="none" stroke="{c}" stroke-width="3"/>')


def T(x, y, s, size=26, fill='#efeee4', weight=400, anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>'


def page(title, body, note):
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>' + title + '</title>'
            '<style>*{box-sizing:border-box}body{margin:0;width:1440px;height:900px;overflow:hidden;background:#f1f0ea;'
            'font:16px/1.4 system-ui,sans-serif}svg{display:block}</style></head><body>'
            '<svg width="1440" height="900" viewBox="0 0 1440 900" font-family="system-ui,sans-serif">' + body +
            ''.join(T(60, 856 + 22 * i, line, 16, '#4b5a52') for i, line in enumerate(note.split('\n'))) + '</svg></body></html>')


def tv(art):
    s = '<rect width="1440" height="900" fill="#e4e8e2"/><rect x="60" y="40" width="1320" height="790" rx="10" fill="#070d14"/>'
    s += '<rect x="120" y="70" width="1200" height="730" fill="#152d27"/>' + T(160, 130, 'Level Settings', 34, weight=600)
    s += '<rect x="150" y="175" width="270" height="52" fill="#4a7f52"/>'          # About focused on the rail
    s += T(170, 210, NAME, 24, '#9fb3a8') + T(170, 275, 'Display', 24, '#9fb3a8') + T(170, 340, 'About', 24)
    s += '<rect x="150" y="303" width="270" height="52" fill="#4a7f52"/>' + T(170, 340, 'About', 24)
    s = s.replace('<rect x="150" y="175" width="270" height="52" fill="#4a7f52"/>', '')
    s += T(170, 410, '↺  Defaults', 24, '#6f7d74')
    # read-only rows: dimmed ground, padlock, value in the row
    for i, (k, v) in enumerate((('Name', NAME), ('Version', VERSION))):
        y = 175 + i * 72
        s += f'<rect x="450" y="{y}" width="840" height="58" fill="#1c302a"/>' + lock(468, y + 15)
        s += T(506, y + 38, f'{k}: {v}', 26, '#9eb1a7')
    s += '<rect x="450" y="319" width="840" height="230" fill="#1c302a"/>' + lock(468, 334)
    s += T(506, 353, 'Artwork', 26, '#9eb1a7')
    s += f'<image x="860" y="329" width="320" height="180" href="{art}"/><rect x="860" y="329" width="320" height="180" fill="none" stroke="#5d7d66" stroke-width="2"/>'
    s += T(475, 540, 'The bridge, concept art', 20, '#a9b3aa')
    s += T(450, 600, 'Cloudgate Gompa, a World Foundry 3D clock.', 20, '#a9b3aa')
    s += T(450, 632, 'Name, version and artwork are stored in the level itself and cannot be changed here.', 20, '#a9b3aa')
    return s


def phone(art):
    s = '<rect width="1440" height="900" fill="#e4e8e2"/><rect x="540" y="30" width="360" height="800" rx="34" fill="#0b1217"/>'
    s += '<rect x="556" y="60" width="328" height="740" rx="10" fill="#152d27"/>'
    s += T(576, 108, 'Level Settings', 24, weight=600)
    for i, (n, on) in enumerate(((NAME, 0), ('Display', 0), ('About', 1))):
        x = 576 + i * 98
        s += f'<rect x="{x - 8}" y="124" width="{92 if i else 98}" height="38" fill="{"#4a7f52" if on else "#203b33"}"/>' + T(x, 150, n if i else 'Gompa', 17)
    for i, (k, v) in enumerate((('Name', NAME), ('Version', VERSION))):
        y = 190 + i * 64
        s += f'<rect x="572" y="{y}" width="296" height="52" fill="#1c302a"/>' + lock(582, y + 13)
        s += T(614, y + 33, f'{k}: {v}', 19, '#9eb1a7')
    s += '<rect x="572" y="318" width="296" height="222" fill="#1c302a"/>' + lock(582, 330) + T(614, 349, 'Artwork', 19, '#9eb1a7')
    s += f'<image x="588" y="366" width="264" height="148" href="{art}"/><rect x="588" y="366" width="264" height="148" fill="none" stroke="#5d7d66" stroke-width="2"/>'
    s += T(572, 570, 'Read-only: stored in the level.', 16, '#a9b3aa')
    return s


art = thumb_uri()
note = ('Replica of the level’s own Level Settings form (hold OK for one second on the TV; the phone opens the same form).\n'
        'Mockup, not an engine capture. Artwork is the 256 × 144 thumbnail the level will carry.')
(HERE / 'about-tv.html').write_text(page('Cloudgate Gompa: About sheet (TV)', tv(art), note))
(HERE / 'about-phone.html').write_text(page('Cloudgate Gompa: About sheet (phone)', phone(art), note))
