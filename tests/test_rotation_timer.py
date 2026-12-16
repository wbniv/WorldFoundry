import json
from pathlib import Path
import subprocess
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import rotation_timer
import verify_minute_machine_forth as vm


def test_inject_preserves_director_script_and_is_guarded():
    level = "\t{ 'OBJ' { 'NAME' \"Director\" } { 'STR' { 'NAME' \"Script\" } { 'STR' \"old-tick\" } } }"
    output = rotation_timer.inject(level)
    script = json.loads(rotation_timer.SCRIPT.search(output).group(2))
    definition, call = rotation_timer.TIMER.rsplit("\n", 1)
    assert script.startswith(definition + "\n")
    assert script.endswith("old-tick\n" + call + "\n")
    with pytest.raises(ValueError, match="already present"):
        rotation_timer.inject(output)


def test_engine_split_keeps_each_bundle_director_tick_in_frame_body(tmp_path):
    # Use the engine's real splitter: definitions run once, but the body runs
    # every frame. Moving the authored tick into definitions freezes animation.
    source = tmp_path / "split.cpp"
    source.write_text('''#include "engine/stubs/forth_source.hp"\n#include <iostream>\n#include <iterator>\n#include <string>\nint main() { std::string s((std::istreambuf_iterator<char>(std::cin)), {}); auto p = forth_source::Split(s.c_str()); std::cout << p.body; }\n''')
    binary = tmp_path / "split"
    subprocess.run(["c++", "-std=c++17", "-I", str(ROOT), str(source), "-o", str(binary)], check=True)
    import re
    levels = []
    for bundle in ("aquarium", "clocks"):
        manifest = (ROOT / "wflevels" / f"{bundle}-menu.manifest").read_text()
        levels.extend(re.findall(r"(?m)^level\s+(\S+)-standalone\.iff\s*\|", manifest))
    for tank in levels:
        level = (ROOT / "wflevels" / tank / f"{tank}.lev").read_text()
        def director(text):
            block = next(b for b in text.split("\t{ 'OBJ'") if "{ 'NAME' \"Director\" }" in b)
            return json.loads(rotation_timer.SCRIPT.search(block).group(2))
        original = director(level)
        modified = director(rotation_timer.inject(level))
        assert modified.startswith("\\ wf\n") == original.startswith("\\ wf\n"), tank
        def body(script):
            return subprocess.run([str(binary)], input=script, text=True, capture_output=True, check=True).stdout.strip()
        original_body = body(original)
        assert original_body, tank
        assert body(modified) == original_body + "\nwf-rotation-tick", tank


def test_timer_in_real_forth_vm(tmp_path):
    class Generator:
        @staticmethod
        def default_indices(): return {}
        @staticmethod
        def definitions(_):
            return rotation_timer.TIMER.rsplit("\n", 1)[0] + "\n: mm-tick wf-rotation-tick ;\n"
    host = vm.HOST.replace('printf("END\\n");',
                           'printf("VALUE %.9g\\n", mbx.count(1905) ? mbx[1905] : 0.0f); printf("END\\n");')
    vm.build_with(tmp_path, host, ["TIME", "END_OF_LEVEL"], Generator)
    proc = subprocess.run([str(tmp_path / "host"), str(tmp_path / "bootstrap.fth"), str(tmp_path / "director.fth")],
                          input="M 1935 0\nM 1936 900\nT\nM 1935 60\nM 1936 59\nT\nM 1936 60\nT\n",
                          text=True, capture_output=True, check=True)
    assert [line for line in proc.stdout.splitlines() if line.startswith("VALUE ")] == [
        "VALUE 0", "VALUE 0", "VALUE 1"]
    assert all("RESULT 0 dsp 0 rsp 0" in line for line in proc.stdout.splitlines() if line.startswith("RESULT"))


def test_committed_clocks_levels_and_bundle_carry_the_rotation_timer():
    # The Clocks APK ships wflevels/clocks-cd.iff unchanged, so every committed clock and the bundle must carry
    # the timer the rotating Dream needs; check-screensaver-apk-assets.py refuses the APK otherwise. Gompa lost it
    # once, rebuilt with a plain build.sh instead of WF_ROTATION_TIMER=1 (About sheet, 52e3ee0b5), and the bundle
    # was packed from it (fe02f19d5). Rebuild a clock with `scripts/clocks-levels.sh update <id>`.
    import importlib.util
    import re
    spec = importlib.util.spec_from_file_location("apk_assets", ROOT / "scripts/check-screensaver-apk-assets.py")
    apk_assets = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(apk_assets)
    manifest = (ROOT / "wflevels/clocks-menu.manifest").read_bytes()
    ids = re.findall(r"(?m)^level\s+(\S+)-standalone\.iff\s*\|", manifest.decode())
    assert len(ids) > 1
    missing = [i for i in ids if (ROOT / f"wflevels/{i}-standalone.iff").read_bytes().count(b"wf-rotation-tick") < 2]
    assert not missing, f"rebuild with WF_ROTATION_TIMER=1: {missing}"
    apk_assets.verify_rotation((ROOT / "wflevels/clocks-cd.iff").read_bytes(), manifest)


def test_every_committed_clock_of_the_pack_carries_the_timer():
    """The Clocks pack bundles the committed levels as they are. One rebuilt by hand with wflevels/<level>/build.sh and no
    WF_ROTATION_TIMER=1 loses the timer, and the rotating screensaver then never leaves it (four did, 2026-12-16)."""
    import level_manifest
    built = {i: ROOT / "wflevels" / f"{i}-standalone.iff" for i in level_manifest.read(ROOT / "wflevels/clocks-menu.manifest").ids}
    missing = [i for i, p in built.items() if p.exists() and b"wf-rotation-tick" not in p.read_bytes()]
    assert not missing, f"rebuild with WF_ROTATION_TIMER=1: {missing}"
