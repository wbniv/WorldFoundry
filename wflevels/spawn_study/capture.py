"""Capture the cast from the same standalone level and web engine as the gallery."""

import argparse
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "build-docker/gallery-web"
PAGE = """<style>body{margin:0}canvas{width:1600px;height:900px}</style>
<canvas id="canvas" width="1600" height="900"></canvas>
<script type="module">
const name='spawn_study-standalone.iff';
const bytes=new Uint8Array(await (await fetch(name)).arrayBuffer());
let frame=0;
window.Module={canvas:document.getElementById('canvas'),noInitialRun:true,
onRuntimeInitialized(){
 Module.FS_createDataFile('/'+name,null,bytes,true,true,true);
 Module.callMain(['-L/'+name,'-width=1600','-height=900','--no-fps']);
},postMainLoop(){
 window.frame=++frame; if(frame===4 && Module.canvas.width===1600) window.poster=Module.canvas.toDataURL();
}};
const game=document.createElement('script');
game.src='wf_game.js';
document.body.append(game);
</script>"""


def serve(route):
    file = route.request.url.split("/")[-1]
    if not file:
        route.fulfill(body=PAGE, content_type="text/html")
    elif file in ("wf_game.js", "wf_game.wasm", "wf_game.data"):
        route.fulfill(path=WEB / file)
    elif file == "spawn_study-standalone.iff":
        route.fulfill(path=ROOT / "wflevels" / file)
    else:
        route.abort()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--portraits",
    type=Path,
    help="Exercise the camera controls and save five close-ups here",
)
parser.add_argument(
    "--arc",
    type=Path,
    help="Check automatic movement and save both ends of the camera arc",
)
args = parser.parse_args()
with sync_playwright() as api:
    browser = api.chromium.launch(
        channel="chrome", args=["--enable-unsafe-swiftshader"]
    )
    tab = browser.new_page(viewport={"width": 1600, "height": 900})
    tab.set_default_timeout(150000)
    errors = []
    tab.on("pageerror", lambda error: errors.append(str(error)))
    tab.on(
        "console",
        lambda msg: (
            print(msg.text[:150])
            if msg.type == "error" or "forth error" in msg.text.lower()
            else None
        ),
    )
    tab.on(
        "console",
        lambda msg: (
            errors.append(msg.text)
            if "forth error" in msg.text.lower()
            or "forth compile error" in msg.text.lower()
            else None
        ),
    )
    tab.route("**/*", serve)
    tab.goto("http://localhost/")
    tab.wait_for_function("window.poster", timeout=150000)
    (ROOT / "docs/release-2/captures/spawn-study.png").write_bytes(
        base64.b64decode(tab.evaluate("poster").split(",")[1])
    )
    if args.arc:
        args.arc.mkdir(parents=True, exist_ok=True)
        tab.evaluate(
            "Object.assign(Module.canvas.style, {width:'480px',height:'270px'})"
        )
        initial = tab.evaluate("Module._wf_read_mailbox(735)")
        tab.wait_for_function("n=>Module._wf_read_mailbox(735)>n", arg=initial)
        for side, phase in (("right", 0.20), ("left", 0.70)):
            start = tab.evaluate(
                "v=>{Module._wf_write_mailbox(735,v);return window.frame}", phase
            )
            tab.wait_for_function("n=>window.frame>=n", arg=start + 8)
            data = tab.evaluate("Module.canvas.toDataURL()")
            (args.arc / (side + ".png")).write_bytes(
                base64.b64decode(data.split(",")[1])
            )
            print(side, tab.evaluate("Module._wf_read_mailbox(735)"), flush=True)
        assert (args.arc / "right.png").read_bytes() != (
            args.arc / "left.png"
        ).read_bytes()
    if args.portraits:
        args.portraits.mkdir(parents=True, exist_ok=True)
        tab.evaluate(
            "Object.assign(Module.canvas.style, {width:'960px',height:'540px'})"
        )

        # Read camera selection and key release from the running director.
        def move(key, index):
            tab.keyboard.down(key)
            tab.wait_for_function("i=>Module._wf_read_mailbox(730)===i", arg=index)
            tab.keyboard.up(key)
            tab.wait_for_function("!Module._wf_read_mailbox(731)")
            # Allow the camera to cross the stage before the first portrait.
            if index == 1:
                tab.wait_for_function(
                    "Module._wf_read_mailbox(734) > 0.18", timeout=300000
                )
            else:
                tab.wait_for_function(
                    "n=>window.frame>=n", arg=tab.evaluate("window.frame") + 2
                )
            assert tab.evaluate("Module._wf_read_mailbox(733)>0") == bool(index)

        for index, name in enumerate(
            ("Gnome", "Ember", "Pepe", "Chameleon", "Lemur"), 1
        ):
            move("ArrowRight" if index % 2 else "Space", index)
            image = tab.evaluate("Module.canvas.toDataURL('image/webp', .94)")
            (args.portraits / (name + ".webp")).write_bytes(
                base64.b64decode(image.split(",")[1])
            )
            print(name, flush=True)
        move("ArrowLeft", 4)
        move("ArrowDown", 0)
    browser.close()
    if errors:
        raise RuntimeError(errors)
