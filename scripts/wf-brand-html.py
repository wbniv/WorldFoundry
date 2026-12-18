#!/usr/bin/env python3
"""wf-brand-html.py: render Markdown in World Foundry's look (worldfoundry.org's colours and fonts).

Runs ~/python-tui-lib/scripts/md-to-html.sh on each file, then adds the brand stylesheet to the
self-contained page it wrote (~/tmp/<name>.html), with the fonts from docs/brand/fonts embedded.
The tokens are listed in docs/brand/README.md.

usage: wf-brand-html.py [--open] FILE.md [FILE.md ...]
       wf-brand-html.py -h | --help

  --open   open each page in the browser afterwards
"""
import base64, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / 'docs' / 'brand' / 'fonts'
RENDER = pathlib.Path.home() / 'python-tui-lib' / 'scripts' / 'md-to-html.sh'
OUT_DIR = pathlib.Path.home() / 'tmp'
MARK = '<!-- wf-brand -->'


from html import escape as html_escape
GITHUB = 'https://github.com/wbniv/WorldFoundry'
BRANCH = '2026-new-level'


def face(family, weight, name):
    data = base64.b64encode((FONTS / name).read_bytes()).decode()
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;font-display:block;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2');}}")


CSS = """
:root{--wf-surface:#1a1714;--wf-raised:#241f1b;--wf-text:#f2ede6;--wf-muted:#b8aea3;--wf-accent:#f80000;
 --wf-link:#ff5a4c;--wf-border:#3a322c;--wf-display:'WF Anton',Impact,'Arial Narrow',sans-serif;
 --wf-body:'WF Space Grotesk',system-ui,-apple-system,'Segoe UI',sans-serif}
html,body{background:var(--wf-surface)!important;color:var(--wf-text)!important}
body{font-family:var(--wf-body)!important;line-height:1.55!important}
body ::selection{background:var(--wf-accent);color:var(--wf-surface)}
h1,h2,h3,h4{font-family:var(--wf-display)!important;font-weight:400!important;text-transform:uppercase;
 color:var(--wf-text)!important;border:0!important}
h1{font-size:2.6rem!important;letter-spacing:.14em!important;line-height:1.15!important}
h2{font-size:1.55rem!important;letter-spacing:.2em!important;margin-top:2.6rem!important;padding:0 0 .35rem!important;
 border-bottom:3px solid var(--wf-accent)!important}
/* the renderer's revision marks hang off headings as ::before/::after: keep them in the body face */
h1[data-rev]::before,h2[data-rev]::before,h3[data-rev]::before,h4[data-rev]::before,
h1[data-rev]::after,h2[data-rev]::after,h3[data-rev]::after,h4[data-rev]::after{font-family:var(--wf-body)!important;
 letter-spacing:normal!important;text-transform:none!important;font-size:.72rem!important}
h3{font-size:1.15rem!important;letter-spacing:.18em!important;color:var(--wf-muted)!important}
a,a:visited{color:var(--wf-link)!important;text-decoration-color:color-mix(in srgb,var(--wf-link) 45%,transparent)!important}
a:hover{color:var(--wf-text)!important}
strong{color:#fff}
code{background:var(--wf-raised)!important;color:var(--wf-text)!important;border:1px solid var(--wf-border)!important}
pre{background:var(--wf-raised)!important;border:1px solid var(--wf-border)!important}
table{border-collapse:collapse!important;background:transparent!important}
th{background:var(--wf-raised)!important;color:var(--wf-text)!important;font-family:var(--wf-display)!important;
 font-weight:400!important;letter-spacing:.08em;font-variant:small-caps;border:1px solid var(--wf-border)!important}
td{border:1px solid var(--wf-border)!important;background:transparent!important;color:var(--wf-text)!important}
tr,thead tr,tbody tr,tr:nth-child(2n),tr:nth-child(2n+1){background:transparent!important}
tr:nth-child(2n) td{background:rgba(255,255,255,.03)!important}
hr{border:0!important;height:2px!important;background:var(--wf-accent)!important}
blockquote{border-left:3px solid var(--wf-accent)!important;color:var(--wf-muted)!important}
img.wf-logo{image-rendering:pixelated;width:108px;height:auto}
.wf-source{font-size:.82rem;color:var(--wf-muted);margin:0 0 .6rem}
.wf-source code{font-size:.82rem}
.wf-masthead{display:flex;align-items:center;gap:28px;margin:0 0 1.2rem}
.wf-masthead .wf-wordmark{font-family:var(--wf-display);font-size:1.05rem;letter-spacing:.3em;text-transform:uppercase;color:var(--wf-muted)}
img.wf-strip{display:block;width:100%;height:auto;margin:.6rem 0 1rem;border-top:2px solid var(--wf-accent)}
@media print{html,body{background:#fff!important;color:#1a1714!important}
 h1,h2,h4,td,th{color:#1a1714!important} th{background:#f2ede6!important} h3{color:#5a514a!important}
 a,a:visited{color:#c00000!important} code,pre{background:#f6f2ec!important;color:#1a1714!important}}
"""


def source_line(md):
    """The Markdown file's path in the repository, linked to it on GitHub's 2026-new-level branch."""
    path = pathlib.Path(md).resolve()
    try:
        top = pathlib.Path(subprocess.run(['git', '-C', str(path.parent), 'rev-parse', '--show-toplevel'],
                                          check=True, capture_output=True, text=True).stdout.strip())
        rel = path.relative_to(top).as_posix()
    except (subprocess.CalledProcessError, ValueError):
        return f'<p class="wf-source"><code>{html_escape(path.name)}</code></p>'
    url = f'{GITHUB}/blob/{BRANCH}/{rel}'
    return f'<p class="wf-source">Source: <a href="{url}"><code>{html_escape(rel)}</code></a></p>'


def brand(html, md=None):
    if MARK in html:
        return html
    if md:
        src = source_line(md)
        j = html.find('<h1')
        if j >= 0:
            html = html[:j] + src + html[j:]
    fonts = ''.join([face('WF Anton', 400, 'anton-400.woff2'),
                     face('WF Space Grotesk', 400, 'space-grotesk-400.woff2'),
                     face('WF Space Grotesk', 500, 'space-grotesk-500.woff2'),
                     face('WF Space Grotesk', 700, 'space-grotesk-700.woff2')])
    style = f'{MARK}<style>{fonts}{CSS}</style>'
    i = html.rfind('</head>')
    if i < 0:
        raise SystemExit('wf-brand-html: no </head> in the rendered page')
    return html[:i] + style + html[i:]


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__.strip())
        return 0
    want_open = '--open' in argv
    files = [a for a in argv if a != '--open']
    for md in files:
        subprocess.run([str(RENDER), md], check=True, stdout=subprocess.DEVNULL)
        out = OUT_DIR / (pathlib.Path(md).stem + '.html')
        out.write_text(brand(out.read_text(), md))
        print(f'{out} ({out.stat().st_size // 1024} KB, branded)')
        if want_open:
            subprocess.Popen(['setsid', '-f', 'xdg-open', str(out)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
