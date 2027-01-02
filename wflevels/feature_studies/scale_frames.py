"""Pack 51 frames from Three pines for the release card's scale slider."""

import base64

from capture import POSTERS, run, sync_playwright


def frames(tab):
    tab.wait_for_function("Module._wf_read_mailbox(732)>1.05", timeout=8000)
    image = tab.evaluate("""async () => {
      const sheet = document.createElement('canvas');
      sheet.width = 8*512;
      sheet.height = 7*288;
      const ctx = sheet.getContext('2d');
      const read = Module._wf_read_mailbox;
      Module._wf_write_mailbox(712,1);
      for (let i=0; i<=50; i++) {
        const scale = .5+i*.02;
        Module._wf_write_mailbox(730,scale);
        window.wantReference = true;
        const start = performance.now();
        while (window.wantReference) {
          await new Promise(requestAnimationFrame);
          if (performance.now()-start > 10000) throw Error('Frame timeout');
        }
        for (const axis of [732,733,734]) {
          if (Math.abs(read(axis)-scale)>.0001) throw Error('Wrong size at '+i+' on '+axis+': '+read(axis));
        }
        const frame = new Image();
        frame.src = window.reference;
        await frame.decode();
        ctx.drawImage(frame,(i%8)*512,Math.floor(i/8)*288,512,288);
      }
      return sheet.toDataURL('image/webp',.94);
    }""")
    (POSTERS / "pine-steps.webp").write_bytes(base64.b64decode(image.split(",")[1]))


if __name__ == "__main__":
    with sync_playwright() as api:
        browser = api.chromium.launch(
            channel="chrome", args=["--enable-unsafe-swiftshader"]
        )
        run(browser, "scalecard", inspect=frames)
        browser.close()
