"""Run Snowgoons in a fresh Chrome page without the native WebAssembly global."""

import argparse
import filecmp
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
import tempfile
import threading
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


PROBE = """
delete window.WebAssembly;
window.probe = {boot: typeof WebAssembly, draws: 0, frames: 0};
for (const name of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) {
    const proto = WebGL2RenderingContext.prototype;
    const draw = proto[name];
    proto[name] = function(...args) {
        const result = draw.apply(this, args);
        if (this.canvas === document.getElementById('canvas')) probe.draws++;
        return result;
    };
}
let previous = 0;
function countFrame() {
    if (probe.draws > previous) probe.frames++;
    previous = probe.draws;
    requestAnimationFrame(countFrame);
}
requestAnimationFrame(countFrame);
"""


def prepare_player(repo, site):
    components = repo / "public/v2/play/component"
    bundle_id = json.loads((components / "manifest.json").read_text())["bundleId"]
    bundle = components / "bundles" / bundle_id
    if not filecmp.cmp(site / "wf_game.data", bundle / "wf_game.data", shallow=False):
        raise SystemExit("Player level data differs. Run the standalone check or match the bundle.")
    # Only the disposable copy skips the check before the wasm2js shim is loaded.
    player = (bundle / "player.js").read_text()
    guard = "if (typeof WebAssembly === 'undefined')"
    if player.count(guard) != 1:
        raise SystemExit("Player startup check changed. Inspect player.js before adapting the test.")
    (site / "player.js").write_text(player.replace(guard, "if (false)"))
    for name in ("frame.html", "player.css", "adapters/worldfoundry.js", "adapters/snes.js"):
        (site / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(bundle / name, site / name)
    print(f"Testing player {bundle_id}")


def check(work, url, chrome, label):
    screenshot = work / f"{label}.png"
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chrome, headless=True, args=[
            "--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--disable-dev-shm-usage",
        ])
        page = browser.new_page(viewport={"width": 720, "height": 480})
        page.add_init_script(PROBE)
        page.on("pageerror", lambda error: errors.append(str(error)))
        with (work / f"{label}.log").open("w") as log:
            page.on("console", lambda msg: print(msg.type, msg.text, file=log))
            page.on("request", lambda req: print("GET", req.url, file=log))
            page.set_default_timeout(90000)
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_function("probe.frames >= 5")
                page.keyboard.down("ArrowRight")
                page.wait_for_timeout(450)
                page.keyboard.up("ArrowRight")
                page.wait_for_function("start => probe.frames > start", arg=page.evaluate("probe.frames"))
                result = page.evaluate("({...probe, shim: window.WebAssembly?.isWasm2js === true})")
                print(result)
                if result["boot"] != "undefined" or not result["shim"]:
                    raise SystemExit("Expected an absent WebAssembly global at boot and a JS shim later.")
            finally:
                page.screenshot(path=screenshot)
                print(f"Inspect {screenshot} and {log.name}")
                browser.close()
                for error in errors:
                    print(error, file=log)
    if errors:
        raise SystemExit(errors[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="directory from build.py")
    parser.add_argument("--player", type=Path, help="path to the worldfoundry.org checkout")
    parser.add_argument("--chrome", default="google-chrome", help="Chrome executable")
    args = parser.parse_args()
    chrome = shutil.which(args.chrome)
    if not chrome:
        raise SystemExit("Pass the browser executable with --chrome.")
    wasm_requests = []

    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if urlsplit(self.path).path.endswith(".wasm"):
                wasm_requests.append(self.path)
                return self.send_error(403)
            super().do_GET()

    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        for ext in ("js", "data", "html"):
            shutil.copy(args.work / "site" / f"wf_game.{ext}", site)
        if args.player:
            prepare_player(args.player, site)
        name, label = ("frame", "player") if args.player else ("wf_game", "standalone")
        handler = partial(Handler, directory=tmp)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            url = f"http://127.0.0.1:{server.server_port}/{name}.html?level=snowgoons-standalone"
            try:
                check(args.work, url, chrome, label)
            finally:
                server.shutdown()
    if wasm_requests:
        raise SystemExit(f"Unexpected WebAssembly requests: {wasm_requests}")
    print("PASS — Snowgoons drew frames without requesting a .wasm file.")


if __name__ == "__main__":
    main()
