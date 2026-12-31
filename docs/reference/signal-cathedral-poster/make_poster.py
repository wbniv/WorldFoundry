#!/usr/bin/env python3
"""Signal Cathedral, an A3 portrait poster. Usage: make_poster.py

Redraws the hall from the design study's own code (docs/plans/2026-12-22-signal-cathedral/index.html) in portrait at
300 dpi, at the moment the expected drum goes missing, lays the text over it, prints the PDF and checks it.
Writes signal-cathedral-a3.pdf and poster.png. Needs Playwright, qrcode, Chrome, Poppler, IBM Plex and URW Gothic.
"""
import base64, re, shutil, subprocess, sys
from html import escape
from io import BytesIO
from pathlib import Path

import qrcode
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "plans/2026-12-22-signal-cathedral/index.html"
PDF = HERE / "signal-cathedral-a3.pdf"
URL = "https://github.com/wbniv/WorldFoundry/blob/2026-new-level/wflevels/signal_cathedral/README.md"
W, H = 1188, 1682  # 4 units to the millimetre
SKY, MINT, CORAL, GOLD, CREAM, SLATE = "#72c8ff", "#6cf2d7", "#ff856e", "#ffd186", "#fff6df", "#b4c6de"

# The study is drawn for a 1600 x 900 screen. Each edit must match exactly once, so a changed study fails here.
PORTRAIT = [
    ("g=C.getContext('2d',{alpha:false})", ""),
    ("const $=i=>document.getElementById(i),C=$('screen'),", "let g=document.getElementById('screen').getContext('2d',{alpha:false});const $=i=>document.getElementById(i),C=$('screen')"),
    ("const [W,H]=[1600,900]", f"const [W,H]=[{W},{H}]"),
    ("const F=850,horizon=548", "const F=1000,horizon=880"),
    ("return [800+(p[0]-cam[0])", "return [W/2+(p[0]-cam[0])"),
    ("rect(0,0,W,H,grad(0,0,0,900,'#050817'", "rect(0,0,W,H,grad(0,0,0,H,'#050817'"),
    ("rect(0,end,W,900-end,grad(0,end,0,900,", "rect(0,end,W,H-end,grad(0,end,0,H,"),
    ("grad(0,0,0,850,'#10122b'", "grad(0,0,0,H,'#10122b'"),
    ("p(12,25),p(0,25)", "p(12,60),p(0,60)"),  # close the vault above each arch: a tall page sees over the old wall
    ("halo(800,2,650,", "halo(W/2,2,650,"),
    ("halo(800,894,530,", "halo(W/2,H-6,530,"),
    # The walls as the TV draws them: one pitch range a bay, bass by the rose window, a bar and its peak line.
    # wflevels/signal_cathedral/level.py holds the colours. The heights are one invented moment of music.
    ("polygon(win(2,3,17.8),grad(...A(0,3),...A(0,18),'#121b3b','#4584b4','#4c559d','#b17ac1'))", """
    polygon(win(2,3,17.8),'#0d1630')
    const bay=(60-Y)/6,tint=['#4f8dff','#3fb9ff','#45dff0','#62efc4','#a5b8ff','#c393ff','#f08fd0','#ff8f8f','#ffb35c','#ffe9a8'][min(9,bay)]
    const fill=[[.92,.8,.58,.66,.47,.6,.72,.5,.64,.46],[.9,.84,.5,.56,.63,.74,.55,.68,.42,.6]][s<0?0:1][min(9,bay)],top=3+12.6*fill,peak=min(16.4,top+1.1)
    g.save();g.beginPath();for(const q of win(2,3,17.8))g.lineTo(...q);g.clip()
    polygon([A(-2,3),A(-2,top),A(2,top),A(2,3)],grad(...A(0,3),...A(0,top),tint+'99',tint))
    halo(...A(0,top),sf*2.4,tint,.35)
    g.restore()"""),
    ("polygon([A(oy,z-.72),A(oy+.32,z),A(oy,z+.72),A(oy-.32,z)],c+'c0')",
     "polygon([A(oy,z-.72),A(oy+.32,z),A(oy,z+.72),A(oy-.32,z)],'#0b1226',max(1,sf*.05))"),
    ("halo(...A(0,10),sf*2.2,'#3c8bea',.22,3)",
     "g.save();g.beginPath();for(const q of win(2,3,17.8))g.lineTo(...q);g.clip();"
     "polygon([A(-2,peak),A(-2,peak+.22),A(2,peak+.22),A(2,peak)],'#fff6df');g.restore()"),
    ("g.createRadialGradient(800,444,327,800,444,925)", "g.createRadialGradient(W/2,760,430,W/2,760,1250)"),
]
DRIVER = """([scale]) => {
 playing=false; hold=true; lesson()
 const scores=[]
 for(let i=0;i<37;i++){ if(i%8===5)scores.push(study.learner.p); resolveSlot(false); nextSlot() }
 scores.push(study.learner.p); resolveSlot(false)
 const l=study.learner, d=l.result.delta
 const canvas=(w,h,alpha)=>{const c=document.createElement('canvas');c.width=Math.round(w*scale);c.height=Math.round(h*scale);
  g=c.getContext('2d',{alpha});g.scale(c.width/w,c.height/h);return c}
 const rings=(X,Y,R,p,hit,age,k0)=>{
  const e=hit-p, w=R/121
  g.save();g.globalAlpha=.3+.7*p;g.setLineDash([16*w+2,9*w+1]);disk(X,Y,R*(1.13+.55*p),sky,(4+4*p)*w+k0);g.setLineDash([]);g.globalAlpha=1
  if(hit){halo(X,Y,R*1.6,gold,.6);disk(X,Y,R*(1.13+.55),gold,5*w+k0);disk(X,Y,R*.32,'#fff1b5')}
  if(abs(e)>.1)for(let k=0;k<3;k++){g.globalAlpha=abs(e)*(1-.4*age);disk(X,Y,R*(e<0?1.65-age*.86-k*.17:1.3+age*1.1+k*.16),e<0?red:mint,(7-k)*w+k0)}
  g.restore()}
 const hall=canvas(W,H,false)
 x=l.input;h=l.hidden;net=l.snapshot;y=[l.p,0,abs(d)];t=2.1;trip=0
 scene()
 const [X,Y]=project([0,60,11.5]),R=8.5*F/(60-cam[1])
 halo(X,Y,R*2.6,red,.42);rings(X,Y,R,l.p,0,.18,0)
 const out={hall:hall.toDataURL('image/png'),scores,input:l.input,X,Y,R,parameters:8*7+9,panels:[]}
 for(const [p,hit,age] of [[.97,1,0],[.97,0,.18],[.03,1,.25],[.03,0,0]]){
  const c=canvas(250,190,true);wheel(125,95,46,hit?.9:0)
  rings(125,95,46,p,hit,age,.8);out.panels.push(c.toDataURL('image/png'))}
 out.at=coords.map(c=>c.map(project))
 return out }"""


