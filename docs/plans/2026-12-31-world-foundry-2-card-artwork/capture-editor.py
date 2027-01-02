"""Capture the selected dragon in a local wf-edit web build."""

import argparse
import base64
import functools
import http.server
import json
import re
import subprocess
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--editor", type=Path, default=Path("build-web-edit"))
parser.add_argument(
    "--levtree", default="build-docker/web-edit-levtree/release/levtree"
)
args = parser.parse_args()
folder = args.editor.resolve()
out = Path("build-docker/editor_actor")
lev = out / "editor_actor.lev"
files = {
    "/level/Ember.lev": lev.read_bytes(),
    "/level/Ember.lev.json": subprocess.check_output([args.levtree, "parse", str(lev)]),
    "/Ember.iff": out.with_name("editor_actor-standalone.iff").read_bytes(),
}
js = "".join(
    "FS.writeFile("
    + json.dumps(k)
    + ',Uint8Array.from(atob("'
    + base64.b64encode(v).decode()
    + '"),c=>c.charCodeAt(0)));'
    for k, v in files.items()
)
server = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0),
    functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(folder)),
)
threading.Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path="/usr/bin/google-chrome",
        args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
    )
    t = b.new_page(viewport={"width": 1480, "height": 810})
    t.on("pageerror", lambda e: print("error:", str(e)[:260]))

    t.set_default_timeout(180000)
    t.on(
        "console", lambda msg: print(msg.text[:170]) if "[bridge]" in msg.text else None
    )

    def boot(route):
        html = (folder / "wf-edit.html").read_text()
        # The Emscripten build may minify whitespace in the browser shell.
        html, select = re.subn(
            r"\bargs\s*=\s*\[", 'args=["--select=11",', html, count=1
        )
        html, inject = re.subn(
            r"onRuntimeInitialized:\s*\(\)\s*=>\s*\{",
            lambda m: m.group(0) + js + "window.loadedEmber=true;",
            html,
            count=1,
        )
        if not select or not inject:
            raise RuntimeError("Unexpected wf-edit shell")
        route.fulfill(body=html, content_type="text/html")

    t.route(re.compile(r"/wf-edit[.]html"), boot)
    t.goto(
        "http://127.0.0.1:"
        + str(server.server_port)
        + "/wf-edit.html?leveltree=/level/Ember.lev&level=/Ember.iff&wfenv=WF_EDIT_AUTO_SELECT=11"
    )
    t.wait_for_function("window.loadedEmber")
    t.wait_for_timeout(8000)
    # Move the floating frame counter to the bottom edge for publication.
    t.mouse.move(330, 76)
    t.wait_for_timeout(900)
    t.mouse.down()
    t.wait_for_timeout(1100)
    t.mouse.move(330, 805, steps=6)
    t.wait_for_timeout(1400)
    t.mouse.up()
    t.wait_for_timeout(1200)
    t.screenshot(path="docs/release-2/captures/editor-ember.png", timeout=90000)
    b.close()
server.shutdown()
