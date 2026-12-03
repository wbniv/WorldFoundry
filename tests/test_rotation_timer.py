import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import rotation_timer
import verify_minute_machine_forth as vm


def test_inject_preserves_director_script_and_is_guarded():
    level = "\t{ 'OBJ' { 'NAME' \"Director\" } { 'STR' { 'NAME' \"Script\" } { 'STR' \"old-tick\" } } }"
    output = rotation_timer.inject(level)
    script = json.loads(rotation_timer.SCRIPT.search(output).group(2))
    assert script.startswith("old-tick\n")
    assert rotation_timer.TIMER in script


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
