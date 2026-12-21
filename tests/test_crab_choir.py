"""Feed the level's exported Director through the native zForth VM at 25 Hz."""
import subprocess
import types
from pathlib import Path

import verify_minute_machine_forth as vm


def test_singers_and_companions(tmp_path):
    script = Path("build/crab_choir/crab_choir/director.fth").read_text().removesuffix("sing\n")
    header = ": r@ ' lit , 0 , ' pickr , ; immediate : deform-block 182 sys ;\n"
    gen = types.SimpleNamespace(default_indices=lambda: {}, definitions=lambda _: header + script)
    host = vm.HOST.replace('eval("mm-tick")', 'eval("sing")').replace(
        "zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f);",
        """zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f);
      } else if ((int)id == 182) {
        int actor=zf_pop(c), kind=zf_pop(c), count=zf_pop(c), first=zf_pop(c);
        if(kind!=8 || count>104 || first!=700) abort();
        printf("POSE %d",actor); puts(""); zf_push(c,0);""")
    keys = ["X_POS","Y_POS","Z_POS","ROTATION_A","ROTATION_B","ROTATION_C","CAMSHOT","DELTA_TIME"]
    ids, _ = vm.build_with(tmp_path, host, keys, gen)
    commands = [f"M {ids['DELTA_TIME']} 0.04\n"]
    leads = set(range(10,34,3))
    checks = {}

    def hold(values, expected):
        commands.append("".join(f"M {600+i} {v}\n" for i,v in enumerate(values))+"T\n"*38)
        checks[(len(commands)-1)*38-1] = expected

    hold([0]*8, leads)
    for i in range(8):
        for level, count in ((.52,1),(.35,1),(.85,2),(.60,2),(.10,0)):
            hold([level if j == i else 0 for j in range(8)], leads | set(range(11+i*3,11+i*3+count)))
    hold([1]*8, set(range(10,34)))
    hold([0]*8, leads)
    result = subprocess.run([tmp_path/"host",tmp_path/"bootstrap.fth",tmp_path/"director.fth"],
                            input="".join(commands),text=True,capture_output=True,check=True)
    frames = result.stdout.strip().split("END\n")
    assert len(frames)==max(checks)+1
    for i,frame in enumerate(frames):
        assert "RESULT 0 dsp 0 rsp 0" in frame, frame[-300:]
        if i in checks:
            assert {int(line.split()[1]) for line in frame.splitlines() if line.startswith("POSE ")} == checks[i], i
