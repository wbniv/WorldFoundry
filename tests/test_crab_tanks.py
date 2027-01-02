"""Run the tank Director's real band, flight and ride words with controlled inputs."""
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace

import pytest

import verify_minute_machine_forth as vm


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("tank-flight")
    source = Path("wflevels/crab_tanks/director.fth").read_text()
    keys = sorted(set(re.findall(r"INDEXOF_(\w+)", source)))
    # Settings normally read via property@. Leave rig deformation to the engine check.
    settings = """
: r@ ' lit , 0 , ' pickr , ; immediate
: wide 7 ; : glint 12 ; : reflection 0 ; : camera-drift 0 ;
: test-pattern 0 ; : surface-light 0 ; : water-surface 0 ;
: bubbles 0 ; : point-lights 0 ; : sills 0 ; : rising-pulse 0 ;
: full-crab-detail 0 ; : response 609 read-mailbox ;
: crab-motion 610 read-mailbox ; : crab-momentum 611 read-mailbox ;
"""
    tick = """: mm-tick setup 8 0 do
  i band 0 i 20 + ride
  wave-z 1 i write-actor-mailbox
  gap 2 i write-actor-mailbox
  velocity 3 i write-actor-mailbox
loop ;
"""
    gen = SimpleNamespace(default_indices=lambda: {}, definitions=lambda _: settings+source+tick)
    ids, _ = vm.build_with(tmp, vm.HOST, keys, gen)

    def trace(rate, levels, response=1, switch=None):
        commands = [f"M {ids['DELTA_TIME']} {1/rate}\nM 609 {response}\nM 610 1\nM 611 1\n"]
        for i, value in enumerate(levels):
            if switch and i == rate//5:
                commands.append(switch)
            commands.append(f"M 600 {value}\nT\n")
        result = subprocess.run([tmp/"host",tmp/"bootstrap.fth",tmp/"director.fth"],
                                text=True,input="".join(commands),capture_output=True,check=True)
        rows = []
        for frame in result.stdout.strip().split("END\n"):
            assert "RESULT 0 dsp 0 rsp 0" in frame, frame[-300:]
            writes = {}
            for line in frame.splitlines():
                if line.startswith("W "):
                    _, actor, key, value = line.split()
                    writes[int(actor),int(key)] = float(value)
            water, gap, speed = (writes[0,key] for key in (1,2,3))
            height = writes[20,ids['Z_POS']]
            assert water <= height + 1e-5 < 4.31 and height-water == pytest.approx(gap,abs=1e-5)
            assert all(writes[j,2] == writes[j,3] == 0 for j in range(1,8))
            rows.append((water, height, gap, speed))
        assert len(rows)==len(levels)
        return rows
    return trace


@pytest.mark.parametrize("rate", [20,30,60,120])
def test_toss_and_landing(run,rate):
    hit = rate//10
    rows = run(rate,[1]*hit+[0]*rate)
    water, crab, gap, speed = rows[hit]
    assert water < rows[hit-1][0] and crab > rows[hit-1][1] and gap > 0 and speed > 0
    assert rows[-1][2:] == (0,0)
    assert sum(a[2]==0 and b[2]>0 for a,b in zip(rows,rows[1:])) == 1
    for response in range(3):
        held = run(rate,[1]*rate+[0]*rate,response)
        assert .02 < max(row[2] for row in held) < .41
        assert all(row[2]==0 for row in held[rate:])
    ramp = run(rate,[(i+1)/(2*rate) for i in range(2*rate)]+[1]*rate)
    assert all(row[2]==0 for row in ramp)


@pytest.mark.parametrize("switch", ["M 608 1\n", "M 610 0\n", "M 611 0\n"])
def test_stop_in_midair(run,switch):
    rows = run(30,[1]*3+[0]*30,switch=switch)
    assert rows[5][2]>0
    assert all(row[2:]==(0,0) for row in rows[6:])


def test_next_wave_catches_falling_crab(run):
    rows = run(30,[1]*3+[0]*15+[1]*30)
    assert rows[17][2]>1 and rows[17][3]<0
    assert any(row[2:]==(0,0) for row in rows[18:25])
    assert rows[-1][2:]==(0,0)
