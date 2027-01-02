"""Capture the opening engine frame locally. Requires the web build and Playwright."""

import argparse
import base64
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "docs/release-2"
WEB = ROOT / "build-docker/gallery-web"
LEVELS = ROOT / "build/feature-studies"
POSTERS = SITE / "captures/studies"
PAGE = """
<style>body{margin:0}canvas{width:960px;height:540px}</style>
<div id="stage"><canvas width="960" height="540" id="canvas"></canvas></div>
<script type="module">
import {drawMeter} from './meter.js';
// The stack poster shows a low shot 31 frames after launch, on a fixed clock.
const stack = location.hash==='#study_striker';
// The pile poster shows 160 figures with the last ones still falling.
const pile = location.hash==="#study_ragdoll_pile";
// The cargo poster shows the load sliding off after a hard run to the top.
const cargo = location.hash==="#study_cargo";
const posterFrame = stack ? 92 : pile ? 300 : cargo ? 164 : 2;
const canvas=document.querySelector('canvas');
const meter=drawMeter(canvas);
const name=location.hash.substring(1)+'-standalone.iff';
const bytes=new Uint8Array(await (await fetch(name)).arrayBuffer());
const pair=location.hash==='#study_pair' && await import('./paired-view.js');
window.framesDrawn=0;
window.Module={canvas,noInitialRun:true,
  onRuntimeInitialized(){
    if(pair) window.views=pair.pairedView(canvas,'study_pair',bytes,['-L/'+name,'--no-fps'],msg=>{throw Error(msg)});
    Module.FS_createDataFile('/'+name,null,bytes,true,true,true);
    Module.callMain(['-L/'+name,'-width=960','-height=540','--no-fps',...(stack || pile || cargo ? ['-rate60'] : []),...(pile ? ['--property=RagdollPileSettings.Figures=160'] : []),...(window.overrides || [])]);
  },
  postMainLoop(){
    if(stack && window.framesDrawn===60) Module._wf_write_mailbox(741,.74);
    if(cargo && window.framesDrawn>=40 && window.framesDrawn<115) {
      Module._wf_write_mailbox(714,1);
      Module._wf_write_mailbox(741,5.5);
    }
    window.stats=meter();
    if(window.wantReference){
      window.reference=canvas.toDataURL();
      window.wantReference=false;
    }
    if(window.wantComparison){
      window.matches=window.reference===canvas.toDataURL();
      window.wantComparison=false;
    }
    if(++window.framesDrawn===posterFrame) window.poster=canvas.toDataURL('image/webp',.94);
  }
};
const game=document.createElement('script');
game.src='wf_game.js';
document.body.append(game);
</script>"""


def run(browser, name, *, overrides=(), inspect=None, save=True):
    tab = browser.new_page(viewport={"width": 960, "height": 540})
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.on(
        "console",
        lambda m: (
            errors.append(m.text[:160])
            if m.text.lower().startswith(("zforth error", "zforth compile error"))
            else None
        ),
    )
    routes = {
        "wf_game.js": WEB / "wf_game.js",
        "wf_game.wasm": WEB / "wf_game.wasm",
        "wf_game.data": WEB / "wf_game.data",
        "meter.js": SITE / "play/meter.js",
        "paired-view.js": SITE / "play/paired-view.js",
        "study-controls.js": SITE / "play/study-controls.js",
        "frame.css": SITE / "play/frame.css",
        name + "-standalone.iff": LEVELS / (name + "-standalone.iff"),
    }

    def serve(route):
        file = route.request.url.split("/")[-1]
        if not file:
            page = PAGE
            if name == "study_pair":
                page = page.replace(
                    "<style>", '<link rel="stylesheet" href="/frame.css"><style>'
                )
            route.fulfill(body=page, content_type="text/html")
        elif file in routes:
            route.fulfill(path=routes[file])
        else:
            route.abort()

    tab.route("**/*", serve)
    tab.add_init_script("window.overrides=" + json.dumps(overrides))
    try:
        tab.goto("http://localhost/#" + name)
        tab.wait_for_function("window.poster && window.framesDrawn >= 4", timeout=300000)
        start = tab.evaluate("Module._wf_read_mailbox(710)")
        tab.wait_for_function(
            "t => Module._wf_read_mailbox(710)>t", arg=start, timeout=12000
        )
        poster = tab.evaluate("poster")
        if errors or not poster.startswith("data:image/webp;base64,"):
            raise RuntimeError((name, errors))
        if name in ("study_scales", "study_canyon", "study_avenue"):
            # Compare the default, fixed camera. A direction key starts travel.
            tab.evaluate("window.wantReference=true")
            tab.wait_for_function("window.reference || false", timeout=60000)
            before = tab.evaluate("stats")
            tab.keyboard.down("Space")
            tab.evaluate("window.startFrame=framesDrawn")
            tab.wait_for_function("framesDrawn > startFrame+3")
            tab.keyboard.up("Space")
            after = tab.evaluate("stats")
            tab.evaluate("window.wantComparison=true")
            tab.wait_for_function("!window.wantComparison", timeout=60000)
            if not tab.evaluate("window.matches"):
                raise RuntimeError(
                    "Visible change during optimization comparison for " + name
                )
            print(name, before, after, flush=True)
            key = "assignments" if name == "study_avenue" else "calls"
            if before[key] >= after[key] or (
                name != "study_canyon" and before["triangles"] != after["triangles"]
            ):
                raise RuntimeError("No measured improvement for " + name)
        if inspect:
            inspect(tab)
        if errors:
            raise RuntimeError((name, errors))
        print(name, tab.evaluate("stats"), flush=True)
        image = base64.b64decode(poster.split(",")[1])
        if name in ("study_bloom", "study_pair"):
            # Include the other camera or settings outside the primary canvas.
            import subprocess

            if name == "study_pair":
                tab.evaluate(
                    "Module._wf_write_mailbox(712,1); Module._wf_write_mailbox(721,0)"
                )
                tab.wait_for_function(
                    """!views.waiting && Module._wf_read_mailbox(730)<0 &&
                    document.querySelector('iframe').contentWindow.Module._wf_read_mailbox(730)>0 &&
                    Module._wf_read_mailbox(731)===0""",
                    timeout=90000,
                )
            else:
                tab.add_style_tag(url="/frame.css")
                tab.evaluate("""async ()=>{
                    const {studyControls}=await import('/study-controls.js');
                    studyControls('study_bloom').tick();
                }""")
            image = subprocess.check_output(
                ["convert", "png:-", "-quality", "94", "webp:-"], input=tab.screenshot()
            )
        if errors:
            raise RuntimeError((name, errors))
        if save:
            (POSTERS / (name + ".webp")).write_bytes(image)
        return image
    finally:
        tab.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*")
    parser.add_argument(
        "--gpu", action="store_true", help="draw with the graphics card"
    )
    args = parser.parse_args()
    POSTERS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as api:
        browser = api.chromium.launch(
            channel="chrome",
            args=["--enable-gpu", "--ignore-gpu-blocklist", "--use-angle=gl-egl"]
            if args.gpu
            else ["--enable-unsafe-swiftshader"],
        )
        for name in args.ids or [
            key
            for key, entry in json.loads(
                (SITE / "play/studies.json").read_text()
            ).items()
            if entry["enabled"]
        ]:
            run(browser, name)
        browser.close()
