"""Exercise the TV levels' local inputs without a phone or a Homeboard connection."""

from capture import LEVELS, run, sync_playwright


def check_bands(tab):
    # Inject each Homeboard input independently. Only its own envelope may move.
    for i in range(8):
        tab.evaluate("i=>Module._wf_write_mailbox(600+i,1)", i)
        tab.wait_for_function("i=>Module._wf_read_mailbox(730+i)>.9", arg=i)
        bands = tab.evaluate(
            "Array.from({length:8},(_,i)=>Module._wf_read_mailbox(730+i))"
        )
        assert all(value < 0.01 for j, value in enumerate(bands) if i != j), bands
        tab.evaluate("i=>Module._wf_write_mailbox(600+i,0)", i)
        tab.wait_for_function("i=>Module._wf_read_mailbox(730+i)<.01", arg=i)
    print("PASS band isolation and release")


def check_lamp(browser):
    # Same camera and frame. Each setting must change the actual rendered image.
    shots = set()
    for turn, spread in [(0, 48), (40, 48), (40, 100)]:
        image = run(
            browser,
            "study_beacon",
            save=False,
            overrides=[
                f"--property=TourbillonSettings.Turn={turn}",
                f"--property=TourbillonSettings.Spread={spread}",
            ],
        )
        (LEVELS / f"lamp-{turn}-{spread}.webp").write_bytes(image)
        shots.add(image)
    assert len(shots) == 3, "Turn and Spread must each change the beam"
    print("PASS lighthouse settings")


if __name__ == "__main__":
    with sync_playwright() as api:
        browser = api.chromium.launch(
            channel="chrome", args=["--enable-unsafe-swiftshader"]
        )
        check_lamp(browser)
        run(browser, "study_reeds", save=False, inspect=check_bands)
        browser.close()
