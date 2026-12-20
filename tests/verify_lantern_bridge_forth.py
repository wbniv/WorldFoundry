#!/usr/bin/env python3
"""Run the Lantern Bridge director in the engine's real zForth VM and compare every write with timeline.py.

No engine, no display: Minute Machine's VM host (tests/verify_minute_machine_forth.py), answering property@ from a
table and printing the visibility cells after each frame. Plan docs/plans/2026-12-02-chinese-water-town-cuckoo-
village.md, Acceptance 3 (HOWTO T4):

  - the hour show frame by frame at noon, midnight, 01:00 and 10:00 (12, 12, 1 and 10 carp leaps), and the three
    solos, including the left and right lions on even and odd hours;
  - entry at 09:59:59, 10:00:10, 10:30:04 and 23:59:59, and clock jumps both ways (every frame is a jump: the
    director keeps no state, so a jump is just the next sample);
  - a whole Journey quarter, Still, dawn and dusk, and Window and lantern lights off;
  - the stacks stay balanced every frame.

    python3 tests/verify_lantern_bridge_forth.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import level_modules  # noqa: E402
import verify_minute_machine_forth as mm  # noqa: E402

L, tl, D = level_modules.load("lantern_bridge", "layout", "timeline", "director")

HOST = (mm.HOST
        .replace('static std::vector<W> writes;', 'static std::vector<W> writes;\nstatic std::map<std::pair<int,int>, float> props;')
        .replace('  else if ((int)id == 178) { zf_pop(c); zf_pop(c); zf_push(c, 0.0f); zf_push(c, 0.0f); }\n', '')
        .replace('  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}',
                 '''  else if ((int)id == 178) { int f = (int)zf_pop(c); int a = (int)zf_pop(c); auto it = props.find({a, f});
    zf_push(c, it == props.end() ? 0.0f : it->second); zf_push(c, it == props.end() ? 0.0f : 1.0f); }
  else if ((int)id >= 128 && wf::forthmath::HandleSyscall(c, (int)id - 128)) {}''')
        .replace("else if (line[0] == 'T') {", '''else if (line[0] == 'P') { int a, f; float v; sscanf(line + 2, "%d %d %f", &a, &f, &v); props[{a, f}] = v; }
    else if (line[0] == 'Q') { props.clear(); }
    else if (line[0] == 'T') {''')
        .replace('for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);',
                 'for (auto& w : writes) printf("W %d %d %.9g\\n", w.actor, w.idx, w.val);\n'
                 '      for (auto& kv : mbx) if (kv.first >= 200 && kv.first < 300) printf("V %d %.9g\\n", kv.first, kv.second);')
        .replace('eval("mm-tick")', 'eval("lb-tick")'))
assert HOST.count("lb-tick") == 1 and "(int)id == 178" in HOST and '"V %d' in HOST, "the Minute Machine host changed: patch points not found"
CONSTANTS = ["X_POS", "Y_POS", "Z_POS", "ROTATION_A", "ROTATION_B", "ROTATION_C", "WALL_HOUR", "WALL_MINUTE", "WALL_SECOND"]
FIELDS = json.loads((ROOT / "wflevels/lantern_bridge/actor-map.json").read_text())["fields"]
AXES = {"x": "X_POS", "y": "Y_POS", "z": "Z_POS", "a": "ROTATION_A", "b": "ROTATION_B", "c": "ROTATION_C"}


class Host:
    def __init__(self, tmp: Path, ids, ix):
        self.ids, self.ix = ids, ix
        self.proc = subprocess.Popen([str(tmp / "host"), str(tmp / "bootstrap.fth"), str(tmp / "director.fth")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def settings(self, still: int, lights: int):
        who = self.ix["LanternBridgeSettings"]
        self.proc.stdin.write(f"P {who} {FIELDS['Camera motion']} {still}\nP {who} {FIELDS['Window and lantern lights']} {lights}\n")

    def frame(self, hour: int, minute: int, second: float):
        for name, v in (("WALL_HOUR", hour), ("WALL_MINUTE", minute), ("WALL_SECOND", second)):
            self.proc.stdin.write(f"M {self.ids[name]} {v!r}\n")
        self.proc.stdin.write("T\n")
        self.proc.stdin.flush()
        head = self.proc.stdout.readline().split()
        if not head or head[0] != "RESULT":
            raise RuntimeError(f"host: {head}")
        writes, cells = {}, {}
        while True:
            line = self.proc.stdout.readline().split()
            if line[0] == "END":
                break
            if line[0] == "W":
                writes[(int(line[1]), int(line[2]))] = float(line[3])
            else:
                cells[int(line[1])] = float(line[2])
        return int(head[1]), int(head[3]), int(head[5]), writes, cells

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=10)


def build(tmp: Path):
    ix = {name: 100 + i for i, name in enumerate(D.ACTORS)}
    shim = types.SimpleNamespace(definitions=lambda ix: D.script(ix, FIELDS), default_indices=lambda: ix)
    ids, ix = mm.build_with(tmp, HOST, CONSTANTS, shim)
    with (tmp / "bootstrap.fth").open("a") as f:
        f.write(": property@ 178 sys ;\n")                     # as scripting_zforth.cc registers it
    return ids, ix


def cases():
    out = []
    for hour in (0, 12, 1, 10):                                      # the hour show, frame by frame (25 fps)
        out += [(hour, 0, 0.013 + 0.04 * i) for i in range(626)]
    for minute, hours in ((15, (10,)), (30, (10, 11)), (45, (10,))):  # the solos; both lions
        for hour in hours:
            out += [(hour, minute, 0.007 + 0.1 * i) for i in range(85)]
    out += [(9, 59, 59.0), (10, 0, 10.0), (10, 30, 4.0), (23, 59, 59.0), (0, 0, 0.0)]
    out += [(10, 0, 0.0), (9, 59, 59.5), (10, 0, 12.0), (10, 0, 3.0)]      # jumps both ways mid-show
    out += [(14, m, s) for m in range(15) for s in (0.3, 13.7, 29.1, 44.9, 58.2)]  # a whole Journey quarter
    out += [(h, m, 0.0) for h, m in ((5, 30), (6, 0), (6, 31), (17, 20), (17, 45), (18, 0), (18, 31), (23, 0))]
    return out


def compare(tag, got, want, ids, ix, bad, worst):
    r, dsp, rsp, writes, cells = got
    if r != 0 or dsp != 0 or rsp != 0:
        bad.append(f"{tag}: VM result {r}, data stack {dsp}, return stack {rsp}")
        return
    poses, want_cells = want
    for (name, axis), value in poses.items():
        key = (ix[name], ids[AXES[axis]] if isinstance(axis, str) else axis)
        if key not in writes:
            bad.append(f"{tag} {name}.{axis}: not written")
            continue
        have = writes[key]
        if axis in ("a", "b", "c"):
            d, kind, lim = abs((have - value + .5) % 1.0 - .5), "rot", 2e-4
        else:
            # A float32 clock second (ulp 6e-5 s near 900) and float32 coefficients: 2 mm is the most a correct
            # director can differ from the float64 model here; the camera's fastest is 2.5 m/s.
            d, kind, lim = abs(have - value), "pos", 2e-3
        worst[kind] = max(worst[kind], d)
        if d > lim:
            bad.append(f"{tag} {name}.{axis}: forth {have:.6f} reference {value:.6f}")
    for c, value in want_cells.items():
        if abs(cells.get(c, -1) - value) > 1e-6:
            bad.append(f"{tag} cell {c}: forth {cells.get(c)} reference {value}")


def time_of_day(host, ix):
    """Time of day: each choice gives the sky, the lights and the lit windows of its own moment, the clock and the troupe
    keep the real time, and Local is the first frame again."""
    look = {ix[name] for name in ("LanternSkyDay", "LanternSkyWarm", "Sun", "Ambient")}
    bad, who = [], ix["LanternBridgeSettings"]
    for h, m, s in ((10, 8, 30.0), (22, 8, 30.0), (12, 0, 9.0)):
        real = host.frame(h, m, s)
        for choice in (1, 2, 3, 4, 0):
            sod = D.tod.look_seconds(choice, h * 3600 + m * 60 + s)
            host.proc.stdin.write(f"P {who} {FIELDS['Time of day']} 0\n")
            then = host.frame(int(sod // 3600), int(sod // 60) % 60, sod % 60)
            host.proc.stdin.write(f"P {who} {FIELDS['Time of day']} {choice}\n")
            got = host.frame(h, m, s)
            want = {k: (then if k[0] in look else real)[3][k] for k in real[3]}
            if got[:3] != (0, 0, 0) or got[3] != want or got[4] != then[4]:
                bad.append(f"{h:02}:{m:02} time of day {choice}: {[k for k in want if got[3].get(k) != want[k]][:5]} {got[:3]}")
    return bad


def run(tmp: Path):
    ids, ix = build(tmp)
    host = Host(tmp, ids, ix)
    bad, worst, count = [], {"pos": 0.0, "rot": 0.0}, 0
    try:
        for still, lights in ((0, 1), (1, 1), (0, 0)):
            host.settings(still, lights)
            for h, m, s in (cases() if (still, lights) == (0, 1) else cases()[::17]):
                count += 1
                compare(f"{h:02}:{m:02}:{s:06.3f} still={still} lights={lights}", host.frame(h, m, s),
                        tl.frame(h, m, s, still=still, lights=lights), ids, ix, bad, worst)
        # Switch both ways in a single VM, then remove all overrides to check the default.
        host.settings(0, 1)
        for trees in (1, 6, 2, 5, 4, 3, 1):
            host.proc.stdin.write(f"P {ix['LanternBridgeSettings']} {FIELDS['Trees']} {trees}\n")
            compare(f"trees={trees}", host.frame(10, 3, 14), tl.frame(10, 3, 14, trees=trees),
                    ids, ix, bad, worst)
            count += 1
        bad += time_of_day(host, ix)
        host.proc.stdin.write("Q\n")                               # no settings object: the defaults apply
        count += 1
        compare("defaults 21:40", host.frame(21, 40, 0.0), tl.frame(21, 40, 0.0), ids, ix, bad, worst)
    finally:
        host.close()
    return count, worst, bad


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        count, worst, bad = run(Path(tmp))
    for line in bad[:40]:
        print("FAIL", line)
    print(f"{count} frames; worst position {worst['pos'] * 1000:.3f} mm, rotation {worst['rot']:.2e} rev; "
          f"{len(bad)} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
