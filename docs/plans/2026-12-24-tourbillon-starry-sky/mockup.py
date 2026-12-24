"""Write the plan's live mockup: today's engine capture with its background keyed out, the proposed sky animated behind it."""
import base64, io
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]
BUNDLE = ROOT / "docs/plans/2026-12-24-tourbillon-starry-sky"
im = Image.open(BUNDLE / "before.png").convert("RGBA")
key = im.getpixel((5, 5))
im.putdata([(0, 0, 0, 0) if max(abs(p[i] - key[i]) for i in range(3)) <= 2 else p for p in im.getdata()])
# the frame counter in the corner is not part of the level
im.paste((0, 0, 0, 0), (1180, 660, 1280, 720))
b = io.BytesIO(); im.save(b, "PNG", optimize=True)
uri = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
html = """<!doctype html><meta charset="utf-8"><title>Tourbillon under a starry sky</title>
<style>
 body{margin:0;background:#0d0f14;color:#e8e6df;font:15px system-ui,sans-serif;width:1440px;height:900px;overflow:hidden}
 canvas{position:absolute;left:0;top:0;width:1080px;height:607px}
 .note{position:absolute;left:24px;top:624px;width:1030px;line-height:1.5;color:#b9b6ad}
 form{position:absolute;left:1096px;top:0;width:320px;height:868px;background:#171a22;padding:16px 12px}
 h1{font-size:17px;margin:0 0 4px} h2{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#d8a94a;margin:22px 0 8px}
 label{display:flex;gap:10px;padding:7px 2px;align-items:center;font-size:15px}
</style>
<canvas id="c" width="1280" height="720"></canvas>
<div class="note"><b>Mockup, not an engine capture.</b> The clock is today's desktop-engine capture at 22:08 with its flat brown background
cut out; the sky behind it is drawn by this page with the plan's star counts, twinkle groups and camera projection. The clock does not move here.</div>
<form id="f"><h1>Triple-axis Tourbillon</h1><div style="color:#8d8a82">Level settings (the new rows)</div>
<h2>Sky</h2>
<label><input type="radio" name="sky" value="stars" checked>Stars</label>
<label><input type="radio" name="sky" value="clock">Follow Time of day</label>
<label><input type="radio" name="sky" value="plain">Plain (today)</label>
<h2>Twinkle</h2>
<label><input type="radio" name="tw" value="0">Off</label>
<label><input type="radio" name="tw" value="1" checked>Real</label>
<label><input type="radio" name="tw" value="2">Lively</label>
<h2>Shooting stars</h2>
<label><input type="checkbox" name="shoot" checked>On</label>
<h2>Time of day (existing)</h2>
<label><input type="radio" name="tod" value="night" checked>Night</label>
<label><input type="radio" name="tod" value="dusk">Dusk</label>
<label><input type="radio" name="tod" value="day">Day</label>
</form>
<script>
const Q=new URLSearchParams(location.search), F=document.getElementById('f');
for(const k of ['sky','tw','tod']) if(Q.get(k)) F.querySelector(`[name=${k}][value="${Q.get(k)}"]`).checked=true;
const g=document.getElementById('c').getContext('2d'), W=1280,H=720, tv=Math.tan(Math.PI/6), th=tv*W/H;
const eye=[0,-11,6], look=[0,0,3.3];
const norm=v=>{const n=Math.hypot(...v);return v.map(c=>c/n)};
const f=norm(look.map((c,i)=>c-eye[i])), r=norm([f[1],-f[0],0]), u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
function project(d){const z=dot(d,f); if(z<=0.05) return null; const x=dot(d,r)/z/th, y=dot(d,u)/z/tv;
 return (Math.abs(x)>1.05||Math.abs(y)>1.05)?null:[(x+1)*W/2,(1-y)*H/2];}
let seed=24122026; const rnd=()=>(seed=(seed*48271)%2147483647)/2147483647;
const dir=()=>{const z=2*rnd()-1,a=2*Math.PI*rnd(),s=Math.sqrt(1-z*z);return [s*Math.cos(a),s*Math.sin(a),z];};
const pole=norm([0.45,0.2,0.87]);
const milky=()=>{for(;;){const d=dir(), k=dot(d,pole); if(rnd()<Math.exp(-k*k/0.02)) return d;}};
const faint=[]; for(let i=0;i<700;i++) faint.push({d:dir(),s:.7+rnd()*.7,a:.25+rnd()*.45});
for(let i=0;i<900;i++) faint.push({d:milky(),s:.6+rnd()*.6,a:.15+rnd()*.35});
const RMS=[.209,.209,.126,.078];
const bright=[]; for(let i=0;i<240;i++){const d=dir(), el=Math.abs(Math.asin(d[2]))*180/Math.PI;
 const band=el<10?0:el<20?1:el<30?2:3;
 bright.push({d,band,group:band*6+i%6,s:i%8==0?3.6:1.2+rnd()*1.2,four:i%8==0,c:['#fff3cf','#ffffff','#cfe0ff'][i%3]});}
const clock=new Image(); clock.src="CLOCK";
const sine=(t,p,o)=>Math.sin(2*Math.PI*(t/p+o));
function level(group,band,t,k){ const p=2.4+group*0.11;
 const n=(sine(t,p,group*.37)+sine(t,p*.618,group*.71)+sine(t,p*1.731,group*.13))/Math.sqrt(1.5);
 return Math.max(0,Math.min(1,0.82+n*RMS[band]*k));}
function draw(ms){
 const t=ms/1000, sky=F.sky.value, tod=F.tod.value, k=+F.tw.value, night=sky==='stars'?1:sky==='clock'?{night:1,dusk:.45,day:0}[tod]:0;
 g.globalAlpha=1; g.fillStyle='#21180f'; g.fillRect(0,0,W,H);
 if(sky!=='plain'){
  const top=project(norm([0,1,.45])), grad=g.createLinearGradient(0,0,0,H);
  const cols = sky==='clock'&&tod==='day' ? ['#4f7fb8','#a9c8e2','#46607c'] : sky==='clock'&&tod==='dusk' ? ['#1d2350','#c4704a','#17132a'] : ['#070b1f','#18244a','#04050c'];
  grad.addColorStop(0,cols[0]); grad.addColorStop(.12,cols[1]); grad.addColorStop(1,cols[2]); g.fillStyle=grad; g.fillRect(0,0,W,H);
  if(night>0){
   for(let i=0;i<260;i++){const a=i/260*2*Math.PI, e1=norm([pole[1],-pole[0],0]), e2=[pole[1]*e1[2]-pole[2]*e1[1],pole[2]*e1[0]-pole[0]*e1[2],pole[0]*e1[1]-pole[1]*e1[0]];
    const p=project(norm(e1.map((c,j)=>c*Math.cos(a)+e2[j]*Math.sin(a)))); if(!p) continue;
    const rg=g.createRadialGradient(p[0],p[1],0,p[0],p[1],95); rg.addColorStop(0,`rgba(150,165,210,${.035*night})`); rg.addColorStop(1,'rgba(150,165,210,0)'); g.fillStyle=rg; g.fillRect(p[0]-95,p[1]-95,190,190);}
   g.fillStyle='#e6ecff';
   for(const s of faint){const p=project(s.d); if(!p) continue; g.globalAlpha=s.a*night; g.fillRect(p[0],p[1],s.s,s.s);}
   for(const s of bright){const p=project(s.d); if(!p) continue; g.globalAlpha=level(s.group,s.band,t,k)*night; g.fillStyle=s.c;
    const R=s.s*1.6, w=s.four?R*.22:R*.6, H2=s.four?R*1.6:R;
    for(const [a,b] of s.four?[[H2,w],[w,H2]]:[[R*.75,R*.75]]){g.beginPath();g.moveTo(p[0]-a,p[1]);g.lineTo(p[0],p[1]-b);g.lineTo(p[0]+a,p[1]);g.lineTo(p[0],p[1]+b);g.fill();}}
   const phase=(t%14);
   if(F.shoot.checked && phase<.9){const x=180+phase*330,y=70+phase*120; const lg=g.createLinearGradient(x-110,y-40,x,y);
    lg.addColorStop(0,'rgba(255,255,255,0)'); lg.addColorStop(1,'rgba(255,255,255,.95)'); g.globalAlpha=Math.sin(Math.PI*phase/.9)*night; g.strokeStyle=lg; g.lineWidth=2.2;
    g.beginPath(); g.moveTo(x-110,y-40); g.lineTo(x,y); g.stroke();}
   g.globalAlpha=1;
  }
 }
 if(clock.complete) g.drawImage(clock,0,0);
}
const still=Q.get('t'); clock.onload=()=>{ if(still){draw(+still*1000); document.body.dataset.ready=1;} else {const loop=ms=>{draw(ms);requestAnimationFrame(loop)};requestAnimationFrame(loop);} };
</script>
""".replace("CLOCK", uri)
(BUNDLE / "sky.html").write_text(html)
import shutil
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
    tab = br.new_page(viewport={"width": 1440, "height": 900})
    for name, q in (("sky", "t=0.45"), ("sky-states-dusk", "t=2&sky=clock&tod=dusk"), ("sky-states-day", "t=2&sky=clock&tod=day"), ("sky-states-plain", "t=2&sky=plain")):
        tab.goto((BUNDLE / "sky.html").as_uri() + "?" + q); tab.wait_for_selector("body[data-ready]")
        tab.screenshot(path=str((BUNDLE if name == "sky" else ROOT / "build/tourbillon-sky") / f"{name}.png"))
    br.close()
parts = [Image.open(ROOT / f"build/tourbillon-sky/sky-states-{n}.png").crop((0, 0, 1080, 607)).resize((480, 270)) for n in ("dusk", "day", "plain")]
sheet = Image.new("RGB", (1440, 270))
for k, part in enumerate(parts): sheet.paste(part, (k * 480, 0))
sheet.save(BUNDLE / "states.png")
