"""Android 11 creates its DreamActivity in the application's default process."""

from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

ROOT = Path(__file__).resolve().parents[1] / "android/screensaver/src"
ANDROID = "{http://schemas.android.com/apk/res/android}"


@pytest.mark.parametrize("flavor,service,launcher,provider", [
    ("clocks", ".ClocksDreamService", ".ClocksActivity", ".ClocksSettingsProvider"),
    ("aquarium", ".AquariumDreamService", ".AquariumActivity", ".TankSettingsProvider"),
])
def test_dream_and_framework_activity_share_a_process(flavor, service, launcher, provider):
    app = ET.parse(ROOT / flavor / "AndroidManifest.xml").find("application")
    assert app is not None
    assert app.get(ANDROID + "process") == ":dream"
    components = {item.get(ANDROID + "name"): item for item in app}
    assert components[service].get(ANDROID + "process") == ":dream"
    assert components[launcher].get(ANDROID + "process") == "${applicationId}"
    assert components[provider].get(ANDROID + "process") == ":settings"