def text(x, y, s, size, fill=CREAM, weight=400, anchor="start", family="IBM Plex Sans", space=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{space}">{escape(s)}</text>')


def tag(x, y, s, fill=GOLD, anchor="start"):
    return text(x, y, s, 14, fill, 500, anchor, "IBM Plex Mono", 2.4)


def lines(x, y, rows, size=17, gap=24, **kw):
    return "".join(text(x, y + i * gap, r, size, **kw) for i, r in enumerate(rows))


def leader(points, fill):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{p}" fill="none" stroke="{fill}" stroke-width="1.4"/><circle cx="{points[-1][0]:.1f}" cy="{points[-1][1]:.1f}" r="3.2" fill="{fill}"/>'


def rule(y, x1=56, x2=W - 56):
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>'


def title():
    s = tag(W / 2, 146, "WORLD FOUNDRY", anchor="middle")
    s += text(W / 2 + 9, 222, "SIGNAL", 74, CREAM, 400, "middle", "URW Gothic", 18)
    s += text(W / 2 + 6, 318, "CATHEDRAL", 104, CREAM, 400, "middle", "URW Gothic", 12)
    return s + text(W / 2, 364, "A hall that listens for the next beat.", 25, GOLD, 400, "middle", "IBM Plex Serif")


def callouts(a):
    ins, hid, _ = a["at"]
    X, Y, R = a["X"], a["Y"], a["R"]
    lit = [i for i, v in enumerate(a["input"]) if v]
    s = tag(56, 470, "SIX LANTERNS", SKY) + lines(56, 496, ["light with the music,", "from deep bass to", "bright treble."])
    s += leader([(56, 562), (56, 590), (ins[lit[0]][0] - 34, ins[lit[0]][1] - 14)], SKY)
    r = W - 56
    s += tag(r, 470, "EIGHT GLASS CELLS", MINT, "end") + lines(r, 496, ["weigh the last six", "beats and agree on a", "guess: drum or rest?"], anchor="end")
    s += leader([(r, 562), (r, 610), (hid[5][0] + 24, hid[5][1] - 6)], MINT)
    # what the walls do on the TV: wflevels/signal_cathedral/level.py meters() and director.fth meter
    s += tag(56, 988, "WALLS THAT RISE", GOLD) + lines(56, 1014, ["Each bay is one pitch range.", "Its glass fills as the sound", "grows and falls with it."])
    s += leader([(56, 968), (56, 944), (104, 890)], GOLD)
    return s


def windows(a, y):
    s = text(56, y, "The brightest thing in the room is the beat that never came.", 34, CREAM, 500, family="IBM Plex Serif")
    s += lines(56, y + 32, ["The dashed blue ring is what the hall expects. When the drum stays silent, coral rings fold back into the window."], 18, fill=SLATE)
    cells = [("EXPECTED, AND IT CAME", GOLD, "Gold fills the ring."), ("EXPECTED, THEN SILENCE", CORAL, "Coral folds inward."),
             ("A SURPRISE DRUM", MINT, "Mint spreads outward."), ("A REST, AS EXPECTED", SKY, "The window holds still.")]
    step = (W - 112) / 4
    for i, ((head, colour, body), png) in enumerate(zip(cells, a["panels"])):
        cx = 56 + step * (i + .5)
        s += f'<image x="{cx - 125}" y="{y + 44}" width="250" height="190" href="{png}"/>'
        s += tag(cx, y + 256, head, colour, "middle") + text(cx, y + 280, body, 18, CREAM, anchor="middle")
    return s


def lesson(a, y):
    """Five bars of the drum pattern, with the forecast for the sixth beat, which goes missing in bar five."""
    pattern, x0, bar, gap = [1, 0, 0, 1, 0, 1, 1, 0], 56, 128, 17
    s = rule(y - 34) + tag(56, y, "IT LEARNS THE RHYTHM AS IT PLAYS")
    for b, p in enumerate(a["scores"]):
        x = x0 + b * (bar + gap)
        s += text(x, y + 88, f"Bar {b + 1}", 15, SLATE)
        for i, hit in enumerate(pattern):
            cx, cy = x + 8 + i * 16, y + 62
            if i == 5:
                top = cy - 14 - 30 * p
                s += f'<line x1="{cx}" y1="{cy - 11}" x2="{cx}" y2="{top + 4:.1f}" stroke="{SKY}" stroke-width="5"/>'
                s += text(cx + 8, top + 9, f"{p * 100:.0f}%" if p < .99 else f"{p * 100:.1f}%", 19, SKY, 600)
                missing = b == 4
                s += f'<circle cx="{cx}" cy="{cy}" r="6.4" fill="{"none" if missing else GOLD}" stroke="{CORAL if missing else GOLD}" stroke-width="2"/>'
            else:
                s += f'<circle cx="{cx}" cy="{cy}" r="{5.6 if hit else 1.8}" fill="{GOLD if hit else SLATE}"/>'
    s += text(x + bar, y + 88, "silence", 15, CORAL, 600, "end")
    return s + lines(56, y + 113, ["How sure it was of the sixth beat, before hearing it. Bar 1 is a coin toss.",
                                   f"By bar 5 it is certain, and wrong. The whole mind is {a['parameters']} numbers."], 17, 23, fill=SLATE)


def visit(y, x):
    qr = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(URL)
    m = qr.get_matrix()
    u = 124 / len(m)
    path = "".join(f"M{c * u:.2f} {r * u:.2f}h{u + .05:.2f}v{u + .05:.2f}h-{u + .05:.2f}z" for r, row in enumerate(m) for c, v in enumerate(row) if v)
    qx = W - 56 - 124
    s = tag(x, y, "HEAR IT AT HOME") + lines(x, y + 32, ["In Homeboard, choose", "the WF Signal", "Cathedral screensaver.", "Play something with", "a strong kick drum."], 17, 24)
    return s + (f'<a href="{URL}"><g transform="translate({qx},{y + 8})"><rect id="qr" width="124" height="124" rx="4" fill="{CREAM}"/>'
                f'<path d="{path}" fill="#0a1020"/></g></a>')


def page(a):
    shade = (f'<defs><linearGradient id="floor" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#050a1b" stop-opacity="0"/>'
             f'<stop offset=".14" stop-color="#050a1b" stop-opacity=".8"/><stop offset="1" stop-color="#040817" stop-opacity=".94"/></linearGradient></defs>'
             f'<rect x="0" y="1010" width="{W}" height="{H - 1010}" fill="url(#floor)"/>')
    # soft dark plates keep the side notes readable over the stained glass
    shade += ('<defs><radialGradient id="plate"><stop offset="0" stop-color="#050a1b" stop-opacity=".94"/><stop offset=".62" stop-color="#050a1b" stop-opacity=".86"/>'
              '<stop offset="1" stop-color="#050a1b" stop-opacity="0"/></radialGradient></defs>'
              + "".join(f'<ellipse cx="{x}" cy="505" rx="215" ry="105" fill="url(#plate)"/>' for x in (118, W - 118))
              + '<ellipse cx="140" cy="1022" rx="235" ry="92" fill="url(#plate)"/>')
    body = title() + callouts(a) + windows(a, 1126) + lesson(a, 1470) + visit(1470, 822)
    body += lines(56, 1629, ["No microphone. Sound levels from the player are all the hall ever hears.",
                             "The picture shows a drum lesson: the six lanterns are the last six beats. The walls are drawn as music fills them."], 15, 19, fill=SLATE)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Signal Cathedral · World Foundry</title>
<style>@page{{size:297mm 420mm;margin:0}}body{{margin:0;background:#050817;print-color-adjust:exact}}svg{{display:block;width:296.9mm;height:419.9mm}}</style>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><image width="{W}" height="{H}" preserveAspectRatio="none" href="{a['hall']}"/>{shade}<g id="words">{body}</g></svg></html>"""


OVERLAPS = """() => {const b=[...document.querySelectorAll('#words text')].map(e=>[e.textContent,e.getBBox()]),bad=[]
 const q=document.querySelector('#qr'),o=q.getBoundingClientRect(),v=q.ownerSVGElement.getBoundingClientRect(),k=1188/v.width
 b.push(['QR code',{x:(o.x-v.x)*k,y:(o.y-v.y)*k,width:o.width*k,height:o.height*k}])
 b.forEach(([s,p],i)=>{if(p.x<40||p.x+p.width>1148||p.y<40||p.y+p.height>1654)bad.push(['margin',s])
  b.slice(i+1).forEach(([q,r])=>{if(min(p.x+p.width,r.x+r.width)-max(p.x,r.x)>1&&min(p.y+p.height*.82,r.y+r.height*.82)-max(p.y+p.height*.2,r.y+r.height*.2)>1)bad.push([s,q])})})
 return bad}""".replace("min(", "Math.min(").replace("max(", "Math.max(")


def main():
    if set(sys.argv[1:]) & {"-h", "--help"}:
        return print(__doc__)
    study = STUDY.read_text(encoding="utf-8")
    for old, new in PORTRAIT:
        assert study.count(old) == 1, f"the study changed: {old}"
        study = study.replace(old, new)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
        tab = browser.new_page()
        tab.set_content(study)
        art = tab.evaluate(DRIVER, [300 / 25.4 / 4])
        assert art["scores"][-1] > .99 and [round(v, 3) for v in art["scores"]][0] == .5, art["scores"]
        tab = browser.new_page()
        tab.set_content(page(art))
        tab.evaluate("document.fonts.ready")
        bad = tab.evaluate(OVERLAPS)
        tab.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
        browser.close()
    info = subprocess.check_output(["pdfinfo", PDF], text=True)
    mm = [float(v) * 25.4 / 72 for v in re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", info).groups()]
    fonts = subprocess.check_output(["pdffonts", PDF], text=True)
    print([round(v, 3) for v in art["scores"]], "last six", art["input"], [round(v, 1) for v in mm], f"{PDF.stat().st_size / 1e6:.1f} MB")
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "90", PDF, HERE / "poster"], check=True)
    assert re.search(r"Pages:\s+1\n", info) and abs(mm[0] - 297) < 1 and abs(mm[1] - 420) < 1
    assert "URWGothic" in fonts and "IBMPlex" in fonts, fonts
    assert URL in subprocess.check_output(["pdfinfo", "-url", PDF], text=True)
    assert not bad, bad


if __name__ == "__main__":
    main()
